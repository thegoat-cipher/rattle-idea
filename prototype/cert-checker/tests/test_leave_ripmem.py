"""leave (C9), RIP-relative/absolute non-branch memory metadata, and push/pop r/m64 tests.

Covers:
  * leave decoded as explicit Leave class; checker/analyzer transfer
    rsp := rbp; pop rbp (new depth = rbp_depth - 8, rbp Top, return address at
    rbp+8), rbp interval and rbp-Top in-block gap fallback, non-singleton rbp
    interval bounds, underflow/frame_bound/fp_unknown/wrong-depth rejections,
    rbp reset, provenance invalidation, restore-matcher abort;
  * P2 window accounting for leave's combined drop and P3 explicit probe
    witness requirement/synthesis for large leave drops;
  * RIP-relative and absolute non-branch memory accesses decoded as Neutral
    with mem_kind="mem_rip"/"abs", base_reg=None, width/read/write/dest/store
    metadata; bounds unaffected; provenance invalidation/preservation;
    branch RIP-relative forms unchanged;
  * push imm8/imm32, push r/m64 (register and memory), pop r/m64 (register and
    memory) decode metadata, rsp depth, register writes, stack destination
    bounds/red-zone/fp_unknown, pop rsp special case, and spilled-restore
    matcher conservatism for memory pop.
"""

from __future__ import annotations

import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import G, MAIN, hx, make_cert_bytes, rel32
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region


def single_elf(body: bytes, span: int = 0x400):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def two_func_elf(body: bytes, callee: bytes = hx("c3"), span: int = 0x400):
    text = place_text(span, [(MAIN, body), (G, callee)])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, G, len(callee))]


def decoded(body: bytes):
    ins, err = decode_region(MAIN, body)
    assert err is None, err
    return ins


def manual_cert(elf: bytes, body: bytes, claims, phi=None) -> bytes:
    ins = decoded(body)
    assert len(ins) == len(claims), (len(ins), len(claims))
    pcs = []
    for i, c in zip(ins, claims):
        if isinstance(c, dict):
            d = dict(c)
            d["pc"] = i.pc
            pcs.append(d)
        else:
            lo, hi = c
            pcs.append(dict(pc=i.pc, lo=lo, hi=hi))
    if phi is None:
        phi = max([8] + [p["hi"] for p in pcs])
    return make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                      frame_bound=phi, pcs=pcs)])


SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")
STORE_RAX = hx("488938")       # mov [rax],rdi
LEA_RAX_RSP20 = hx("488d442420")
LEA_RAX_RBP8 = hx("488d4508")


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerReject(self, body, cls, msg="", elf_specs=None):
        if elf_specs is None:
            elf, specs = single_elf(body)
        else:
            elf, specs = elf_specs
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")

    def analyze_ok(self, body, msg="", probe_policy="claim"):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0, probe_policy=probe_policy)
        v = check(elf, cb, probe_policy=probe_policy)
        self.assertAccept(v, msg)
        return elf, cert, cb

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


class TestLeaveDecoder(Base):
    def test_leave_decodes_explicit_class(self):
        ins = self.dec("c9")
        self.assertEqual((ins.cls, ins.length, ins.imm, ins.reg),
                         ("Leave", 1, None, None))
        ins2 = self.dec("48c9")
        self.assertEqual((ins2.cls, ins2.length), ("Leave", 2))
        for h in ("66c9", "f0c9", "f2c9", "f3c9"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)


class TestLeaveTransfer(Base):
    def test_standard_frame_leave_accepts(self):
        body = (hx("55") + hx("4889e5") + SUB20 + hx("48897c2410")
                + hx("c9") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        pcs = cert.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs],
                         [(0, 0), (8, 8), (8, 8), (40, 40), (40, 40), (0, 0)])
        self.assertIsNone(pcs[1].rbp_lo)
        self.assertEqual((pcs[2].rbp_lo, pcs[2].rbp_hi), (8, 8))
        self.assertEqual((pcs[3].rbp_lo, pcs[3].rbp_hi), (8, 8))
        self.assertEqual((pcs[4].rbp_lo, pcs[4].rbp_hi), (8, 8))
        self.assertIsNone(pcs[5].rbp_lo)
        self.assertEqual(cert.functions[0].frame_bound, 40)

    def test_leave_with_lea_rbp_origin_accepts(self):
        body = hx("55") + hx("488d6c2400") + hx("c9") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        pcs = cert.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs],
                         [(0, 0), (8, 8), (8, 8), (0, 0)])
        self.assertIsNone(pcs[1].rbp_lo)
        self.assertEqual((pcs[2].rbp_lo, pcs[2].rbp_hi), (8, 8))
        self.assertIsNone(pcs[3].rbp_lo)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        # push rbp; sub rsp,0x20; lea rbp,[rsp+0x20]; leave; ret
        body2 = (hx("55") + SUB20 + hx("488d6c2420") + hx("c9") + hx("c3"))
        elf2, cert2, cb2 = self.analyze_ok(body2)
        pcs2 = cert2.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs2],
                         [(0, 0), (8, 8), (40, 40), (40, 40), (0, 0)])
        self.assertEqual((pcs2[3].rbp_lo, pcs2[3].rbp_hi), (8, 8))
        self.assertIsNone(pcs2[4].rbp_lo)
        self.assertEqual(cert2.functions[0].frame_bound, 40)

    def test_leave_rbp_top_gap_fallback_accepts(self):
        # push rbp; mov rbp,rsp; leave; ret with rbp claimed Top everywhere
        body = hx("55") + hx("4889e5") + hx("c9") + hx("c3")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (8, 8), (8, 8), (0, 0)], phi=16)
        self.assertAccept(check(elf, cb))
        # lea rbp,[rsp-8]; leave; ret with rbp claimed Top everywhere
        body2 = hx("488d6c24f8") + hx("c9") + hx("c3")
        elf2, specs2 = single_elf(body2)
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=16)
        self.assertAccept(check(elf2, cb2))
        cert2, cb2a = analyze(elf2, specs2, 0)
        self.assertAccept(check(elf2, cb2a))
        self.assertEqual((cert2.functions[0].pcs[1].rbp_lo,
                          cert2.functions[0].pcs[1].rbp_hi), (8, 8))

    def test_leave_rbp_top_without_gap_rejects_fp_unknown(self):
        body = hx("c9") + hx("c3")
        self.assertAnalyzerReject(body, "fp_unknown")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "fp_unknown")
        # push rbp does not establish an rbp-rsp gap
        body2 = hx("55") + hx("c9") + hx("c3")
        self.assertAnalyzerReject(body2, "fp_unknown")
        elf2, specs2 = single_elf(body2)
        cb2 = manual_cert(elf2, body2, [(0, 0), (8, 8), (0, 0)], phi=16)
        self.assertReject(check(elf2, cb2), "fp_unknown")
        # incoming branch target at leave resets the in-block gap
        body3 = hx("55") + hx("4889e5") + hx("7400") + hx("c9") + hx("c3")
        elf3, specs3 = single_elf(body3)
        cb3 = manual_cert(elf3, body3,
                          [(0, 0), (8, 8), (8, 8), (8, 8), (0, 0)], phi=16)
        self.assertReject(check(elf3, cb3), "fp_unknown")

    def test_leave_underflow_rejects(self):
        body = hx("4889e5") + hx("c9") + hx("c3")   # mov rbp,rsp; leave; ret
        self.assertAnalyzerReject(body, "rsp_underflow")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "rsp_underflow")
        # lea rbp,[rsp-4] -> rbp depth 4 < 8
        body2 = hx("488d6c24fc") + hx("c9") + hx("c3")
        self.assertAnalyzerReject(body2, "rsp_underflow")
        elf2, specs2 = single_elf(body2)
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=16)
        self.assertReject(check(elf2, cb2), "rsp_underflow")

    def test_leave_frame_bound_saved_rbp_read(self):
        # lea rbp,[rsp-8]; leave; ret: saved-rbp read at depth 8 needs bound 16
        body = hx("488d6c24f8") + hx("c9") + hx("c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertAccept(check(elf, cb))
        cb_bad = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb_bad), "frame_bound")

    def test_leave_wrong_claimed_depth_rejects(self):
        body = hx("55") + hx("4889e5") + hx("c9") + hx("c3")
        elf, specs = single_elf(body)
        # claim depth 8 after leave instead of 0
        cb = manual_cert(elf, body, [(0, 0), (8, 8), (8, 8), (8, 8)], phi=16)
        self.assertReject(check(elf, cb), "interval_inconsistent")
        # leave at rbp depth 16 -> new depth 8 -> ret_offset
        body2 = hx("488d6c24f0") + hx("c9") + hx("c3")   # lea rbp,[rsp-0x10]
        self.assertAnalyzerReject(body2, "ret_offset")
        elf2, specs2 = single_elf(body2)
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (8, 8)], phi=24)
        self.assertReject(check(elf2, cb2), "ret_offset")
        # tampered rbp claim at leave: predecessor out rbp (16,16) not contained
        cb3 = manual_cert(elf2, body2,
                          [dict(pc=MAIN, lo=0, hi=0),
                           dict(pc=MAIN + 4, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
                           dict(pc=MAIN + 5, lo=8, hi=8)], phi=24)
        self.assertReject(check(elf2, cb3), "interval_inconsistent")

    def test_leave_non_singleton_rbp_interval_conservative(self):
        body = hx("55") + hx("4889e5") + hx("c9") + hx("c3")
        elf, specs = single_elf(body)
        # rbp [8,16] at leave -> new depth interval [0,8]
        claims = [dict(pc=MAIN, lo=0, hi=0),
                  dict(pc=MAIN + 1, lo=8, hi=8),
                  dict(pc=MAIN + 4, lo=8, hi=8, rbp_lo=8, rbp_hi=16),
                  dict(pc=MAIN + 5, lo=0, hi=8)]
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=24, pcs=claims)])
        self.assertReject(check(elf, cb), "rsp_not_exact")
        # claiming singleton [0,0] after leave does not contain [0,8]
        claims2 = [dict(pc=MAIN, lo=0, hi=0),
                   dict(pc=MAIN + 1, lo=8, hi=8),
                   dict(pc=MAIN + 4, lo=8, hi=8, rbp_lo=8, rbp_hi=16),
                   dict(pc=MAIN + 5, lo=0, hi=0)]
        cb2 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                         frame_bound=24, pcs=claims2)])
        self.assertReject(check(elf, cb2), "interval_inconsistent")
        # non-singleton rbp [4,8] has lower bound < 8 -> rsp_underflow
        claims3 = [dict(pc=MAIN, lo=0, hi=0),
                   dict(pc=MAIN + 1, lo=8, hi=8),
                   dict(pc=MAIN + 4, lo=8, hi=8, rbp_lo=4, rbp_hi=8),
                   dict(pc=MAIN + 5, lo=0, hi=0)]
        cb3 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                         frame_bound=24, pcs=claims3)])
        self.assertReject(check(elf, cb3), "rsp_underflow")

    def test_leave_resets_rbp_top(self):
        body = (hx("55") + hx("4889e5") + hx("c9") + hx("488b4508")
                + hx("c3"))   # ... leave; mov rax,[rbp+8]; ret
        self.assertAnalyzerReject(body, "fp_unknown")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (8, 8), (8, 8), (0, 0), (0, 0)],
                         phi=16)
        self.assertReject(check(elf, cb), "fp_unknown")

    def test_leave_invalidates_lea_provenance(self):
        # rsp-based provenance: after leave the old rsp copy in rax stays
        # pointer-tainted, so the store is rejected, not unchecked.
        body = (SUB20 + LEA_RAX_RSP20 + hx("55") + hx("4889e5") + hx("c9")
                + STORE_RAX + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")
        # rbp-based provenance: old rbp copy in rax is tainted across leave
        body2 = (hx("488d6c24f8") + LEA_RAX_RBP8 + hx("c9") + STORE_RAX
                 + hx("c3"))
        self.assertAnalyzerReject(body2, "stack_ptr_escape")

    def test_leave_aborts_frame_restore_match(self):
        body = (hx("488d4424e0") + hx("55") + hx("4889e5") + hx("c9")
                + hx("4889c4") + hx("c3"))
        self.assertAnalyzerReject(body, "unsupported_dynamic")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (8, 8), (8, 8), (0, 0),
                                     (0, 0)], phi=16)
        self.assertReject(check(elf, cb), "unsupported_rsp")


class TestLeaveWindowProbes(Base):
    def test_leave_window_drop_accounted_accepts(self):
        # lea rbp,[rsp-0x1000]; leave; add rsp,0xff8; ret
        # leave drop = 0x1000 - 8 = 0xff8 = 4088 <= reserve 4112
        body = (hx("488dac2400f0ffff") + hx("c9") + hx("4881c4f80f0000")
                + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (4088, 4088), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 4104)

    def test_leave_window_drop_exceeds_reserve_rejects(self):
        # lea rbp,[rsp-0x2000]; leave; add rsp,0x1ff8; ret
        # leave drop = 0x1ff8 = 8184 > reserve 4112 -> window_exceeded
        body = (hx("488dac2400e0ffff") + hx("c9") + hx("4881c4f81f0000")
                + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertReject(check(elf, cb), "window_exceeded")

    def test_leave_explicit_probe_witness_accepts(self):
        # lea rbp,[rsp-0x1010]; mov [rsp-8],rdi; leave; add rsp,0x1008; ret
        # store at depth 8; leave drop = 0x1010-8 = 0x1008 = 4104
        body = (hx("488dac24f0efffff") + hx("48897c24f8") + hx("c9")
                + hx("4881c408100000") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(len(cert.functions[0].probes), 1)
        w = cert.functions[0].probes[0]
        self.assertEqual(w.drop_pc, MAIN + 8 + 5)
        self.assertEqual(w.ks, [8])
        self.assertAccept(check(elf, cb, probe_policy="explicit"))
        # claim-policy certificate (no probes) accepts under claim, rejects
        # probe_missing under explicit
        cert_claim, cb_claim = analyze(elf, specs, 0)
        self.assertEqual(cert_claim.functions[0].probes, [])
        self.assertAccept(check(elf, cb_claim, probe_policy="claim"))
        self.assertReject(check(elf, cb_claim, probe_policy="explicit"),
                          "probe_missing")

    def test_leave_explicit_probe_without_stores_rejects(self):
        body = (hx("488dac24f0efffff") + hx("c9")
                + hx("4881c408100000") + hx("c3"))
        elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(cm.exception.cls, "probe")


class TestRipAbsDecoder(Base):
    def test_rip_relative_load_store_metadata(self):
        ld = self.dec("488b0500000000")       # mov rax,[rip+0]
        self.assertEqual((ld.cls, ld.mem_kind, ld.base_reg, ld.rip_disp,
                          ld.disp, ld.width, ld.is_read, ld.is_write,
                          ld.dest_reg, ld.store_reg),
                         ("Neutral", "mem_rip", None, 0, 0, 8, True, False,
                          "rax", None))
        st = self.dec("48890500000000")       # mov [rip+0],rax
        self.assertEqual((st.cls, st.mem_kind, st.base_reg, st.rip_disp,
                          st.disp, st.width, st.is_read, st.is_write,
                          st.dest_reg, st.store_reg),
                         ("Neutral", "mem_rip", None, 0, 0, 8, False, True,
                          None, "rax"))
        ld32 = self.dec("8b0500000000")       # mov eax,[rip+0]
        self.assertEqual((ld32.cls, ld32.mem_kind, ld32.width, ld32.dest_reg),
                         ("Neutral", "mem_rip", 4, "rax"))
        st8 = self.dec("880500000000")        # mov [rip+0],al
        self.assertEqual((st8.cls, st8.mem_kind, st8.width, st8.is_write,
                          st8.store_reg),
                         ("Neutral", "mem_rip", 1, True, "rax"))
        ld8 = self.dec("8a0500000000")        # mov al,[rip+0]
        self.assertEqual((ld8.cls, ld8.mem_kind, ld8.width, ld8.is_read,
                          ld8.dest_reg),
                         ("Neutral", "mem_rip", 1, True, "rax"))
        ld_rbp = self.dec("488b2d00000000")   # mov rbp,[rip+0]
        self.assertEqual((ld_rbp.cls, ld_rbp.mem_kind, ld_rbp.rip_disp,
                          ld_rbp.width, ld_rbp.is_read),
                         ("OtherRbpWrite", "mem_rip", 0, 8, True))

    def test_rip_relative_alu_cmp_metadata(self):
        cmp_imm = self.dec("48833d0000000000")   # cmp qword [rip+0],0
        self.assertEqual((cmp_imm.cls, cmp_imm.mem_kind, cmp_imm.width,
                          cmp_imm.is_read, cmp_imm.is_write, cmp_imm.dest_reg,
                          cmp_imm.store_reg),
                         ("Neutral", "mem_rip", 8, True, False, None, None))
        add_load = self.dec("48030500000000")    # add rax,[rip+0]
        self.assertEqual((add_load.cls, add_load.mem_kind, add_load.width,
                          add_load.is_read, add_load.is_write,
                          add_load.dest_reg),
                         ("Neutral", "mem_rip", 8, True, False, "rax"))
        add_store = self.dec("48010500000000")   # add [rip+0],rax
        self.assertEqual((add_store.cls, add_store.mem_kind, add_store.width,
                          add_store.is_read, add_store.is_write,
                          add_store.dest_reg),
                         ("Neutral", "mem_rip", 8, True, True, None))
        test_mem = self.dec("48850500000000")    # test [rip+0],rax
        self.assertEqual((test_mem.cls, test_mem.mem_kind, test_mem.is_read,
                          test_mem.is_write),
                         ("Neutral", "mem_rip", True, False))
        movzx = self.dec("0fb60500000000")       # movzx eax,byte [rip+0]
        self.assertEqual((movzx.cls, movzx.mem_kind, movzx.width,
                          movzx.is_read, movzx.dest_reg),
                         ("Neutral", "mem_rip", 1, True, "rax"))
        movsxd = self.dec("48630500000000")      # movsxd rax,dword [rip+0]
        self.assertEqual((movsxd.cls, movsxd.mem_kind, movsxd.width,
                          movsxd.is_read, movsxd.dest_reg),
                         ("Neutral", "mem_rip", 4, True, "rax"))
        movups = self.dec("0f100500000000")      # movups xmm0,[rip+0]
        self.assertEqual((movups.cls, movups.mem_kind, movups.width,
                          movups.is_read, movups.is_write),
                         ("Neutral", "mem_rip", 16, True, False))
        mov_imm = self.dec("c7050000000001000000")  # mov dword [rip+0],1
        self.assertEqual((mov_imm.cls, mov_imm.mem_kind, mov_imm.width,
                          mov_imm.is_write, mov_imm.is_read, mov_imm.store_reg),
                         ("Neutral", "mem_rip", 4, True, False, None))

    def test_absolute_memory_metadata(self):
        ld = self.dec("488b042500204000")     # mov rax,[0x402000]
        self.assertEqual((ld.cls, ld.mem_kind, ld.base_reg, ld.disp,
                          ld.width, ld.is_read, ld.is_write, ld.dest_reg),
                         ("Neutral", "abs", None, 0x402000, 8, True, False,
                          "rax"))
        st = self.dec("4889042500204000")     # mov [0x402000],rax
        self.assertEqual((st.cls, st.mem_kind, st.base_reg, st.disp,
                          st.width, st.is_read, st.is_write, st.store_reg),
                         ("Neutral", "abs", None, 0x402000, 8, False, True,
                          "rax"))
        cmp_imm = self.dec("48833c250020400000")  # cmp qword [0x402000],0
        self.assertEqual((cmp_imm.cls, cmp_imm.mem_kind, cmp_imm.disp,
                          cmp_imm.width, cmp_imm.is_read, cmp_imm.is_write),
                         ("Neutral", "abs", 0x402000, 8, True, False))
        add_load = self.dec("4803042500204000")   # add rax,[0x402000]
        self.assertEqual((add_load.cls, add_load.mem_kind, add_load.disp,
                          add_load.width, add_load.is_read, add_load.dest_reg),
                         ("Neutral", "abs", 0x402000, 8, True, "rax"))
        ld32 = self.dec("8b042500204000")     # mov eax,[0x402000]
        self.assertEqual((ld32.cls, ld32.mem_kind, ld32.width, ld32.dest_reg),
                         ("Neutral", "abs", 4, "rax"))
        # indexed no-base [rcx*4+0x402000] is not absolute
        idx = self.dec("488b048d00204000")
        self.assertEqual((idx.cls, idx.base_reg, idx.mem_kind, idx.dest_reg),
                         ("Neutral", None, None, "rax"))

    def test_rip_relative_branch_forms_unchanged(self):
        j = self.dec("ff2500000000")
        self.assertEqual((j.cls, j.mem_kind, j.rip_disp), ("JmpInd", "mem_rip", 0))
        c = self.dec("ff1500000000")
        self.assertEqual((c.cls, c.mem_kind, c.rip_disp), ("CallInd", "mem_rip", 0))
        mv = self.dec("488b2500000000")       # mov rsp,[rip+0]
        self.assertEqual((mv.cls, mv.form, mv.rip_disp, mv.width),
                         ("NonConstRsp", "mov_rsp_mem_rip", 0, 8))
        self.assertEqual(self.dec("e800000000").cls, "CallRel")
        self.assertEqual(self.dec("e900000000").cls, "JmpRel")


class TestRipAbsCheckerAnalyzer(Base):
    def test_rip_abs_accesses_accept_and_bounds_unaffected(self):
        body = (SUB20 + hx("488b0500000000") + hx("48890500000000")
                + hx("48833d0000000000") + hx("48030500000000")
                + hx("488b0c2500204000") + hx("48890c2500204000")
                + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (32, 32), (32, 32), (32, 32), (32, 32),
                          (32, 32), (32, 32), (32, 32), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_rip_abs_loads_invalidate_provenance(self):
        baseline = SUB20 + LEA_RAX_RSP20 + STORE_RAX + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        for load in (hx("488b0500000000"), hx("488b042500204000")):
            body = SUB20 + LEA_RAX_RSP20 + load + STORE_RAX + ADD20 + hx("c3")
            self.analyze_ok(body, load.hex())

    def test_rip_abs_stores_and_cmp_preserve_provenance(self):
        for op in (hx("48890500000000"), hx("4889042500204000"),
                   hx("48833d0000000000")):
            body = SUB20 + LEA_RAX_RSP20 + op + STORE_RAX + ADD20 + hx("c3")
            self.assertAnalyzerReject(body, "access_above_entry", op.hex())

    def test_rip_abs_store_at_entry_accepts(self):
        body = hx("48890500000000") + hx("4889042500204000") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 8)


class TestPushPopForms(Base):
    def test_push_imm_and_rm64_decode(self):
        for h in ("6a00", "6800000000", "fff0"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.base, ins.mem_kind), ("Push", None, None), h)
        p_other = self.dec("ff30")            # push qword [rax]
        self.assertEqual((p_other.cls, p_other.mem_kind, p_other.base_reg,
                          p_other.disp, p_other.width, p_other.is_read),
                         ("Push", "mem_other", "rax", 0, 8, True))
        p_rsp = self.dec("ff3424")            # push qword [rsp]
        self.assertEqual((p_rsp.cls, p_rsp.mem_kind, p_rsp.base, p_rsp.disp,
                          p_rsp.width, p_rsp.is_read),
                         ("Push", "mem_stack", "rsp", 0, 8, True))
        p_rbp = self.dec("ff75f8")            # push qword [rbp-8]
        self.assertEqual((p_rbp.cls, p_rbp.mem_kind, p_rbp.base, p_rbp.disp,
                          p_rbp.width, p_rbp.is_read),
                         ("Push", "mem_stack", "rbp", -8, 8, True))
        p_rip = self.dec("ff3500000000")      # push qword [rip+0]
        self.assertEqual((p_rip.cls, p_rip.mem_kind, p_rip.rip_disp,
                          p_rip.disp, p_rip.width, p_rip.is_read),
                         ("Push", "mem_rip", 0, 0, 8, True))
        p_abs = self.dec("ff342500204000")    # push qword [0x402000]
        self.assertEqual((p_abs.cls, p_abs.mem_kind, p_abs.disp, p_abs.width,
                          p_abs.is_read),
                         ("Push", "abs", 0x402000, 8, True))

    def test_pop_rm64_decode(self):
        p_rax = self.dec("8fc0")
        self.assertEqual((p_rax.cls, p_rax.reg, p_rax.base), ("Pop", "rax", None))
        p_rsp = self.dec("8fc4")
        self.assertEqual((p_rsp.cls, p_rsp.form), ("NonConstRsp", "pop_rsp"))
        p_rbp = self.dec("8fc5")
        self.assertEqual((p_rbp.cls, p_rbp.reg), ("Pop", "rbp"))
        p_other = self.dec("8f00")            # pop qword [rax]
        self.assertEqual((p_other.cls, p_other.mem_kind, p_other.base_reg,
                          p_other.disp, p_other.width, p_other.is_write),
                         ("Pop", "mem_other", "rax", 0, 8, True))
        p_rspm = self.dec("8f0424")           # pop qword [rsp]
        self.assertEqual((p_rspm.cls, p_rspm.mem_kind, p_rspm.base,
                          p_rspm.disp, p_rspm.width, p_rspm.is_write),
                         ("Pop", "mem_stack", "rsp", 0, 8, True))
        p_rsp8 = self.dec("8f442408")         # pop qword [rsp+8]
        self.assertEqual((p_rsp8.cls, p_rsp8.base, p_rsp8.disp),
                         ("Pop", "rsp", 8))
        p_abs = self.dec("8f042500204000")    # pop qword [0x402000]
        self.assertEqual((p_abs.cls, p_abs.mem_kind, p_abs.disp, p_abs.width,
                          p_abs.is_write),
                         ("Pop", "abs", 0x402000, 8, True))
        p_rip = self.dec("8f0500000000")      # pop qword [rip+0]
        self.assertEqual((p_rip.cls, p_rip.mem_kind, p_rip.rip_disp,
                          p_rip.disp, p_rip.width, p_rip.is_write),
                         ("Pop", "mem_rip", 0, 0, 8, True))
        with self.assertRaises(DecodeError) as cm:
            decode_one(hx("8fc8"), 0, 0x1000)
        self.assertEqual(cm.exception.code, "decode")
        for h in ("668fc0", "f08fc0"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)

    def test_push_pop_register_depth_and_provenance(self):
        body = hx("50") + hx("59") + hx("c3")   # push rax; pop rcx; ret
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (8, 8), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 16)
        body2 = hx("6a00") + hx("58") + hx("c3")  # push 0; pop rax; ret
        self.analyze_ok(body2)
        # pop rbp via 8F /0 resets rbp Top
        body3 = (hx("55") + hx("4889e5") + hx("8fc5") + hx("488b4508")
                 + hx("c3"))
        self.assertAnalyzerReject(body3, "fp_unknown")
        # pop rsp special case rejects
        body4 = hx("8fc4") + hx("c3")
        self.assertAnalyzerReject(body4, "unsupported_dynamic")
        elf4, specs4 = single_elf(body4)
        cb4 = manual_cert(elf4, body4, [(0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf4, cb4), "unsupported_rsp")
        # pop rax invalidates rax provenance
        body5 = (SUB20 + LEA_RAX_RSP20 + hx("51") + hx("58") + STORE_RAX
                 + ADD20 + hx("c3"))
        self.analyze_ok(body5)

    def test_push_memory_operand_bounds(self):
        body = hx("ff3424") + hx("58") + hx("c3")   # push [rsp]; pop rax; ret
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (8, 8), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 16)
        for push in (hx("ff742408"), hx("ff7424f8")):  # push [rsp+8] / [rsp-8]
            self.analyze_ok(push + hx("58") + hx("c3"), push.hex())
        # push [rbp-8] with rbp Top and no gap rejects fp_unknown
        body_rbp = hx("ff75f8") + hx("58") + hx("c3")
        self.assertAnalyzerReject(body_rbp, "fp_unknown")
        elf_r, specs_r = single_elf(body_rbp)
        cb_r = manual_cert(elf_r, body_rbp, [(0, 0), (8, 8), (0, 0)],
                           phi=16)
        self.assertReject(check(elf_r, cb_r), "fp_unknown")
        # push [rbp-8] with known rbp/gap accepts (analyzer and rbp-Top manual)
        body_ok = (hx("55") + hx("4889e5") + hx("ff75f8") + hx("58")
                   + hx("5d") + hx("c3"))
        elf_ok, cert_ok, cb_ok = self.analyze_ok(body_ok)
        self.assertEqual(cert_ok.functions[0].frame_bound, 24)
        cb_top = manual_cert(elf_ok, body_ok,
                             [(0, 0), (8, 8), (8, 8), (16, 16), (8, 8),
                              (0, 0)], phi=24)
        self.assertAccept(check(elf_ok, cb_top))
        # push [rsp-8] with a call -> red_zone_call
        call_pc = MAIN + 4
        body_rz = (hx("ff7424f8") + hx("e8") + rel32(call_pc, call_pc + 5, G)
                   + hx("58") + hx("c3"))
        elf_rz, specs_rz = two_func_elf(body_rz)
        self.assertAnalyzerReject(body_rz, "red_zone_call", elf_specs=(elf_rz, specs_rz))
        cb_rz = make_cert_bytes(elf_rz, [
            dict(mir_id=0, entry=MAIN, size=len(body_rz), frame_bound=16,
                 pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 4, lo=8, hi=8),
                      dict(pc=MAIN + 9, lo=8, hi=8), dict(pc=MAIN + 10, lo=0, hi=0)]),
            dict(mir_id=1, entry=G, size=1, frame_bound=8,
                 pcs=[dict(pc=G, lo=0, hi=0)])])
        self.assertReject(check(elf_rz, cb_rz), "red_zone_call")

    def test_pop_memory_operand_bounds(self):
        body = hx("50") + hx("8f4424f8") + hx("c3")  # push rax; pop [rsp-8]; ret
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (8, 8), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 16)
        # pop [rsp] / pop [rsp+8] after push store above entry
        for pop in (hx("8f0424"), hx("8f442408")):
            body_bad = hx("50") + pop + hx("c3")
            self.assertAnalyzerReject(body_bad, "access_above_entry", pop.hex())
            elf_b, specs_b = single_elf(body_bad)
            cb_b = manual_cert(elf_b, body_bad,
                               [(0, 0), (8, 8), (0, 0)], phi=16)
            self.assertReject(check(elf_b, cb_b), "access_above_entry", pop.hex())
        # pop [rsp-0x100] needs bound 0x108; phi 16 rejects frame_bound
        pop_deep = hx("8f842400ffffff")
        body_deep = hx("50") + pop_deep + hx("c3")
        elf_d, specs_d = single_elf(body_deep)
        cert_d, cb_d = analyze(elf_d, specs_d, 0)
        self.assertEqual(cert_d.functions[0].frame_bound, 0x108)
        self.assertAccept(check(elf_d, cb_d))
        cb_d_bad = manual_cert(elf_d, body_deep,
                               [(0, 0), (8, 8), (0, 0)], phi=16)
        self.assertReject(check(elf_d, cb_d_bad), "frame_bound")
        # pop [rbp-8] with known rbp/gap accepts; rbp Top no gap rejects
        body_rbp = (hx("55") + hx("4889e5") + hx("50") + hx("8f45f8")
                    + hx("5d") + hx("c3"))
        elf_r, cert_r, cb_r = self.analyze_ok(body_rbp)
        self.assertEqual(cert_r.functions[0].frame_bound, 24)
        cb_top = manual_cert(elf_r, body_rbp,
                             [(0, 0), (8, 8), (8, 8), (16, 16), (8, 8),
                              (0, 0)], phi=24)
        self.assertAccept(check(elf_r, cb_top))
        body_no = hx("50") + hx("8f45f8") + hx("c3")
        self.assertAnalyzerReject(body_no, "fp_unknown")
        elf_n, specs_n = single_elf(body_no)
        cb_n = manual_cert(elf_n, body_no, [(0, 0), (8, 8), (0, 0)],
                           phi=16)
        self.assertReject(check(elf_n, cb_n), "fp_unknown")
        # non-stack destinations accept
        for pop in (hx("8f00"), hx("8f0500000000"), hx("8f042500204000")):
            self.analyze_ok(hx("50") + pop + hx("c3"), pop.hex())
        # pop [rsp-8] with a call -> red_zone_call
        call_pc = MAIN + 1 + 4 + 1
        body_rz = (hx("50") + hx("8f4424f8") + hx("50") + hx("e8")
                   + rel32(call_pc, call_pc + 5, G) + hx("58") + hx("c3"))
        elf_rz, specs_rz = two_func_elf(body_rz)
        self.assertAnalyzerReject(body_rz, "red_zone_call", elf_specs=(elf_rz, specs_rz))

    def test_pop_memory_aborts_spilled_restore_match(self):
        # mov rbp,rsp; sub rsp,0x28; mov rax,rbp; mov [rsp+0x20],rax;
        # pop qword [rax]; mov rax,[rsp+0x18]; mov rsp,rax; ret
        body = (hx("4889e5") + hx("4883ec28") + hx("4889e8")
                + hx("4889442420") + hx("8f00") + hx("488b442418")
                + hx("4889c4") + hx("c3"))
        self.assertAnalyzerReject(body, "unsupported_dynamic")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body,
                         [(0, 0), (0, 0), (40, 40), (40, 40), (40, 40),
                          (32, 32), (32, 32), (0, 0)], phi=48)
        self.assertReject(check(elf, cb), "unsupported_rsp")


if __name__ == "__main__":
    unittest.main()
