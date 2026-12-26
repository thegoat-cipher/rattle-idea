"""Saved stack-pointer restore provenance and targeted rbp fallback tests.

Covers:
  * mov reg,rsp copy origins and stack-load dest_reg decoding;
  * spilled stack-pointer restores (mov [slot],reg; reload; mov rsp,reg)
    with rsp/rbp slots, static rsp drift from origin to store, and rejection
    of intervening rsp writes, slot overwrites, width/reg mismatches,
    post-load slot stores, disp mismatches, missing origins, rbp-slot
    invalidation, and incoming branch targets;
  * mov rsp,rbp matched to mov rbp,rsp (rbp Top tolerated);
  * lea rsp,[rbp+disp] fallback to an in-block lea rbp,[rsp+d] / mov rbp,rsp
    origin when rbp is Top.
"""

from __future__ import annotations

import os
import sys
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, make_cert_bytes, serialize_cert
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region


def ser(c):
    return serialize_cert(c)


def single_elf(body: bytes, span: int = 0x100):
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
        if isinstance(c, tuple):
            lo, hi = c
            pcs.append(dict(pc=i.pc, lo=lo, hi=hi))
        else:
            d = dict(c)
            d["pc"] = i.pc
            pcs.append(d)
    if phi is None:
        phi = max([8] + [p["hi"] for p in pcs])
    return make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                      frame_bound=phi, pcs=pcs)])


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerReject(self, elf, body, cls, msg=""):
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


class TestRestoreProvenanceDecoder(Base):
    def test_mov_reg_rsp_copy_origin_decodes(self):
        cases = [("4889e0", "rax"), ("4989e0", "r8"), ("488bc4", "rax")]
        for h, reg in cases:
            ins = self.dec(h)
            self.assertEqual(ins.cls, "LeaStackAddr", h)
            self.assertEqual(ins.base, "rsp", h)
            self.assertEqual(ins.imm, 0, h)
            self.assertEqual(ins.dest_reg, reg, h)
        for h in ("89e0", "4889e8"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)

    def test_stack_load_records_dest_reg(self):
        ins = self.dec("488b442408")
        self.assertEqual((ins.cls, ins.base, ins.disp, ins.width, ins.is_read,
                          ins.is_write, ins.dest_reg),
                         ("StackOp", "rsp", 8, 8, True, False, "rax"))
        ins2 = self.dec("488b45f8")
        self.assertEqual((ins2.cls, ins2.base, ins2.disp, ins2.width,
                          ins.is_read, ins.is_write, ins2.dest_reg),
                         ("StackOp", "rbp", -8, 8, True, False, "rax"))
        # mov rbp,[rsp] keeps writes_rbp=True and does not set dest_reg
        ins3 = self.dec("488b2c24")
        self.assertEqual((ins3.cls, ins3.base, ins3.disp, ins3.writes_rbp,
                          ins3.dest_reg),
                         ("StackOp", "rsp", 0, True, None))


class TestSpilledStackPointerRestore(Base):
    def test_spilled_rsp_before_sub_accepts(self):
        # mov rax,rsp; sub rsp,0x28; mov [rsp+0x20],rax;
        # mov rax,[rsp+0x20]; mov rsp,rax; ret
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (40, 40), (40, 40), (40, 40), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 40)

    def test_spilled_restore_tampered_depth_rejected(self):
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        ins = decoded(body)
        mov_idx = [i for i, x in enumerate(ins) if x.cls == "NonConstRsp"][0]
        ret_pc = ins[mov_idx + 1].pc
        bad_pcs = [replace(p, lo=40, hi=40) if p.pc == ret_pc else p
                   for p in cert.functions[0].pcs]
        bad = replace(cert, functions=[replace(cert.functions[0], pcs=bad_pcs)])
        self.assertReject(check(elf, ser(bad)), "interval_inconsistent")

    def test_spilled_rsp_with_rbp_slot_accepts(self):
        # mov rbp,rsp; mov rax,rsp; sub rsp,0x28; mov [rbp-8],rax;
        # mov rax,[rbp-8]; mov rsp,rax; ret
        body = (hx("4889e5") + hx("4889e0") + hx("4883ec28")
                + hx("488945f8") + hx("488b45f8") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        pcs = cert.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs],
                         [(0, 0), (0, 0), (0, 0), (40, 40), (40, 40),
                          (40, 40), (0, 0)])
        self.assertEqual((pcs[1].rbp_lo, pcs[1].rbp_hi), (0, 0))
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 40)

    def test_spilled_lea_origin_with_rsp_drift_accepts(self):
        # lea rax,[rsp-0x18]; sub rsp,0x10; mov [rsp+8],rax;
        # mov rax,[rsp+8]; mov rsp,rax; add rsp,0x18; ret
        body = (hx("488d4424e8") + hx("4883ec10") + hx("4889442408")
                + hx("488b442408") + hx("4889c4") + hx("4883c418") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (16, 16), (16, 16), (16, 16),
                          (24, 24), (0, 0)])
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 24)

    def test_intervening_rsp_write_rejects(self):
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("4883ec08") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (48, 48), (48, 48), (0, 0)], phi=48)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_slot_overwrite_rejects(self):
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("48897c2420") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_wrong_store_width_rejects(self):
        # mov [rsp+0x20],eax (4 bytes) then 8-byte reload
        body = (hx("4889e0") + hx("4883ec28") + hx("89442420")
                + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_wrong_store_register_rejects(self):
        # stack pointer spilled from rcx, reloaded into rax, mov rsp,rax
        body = (hx("4889e1") + hx("4883ec28") + hx("48894c2420")
                + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_store_to_slot_after_load_rejects(self):
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("488b442420") + hx("48897c2420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_slot_disp_mismatch_rejects(self):
        body = (hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("488b442418") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (40, 40), (40, 40),
                                     (40, 40), (0, 0)], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_store_without_stack_pointer_origin_rejects(self):
        # sub rsp,8; mov [rsp],rax; mov rax,[rsp]; mov rsp,rax; ret
        body = (hx("4883ec08") + hx("48890424") + hx("488b0424")
                + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (8, 8), (8, 8), (8, 8), (0, 0)],
                         phi=16)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_rbp_slot_invalidated_by_rbp_write_rejects(self):
        body = (hx("4889e5") + hx("4889e0") + hx("4883ec28") + hx("488945f8")
                + hx("488d6c24f8") + hx("488b45f8") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=48, rbp_hi=48),
            dict(lo=40, hi=40, rbp_lo=48, rbp_hi=48),
            dict(lo=0, hi=0),
        ], phi=64)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_incoming_branch_into_provenance_rejects(self):
        # jz load; mov rax,rsp; sub rsp,0x28; mov [rsp+0x20],rax;
        # load: mov rax,[rsp+0x20]; mov rsp,rax; ret
        body = (hx("740c") + hx("4889e0") + hx("4883ec28") + hx("4889442420")
                + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0),
            dict(lo=0, hi=0),
            dict(lo=40, hi=40),
            dict(lo=0, hi=40),
            dict(lo=0, hi=40),
            dict(lo=0, hi=0),
        ], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")


class TestRbpOriginTargetedRules(Base):
    def test_mov_rsp_rbp_matches_mov_rbp_rsp_with_rbp_top(self):
        body = hx("4889e5") + hx("4889ec") + hx("c3")  # mov rbp,rsp; mov rsp,rbp; ret
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertAccept(check(elf, cb))
        # manual certificate claiming rbp Top everywhere still accepts
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))

    def test_mov_rsp_rbp_rejects_intervening_rsp_write(self):
        body = (hx("4889e5") + hx("4883ec08") + hx("4889ec") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (8, 8), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_lea_rsp_rbp_fallback_with_rbp_top_accepts(self):
        # lea rbp,[rsp-8]; lea rsp,[rbp+8]; ret
        body = hx("488d6c24f8") + hx("488d6508") + hx("c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        cb_top = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf, cb_top))
        # mov rbp,rsp; lea rsp,[rbp+0]; ret fallback as well
        body2 = hx("4889e5") + hx("488d6500") + hx("c3")
        elf2, specs2 = single_elf(body2)
        cb2_top = manual_cert(elf2, body2, [(0, 0), (0, 0), (0, 0)], phi=8)
        self.assertAccept(check(elf2, cb2_top))

    def test_lea_rsp_rbp_fallback_no_origin_rejects(self):
        body = hx("488d6508") + hx("c3")  # lea rsp,[rbp+8]; ret
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "fp_unknown")

    def test_lea_rsp_rbp_fallback_rbp_reset_rejects(self):
        # lea rbp,[rsp-8]; mov rbp,[rsp]; lea rsp,[rbp+8]; ret
        body = hx("488d6c24f8") + hx("488b2c24") + hx("488d6508") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (0, 0)], phi=8)
        self.assertReject(check(elf, cb), "fp_unknown")


if __name__ == "__main__":
    unittest.main()
