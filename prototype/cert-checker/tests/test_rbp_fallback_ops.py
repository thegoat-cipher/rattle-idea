"""rbp-Top gap fallback and neutral integer codegen instruction tests.

Covers:
  * rbp-Top fallback for rbp-based LeaStackAddr accesses, direct rbp StackOps,
    matched restores and spilled-slot origins when an in-block
    lea rbp,[rsp+d] / mov rbp,rsp origin gives a known rbp-rsp gap;
  * unmatched rbp Top still rejects fp_unknown (no origin, gap reset by
    incoming branch target or rbp write);
  * decoder metadata for cdqe/cwde/cbw, cdq/cqo/cwd, lahf, wait, xchg
    eax/rax,reg (90+rd, REX.B, 66 forms), endbr64 and multi-byte nop;
  * provenance invalidation for cdq/cqo/cwd (rdx), cdqe/cwde/cbw/lahf (rax),
    xchg both operands, and preservation for wait/flags/nop/endbr64;
  * privileged/runtime forms remain rejected.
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


class TestRbpGapFallbackAccess(Base):
    def test_lea_rbp_origin_rbp_access_with_rbp_top_accepts(self):
        # lea rbp,[rsp-8]; lea rax,[rbp-0x18]; mov [rax],rdi; ret
        # effective rsp disp = -8 + -0x18 = -0x20 -> depth 0x20, bound 0x28
        body = hx("488d6c24f8") + hx("488d45e8") + STORE_RAX + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=40)
        self.assertAccept(check(elf, cb_top))

    def test_mov_rbp_rsp_origin_rbp_access_with_rbp_top_accepts(self):
        # mov rbp,rsp; lea rax,[rbp-0x18]; mov [rax],rdi; ret
        body = hx("4889e5") + hx("488d45e8") + STORE_RAX + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=32)
        self.assertAccept(check(elf, cb_top))

    def test_rbp_top_access_above_entry_rejected(self):
        # mov rbp,rsp; lea rax,[rbp+8]; mov [rax],rdi; ret -> eff disp 8
        body = hx("4889e5") + hx("488d4508") + STORE_RAX + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "access_above_entry")
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=16)
        self.assertReject(check(elf, cb_top), "access_above_entry")
        # direct rbp StackOp: lea rbp,[rsp-8]; mov [rbp+8],rdi; ret -> eff 0
        body2 = hx("488d6c24f8") + hx("48897d08") + hx("c3")
        elf2, specs2 = single_elf(body2)
        self.assertAnalyzerReject(body2, "access_above_entry")
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=16)
        self.assertReject(check(elf2, cb2), "access_above_entry")

    def test_direct_rbp_stackop_with_rbp_top_fallback(self):
        # lea rbp,[rsp-8]; mov [rbp-0x18],rdi; ret -> eff -0x20, bound 40
        body = hx("488d6c24f8") + hx("48897de8") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=40)
        self.assertAccept(check(elf, cb_top))
        # load form: lea rbp,[rsp-8]; mov rax,[rbp-8]; ret -> eff -0x10,
        # bound = depth 16 + width 8 = 24
        body2 = hx("488d6c24f8") + hx("488b45f8") + hx("c3")
        elf2, cert2, cb2 = self.analyze_ok(body2)
        self.assertEqual(cert2.functions[0].frame_bound, 24)
        cb2_top = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=24)
        self.assertAccept(check(elf2, cb2_top))

    def test_rbp_top_without_origin_still_rejects_fp_unknown(self):
        # lea rax,[rbp-0x18]; mov [rax],rdi; ret (no rbp origin)
        body = hx("488d45e8") + STORE_RAX + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "fp_unknown")
        # direct rbp StackOp without origin
        body2 = hx("48897de8") + hx("c3")
        elf2, specs2 = single_elf(body2)
        self.assertAnalyzerReject(body2, "fp_unknown")
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0)], phi=40)
        self.assertReject(check(elf2, cb2), "fp_unknown")

    def test_rbp_top_gap_reset_by_incoming_target_rejects(self):
        # lea rbp,[rsp-8]; jz +0 (incoming target at lea rax); lea rax,[rbp-0x18];
        # mov [rax],rdi; ret -> gap reset at target, manual rbp Top rejects
        body = hx("488d6c24f8") + hx("7400") + hx("488d45e8") + STORE_RAX + hx("c3")
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "fp_unknown")

    def test_rbp_top_gap_reset_by_rbp_write_rejects(self):
        # lea rbp,[rsp-8]; mov rbp,[rsp]; lea rax,[rbp-0x18]; mov [rax],rdi; ret
        body = hx("488d6c24f8") + hx("488b2c24") + hx("488d45e8") + STORE_RAX + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "fp_unknown")

    def test_rbp_top_gap_after_rbp_rewrite_uses_new_gap(self):
        # lea rbp,[rsp-8]; mov rbp,rsp (gap 0); lea rax,[rbp-0x18]; store; ret
        body = hx("488d6c24f8") + hx("4889e5") + hx("488d45e8") + STORE_RAX + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0)], phi=32)
        self.assertAccept(check(elf, cb_top))

    def test_analyzer_rbp_top_fallback_with_above_entry_lea_rbp(self):
        # lea rbp,[rsp+8] puts rbp above entry -> analyzer rbp Top, gap 8;
        # lea rax,[rbp-8] -> eff disp 0; load at depth 0 accepts, store rejects
        body = hx("488d6c2408") + hx("488d45f8") + hx("488b00") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 8)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))
        body_store = hx("488d6c2408") + hx("488d45f8") + STORE_RAX + hx("c3")
        elf2, specs2 = single_elf(body_store)
        self.assertAnalyzerReject(body_store, "access_above_entry")
        cb2 = manual_cert(elf2, body_store, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf2, cb2), "access_above_entry")


class TestRbpGapFallbackRestore(Base):
    def test_direct_rbp_restore_with_rbp_top_fallback_accepts(self):
        # lea rbp,[rsp-8]; lea rax,[rbp+8]; mov rsp,rax; ret -> eff 0
        body = hx("488d6c24f8") + hx("488d4508") + hx("4889c4") + hx("c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].dynamic, [])
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))

    def test_direct_rbp_restore_with_rbp_top_effective_disp(self):
        # lea rbp,[rsp-8]; lea rax,[rbp+0]; mov rsp,rax; add rsp,8; ret
        # eff = -8 -> new depth 8, then add rsp,8 -> 0
        body = (hx("488d6c24f8") + hx("488d4500") + hx("4889c4")
                + hx("4883c408") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (0, 0), (8, 8), (0, 0)])
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (8, 8),
                                         (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))
        # lea rbp,[rsp-8]; lea rax,[rbp+0x10]; mov rsp,rax; ret -> eff 8 -> underflow
        body_bad = hx("488d6c24f8") + hx("488d4510") + hx("4889c4") + hx("c3")
        elf_b, specs_b = single_elf(body_bad)
        self.assertAnalyzerReject(body_bad, "rsp_underflow")
        cb_b = manual_cert(elf_b, body_bad, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf_b, cb_b), "rsp_underflow")

    def test_spilled_rbp_origin_restore_with_rbp_top_fallback_accepts(self):
        # mov rbp,rsp; sub rsp,0x28; mov rax,rbp; mov [rsp+0x20],rax;
        # mov rax,[rsp+0x20]; mov rsp,rax; ret -> gap 40, eff 40, depth 0
        body = (hx("4889e5") + hx("4883ec28") + hx("4889e8")
                + hx("4889442420") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                         (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertAccept(check(elf, cb_top))

    def test_rbp_slot_spilled_restore_with_rbp_top_fallback_accepts(self):
        # mov rbp,rsp; sub rsp,0x28; mov rax,rbp; mov [rbp-8],rax;
        # mov rax,[rbp-8]; mov rsp,rax; ret -> rbp slot canonical eff 32,
        # origin rbp disp 0, gap at mov 40 -> eff 40, depth 0
        body = (hx("4889e5") + hx("4883ec28") + hx("4889e8")
                + hx("488945f8") + hx("488b45f8") + hx("4889c4") + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                         (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertAccept(check(elf, cb_top))

    def test_spilled_rbp_origin_with_rbp_top_gap_reset_rejects(self):
        # mov rbp,rsp; sub rsp,0x28; mov rax,rbp; jz +0 (incoming target at
        # store resets gap); mov [rsp+0x20],rax; mov rax,[rsp+0x20];
        # mov rsp,rax; ret -> unmatched
        body = (hx("4889e5") + hx("4883ec28") + hx("4889e8") + hx("7400")
                + hx("4889442420") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_rbp_top_restore_without_origin_rejects_fp_unknown(self):
        # lea rax,[rbp+8]; mov rsp,rax; ret (no rbp origin)
        body = hx("488d4508") + hx("4889c4") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "fp_unknown")
        # lea rbp,[rsp-8]; mov rbp,[rsp]; lea rax,[rbp+8]; mov rsp,rax; ret
        body2 = (hx("488d6c24f8") + hx("488b2c24") + hx("488d4508")
                 + hx("4889c4") + hx("c3"))
        elf2, specs2 = single_elf(body2)
        self.assertAnalyzerReject(body2, "fp_unknown")
        cb2 = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf2, cb2), "fp_unknown")


class TestNeutralDecoderOps(Base):
    def test_cdqe_cdq_cqo_cwd_cwde_decode_metadata(self):
        cases = [
            ("98", "rax"), ("4898", "rax"), ("6698", "rax"),
            ("99", "rdx"), ("4899", "rdx"), ("6699", "rdx"),
            ("9f", "rax"),
        ]
        for h, dest in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes),
                             ("Neutral", dest, ()), h)
        for h in ("9e", "9b", "f5", "f8", "f9", "fc", "fd"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes),
                             ("Neutral", None, ()), h)

    def test_xchg_accumulator_forms_decode_metadata(self):
        for h in ("90", "4890", "6690", "f390"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes),
                             ("Neutral", None, ()), h)
        for h, other in (("91", "rcx"), ("4891", "rcx"), ("6691", "rcx"),
                         ("4990", "r8"), ("4190", "r8"), ("4991", "r9"),
                         ("4191", "r9"), ("664190", "r8"),
                         ("4194", "r12"), ("4195", "r13")):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes),
                             ("Neutral", "rax", (other,)), h)
        for h in ("94", "4894", "6694"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.form, ins.extra_writes),
                             ("NonConstRsp", "xchg_rsp", ("rax",)), h)
        for h in ("95", "4895", "6695"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.extra_writes),
                             ("OtherRbpWrite", ("rax",)), h)

    def test_existing_neutral_codegen_forms_metadata(self):
        for h in ("f30f1efa", "0f1f00", "660f1f440000", "0f1f4000", "660f1f00"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes),
                             ("Neutral", None, ()), h)

    def test_privileged_runtime_forms_still_rejected(self):
        for h in ("0f05", "0f0b", "f4", "cc", "cd80", "0f31", "0fa2",
                  "e4", "e5", "e6", "e7", "c8", "f34190"):
            with self.assertRaises(DecodeError, msg=h):
                decode_one(bytes.fromhex(h), 0, 0x1000)


class TestNeutralProvenanceInvalidation(Base):
    def test_cdq_cqo_cwd_clobber_rdx_provenance(self):
        baseline = SUB20 + hx("488d542420") + hx("48893a") + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        for op in ("99", "4899", "6699"):
            body = (SUB20 + hx("488d542420") + hx(op) + hx("48893a")
                    + ADD20 + hx("c3"))
            self.analyze_ok(body, op)

    def test_cdqe_cwde_cbw_lahf_clobber_rax_provenance(self):
        baseline = SUB20 + hx("488d442420") + STORE_RAX + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        for op in ("98", "4898", "6698", "9f"):
            body = SUB20 + hx("488d442420") + hx(op) + STORE_RAX + ADD20 + hx("c3")
            self.analyze_ok(body, op)

    def test_xchg_writes_both_operands_invalidates_provenance(self):
        # 64-bit xchg rax,rcx swaps the two provenance values: both stay
        # tracked (soundness round 10b update; previously treated as kill).
        body = (SUB20 + hx("488d442420") + hx("488d4c2420") + hx("4891")
                + STORE_RAX + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "access_above_entry")
        # 32-bit xchg eax,ecx writes both canonical GPRs (zero-extended, not
        # stack pointers): provenance is killed, store is unchecked.
        body32 = (SUB20 + hx("488d442420") + hx("488d4c2420") + hx("91")
                  + STORE_RAX + ADD20 + hx("c3"))
        self.analyze_ok(body32)
        # only rax has provenance; 64-bit xchg moves it to rcx, so the store
        # through rax is unchecked
        only_rax = (SUB20 + hx("488d442420") + hx("4891") + STORE_RAX
                    + ADD20 + hx("c3"))
        self.analyze_ok(only_rax)
        # only rcx has provenance; 64-bit xchg moves it to rax, so the store
        # through rcx is unchecked
        only_rcx = (SUB20 + hx("488d4c2420") + hx("4891") + hx("488939")
                    + ADD20 + hx("c3"))
        self.analyze_ok(only_rcx)
        # extended register form xchg rax,r8 (49 90): r8 holds the provenance,
        # which moves to rax; the store through r8 is unchecked
        r8_body = (SUB20 + hx("4c8d442420") + hx("4990") + hx("498938")
                   + ADD20 + hx("c3"))
        self.analyze_ok(r8_body)

    def test_wait_flags_nop_endbr_preserve_provenance(self):
        for op in ("9b", "9e", "f5", "f8", "f9", "fc", "fd",
                   "f30f1efa", "0f1f00"):
            body = (SUB20 + hx("488d442420") + hx(op) + STORE_RAX
                    + ADD20 + hx("c3"))
            self.assertAnalyzerReject(body, "access_above_entry", op)


if __name__ == "__main__":
    unittest.main()
