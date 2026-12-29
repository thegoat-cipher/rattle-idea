"""E7: backend-shaped PIE fixture + real-ELF preparation script tests.

Covers the separate deterministic backend_forms_pie fixture (rounds 1-6
decoder forms in prologue/epilogue/SSE streams), analyzer/checker/cert/
manifest determinism, byte parity across two emit runs, certificate
re-verification, and the Linux-host-only scripts/e7_real_elf_prepare.sh
(static checks on every host; execution only where a real bash exists).
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from fixtures_elf import backend_forms_pie as bp
from fixtures_elf import rattle_pie as rp
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import serialize_cert
from certcheck.checker import check
from certcheck.decode import decode_region
from certcheck.elf import PF_R, PF_W, PF_X, parse_elf
from certcheck.tooling import (
    emit_certificate, emit_job, parse_job_bytes, verify_manifest_bytes,
)

FIX_DIR = os.path.join(HERE, "fixtures_elf")
ELF_PATH = os.path.join(FIX_DIR, "backend_forms_pie.elf")
PLAN_PATH = os.path.join(FIX_DIR, "backend_forms_pie.plan.json")
SCRIPT_PATH = os.path.join(ROOT, "scripts", "e7_real_elf_prepare.sh")

ELF_SHA256 = "78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558"
PLAN_SHA256 = "997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04"
RATTLE_ELF_SHA256 = "ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8"
RATTLE_PLAN_SHA256 = "23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d"
EXPECTED_PHI = {0: 72, 1: 72, 2: 56, 3: 32, 4: 96, 5: 72, 6: 72}


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def fixture_specs():
    return [FuncSpec(f["mir_id"], f["entry"], f["size"])
            for f in bp.build_plan_obj()["functions"]]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "certcheck.emit_cli", *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def working_bash():
    bash = shutil.which("bash")
    if not bash:
        return None
    try:
        r = subprocess.run([bash, "-c", "exit 0"], capture_output=True, timeout=10)
        return bash if r.returncode == 0 else None
    except Exception:
        return None


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")


class TestBackendFormsFixture(Base):
    def test_fixture_hashes_match_builder_and_existing_fixture_unchanged(self):
        elf = read_bytes(ELF_PATH)
        self.assertEqual(elf, bp.build_backend_forms_pie())
        self.assertEqual(len(elf), 16384)
        self.assertEqual(hashlib.sha256(elf).hexdigest(), ELF_SHA256)
        plan_bytes = read_bytes(PLAN_PATH)
        self.assertEqual(hashlib.sha256(plan_bytes).hexdigest(), PLAN_SHA256)
        self.assertEqual(json.loads(plan_bytes.decode("utf-8")), bp.build_plan_obj())
        # byte determinism of the builder
        self.assertEqual(bp.build_backend_forms_pie(), elf)
        self.assertEqual(
            hashlib.sha256((json.dumps(bp.build_plan_obj(), indent=2) + "\n").encode()).hexdigest(),
            PLAN_SHA256)

        # rattle fixture files match the round-8 integrated (15-function) builder and hashes
        self.assertEqual(
            hashlib.sha256(read_bytes(os.path.join(FIX_DIR, "rattle_shapes_pie.elf"))).hexdigest(),
            RATTLE_ELF_SHA256)
        self.assertEqual(
            hashlib.sha256(read_bytes(os.path.join(FIX_DIR, "rattle_shapes_pie.plan.json"))).hexdigest(),
            RATTLE_PLAN_SHA256)
        self.assertEqual(
            hashlib.sha256(rp.build_rattle_pie()).hexdigest(), RATTLE_ELF_SHA256)

        img = parse_elf(elf)
        self.assertEqual([(s.flags, s.offset, s.vaddr) for s in img.load_segments],
                         [(PF_R, 0x0000, 0x0000),
                          (PF_R | PF_X, 0x1000, 0x1000),
                          (PF_R, 0x2800, 0x2800),
                          (PF_R | PF_W, 0x3000, 0x3000)])
        self.assertEqual(len(img.relative_by_offset), 1)
        self.assertFalse(any(s.p_type == 3 for s in img.segments))

    def test_decodes_rounds_1_to_6_forms(self):
        bodies = bp.function_bodies()
        decoded = {}
        for mid, name, entry in bp.FUNCS:
            ins, err = decode_region(entry, bodies[mid])
            self.assertIsNone(err, name)
            self.assertEqual(ins[0].pc, entry)
            decoded[mid] = ins

        # 0: backend prologue + SSE stream + leave
        s = decoded[0]
        self.assertEqual([i.cls for i in s[:4]],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm"])
        sse = [(i.cls, i.base, i.disp, i.width, i.is_read, i.is_write) for i in s
               if i.cls == "StackOp"]
        self.assertEqual(sse, [
            ("StackOp", "rsp", 0x18, 8, False, True),
            ("StackOp", "rsp", 0x20, 16, False, True),
            ("StackOp", "rsp", 0x20, 16, True, False),
            ("StackOp", "rsp", 0x30, 16, False, True),
            ("StackOp", "rsp", 0x30, 16, True, False),
            ("StackOp", "rsp", 0x18, 8, False, True),   # second movsd store
        ])
        self.assertEqual([i.cls for i in s[-2:]], ["Leave", "Ret"])

        # 1: movbe / crc32 / bswap / popcnt / fences / clflush + SSE
        m = decoded[1]
        self.assertEqual([i.cls for i in m[:5]],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm", "StackOp"])
        mem = [(i.base, i.disp, i.width, i.is_read, i.is_write) for i in m
               if i.cls == "StackOp"]
        self.assertEqual(mem, [
            ("rsp", 0x10, 8, False, True),
            ("rsp", 0x10, 8, True, False),
            ("rsp", 0x18, 8, False, True),
            ("rsp", 0x10, 8, True, False),
            ("rsp", 0x14, 4, True, False),
            ("rsp", 0x1c, 4, True, False),
            ("rsp", 0x10, 1, True, False),
            ("rsp", 0x20, 16, False, True),
            ("rsp", 0x20, 16, True, False),
        ])
        self.assertEqual([i.dest_reg for i in m if i.cls == "StackOp" and i.dest_reg],
                         ["rax", "rax", "rcx", "r9"])
        self.assertEqual([i.dest_reg for i in m if i.cls == "Neutral" and i.dest_reg],
                         ["rdx", "rax", "r11", "r12", "r13"])
        fences = [i for i in m if i.cls == "Neutral" and i.dest_reg is None]
        self.assertEqual(len(fences), 4)   # lfence, mfence, sfence + endbr64

        # 2: shld/shrd register and stack forms + SSE spill
        sh = decoded[2]
        self.assertEqual([i.dest_reg for i in sh if i.cls == "Neutral" and i.dest_reg],
                         ["rax", "rdx", "rax", "r8"])
        self.assertEqual([(i.is_read, i.is_write, i.base, i.disp, i.width)
                          for i in sh if i.cls == "StackOp"],
                         [(False, True, "rsp", 0x10, 8),
                          (True, False, "rsp", 0x10, 8),
                          (True, True, "rsp", 0x10, 8),
                          (False, True, "rsp", 0x18, 8),
                          (False, True, "rsp", 0x18, 8),
                          (True, False, "rsp", 0x18, 8)])

        # 3: stable loop with call + consecutive call
        cl = decoded[3]
        self.assertEqual([i.cls for i in cl],
                         ["Neutral", "Push", "MovRbpRsp", "SubRspImm", "Neutral",
                          "CallRel", "Neutral", "Neutral", "Jcc", "CallRel",
                          "AddRspImm", "Pop", "Ret"])

        # 4: folded const-index mov and movbe load
        cf = decoded[4]
        folded = [i for i in cf if i.index_reg == "rdx"]
        self.assertEqual([(i.index_reg, i.sib_base_reg, i.scale, i.disp, i.dest_reg)
                          for i in folded],
                         [("rdx", "rax", 8, 0, "rcx"), ("rdx", "rax", 8, 0, "rax")])
        self.assertEqual(cf[4].dest_reg, "rdx")
        self.assertEqual(cf[4].const_imm, 2)

        # 5: propagated constant chain (add/shl) before folded load
        cp = decoded[5]
        self.assertEqual([(i.const_op, i.const_width, i.const_arg)
                          for i in cp if i.const_op],
                         [("add", 4, 1), ("shl", 4, 1)])
        self.assertEqual(cp[4].const_imm, 3)

        # 6: push/pop memory + SSE + leave
        pp = decoded[6]
        self.assertEqual([(i.cls, i.base, i.disp, i.width)
                          for i in pp if i.cls in ("Push", "Pop") and i.mem_kind == "mem_stack"],
                         [("Push", "rsp", 0x10, 8), ("Pop", "rsp", 0x10, 8),
                          ("Push", "rbp", -0x10, 8)])
        self.assertTrue(any(i.cls == "Leave" for i in pp))

    def test_analyze_and_emit_deterministic_and_reverify(self):
        elf = read_bytes(ELF_PATH)
        specs = fixture_specs()
        res = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(res.status, "verified")
        self.assertTrue(res.ok)
        self.assertIsNone(res.failure)
        self.assertEqual(res.policy, "claim")
        self.assertEqual(res.cert_bytes, serialize_cert(res.cert))
        self.assertEqual({f.mir_id: f.frame_bound for f in res.cert.functions},
                         EXPECTED_PHI)
        self.assertTrue(all(f.dynamic == [] for f in res.cert.functions))
        self.assertTrue(all(f.probes == [] for f in res.cert.functions))
        self.assertAccept(check(elf, res.cert_bytes, probe_policy="claim"))
        self.assertAccept(check(elf, res.cert_bytes, probe_policy="explicit"))
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])
        self.assertEqual(res.manifest["image"],
                         {"sha256": ELF_SHA256, "size": 16384})
        self.assertEqual(res.manifest["status"], "verified")
        self.assertEqual([f["mir_id"] for f in res.manifest["functions"]],
                         list(range(7)))
        self.assertEqual({f["mir_id"]: f["frame_bound"] for f in res.manifest["functions"]},
                         EXPECTED_PHI)

        # second emit: exact byte parity for cert and manifest
        res2 = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(res2.cert_bytes, res.cert_bytes)
        self.assertEqual(res2.manifest_bytes, res.manifest_bytes)
        # analyzer itself is deterministic
        cert_a, cb_a = analyze(elf, specs, 0)
        cert_b, cb_b = analyze(elf, specs, 0)
        self.assertEqual(cb_a, cb_b)
        self.assertEqual(cb_a, res.cert_bytes)

        # job-driven emit: strict parse, same bytes, explicit policy verified too
        job = parse_job_bytes(read_bytes(PLAN_PATH))
        self.assertEqual(job.elf_name, "backend_forms_pie.elf")
        self.assertEqual(job.root_id, 0)
        r_claim = emit_job(job, elf)
        self.assertEqual(r_claim.cert_bytes, res.cert_bytes)
        self.assertEqual(r_claim.manifest_bytes, res.manifest_bytes)
        r_exp = emit_job(job, elf, policy="explicit")
        self.assertEqual(r_exp.status, "verified")
        self.assertEqual(r_exp.policy, "explicit")
        self.assertEqual(r_exp.cert_bytes, res.cert_bytes)
        self.assertAccept(check(elf, r_exp.cert_bytes, probe_policy="explicit"))
        self.assertEqual(verify_manifest_bytes(r_exp.manifest_bytes, elf, r_exp.cert_bytes), [])
        r_exp2 = emit_job(job, elf, policy="explicit")
        self.assertEqual(r_exp2.cert_bytes, r_exp.cert_bytes)
        self.assertEqual(r_exp2.manifest_bytes, r_exp.manifest_bytes)

    def test_two_cli_emits_byte_parity_and_verify(self):
        job_path = PLAN_PATH
        elf = read_bytes(ELF_PATH)
        with tempfile.TemporaryDirectory() as td:
            dirs = [os.path.join(td, "r1"), os.path.join(td, "r2")]
            for d in dirs:
                r = run_cli("emit", job_path, "--out-dir", d)
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                out = json.loads(r.stdout)
                self.assertEqual(out["status"], "verified")
                self.assertEqual(out["policy"], "claim")
            stem = "backend_forms_pie.plan"
            c1 = read_bytes(os.path.join(dirs[0], stem + ".cert.json"))
            c2 = read_bytes(os.path.join(dirs[1], stem + ".cert.json"))
            m1 = read_bytes(os.path.join(dirs[0], stem + ".manifest.json"))
            m2 = read_bytes(os.path.join(dirs[1], stem + ".manifest.json"))
            self.assertEqual(c1, c2)
            self.assertEqual(m1, m2)
            cert_path = os.path.join(dirs[0], stem + ".cert.json")
            man_path = os.path.join(dirs[0], stem + ".manifest.json")
            for pol in ("claim", "explicit"):
                r = run_cli("verify", ELF_PATH, cert_path, "--policy", pol)
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                out = json.loads(r.stdout)
                self.assertTrue(out["accepted"])
                self.assertEqual(out["policy"], pol)
            r = run_cli("verify-manifest", ELF_PATH, man_path, "--cert", cert_path)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            out = json.loads(r.stdout)
            self.assertTrue(out["ok"])
            self.assertEqual(out["problems"], [])
            # tamper a manifest byte and confirm verify-manifest detects it
            tampered = bytearray(m1)
            tampered[10] ^= 0x01
            tpath = os.path.join(td, "tampered.manifest.json")
            with open(tpath, "wb") as fh:
                fh.write(tampered)
            r = run_cli("verify-manifest", ELF_PATH, tpath, "--cert", cert_path)
            self.assertNotEqual(r.returncode, 0)

    def test_probe_functions_outside_certified_regions_and_rejected(self):
        elf = read_bytes(ELF_PATH)
        extras = bp.extra_specs()
        self.assertEqual([e[0] for e in extras], [7, 8, 9])
        cert, cb = analyze(elf, fixture_specs(), 0)
        self.assertAccept(check(elf, cb))
        for mid, entry, size in extras:
            for f in cert.functions:
                self.assertFalse(f.entry <= entry < f.entry + f.size,
                                 f"extra {mid} overlaps certified {f.mir_id}")
        expected = {
            7: "indexed_stack_access",
            8: "unsupported_dynamic",
            9: "unsupported_instr",
        }
        for mid, entry, size in extras:
            with self.assertRaises(AnalyzerFailure, msg=f"probe {mid}") as cm:
                analyze(elf, [FuncSpec(mid, entry, size)], mid)
            self.assertEqual(cm.exception.cls, expected[mid])


class TestE7PrepareScript(unittest.TestCase):
    def test_script_present_and_has_linux_x86_64_guard(self):
        src = read_bytes(SCRIPT_PATH).decode("utf-8")
        self.assertTrue(src.startswith("#!"))
        self.assertIn("uname -s", src)
        self.assertIn("uname -m", src)
        self.assertIn('"x86_64"', src)
        self.assertIn("certcheck.emit_cli emit", src)
        self.assertIn("certcheck.emit_cli verify", src)
        self.assertIn("verify-manifest", src)
        self.assertIn("-static-pie", src)
        self.assertIn("-no-pie", src)
        self.assertIn("cmp -s", src)
        self.assertIn("rq1-stack-cert-job/1", src)

    def test_script_syntax_if_real_bash_available(self):
        raw = read_bytes(SCRIPT_PATH)
        self.assertNotIn(b"\r", raw)
        src = raw.decode("utf-8")
        self.assertIn("set -eu", src)
        self.assertIn("die()", src)
        self.assertIn("PYEOF", src)
        bash = working_bash()
        if bash is None:
            self.assertTrue(src.rstrip().endswith("EOF") or src.rstrip().endswith("exit 0"))
            return
        r = subprocess.run([bash, "-n", SCRIPT_PATH], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_script_refuses_non_linux_host_on_windows_if_bash_available(self):
        src = read_bytes(SCRIPT_PATH).decode("utf-8")
        guard = src.index("requires a Linux host")
        self.assertLess(guard, src.index("mkdir -p"))
        self.assertLess(guard, src.index("CFLAGS="))
        if platform.system() == "Linux":
            return
        bash = working_bash()
        if bash is None:
            self.assertIn('[ "$os" = "Linux" ] || die', src)
            return
        r = subprocess.run([bash, SCRIPT_PATH], cwd=ROOT, capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("requires a Linux host", r.stderr)

    def test_script_end_to_end_only_on_linux_x86_64(self):
        src = read_bytes(SCRIPT_PATH).decode("utf-8")
        self.assertIn("-fPIE", src)
        self.assertIn("-static-pie", src)
        self.assertIn("rq1-stack-cert-job/1", src)
        self.assertIn("cmp -s", src)
        if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
            return
        if not shutil.which("python3") or not shutil.which("nm") or not (
                shutil.which("gcc") or shutil.which("clang")):
            return
        bash = working_bash()
        if bash is None:
            return
        with tempfile.TemporaryDirectory() as td:
            r = subprocess.run([bash, SCRIPT_PATH, td], cwd=ROOT,
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-4000:])


if __name__ == "__main__":
    unittest.main()
