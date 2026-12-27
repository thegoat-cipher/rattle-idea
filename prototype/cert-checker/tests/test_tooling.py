"""Tooling tests (B3) and synthetic Rattle-shaped PIE fixture tests (B4).

Covers:
  * strict job document parsing (rq1-stack-cert-job/1);
  * emit_certificate / emit_job: analyzer driver, P2/P3 policy wiring,
    cross-policy verdict reporting, rejected/analyzer_failed manifests,
    deterministic canonical manifest bytes and manifest verification;
  * emit_cli subcommands (emit, verify, verify-manifest) and exit codes;
  * the byte-built Rattle-shaped static PIE fixture under tests/fixtures_elf:
    on-disk binary matches the builder, all newly accepted forms decode and
    verify (push rbp/mov rbp,rsp/sub rsp,imm prologue, lea-derived accesses,
    leave and matched mov rsp,reg epilogues, raw and RELA jump tables,
    spilled-slot restore, push/pop r/m64, P3 probe witness), and the
    documented remaining rejection points are exercised on mutated fixtures.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from fixtures_elf import rattle_pie as rp
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import Budget, serialize_cert
from certcheck.checker import RESERVE, check
from certcheck.decode import decode_region
from certcheck.elf import PF_R, PF_W, PF_X, parse_elf
from certcheck.errors import Reject
from certcheck.tooling import (
    JOB_FORMAT, MANIFEST_FORMAT, POLICY_PROFILES, emit_certificate, emit_job,
    parse_job_bytes, parse_manifest_bytes, policy_report, serialize_manifest,
    validate_policy, verify_manifest_bytes,
)

FIX_DIR = os.path.join(HERE, "fixtures_elf")
ELF_PATH = os.path.join(FIX_DIR, "rattle_shapes_pie.elf")
PLAN_PATH = os.path.join(FIX_DIR, "rattle_shapes_pie.plan.json")
FIXTURE_SHA256 = "48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c"
EXPECTED_PHI = {0: 64, 1: 24, 2: 72, 3: 40, 4: 40, 5: 48, 6: 56, 7: 4104,
                8: 40, 9: 40, 10: 32, 11: 80}
PROBE_DROP_PC = rp.TEXT_VA + 0x408
PROBE_TOUCH_PC = rp.TEXT_VA + 0x400
JT_RAW_PC = rp.TEXT_VA + 0x20C
JT_RELA_PC = rp.TEXT_VA + 0x28C


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def fixture_specs():
    return [FuncSpec(f["mir_id"], f["entry"], f["size"])
            for f in rp.build_plan_obj()["functions"]]


def fixture_elf() -> bytes:
    return read_bytes(ELF_PATH)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "certcheck.emit_cli", *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerFail(self, elf, specs, root, cls, msg=""):
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, root)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def assertManifestRejectMalformed(self, data: bytes, msg=""):
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_manifest_bytes(data)
        self.assertEqual(cm.exception.code, "malformed", msg)
        return cm.exception

    def assertJobRejectMalformed(self, data, msg=""):
        if isinstance(data, (dict, list)):
            data = json.dumps(data).encode("utf-8")
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_job_bytes(data)
        self.assertEqual(cm.exception.code, "malformed", msg)
        return cm.exception


# =========================================================================== B4 fixture

class TestRattlePieFixture(Base):
    def test_fixture_binary_matches_builder_and_elf_shape(self):
        elf = fixture_elf()
        self.assertEqual(elf, rp.build_rattle_pie())
        self.assertEqual(len(elf), 16384)
        self.assertEqual(hashlib.sha256(elf).hexdigest(), FIXTURE_SHA256)
        plan = json.loads(read_bytes(PLAN_PATH).decode("utf-8"))
        self.assertEqual(plan, rp.build_plan_obj())

        img = parse_elf(elf)
        self.assertEqual([(s.flags, s.offset, s.vaddr) for s in img.load_segments],
                         [(PF_R, 0x0000, 0x0000),
                          (PF_R | PF_X, 0x1000, 0x1000),
                          (PF_R, 0x2000, 0x2000),
                          (PF_R | PF_W, 0x3000, 0x3000)])
        self.assertEqual(len(img.relative_by_offset), 2)
        targets = rp.jump_table_targets()
        self.assertEqual(img.relative_by_offset[rp.JRELA_SLOT].r_addend, targets[4])
        self.assertEqual(img.relative_by_offset[rp.DATA_PTR_SLOT].r_addend, rp.JRAW_SLOT)
        raw_slot = img.ro_bytes(rp.JRAW_SLOT, 8)
        self.assertEqual(int.from_bytes(raw_slot, "little"), targets[3])
        # no PT_INTERP
        self.assertFalse(any(s.p_type == 3 for s in img.segments))
        # RELA addend slot reads through the relocation table
        self.assertEqual(img.reloc_qword(rp.JRELA_SLOT), targets[4])

    def test_fixture_decodes_all_newly_accepted_forms(self):
        elf = fixture_elf()
        bodies = rp.function_bodies()
        decoded = {}
        for mid, name, entry in rp.FUNCS:
            ins, err = decode_region(entry, bodies[mid])
            self.assertIsNone(err, name)
            self.assertEqual(ins[0].pc, entry)
            decoded[mid] = ins

        # Rattle-style prologue push rbp; mov rbp,rsp; sub rsp,imm
        std = decoded[0]
        self.assertEqual([i.cls for i in std[:4]], ["Neutral", "Push", "MovRbpRsp", "SubRspImm"])
        self.assertEqual(std[3].imm, 0x30)
        self.assertEqual([i.cls for i in std[-2:]], ["Leave", "Ret"])

        # lea-derived stack addresses/accesses (rsp and rbp base)
        leas = [i for i in std if i.cls == "LeaStackAddr"]
        self.assertEqual([(i.base, i.imm, i.dest_reg) for i in leas],
                         [("rsp", 0x20, "rax"), ("rbp", -0x18, "rdx"), ("rsp", 8, "rcx")])
        mem_ops = [i for i in std if i.cls == "Neutral" and i.base_reg is not None]
        self.assertEqual([(i.base_reg, i.is_read, i.is_write) for i in mem_ops],
                         [("rax", False, True), ("rdx", False, True), ("rcx", True, False)])

        # frame_lea_above_save: above-entry save, matched mov rsp,reg restore, lea rbp access
        fl = decoded[2]
        self.assertEqual([i.cls for i in fl[:5]],
                         ["Neutral", "LeaStackAddr", "Guard", "Jcc", "StackOp"])
        self.assertEqual((fl[4].base, fl[4].disp, fl[4].width, fl[4].store_reg),
                         ("rsp", 8, 8, "rbp"))
        ncr = [i for i in fl if i.cls == "NonConstRsp"]
        self.assertEqual([(i.form, i.reg) for i in ncr], [("mov_rsp_reg", "rax")])
        self.assertTrue(any(i.cls == "LeaRbp" for i in fl))
        self.assertTrue(any(i.cls == "LeaRspRbp" for i in fl))

        # jump tables: jmp [rip+slot]
        for mid in (3, 4):
            jmps = [i for i in decoded[mid] if i.cls == "JmpInd"]
            self.assertEqual(len(jmps), 1)
            self.assertEqual((jmps[0].mem_kind, jmps[0].base), ("mem_rip", None))

        # spilled-slot restore: rbp slot store/load + mov rsp,rax
        sp = decoded[5]
        slots = [i for i in sp if i.cls == "StackOp" and i.base == "rbp" and i.disp == -8]
        self.assertEqual([(i.is_write, i.is_read, i.dest_reg, i.store_reg) for i in slots],
                         [(True, False, None, "rax"), (False, True, "rax", None)])

        # push/pop r/m64 memory forms
        ppm = decoded[6]
        pmem = [i for i in ppm if i.cls == "Push" and i.mem_kind == "mem_stack"]
        popmem = [i for i in ppm if i.cls == "Pop" and i.mem_kind == "mem_stack"]
        self.assertEqual([(i.base, i.disp, i.width) for i in pmem],
                         [("rsp", 0x10, 8), ("rbp", -0x10, 8)])
        self.assertEqual([(i.base, i.disp, i.width, i.is_write) for i in popmem],
                         [("rsp", 0x10, 8, True)])
        self.assertTrue(any(i.cls == "Leave" for i in ppm))

        # probe_drop: touch store + sub rsp,4096 + guard + add + ret
        pd = decoded[7]
        self.assertEqual([i.cls for i in pd],
                         ["StackOp", "SubRspImm", "Guard", "Jcc", "AddRspImm", "Ret"])
        self.assertEqual((pd[0].base, pd[0].disp, pd[0].width), ("rsp", -4096, 8))
        self.assertEqual(pd[1].imm, 4096)

        # shld_shrd_forms: shld/shrd reg,reg and stack read+write form
        sh = decoded[8]
        self.assertEqual([i.cls for i in sh[:5]],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm", "StackOp"])
        self.assertEqual([(i.is_read, i.is_write, i.base, i.disp, i.width)
                          for i in sh if i.cls == "StackOp"],
                         [(False, True, "rsp", 0x10, 8),
                          (True, False, "rsp", 0x10, 8),
                          (True, True, "rsp", 0x10, 8),
                          (False, True, "rsp", 0x18, 8)])
        self.assertEqual([i.dest_reg for i in sh if i.cls == "Neutral" and i.dest_reg],
                         ["rax", "rdx", "rax", "r8"])

        # movbe_crc32_forms: movbe load/store/reg, crc32 8/4/4/8-byte sources,
        # bswap/popcnt/lzcnt/tzcnt dests, fences, clflush read
        mc = decoded[9]
        self.assertEqual([i.cls for i in mc[:5]],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm", "StackOp"])
        self.assertEqual([(i.base, i.disp, i.width, i.is_read, i.is_write) for i in mc
                          if i.cls == "StackOp"],
                         [("rsp", 0x10, 8, False, True),
                          ("rsp", 0x10, 8, True, False),
                          ("rsp", 0x18, 8, False, True),
                          ("rsp", 0x10, 8, True, False),
                          ("rsp", 0x14, 4, True, False),
                          ("rsp", 0x1c, 4, True, False),
                          ("rsp", 0x10, 8, True, False),
                          ("rsp", 0x10, 1, True, False)])
        self.assertEqual([i.dest_reg for i in mc if i.cls == "StackOp" and i.dest_reg],
                         ["rax", "rax", "rcx", "r9", "r10"])
        self.assertEqual([i.dest_reg for i in mc if i.cls == "Neutral" and i.dest_reg],
                         ["rdx", "rax", "r11", "r12", "r13"])
        self.assertEqual(sum(1 for i in mc if i.cls == "Neutral" and i.dest_reg is None), 4)

        # call_loop: stable-depth loop containing call leaf
        cl = decoded[10]
        self.assertEqual([i.cls for i in cl],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm", "Neutral",
                          "CallRel", "Neutral", "Neutral", "Jcc", "AddRspImm",
                          "Pop", "Ret"])
        self.assertEqual(cl[5].pc, rp.FUNCS[10][2] + 0x0E)

        # const_index_fold: 32-bit mov imm index candidate + indexed stack access
        cf = decoded[11]
        self.assertEqual([i.cls for i in cf],
                         ["Push", "MovRbpRsp", "SubRspImm", "Neutral",
                          "LeaStackAddr", "Neutral", "Leave", "Ret"])
        self.assertEqual((cf[2].imm, cf[3].dest_reg, cf[3].const_imm),
                         (0x30, "rdx", 2))
        self.assertEqual((cf[4].base, cf[4].imm, cf[4].dest_reg),
                         ("rsp", -0x20, "rax"))
        self.assertEqual((cf[5].index_reg, cf[5].scale, cf[5].sib_base_reg,
                          cf[5].disp, cf[5].is_read),
                         ("rdx", 8, "rax", 0, True))

    def test_fixture_const_index_fold_function(self):
        elf = fixture_elf()
        res = emit_certificate(elf, fixture_specs(), 0, policy="claim")
        self.assertEqual(res.status, "verified")
        f = [f for f in res.cert.functions if f.mir_id == 11][0]
        self.assertEqual(f.frame_bound, 80)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (8, 8), (8, 8), (56, 56), (56, 56),
                          (56, 56), (56, 56), (0, 0)])
        self.assertAccept(check(elf, res.cert_bytes, probe_policy="claim"))

    def test_fixture_claim_certificate_verified_and_manifest(self):
        elf = fixture_elf()
        specs = fixture_specs()
        res = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(res.status, "verified")
        self.assertTrue(res.ok)
        self.assertIsNone(res.failure)
        self.assertEqual(res.policy, "claim")
        self.assertEqual(res.cert_bytes, serialize_cert(res.cert))
        self.assertAccept(check(elf, res.cert_bytes, probe_policy="claim"))

        cert = res.cert
        self.assertEqual({f.mir_id: f.frame_bound for f in cert.functions}, EXPECTED_PHI)
        self.assertTrue(all(f.dynamic == [] for f in cert.functions))
        self.assertTrue(all(f.probes == [] for f in cert.functions))
        targets = {f.mir_id: [(p.pc, p.targets) for p in f.pcs if p.targets is not None]
                   for f in cert.functions if any(p.targets is not None for p in f.pcs)}
        self.assertEqual(targets, {3: [(JT_RAW_PC, [3])], 4: [(JT_RELA_PC, [4])]})
        # rbp interval tracked in the leave-shaped std_leave and frame_lea functions
        self.assertTrue(any(p.rbp_lo == 8 and p.rbp_hi == 8
                            for p in cert.functions[0].pcs))

        man = res.manifest
        self.assertEqual(man["format"], MANIFEST_FORMAT)
        self.assertEqual(man["status"], "verified")
        self.assertEqual(man["image"], {"sha256": FIXTURE_SHA256, "size": 16384})
        csha = hashlib.sha256(res.cert_bytes).hexdigest()
        self.assertEqual(man["certificate"], {"sha256": csha, "size": len(res.cert_bytes)})
        self.assertEqual(man["analyzer"]["name"], "certcheck-analyzer")
        self.assertEqual([f["mir_id"] for f in man["functions"]], list(range(12)))
        self.assertEqual({f["mir_id"]: f["frame_bound"] for f in man["functions"]},
                         EXPECTED_PHI)
        self.assertEqual(man["policy_report"]["claim"]["accepted"], True)
        self.assertEqual(man["policy_report"]["claim"]["meta"]["w_max"], 4096)
        self.assertEqual(man["policy_report"]["claim"]["meta"]["phi"],
                         {str(k): v for k, v in EXPECTED_PHI.items()})
        self.assertEqual(man["policy_report"]["explicit"]["accepted"], False)
        self.assertEqual(man["policy_report"]["explicit"]["code"], "probe_missing")
        self.assertEqual(man["policy_report"]["explicit"]["at"], [7, PROBE_DROP_PC])
        self.assertIsNone(man["failure"])
        self.assertEqual(manifest_bytes_canonical(res), res.manifest_bytes)
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])

        # deterministic emission
        res2 = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(res2.cert_bytes, res.cert_bytes)
        self.assertEqual(res2.manifest_bytes, res.manifest_bytes)

    def test_fixture_explicit_certificate_probe_and_policy_direction(self):
        elf = fixture_elf()
        specs = fixture_specs()
        res = emit_certificate(elf, specs, 0, policy="explicit")
        self.assertEqual(res.status, "verified")
        self.assertAccept(check(elf, res.cert_bytes, probe_policy="explicit"))
        probes = [(w.drop_pc, w.touch_pcs, w.ks) for w in res.cert.functions[7].probes]
        self.assertEqual(probes, [(PROBE_DROP_PC, [PROBE_TOUCH_PC], [4096])])
        self.assertTrue(all(f.probes == [] for f in res.cert.functions if f.mir_id != 7))
        self.assertEqual(res.manifest["policy_report"]["explicit"]["accepted"], True)
        self.assertEqual(res.manifest["policy_report"]["claim"]["accepted"], False)
        self.assertEqual(res.manifest["policy_report"]["claim"]["code"], "probe_unexpected")
        self.assertEqual(res.manifest["policy_report"]["claim"]["at"], [7, PROBE_DROP_PC])
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])

        # an explicit-policy certificate is refused by claim policy
        self.assertReject(check(elf, res.cert_bytes, probe_policy="claim"), "probe_unexpected")
        # dropping the witness gives the claim-policy certificate; explicit refuses it
        no_probe = replace(res.cert, functions=[
            replace(f, probes=[]) if f.mir_id == 7 else f for f in res.cert.functions])
        no_probe_bytes = serialize_cert(no_probe)
        self.assertAccept(check(elf, no_probe_bytes, probe_policy="claim"))
        v = check(elf, no_probe_bytes, probe_policy="explicit")
        self.assertReject(v, "probe_missing")
        self.assertEqual(v.at, (7, PROBE_DROP_PC))
        claim_res = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(no_probe_bytes, claim_res.cert_bytes)

    def test_fixture_extra_functions_are_outside_certified_regions(self):
        elf = fixture_elf()
        extras = rp.extra_specs()
        self.assertEqual([e[0] for e in extras], [12, 13, 14, 15, 16, 17, 18])
        certified = fixture_specs()
        cert, cb = analyze(elf, certified, 0)
        self.assertAccept(check(elf, cb))
        for mid, entry, size in extras:
            for f in cert.functions:
                self.assertFalse(f.entry <= entry < f.entry + f.size,
                                 f"extra {mid} overlaps certified function {f.mir_id}")
        self.assertEqual(sorted(f.mir_id for f in cert.functions), list(range(12)))

    def test_remaining_rejection_points_on_fixture(self):
        elf = fixture_elf()
        bodies = rp.function_bodies()
        extra = {mid: (entry, size) for mid, entry, size in rp.extra_specs()}

        # ud2: runtime-only instruction excluded from the user-code subset
        e = self.assertAnalyzerFail(elf, [FuncSpec(12, extra[12][0], extra[12][1])], 12,
                                    "unsupported_instr", "ud2")
        self.assertIn("runtime-only", e.detail.lower())

        # unmatched mov rsp,rax (no stack-pointer provenance)
        self.assertAnalyzerFail(elf, [FuncSpec(13, extra[13][0], extra[13][1])], 13,
                                "unsupported_dynamic", "mov rsp,rax")

        # above-entry non-save store (rdi not callee-saved)
        self.assertAnalyzerFail(elf, [FuncSpec(14, extra[14][0], extra[14][1])], 14,
                                "access_above_entry", "mov [rsp+8],rdi")

        # call at depth 32 (not 8 mod 16): align
        leaf_entry = rp.FUNCS[1][2]
        leaf_size = len(bodies[1])
        mis_specs = [FuncSpec(1, leaf_entry, leaf_size),
                     FuncSpec(15, extra[15][0], extra[15][1])]
        self.assertAnalyzerFail(elf, mis_specs, 15, "align", "misaligned call")

        # indexed memory operand through a lea-derived stack pointer
        e = self.assertAnalyzerFail(elf, [FuncSpec(16, extra[16][0], extra[16][1])], 16,
                                    "indexed_stack_access", "indexed stack-derived access")
        self.assertEqual(e.at, (16, extra[16][0] + 0x09))

        # stack-derived pointer escaped to non-stack memory then reloaded
        e = self.assertAnalyzerFail(elf, [FuncSpec(17, extra[17][0], extra[17][1])], 17,
                                    "stack_ptr_escape", "stack pointer escape")
        self.assertEqual(e.at, (17, extra[17][0] + 0x10))

        # constant index killed by mov edx,ecx before the indexed access
        e = self.assertAnalyzerFail(elf, [FuncSpec(18, extra[18][0], extra[18][1])], 18,
                                    "indexed_stack_access", "killed-constant index")
        self.assertEqual(e.at, (18, extra[18][0] + 0x10))

        # DT_NEEDED rejected by the ELF subset
        need_elf = rp.build_rattle_pie(dynamic_extra=[(rp.DT_NEEDED, 1)])
        with self.assertRaises(Reject) as cm:
            parse_elf(need_elf)
        self.assertEqual(cm.exception.code, "dynamic_needed")
        res = emit_certificate(need_elf, fixture_specs(), 0)
        self.assertEqual(res.status, "analyzer_failed")
        self.assertIsNone(res.cert_bytes)
        self.assertEqual(res.manifest["failure"]["class"], "elf")
        self.assertIn("dynamic_needed", res.manifest["failure"]["detail"])
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, need_elf), [])

        # jump-table slot in a writable segment: not statically readable
        rw_elf = rp.build_rattle_pie(rodata_flags=PF_R | PF_W)
        self.assertAnalyzerFail(rw_elf, fixture_specs(), 0, "unsupported_indirect",
                                "writable jump-table slot")

        # writable text and non-ET_DYN rejected at ELF parse
        with self.assertRaises(Reject) as cm2:
            parse_elf(rp.build_rattle_pie(text_flags=PF_R | PF_W | PF_X))
        self.assertEqual(cm2.exception.code, "writable_text")
        with self.assertRaises(Reject) as cm3:
            parse_elf(rp.build_rattle_pie(e_type=2))
        self.assertEqual(cm3.exception.code, "elf_header")


def manifest_bytes_canonical(res) -> bytes:
    return serialize_manifest(parse_manifest_bytes(res.manifest_bytes))


# =========================================================================== B3 job

class TestJobDocument(Base):
    def test_job_plan_roundtrip(self):
        job_bytes = read_bytes(PLAN_PATH)
        job = parse_job_bytes(job_bytes)
        self.assertEqual(job.elf_name, "rattle_shapes_pie.elf")
        self.assertEqual(job.root_id, 0)
        self.assertEqual(job.policy, "claim")
        self.assertEqual(job.hints, {})
        self.assertIsNone(job.budget)
        self.assertEqual(len(job.functions), 12)
        self.assertEqual([s.mir_id for s in job.functions], list(range(12)))
        self.assertEqual(job.names[0], "std_leave")
        self.assertEqual(job.names[7], "probe_drop")
        self.assertEqual(job.names[8], "shld_shrd_forms")
        self.assertEqual(job.names[9], "movbe_crc32_forms")
        self.assertEqual(job.names[10], "call_loop")
        self.assertEqual(job.names[11], "const_index_fold")
        self.assertEqual(job.functions[11],
                         FuncSpec(11, rp.TEXT_VA + 0x640,
                                  rp.build_plan_obj()["functions"][11]["size"]))
        self.assertEqual(job.functions[3], FuncSpec(3, rp.TEXT_VA + 0x200,
            rp.build_plan_obj()["functions"][3]["size"]))

        doc = {
            "format": JOB_FORMAT,
            "elf": "x.elf",
            "root_id": 7,
            "policy": "explicit",
            "functions": [
                {"mir_id": 7, "entry": "0x1400", "size": 28},
                {"mir_id": 3, "entry": rp.TEXT_VA + 0x200, "size": 25, "name": "jt"},
            ],
            "hints": [{"pc": "0x120C", "targets": [3]}],
            "budget": {"B_root": 2048, "E_rt": 16, "E_sig": 32},
        }
        job2 = parse_job_bytes(json.dumps(doc).encode("utf-8"))
        self.assertEqual(job2.elf_name, "x.elf")
        self.assertEqual(job2.root_id, 7)
        self.assertEqual(job2.policy, "explicit")
        self.assertEqual(job2.functions[0], FuncSpec(7, 0x1400, 28))
        self.assertEqual(job2.functions[1].entry, rp.TEXT_VA + 0x200)
        self.assertEqual(job2.hints, {0x120C: [3]})
        self.assertEqual(job2.budget, Budget(B_root=2048, E_rt=16, E_sig=32,
                                             reserve=RESERVE, threshold=2048 + 16 + 32))

    def test_job_validation_rejects_bad_documents(self):
        good = rp.build_plan_obj()

        def clone():
            return copy.deepcopy(good)

        # top-level structural errors
        d = clone(); d["extra"] = 1
        self.assertJobRejectMalformed(d, "unknown top key")
        d = clone(); d["format"] = "rq1-stack-cert-job/2"
        self.assertJobRejectMalformed(d, "bad format")
        d = clone(); d["elf"] = ""
        self.assertJobRejectMalformed(d, "empty elf")
        d = clone(); d["elf"] = 5
        self.assertJobRejectMalformed(d, "non-string elf")
        d = clone(); d["root_id"] = True
        self.assertJobRejectMalformed(d, "bool root_id")
        d = clone(); d["root_id"] = -1
        self.assertJobRejectMalformed(d, "negative root_id")
        d = clone(); d["root_id"] = 1 << 32
        self.assertJobRejectMalformed(d, "root_id > u32")
        d = clone(); del d["functions"]
        self.assertJobRejectMalformed(d, "missing functions")
        for bad_funcs in ([], {}, "x"):
            d = clone(); d["functions"] = bad_funcs
            self.assertJobRejectMalformed(d, f"bad functions {type(bad_funcs).__name__}")

        # function entry errors
        d = clone(); d["functions"][0]["size"] = 0
        self.assertJobRejectMalformed(d, "zero size")
        d = clone(); d["functions"][0]["size"] = True
        self.assertJobRejectMalformed(d, "bool size")
        d = clone(); d["functions"][0]["size"] = 1.0
        self.assertJobRejectMalformed(d, "float size")
        d = clone(); d["functions"][1]["mir_id"] = 0
        self.assertJobRejectMalformed(d, "duplicate mir_id")
        d = clone(); d["functions"][0]["entry"] = -1
        self.assertJobRejectMalformed(d, "negative entry")
        d = clone(); d["functions"][0]["entry"] = 1.5
        self.assertJobRejectMalformed(d, "float entry")
        d = clone(); d["functions"][0]["entry"] = "1000"
        self.assertJobRejectMalformed(d, "decimal string entry")
        d = clone(); d["functions"][0]["entry"] = "0x"
        self.assertJobRejectMalformed(d, "empty hex entry")
        d = clone(); d["functions"][0]["entry"] = "0x1g"
        self.assertJobRejectMalformed(d, "bad hex entry")
        d = clone(); d["functions"][0]["entry"] = 1 << 64
        self.assertJobRejectMalformed(d, "entry > u64")
        d = clone(); d["functions"][0]["name"] = 3
        self.assertJobRejectMalformed(d, "non-string name")
        d = clone(); d["functions"][0]["extra"] = 0
        self.assertJobRejectMalformed(d, "unknown function key")

        # hints / policy / budget
        d = clone(); d["hints"] = {}
        self.assertJobRejectMalformed(d, "hints not array")
        d = clone(); d["hints"] = [{"pc": 1, "targets": []}]
        self.assertJobRejectMalformed(d, "empty hint targets")
        d = clone(); d["hints"] = [{"pc": 1, "targets": [True]}]
        self.assertJobRejectMalformed(d, "bool hint target")
        d = clone(); d["hints"] = [{"pc": 1, "targets": [0]}, {"pc": 1, "targets": [1]}]
        self.assertJobRejectMalformed(d, "duplicate hint pc")
        d = clone(); d["hints"] = [{"pc": 1, "targets": [0], "x": 1}]
        self.assertJobRejectMalformed(d, "unknown hint key")
        d = clone(); d["policy"] = "P3"
        self.assertJobRejectMalformed(d, "bad policy")
        d = clone(); d["budget"] = {"B_root": 1024, "E_rt": 16}
        self.assertJobRejectMalformed(d, "budget missing key")
        d = clone(); d["budget"] = {"B_root": 1024, "E_rt": 16, "E_sig": 0, "reserve": 4112}
        self.assertJobRejectMalformed(d, "budget unknown key")
        d = clone(); d["budget"] = {"B_root": -1, "E_rt": 16, "E_sig": 0}
        self.assertJobRejectMalformed(d, "budget negative")
        d = clone(); d["budget"] = {"B_root": True, "E_rt": 16, "E_sig": 0}
        self.assertJobRejectMalformed(d, "budget bool")

        # raw JSON errors: duplicate key, trailing data, BOM, non-UTF-8
        self.assertJobRejectMalformed(b'{"root_id":0,"root_id":0}', "duplicate key")
        self.assertJobRejectMalformed(json.dumps(good).encode() + b"x", "trailing")
        self.assertJobRejectMalformed(b"\xef\xbb\xbf" + json.dumps(good).encode(), "BOM")
        self.assertJobRejectMalformed(b"\xff\xfe", "non-utf8")

    def test_policy_profiles_cover_both_policies(self):
        self.assertEqual(validate_policy("claim"), "claim")
        self.assertEqual(validate_policy("explicit"), "explicit")
        with self.assertRaises(ValueError):
            validate_policy("other")
        self.assertEqual(set(POLICY_PROFILES), {"claim", "explicit"})
        self.assertEqual(POLICY_PROFILES["claim"]["profile"], "P1+P2")
        self.assertEqual(POLICY_PROFILES["claim"]["probes"], "forbidden")
        self.assertEqual(POLICY_PROFILES["explicit"]["profile"], "P1+P2+P3")
        self.assertEqual(POLICY_PROFILES["explicit"]["probes"], "required")


# =========================================================================== B3 emit/manifest

class TestEmitDriver(Base):
    def test_emit_job_policy_override_and_bad_policy(self):
        elf = fixture_elf()
        job = parse_job_bytes(read_bytes(PLAN_PATH))
        r_claim = emit_job(job, elf)
        self.assertEqual((r_claim.status, r_claim.policy), ("verified", "claim"))
        self.assertEqual(r_claim.cert.functions[7].probes, [])
        r_exp = emit_job(job, elf, policy="explicit")
        self.assertEqual((r_exp.status, r_exp.policy), ("verified", "explicit"))
        self.assertEqual(len(r_exp.cert.functions[7].probes), 1)
        self.assertNotEqual(r_claim.cert_bytes, r_exp.cert_bytes)
        with self.assertRaises(ValueError):
            emit_job(job, elf, policy="nope")
        with self.assertRaises(ValueError):
            emit_certificate(elf, fixture_specs(), 0, policy="nope")

    def test_emit_unknown_root_records_analyzer_failure(self):
        elf = fixture_elf()
        specs = [FuncSpec(0, rp.FUNCS[0][2], rp.function_bodies()[0].__len__())]
        res = emit_certificate(elf, specs, 99)
        self.assertEqual(res.status, "analyzer_failed")
        self.assertIsNone(res.cert)
        self.assertIsNone(res.cert_bytes)
        self.assertEqual(res.manifest["failure"]["class"], "root")
        self.assertEqual(res.manifest["failure"]["at"], None)
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf), [])

    def test_emit_rejected_status_when_checker_refuses(self):
        elf = fixture_elf()
        specs = fixture_specs()
        # w_max is 4096 (probe_drop); E_sig 17 pushes E_sig + w_max past reserve 4112
        budget = Budget(B_root=1 << 20, E_rt=16, E_sig=17, reserve=RESERVE,
                        threshold=(1 << 20) + 16 + 17)
        expected_codes = {
            "claim": {"claim": "window_exceeded", "explicit": "probe_missing"},
            "explicit": {"claim": "probe_unexpected", "explicit": "window_exceeded"},
        }
        for pol in ("claim", "explicit"):
            res = emit_certificate(elf, specs, 0, policy=pol, budget=budget)
            self.assertEqual(res.status, "rejected", pol)
            self.assertFalse(res.ok)
            self.assertIsNotNone(res.cert_bytes)
            self.assertIsNone(res.failure)
            for p in ("claim", "explicit"):
                rep = res.manifest["policy_report"][p]
                self.assertFalse(rep["accepted"], f"{pol}/{p}")
                self.assertEqual(rep["code"], expected_codes[pol][p], f"{pol}/{p}")
            self.assertEqual(res.manifest["status"], "rejected")
            self.assertEqual(res.manifest["certificate"]["size"], len(res.cert_bytes))
            self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])

    def test_emit_analyzer_failure_manifest(self):
        elf_need = rp.build_rattle_pie(dynamic_extra=[(rp.DT_NEEDED, 1)])
        specs = fixture_specs()
        res = emit_certificate(elf_need, specs, 0)
        self.assertEqual(res.status, "analyzer_failed")
        self.assertFalse(res.ok)
        self.assertIsNone(res.cert)
        self.assertIsNone(res.cert_bytes)
        self.assertEqual(res.failure, res.manifest["failure"])
        man = parse_manifest_bytes(res.manifest_bytes)
        self.assertEqual(man["format"], MANIFEST_FORMAT)
        self.assertEqual(man["status"], "analyzer_failed")
        self.assertIsNone(man["certificate"])
        self.assertIsNone(man["analyzer"])
        self.assertEqual(man["functions"], [])
        self.assertIsNone(man["policy_report"])
        self.assertEqual(man["failure"]["class"], "elf")
        self.assertIn("dynamic_needed", man["failure"]["detail"])
        self.assertEqual(hashlib.sha256(elf_need).hexdigest(), man["image"]["sha256"])
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf_need), [])
        # supplying certificate bytes with an analyzer_failed manifest is a problem
        probs = verify_manifest_bytes(res.manifest_bytes, elf_need, b"cert")
        self.assertTrue(any("certificate supplied" in p for p in probs))

    def test_policy_report_matches_manifest_and_checker(self):
        elf = fixture_elf()
        res = emit_certificate(elf, fixture_specs(), 0, policy="claim")
        report = policy_report(elf, res.cert_bytes)
        self.assertEqual(report, res.manifest["policy_report"])
        self.assertEqual(report["claim"]["meta"]["phi"],
                         {str(k): v for k, v in EXPECTED_PHI.items()})
        self.assertEqual(report["claim"]["meta"]["reserve"], RESERVE)
        self.assertEqual(report["claim"]["meta"]["E_sig"], 0)
        self.assertEqual(report["explicit"]["at"], [7, PROBE_DROP_PC])
        self.assertEqual(report["explicit"]["meta"], {})
        self.assertEqual(report["claim"], parse_manifest_bytes(res.manifest_bytes)["policy_report"]["claim"])


class TestManifestStrictAndVerify(Base):
    def _valid(self):
        elf = fixture_elf()
        res = emit_certificate(elf, fixture_specs(), 0, policy="claim")
        return elf, res

    def _tamper(self, res, mutate):
        obj = copy.deepcopy(res.manifest)
        mutate(obj)
        return serialize_manifest(obj)

    def test_manifest_parse_rejects_malformed_and_inconsistent(self):
        elf, res = self._valid()
        man = parse_manifest_bytes(res.manifest_bytes)
        self.assertEqual(man["format"], MANIFEST_FORMAT)
        self.assertEqual(serialize_manifest(man), res.manifest_bytes)

        cases = []
        def add(mut, msg):
            cases.append((self._tamper(res, mut), msg))
        add(lambda o: o.__setitem__("extra", 1), "unknown key")
        add(lambda o: o.__setitem__("format", "rq1-stack-cert-manifest/2"), "bad format")
        add(lambda o: o.__setitem__("policy", "P3"), "bad policy")
        add(lambda o: o.__setitem__("status", "maybe"), "bad status")
        add(lambda o: o["image"].__setitem__("sha256", "ABC"), "bad image sha")
        add(lambda o: o["image"].__setitem__("size", True), "bool size")
        add(lambda o: o["certificate"].__setitem__("sha256", "0" * 64), "cert sha shape ok then verify catches")
        add(lambda o: o.__setitem__("certificate", None), "verified without cert")
        add(lambda o: o.pop("failure"), "missing failure key")
        add(lambda o: o["policy_report"]["claim"].__setitem__("accepted", False), "verified/rejected mismatch")
        add(lambda o: (o.__setitem__("status", "rejected")), "rejected with accepted verdict")
        add(lambda o: (o.__setitem__("status", "analyzer_failed"),
                       o.__setitem__("certificate", None),
                       o.__setitem__("analyzer", None),
                       o.__setitem__("functions", []),
                       o.__setitem__("policy_report", None),
                       o.__setitem__("failure", None)), "analyzer_failed without failure")
        add(lambda o: o["policy_report"]["claim"].__setitem__("at", [1]), "bad at length")
        add(lambda o: o["policy_report"]["claim"]["meta"].__setitem__("bogus", 1), "unknown meta key")
        add(lambda o: o["policy_report"]["claim"]["meta"]["phi"].__setitem__("x", 1), "bad phi key")
        add(lambda o: o["policy_report"]["claim"]["meta"]["phi"].__setitem__("\u00b2", 1),
            "unicode digit phi key")
        add(lambda o: o["policy_report"]["claim"]["meta"].__setitem__("w_max", 1.5), "float meta")
        add(lambda o: o["functions"][0].__setitem__("probes", -1), "negative probes")
        add(lambda o: o["functions"][0].__setitem__("mir_id", True), "bool mir_id")
        add(lambda o: o.__setitem__("failure", {"class": "x", "detail": "", "at": None}),
            "failure on verified")
        for data, msg in cases:
            if msg == "cert sha shape ok then verify catches":
                # parse accepts a well-formed hash; verification catches the mismatch
                parsed = parse_manifest_bytes(data)
                self.assertEqual(parsed["certificate"]["sha256"], "0" * 64)
                self.assertTrue(any("certificate sha256/size" in p for p in
                                    verify_manifest_bytes(data, elf, res.cert_bytes)))
                continue
            self.assertManifestRejectMalformed(data, msg)

        # raw JSON malformations
        raw_cases = [
            (b'{"format":"a","format":"b"}', "duplicate key"),
            (res.manifest_bytes + b"x", "trailing data"),
            (b"\xef\xbb\xbf" + res.manifest_bytes, "BOM"),
            (b"[]", "not object"),
        ]
        for data, msg in raw_cases:
            self.assertManifestRejectMalformed(data, msg)

    def test_verify_manifest_detects_tampering(self):
        elf, res = self._valid()
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])

        # image binding mismatch
        need_elf = rp.build_rattle_pie(dynamic_extra=[(rp.DT_NEEDED, 1)])
        probs = verify_manifest_bytes(res.manifest_bytes, need_elf, res.cert_bytes)
        self.assertTrue(any("image sha256" in p for p in probs))

        # missing / tampered certificate bytes
        probs = verify_manifest_bytes(res.manifest_bytes, elf, None)
        self.assertEqual(probs, ["certificate bytes required for status verified"])
        bad_cert = res.cert_bytes[:-1] + b" "
        probs = verify_manifest_bytes(res.manifest_bytes, elf, bad_cert)
        self.assertTrue(any("certificate sha256" in p for p in probs))

        # tampered verdict meta (well-formed manifest, canonical, but differs from re-check)
        def bump(o):
            o["policy_report"]["claim"]["meta"]["w_max"] = 4095
        probs = verify_manifest_bytes(self._tamper(res, bump), elf, res.cert_bytes)
        self.assertTrue(any("policy report differs" in p for p in probs))

        # non-canonical whitespace
        pretty = json.dumps(res.manifest, indent=2).encode("utf-8")
        probs = verify_manifest_bytes(pretty, elf, res.cert_bytes)
        self.assertTrue(any("not canonical" in p for p in probs))
        self.assertTrue(any("policy report" not in p for p in probs))

        # malformed manifest returns a problem instead of raising
        probs = verify_manifest_bytes(b"{", elf, res.cert_bytes)
        self.assertEqual(len(probs), 1)
        self.assertIn("manifest: malformed", probs[0])

        # explicit certificate pairs only with its own manifest/cert bytes
        res_e = emit_certificate(elf, fixture_specs(), 0, policy="explicit")
        self.assertEqual(verify_manifest_bytes(res_e.manifest_bytes, elf, res_e.cert_bytes), [])
        probs = verify_manifest_bytes(res_e.manifest_bytes, elf, res.cert_bytes)
        self.assertTrue(any("certificate sha256" in p for p in probs))


# =========================================================================== B3 CLI

class TestEmitCli(Base):
    def test_cli_emit_claim_then_verify(self):
        with tempfile.TemporaryDirectory() as td:
            p = run_cli("emit", PLAN_PATH, "--out-dir", td)
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual((out["status"], out["policy"]), ("verified", "claim"))
            cert_path = os.path.join(td, "rattle_shapes_pie.plan.cert.json")
            man_path = os.path.join(td, "rattle_shapes_pie.plan.manifest.json")
            self.assertEqual(out["certificate"], cert_path)
            self.assertEqual(out["manifest"], man_path)
            cert_bytes = read_bytes(cert_path)
            man_bytes = read_bytes(man_path)
            elf = fixture_elf()
            self.assertEqual(verify_manifest_bytes(man_bytes, elf, cert_bytes), [])
            man = parse_manifest_bytes(man_bytes)
            self.assertEqual(man["policy_report"]["claim"]["accepted"], True)
            self.assertEqual(man["policy_report"]["explicit"]["code"], "probe_missing")
            self.assertAccept(check(elf, cert_bytes, probe_policy="claim"))

            pv = run_cli("verify", ELF_PATH, cert_path, "--policy", "claim")
            self.assertEqual(pv.returncode, 0, pv.stderr)
            vout = json.loads(pv.stdout)
            self.assertEqual((vout["policy"], vout["accepted"]), ("claim", True))
            self.assertEqual(vout["report"]["explicit"]["code"], "probe_missing")

            pv2 = run_cli("verify", ELF_PATH, cert_path, "--policy", "explicit")
            self.assertEqual(pv2.returncode, 1, pv2.stderr)
            vout2 = json.loads(pv2.stdout)
            self.assertEqual((vout2["policy"], vout2["accepted"]), ("explicit", False))
            self.assertEqual(vout2["report"]["explicit"]["code"], "probe_missing")

            pm = run_cli("verify-manifest", ELF_PATH, man_path, "--cert", cert_path)
            self.assertEqual(pm.returncode, 0, pm.stdout + pm.stderr)
            self.assertEqual(json.loads(pm.stdout), {"ok": True, "problems": []})

    def test_cli_emit_explicit_override_and_verify_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            p = run_cli("emit", PLAN_PATH, "--out-dir", td, "--policy", "explicit")
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual((out["status"], out["policy"]), ("verified", "explicit"))
            cert_path = out["certificate"]
            man_path = out["manifest"]
            cert_bytes = read_bytes(cert_path)
            man_bytes = read_bytes(man_path)
            elf = fixture_elf()
            man = parse_manifest_bytes(man_bytes)
            self.assertEqual(man["policy_report"]["explicit"]["accepted"], True)
            self.assertEqual(man["policy_report"]["claim"]["code"], "probe_unexpected")
            self.assertEqual(verify_manifest_bytes(man_bytes, elf, cert_bytes), [])

            pv = run_cli("verify", ELF_PATH, cert_path, "--policy", "claim")
            self.assertEqual(pv.returncode, 1, pv.stderr)
            self.assertEqual(json.loads(pv.stdout)["report"]["claim"]["code"], "probe_unexpected")
            pv = run_cli("verify", ELF_PATH, cert_path, "--policy", "explicit")
            self.assertEqual(pv.returncode, 0, pv.stderr)
            self.assertTrue(json.loads(pv.stdout)["accepted"])

            # verify-manifest without --cert fails; with --cert succeeds
            pm0 = run_cli("verify-manifest", ELF_PATH, man_path)
            self.assertEqual(pm0.returncode, 1, pm0.stderr)
            out0 = json.loads(pm0.stdout)
            self.assertFalse(out0["ok"])
            self.assertIn("certificate bytes required", " ".join(out0["problems"]))
            pm1 = run_cli("verify-manifest", ELF_PATH, man_path, "--cert", cert_path)
            self.assertEqual(pm1.returncode, 0, pm1.stdout + pm1.stderr)
            self.assertTrue(json.loads(pm1.stdout)["ok"])

            # tampered manifest is rejected by verify-manifest
            obj = copy.deepcopy(man)
            obj["policy_report"]["explicit"]["meta"]["w_max"] = 4095
            bad_man = os.path.join(td, "tampered.manifest.json")
            with open(bad_man, "wb") as fh:
                fh.write(serialize_manifest(obj))
            pm2 = run_cli("verify-manifest", ELF_PATH, bad_man, "--cert", cert_path)
            self.assertEqual(pm2.returncode, 1, pm2.stderr)
            self.assertFalse(json.loads(pm2.stdout)["ok"])

    def test_cli_emit_rejected_and_analyzer_failed_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            # rejected: E_sig 17 + w_max 4096 > reserve 4112
            plan = rp.build_plan_obj()
            plan["budget"] = {"B_root": 1 << 20, "E_rt": 16, "E_sig": 17}
            plan["elf"] = ELF_PATH
            job_path = os.path.join(td, "rejected.plan.json")
            with open(job_path, "wb") as fh:
                fh.write(json.dumps(plan).encode("utf-8"))
            pr = run_cli("emit", job_path, "--out-dir", td)
            self.assertEqual(pr.returncode, 1, pr.stderr)
            pr_out = json.loads(pr.stdout)
            self.assertEqual(pr_out["status"], "rejected")
            self.assertIsNotNone(pr_out["certificate"])
            rej_man = parse_manifest_bytes(read_bytes(pr_out["manifest"]))
            self.assertEqual(rej_man["status"], "rejected")
            self.assertEqual(rej_man["policy_report"]["claim"]["code"], "window_exceeded")
            self.assertTrue(os.path.exists(pr_out["certificate"]))

            # analyzer_failed: DT_NEEDED ELF, no certificate file written
            mut_elf = os.path.join(td, "mutated_pie.elf")
            with open(mut_elf, "wb") as fh:
                fh.write(rp.build_rattle_pie(dynamic_extra=[(rp.DT_NEEDED, 1)]))
            plan2 = rp.build_plan_obj()
            plan2["elf"] = "mutated_pie.elf"
            job2 = os.path.join(td, "failed.plan.json")
            with open(job2, "wb") as fh:
                fh.write(json.dumps(plan2).encode("utf-8"))
            pf = run_cli("emit", job2, "--out-dir", td)
            self.assertEqual(pf.returncode, 1, pf.stderr)
            pf_out = json.loads(pf.stdout)
            self.assertEqual(pf_out["status"], "analyzer_failed")
            self.assertIsNone(pf_out["certificate"])
            failed_man = parse_manifest_bytes(read_bytes(pf_out["manifest"]))
            self.assertEqual(failed_man["status"], "analyzer_failed")
            self.assertIn("dynamic_needed", failed_man["failure"]["detail"])
            self.assertFalse(os.path.exists(os.path.join(td, "failed.plan.cert.json")))

    def test_cli_error_handling(self):
        with tempfile.TemporaryDirectory() as td:
            # missing job file
            p = run_cli("emit", os.path.join(td, "nope.json"), "--out-dir", td)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr)["error"], "io")

            # bad job JSON
            bad_job = os.path.join(td, "bad.json")
            with open(bad_job, "wb") as fh:
                fh.write(b'{"not":"a job"}')
            p = run_cli("emit", bad_job, "--out-dir", td)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr)["error"], "malformed")

            # job pointing at a missing ELF
            plan = rp.build_plan_obj()
            plan["elf"] = "missing.elf"
            job = os.path.join(td, "missing_elf.json")
            with open(job, "wb") as fh:
                fh.write(json.dumps(plan).encode("utf-8"))
            p = run_cli("emit", job, "--out-dir", td)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr)["error"], "io")

            # verify on missing cert
            p = run_cli("verify", ELF_PATH, os.path.join(td, "nope.cert"))
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr)["error"], "io")

            # malformed manifest -> verify-manifest reports ok=false, not a crash
            bad_man = os.path.join(td, "bad.manifest")
            with open(bad_man, "wb") as fh:
                fh.write(b"{")
            p = run_cli("verify-manifest", ELF_PATH, bad_man)
            self.assertEqual(p.returncode, 1, p.stderr)
            out = json.loads(p.stdout)
            self.assertFalse(out["ok"])
            self.assertEqual(len(out["problems"]), 1)

            # argparse rejects an unknown policy
            p = run_cli("verify", ELF_PATH, "x", "--policy", "P3")
            self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
