"""Pointer arithmetic provenance and 64-bit mov GPR,rbp copy-origin tests.

Covers:
  * decoder: 64-bit mov GPR,rbp copies decode as LeaStackAddr(base=rbp,
    imm=0, dest_reg=GPR) for both 89 and 8B encodings; 32-bit mov GPR,ebp
    and 16-bit/other stack copies remain unsupported_operand;
  * decoder metadata for exact 64-bit self adjustments (add/sub reg,imm,
    lea reg,[reg+k], inc/dec reg) and 64-bit reg-reg mov copies; 32-bit
    forms and other ALU operations carry no exact-adjustment metadata;
  * lea-derived stack accesses after exact adjustments and copies:
    boundary accepts/rejects, tampered/wrong final depth claim, unknown
    arithmetic ending provenance, reg overwrite invalidation, copy chains
    and source/copy independence, incoming branch target clearing and
    fall-through preservation, flag comparisons not ending provenance;
  * mov GPR,rbp provenance: rbp Top rejects fp_unknown in analyzer and
    checker, known rbp accepts, rbp writes invalidate, direct and spilled
    rbp-based restores accept with tracked rbp and reject when rbp Top;
  * pointer arithmetic and copies in matched restores and spilled-slot
    origins, underflow rejection, unknown/32-bit arithmetic rejected.
"""

from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, make_cert_bytes
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region


def single_elf(body: bytes, span: int = 0x200):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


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


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerReject(self, body, cls, msg=""):
        elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")

    def analyze_ok(self, body, msg=""):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v, msg)
        return elf, cert, cb

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


class TestPointerArithDecoder(Base):
    def test_mov_rbp_copy_origin_decodes_64bit(self):
        for h, reg in (("4889e8", "rax"), ("488bc5", "rax"),
                       ("4889e9", "rcx"), ("488bcd", "rcx"),
                       ("4989e8", "r8"), ("4c8bc5", "r8")):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.base, ins.imm, ins.dest_reg),
                             ("LeaStackAddr", "rbp", 0, reg), h)

    def test_mov_ebp_32bit_and_16bit_still_unsupported(self):
        for h in ("89e8", "8bc5", "4189e8", "448bc5", "6689e8", "668bc5"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)

    def test_exact_64bit_adjustments_decode_metadata(self):
        cases = [
            ("4883c010", "add", 16, "rax"),
            ("4881c034120000", "add", 0x1234, "rax"),
            ("4883c0f0", "add", -16, "rax"),
            ("4881c0f0ffffff", "add", -16, "rax"),
            ("4883e801", "sub", -1, "rax"),
            ("4883e8f8", "sub", 8, "rax"),
            ("488d4010", "lea", 16, "rax"),
            ("488d40f8", "lea", -8, "rax"),
            ("48ffc0", "inc", 1, "rax"),
            ("48ffc8", "dec", -1, "rax"),
            ("49ffc0", "inc", 1, "r8"),
            ("48ffc9", "dec", -1, "rcx"),
            ("480500100000", "add", 0x1000, "rax"),
            ("482d00100000", "sub", -0x1000, "rax"),
            ("4805f0ffffff", "add", -16, "rax"),
        ]
        for h, op, imm, dest in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.arith_op, ins.arith_imm),
                             ("Neutral", dest, op, imm), h)

    def test_mov_copy_metadata_64bit_only(self):
        for h, dest, src in (("4889c1", "rcx", "rax"),
                             ("488bc8", "rcx", "rax"),
                             ("4889ca", "rdx", "rcx"),
                             ("4c89c1", "rcx", "r8"),
                             ("4889c0", "rax", "rax")):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.src_reg, ins.arith_op),
                             ("Neutral", dest, src, None), h)
        for h, dest in (("89c1", "rcx"), ("8bc8", "rcx"), ("89c8", "rax")):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.src_reg),
                             ("Neutral", dest, None), h)

    def test_non_exact_alu_has_no_adjustment_metadata(self):
        cases = [
            ("83c008", "rax"),          # add eax,8
            ("81c008000000", "rax"),    # add eax,imm32
            ("4801c8", "rax"),          # add rax,rcx
            ("4829c8", "rax"),          # sub rax,rcx
            ("4883e008", "rax"),        # and rax,8
            ("4883f808", None),         # cmp rax,8
            ("488d4808", "rcx"),        # lea rcx,[rax+8]
            ("8d4008", "rax"),          # lea eax,[rax+8]
            ("ffc0", "rax"),            # inc eax
            ("0508000000", "rax"),      # add eax,8
            ("2d08000000", "rax"),      # sub eax,8
        ]
        for h, dest in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.arith_op),
                             ("Neutral", dest, None), h)


class TestPointerArithmeticAccess(Base):
    def test_sub_imm_adjusts_access_and_accepts(self):
        # sub rsp,0x20; lea rax,[rsp+0x20]; sub rax,8; mov [rax],rdi;
        # add rsp,0x20; ret  -> effective disp 0x18, store at depth 8..16
        body = (SUB20 + hx("488d442420") + hx("4883e808") + STORE_RAX
                + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        # accumulator imm32 form: lea rax,[rsp+8]; add rax,0x10 -> eff 0x18
        body2 = (SUB20 + hx("488d442408") + hx("480510000000") + STORE_RAX
                 + ADD20 + hx("c3"))
        self.analyze_ok(body2)
        # 32-bit accumulator add only invalidates provenance -> unchecked accept
        body3 = (SUB20 + hx("488d442420") + hx("0501000000") + STORE_RAX
                 + ADD20 + hx("c3"))
        self.analyze_ok(body3)

    def test_add_imm_above_entry_rejected(self):
        # eff disp 0x18 + 8 = 0x20 -> store at depth 0 overlaps return slot
        body = (SUB20 + hx("488d442418") + hx("4883c008") + STORE_RAX
                + ADD20 + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "access_above_entry")
        cb = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (32, 32),
                                     (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_wrong_final_depth_claim_on_adjusted_access_rejected(self):
        body = (SUB20 + hx("488d442420") + hx("4883e808") + STORE_RAX
                + ADD20 + hx("c3"))
        elf, specs = single_elf(body)
        # claimed interval [0,32] at the store contains predecessor [32,32],
        # but makes the adjusted access loD = 0 - 0x18 < 0 (above entry)
        cb = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (0, 32),
                                     (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_lea_self_adjustment_applied(self):
        # lea rax,[rsp+0x20]; lea rax,[rax-8] -> eff 0x18 accepts
        ok = (SUB20 + hx("488d442420") + hx("488d40f8") + STORE_RAX
              + ADD20 + hx("c3"))
        self.analyze_ok(ok)
        # lea rax,[rsp+0x18]; lea rax,[rax+8] -> eff 0x20 rejects above entry
        bad = (SUB20 + hx("488d442418") + hx("488d4008") + STORE_RAX
               + ADD20 + hx("c3"))
        elf, specs = single_elf(bad)
        self.assertAnalyzerReject(bad, "access_above_entry")
        cb = manual_cert(elf, bad, [(0, 0), (32, 32), (32, 32), (32, 32),
                                    (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_inc_dec_adjustments_boundary(self):
        # lea rax,[rsp+0x19]; dec rax -> eff 0x18 accepts
        ok = (SUB20 + hx("488d442419") + hx("48ffc8") + STORE_RAX
              + ADD20 + hx("c3"))
        self.analyze_ok(ok)
        # lea rax,[rsp+0x18]; inc rax -> eff 0x19 rejects above entry
        bad = (SUB20 + hx("488d442418") + hx("48ffc0") + STORE_RAX
               + ADD20 + hx("c3"))
        elf, specs = single_elf(bad)
        self.assertAnalyzerReject(bad, "access_above_entry")
        cb = manual_cert(elf, bad, [(0, 0), (32, 32), (32, 32), (32, 32),
                                    (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_flags_comparison_does_not_end_provenance(self):
        # inc rax sets flags; cmp rax,rcx reads them without writing a GPR, so
        # provenance survives on fall-through and the 0x19 eff disp rejects
        body = (SUB20 + hx("488d442418") + hx("48ffc0") + hx("4839c8")
                + STORE_RAX + ADD20 + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "access_above_entry")
        cb = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (32, 32),
                                     (32, 32), (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_mov_copy_propagates_provenance_and_chain(self):
        # copy rax->rcx then inc rcx -> eff 0x19 rejects
        bad = (SUB20 + hx("488d442418") + hx("4889c1") + hx("48ffc1")
               + hx("488939") + ADD20 + hx("c3"))
        elf, specs = single_elf(bad)
        self.assertAnalyzerReject(bad, "access_above_entry")
        cb = manual_cert(elf, bad, [(0, 0), (32, 32), (32, 32), (32, 32),
                                    (32, 32), (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")
        # chain rax->rcx->rdx then inc rdx -> eff 0x19 rejects
        chain = (SUB20 + hx("488d442418") + hx("4889c1") + hx("4889ca")
                 + hx("48ffc2") + hx("48893a") + ADD20 + hx("c3"))
        self.assertAnalyzerReject(chain, "access_above_entry")
        # unadjusted copy at eff 0x18 accepts
        ok = (SUB20 + hx("488d442418") + hx("4889c1") + hx("488939")
              + ADD20 + hx("c3"))
        self.analyze_ok(ok)

    def test_mov_copy_overwrite_and_self_move(self):
        # overwriting the copied reg clears its provenance -> unchecked accept
        overwritten = (SUB20 + hx("488d442420") + hx("4889c1") + hx("4889f9")
                       + hx("488939") + ADD20 + hx("c3"))
        self.analyze_ok(overwritten)
        # overwriting the source after copy leaves the copy's provenance live
        source_overwritten = (SUB20 + hx("488d442420") + hx("4889c1")
                              + hx("4889f8") + hx("488939") + ADD20 + hx("c3"))
        elf, specs = single_elf(source_overwritten)
        self.assertAnalyzerReject(source_overwritten, "access_above_entry")
        cb = manual_cert(elf, source_overwritten,
                         [(0, 0), (32, 32), (32, 32), (32, 32), (32, 32),
                          (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")
        # self move rax,rax preserves provenance (inc then rejects)
        self_mov = (SUB20 + hx("488d442418") + hx("4889c0") + hx("48ffc0")
                    + STORE_RAX + ADD20 + hx("c3"))
        self.assertAnalyzerReject(self_mov, "access_above_entry")
        # direct overwrite clears provenance -> unchecked accept
        direct = (SUB20 + hx("488d442420") + hx("4889f8") + STORE_RAX
                  + ADD20 + hx("c3"))
        self.analyze_ok(direct)

    def test_unknown_arithmetic_on_provenance_reg_ends_it(self):
        # stale provenance with eff 0x20 would reject above-entry; all these
        # unknown/32-bit operations must end provenance so the access is
        # unchecked and the function accepts.
        for op in ("4801c8",      # add rax,rcx
                   "83c008",      # add eax,8
                   "ffc0",        # inc eax
                   "8d4008",      # lea eax,[rax+8]
                   "486bc002",    # imul rax,rax,2
                   "4831c0",      # xor rax,rax
                   "48d1e8"):     # shr rax,1
            body = SUB20 + hx("488d442420") + hx(op) + STORE_RAX + ADD20 + hx("c3")
            self.analyze_ok(body, op)

    def test_incoming_branch_clears_adjusted_provenance(self):
        # inc raises eff to 0x19, but the store is an incoming jz target so
        # provenance is cleared there -> unchecked accept
        body = (SUB20 + hx("488d442418") + hx("48ffc0") + hx("7403")
                + hx("909090") + STORE_RAX + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_fallthrough_branch_preserves_adjusted_provenance(self):
        # inc raises eff to 0x19; jz skips the store to add rsp, but the
        # fall-through store still has provenance -> above-entry reject
        body = (SUB20 + hx("488d442418") + hx("48ffc0") + hx("7403")
                + STORE_RAX + ADD20 + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "access_above_entry")
        cb = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (32, 32),
                                     (32, 32), (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")


class TestRbpCopyProvenance(Base):
    def test_mov_rbp_access_unknown_rbp_rejects(self):
        body = hx("4889e8") + hx("48897810") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "fp_unknown")
        # lea rbp origin + arithmetic with rbp Top also rejects
        body2 = hx("488d4510") + hx("4883c008") + STORE_RAX + hx("c3")
        elf2, specs2 = single_elf(body2)
        self.assertAnalyzerReject(body2, "fp_unknown")
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=32)
        self.assertReject(check(elf2, cb2), "fp_unknown")

    def test_mov_rbp_access_known_rbp_accepts(self):
        # lea rbp,[rsp-0x10] (rbp depth 16); mov rax,rbp; add rax,8;
        # mov [rax],rdi -> [rbp+8] store at depth 8..16, bound 16
        body = hx("488d6c24f0") + hx("4889e8") + hx("4883c008") + STORE_RAX + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        # add rax,0x10 gives [rbp+0x10] at depth 0 -> above-entry reject
        body_bad = (hx("488d6c24f0") + hx("4889e8") + hx("4883c010")
                    + STORE_RAX + hx("c3"))
        elf_b, specs_b = single_elf(body_bad)
        self.assertAnalyzerReject(body_bad, "access_above_entry")
        cb_b = manual_cert(elf_b, body_bad, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0, rbp_lo=16, rbp_hi=16),
            dict(lo=0, hi=0, rbp_lo=16, rbp_hi=16),
            dict(lo=0, hi=0, rbp_lo=16, rbp_hi=16),
            dict(lo=0, hi=0, rbp_lo=16, rbp_hi=16),
        ], phi=16)
        self.assertReject(check(elf_b, cb_b), "access_above_entry")

    def test_mov_ebp_32bit_rejected(self):
        body = hx("89e8") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "unsupported_operand")
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=8,
                                        pcs=[dict(pc=MAIN, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "unsupported_operand")

    def test_rbp_write_ends_mov_rbp_provenance(self):
        # mov rax,rbp gives rbp-based provenance; mov rbp,rsp leaves rax
        # holding the old rbp pointer, so it becomes pointer-tainted and the
        # subsequent [rax+0x10] access rejects stack_ptr_escape.
        body = (hx("488d6c24f0") + hx("4889e8") + hx("4889e5") + hx("48897810")
                + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")

    def test_mov_rbp_direct_restore_known_and_top(self):
        body = hx("4889e5") + hx("4889e8") + hx("4889c4") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        # manual certificate claiming rbp Top everywhere now accepts via the
        # in-block mov rbp,rsp gap fallback (rbp = rsp + 0)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))
        # no rbp origin: analyzer and checker both reject fp_unknown
        body2 = hx("4889e8") + hx("4889c4") + hx("c3")
        elf2, specs2 = single_elf(body2)
        self.assertAnalyzerReject(body2, "fp_unknown")
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf2, cb2), "fp_unknown")

    def test_mov_rbp_spilled_restore_known_and_top(self):
        body = (hx("4889e5") + hx("4883ec28") + hx("4889e8")
                + hx("4889442420") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        # same without mov rbp,rsp: rbp Top at the restore rejects fp_unknown
        body_top = (hx("4883ec28") + hx("4889e8") + hx("4889442420")
                    + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf_t, specs_t = single_elf(body_top)
        self.assertAnalyzerReject(body_top, "fp_unknown")
        cb_top = manual_cert(elf_t, body_top, [(0, 0), (40, 40), (40, 40),
                                               (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf_t, cb_top), "fp_unknown")
        # rbp write between the origin and slot store invalidates rbp provenance
        body_rw = (hx("4889e5") + hx("4883ec28") + hx("4889e8") + hx("4889e5")
                   + hx("4889442420") + hx("488b442420") + hx("4889c4")
                   + hx("4883c408") + hx("c3"))
        elf_rw, specs_rw = single_elf(body_rw)
        self.assertAnalyzerReject(body_rw, "unsupported_dynamic")
        cb_rw = manual_cert(elf_rw, body_rw, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=40, rbp_hi=40),
            dict(lo=40, hi=40, rbp_lo=40, rbp_hi=40),
            dict(lo=40, hi=40, rbp_lo=40, rbp_hi=40),
            dict(lo=40, hi=40, rbp_lo=40, rbp_hi=40),
            dict(lo=40, hi=40, rbp_lo=40, rbp_hi=40),
        ], phi=40)
        self.assertReject(check(elf_rw, cb_rw), "unsupported_rsp")


class TestPointerArithmeticRestore(Base):
    def test_direct_restore_with_add_sub_adjustment(self):
        # lea rax,[rsp-0x20]; add rax,0x20 -> value rsp; mov rsp,rax; ret
        body = hx("488d4424e0") + hx("4883c020") + hx("4889c4") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        # lea rax,[rsp+0x10]; sub rax,0x10 -> value rsp; accepted as well
        body2 = hx("488d442410") + hx("4883e810") + hx("4889c4") + hx("c3")
        self.analyze_ok(body2)
        # manual certificate with rsp depth 0 claims accepts
        cb0 = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb0))

    def test_direct_restore_adjustment_underflow_rejected(self):
        # lea rax,[rsp-8]; add rax,0x10 -> value rsp+8; mov rsp,rax raises
        body = hx("488d4424f8") + hx("4883c010") + hx("4889c4") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "rsp_underflow")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "rsp_underflow")

    def test_direct_restore_copy_chain_accepts(self):
        # lea rax,[rsp-0x20]; mov rcx,rax; mov rdx,rcx; mov rsp,rdx;
        # lea rsp,[rsp+0x20]; ret -> depth transition 0 -> 0 -> 0 -> 0 -> 32 -> 0
        body = (hx("488d4424e0") + hx("4889c1") + hx("4889ca") + hx("4889d4")
                + hx("488d642420") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (0, 0), (0, 0), (32, 32), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_spilled_restore_origin_copy_and_adjustment_accepts(self):
        # mov rax,rsp; mov rcx,rax; sub rcx,8; sub rsp,0x28;
        # mov [rsp+0x18],rcx; mov rcx,[rsp+0x18]; mov rsp,rcx;
        # add rsp,8; ret -> origin eff 0 - 8 + 0x28 = 0x20, restore 0x28-0x20=8
        body = (hx("4889e0") + hx("4889c1") + hx("4883e908") + hx("4883ec28")
                + hx("48894c2418") + hx("488b4c2418") + hx("4889cc")
                + hx("4883c408") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        # rbp-based origin with adjustment in spilled slot:
        # mov rbp,rsp; sub rsp,0x28; mov rax,rbp; sub rax,8;
        # mov [rsp+0x20],rax; mov rax,[rsp+0x20]; mov rsp,rax; add rsp,8; ret
        body_rbp = (hx("4889e5") + hx("4883ec28") + hx("4889e8") + hx("4883e808")
                    + hx("4889442420") + hx("488b442420") + hx("4889c4")
                    + hx("4883c408") + hx("c3"))
        elf_r, cert_r, cb_r = self.analyze_ok(body_rbp)
        self.assertEqual(cert_r.functions[0].dynamic, [])
        self.assertEqual(cert_r.functions[0].frame_bound, 40)

    def test_restore_unknown_or_32bit_arithmetic_rejected(self):
        for op in ("4801c8", "83c001", "ffc0"):
            body = hx("488d4424e0") + hx(op) + hx("4889c4") + hx("c3")
            elf, specs = single_elf(body)
            self.assertAnalyzerReject(body, "unsupported_dynamic", op)
            cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=32)
            self.assertReject(check(elf, cb), "unsupported_rsp", op)


if __name__ == "__main__":
    unittest.main()
