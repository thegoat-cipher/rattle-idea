"""Rattle frame-shape tests: lea stack addresses, non-VEX movaps, above-entry
frame saves, matched frame restores, rbp tracking, runtime-only instructions."""

from __future__ import annotations

import os
import struct
import sys
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import realfixtures as rf
from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, make_cert_bytes, serialize_cert
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import RESERVE, check
from certcheck.decode import DecodeError, decode_one, decode_region


def ser(c):
    return serialize_cert(c)


def lea_rax_rsp(disp: int) -> bytes:
    if -128 <= disp <= 127:
        return bytes([0x48, 0x8D, 0x44, 0x24]) + struct.pack("<b", disp)
    return bytes([0x48, 0x8D, 0x84, 0x24]) + struct.pack("<i", disp)


def rattle_body(plan_size: int = 0x20, guarded: bool = True,
                above_save: bool = False) -> bytes:
    """Rattle-shaped prologue/body/epilogue for a plan.size frame."""
    out = lea_rax_rsp(-(plan_size + 8))
    if guarded:
        out += hx("4c39f8")              # cmp rax,r15
        out += hx("727f")                # jb far outside (trap)
    out += hx("48896c2408" if above_save else "48896c24f8")  # mov [rsp+8/-8],rbp
    out += hx("488d6c24f8")              # lea rbp,[rsp-8]
    out += hx("4889c4")                  # mov rsp,rax
    out += hx("48897c2410")              # mov [rsp+0x10],rdi
    out += hx("488d6508")                # lea rsp,[rbp+8]
    out += hx("488b6d00")                # mov rbp,[rbp]
    out += hx("c3")                      # ret
    return out


def single_elf(body: bytes, span: int = 0x100):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def pcs_from_analyzer(cert):
    return cert.functions[0].pcs


def replace_pc(pcs, addr, **kw):
    out = []
    for p in pcs:
        if p.pc == addr:
            out.append(replace(p, **kw))
        else:
            out.append(p)
    return out


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


class TestRattleDecoder(Base):
    def test_lea_stack_address_forms(self):
        cases = [
            ("488d4424d8", "LeaStackAddr", dict(base="rsp", imm=-40, dest_reg="rax")),
            ("488d442420", "LeaStackAddr", dict(base="rsp", imm=32, dest_reg="rax")),
            ("4c8d5c2410", "LeaStackAddr", dict(base="rsp", imm=16, dest_reg="r11")),
            ("488d4508", "LeaStackAddr", dict(base="rbp", imm=8, dest_reg="rax")),
            ("488d55f0", "LeaStackAddr", dict(base="rbp", imm=-16, dest_reg="rdx")),
            ("4c8d5510", "LeaStackAddr", dict(base="rbp", imm=16, dest_reg="r10")),
            ("488da42400e0ffff", "LeaRsp", dict(imm=-8192)),
            ("488d6508", "LeaRspRbp", dict(imm=8)),
            ("488d6c24f8", "LeaRbp", dict(imm=-8)),
        ]
        for h, cls, attrs in cases:
            ins = self.dec(h)
            self.assertEqual(ins.cls, cls, h)
            for k, v in attrs.items():
                self.assertEqual(getattr(ins, k), v, f"{h} {k}")

    def test_non_vex_movaps_and_siblings(self):
        cases = [
            ("0f2800", "Neutral", {}),
            ("0f28c0", "Neutral", {}),
            ("0f28442410", "StackOp", dict(base="rsp", disp=16, width=16,
                                           is_read=True, is_write=False)),
            ("0f29442420", "StackOp", dict(base="rsp", disp=32, width=16,
                                           is_read=False, is_write=True)),
            ("0f2845f0", "StackOp", dict(base="rbp", disp=-16, width=16,
                                         is_read=True, is_write=False)),
            ("660f28442410", "StackOp", dict(base="rsp", disp=16, width=16,
                                             is_read=True, is_write=False)),
            ("660f29442420", "StackOp", dict(base="rsp", disp=32, width=16,
                                             is_read=False, is_write=True)),
            ("660f28c0", "Neutral", {}),
        ]
        for h, cls, attrs in cases:
            ins = self.dec(h)
            self.assertEqual(ins.cls, cls, h)
            for k, v in attrs.items():
                self.assertEqual(getattr(ins, k), v, f"{h} {k}")
        for h in ("f00f28442410", "f30f28c0", "f20f29442420"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)

    def test_ud2_and_syscall_runtime_only_rejected(self):
        for h in ("0f0b", "0f05"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)
            self.assertIn("runtime-only", cm.exception.detail.lower())

    def test_stack_store_records_source_register(self):
        ins = self.dec("48896c2408")
        self.assertEqual(ins.cls, "StackOp")
        self.assertEqual(ins.store_reg, "rbp")
        self.assertTrue(ins.is_write and not ins.is_read)


class TestAboveEntryFrameSave(Base):
    def _check(self, body, pcs, phi=8):
        elf, specs = single_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=phi, pcs=pcs)])
        return check(elf, cb)

    def test_above_entry_callee_saved_saves_accept(self):
        body = hx("48896c2408") + hx("c3")  # mov [rsp+8],rbp; ret
        v = self._check(body, [dict(pc=MAIN, lo=0, hi=0),
                               dict(pc=MAIN + 5, lo=0, hi=0)])
        self.assertAccept(v)
        body2 = hx("48895c2410") + hx("c3")  # mov [rsp+16],rbx; ret
        v2 = self._check(body2, [dict(pc=MAIN, lo=0, hi=0),
                                 dict(pc=MAIN + 5, lo=0, hi=0)])
        self.assertAccept(v2)

    def test_above_entry_non_save_or_ra_slot_rejected(self):
        cases = [
            ("48897c2408", "access_above_entry"),  # mov [rsp+8],rdi (not callee-saved)
            ("896c2408", "access_above_entry"),    # mov [rsp+8],ebp (width 4)
            ("48896c2404", "access_above_entry"),  # mov [rsp+4],rbp (crosses return slot)
            ("48892c24", "access_above_entry"),    # mov [rsp],rbp (writes return slot)
        ]
        for h, code in cases:
            body = hx(h) + hx("c3")
            v = self._check(body, [dict(pc=MAIN, lo=0, hi=0),
                                   dict(pc=MAIN + len(body) - 1, lo=0, hi=0)])
            self.assertReject(v, code, h)

    def test_below_return_slot_write_still_accepts(self):
        # push rbp (depth 8); mov [rsp],rbp (D=8, below RA slot); pop rbp; ret
        body = hx("55") + hx("48892c24") + hx("5d") + hx("c3")
        v = self._check(body, [dict(pc=MAIN, lo=0, hi=0),
                               dict(pc=MAIN + 1, lo=8, hi=8),
                               dict(pc=MAIN + 5, lo=8, hi=8),
                               dict(pc=MAIN + 6, lo=0, hi=0)], phi=16)
        self.assertAccept(v)

    def test_rattle_prologue_with_above_entry_save(self):
        body = rattle_body(plan_size=0x20, guarded=True, above_save=True)
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))


class TestMatchedFrameRestore(Base):
    def test_unguarded_matched_lea_mov_accepts_without_dynentry(self):
        # lea rax,[rsp-0x20]; mov rsp,rax; lea rsp,[rsp+0x20]; ret
        body = hx("488d4424e0") + hx("4889c4") + hx("488d642420") + hx("c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (32, 32), (0, 0)])
        self.assertAccept(check(elf, cb))

    def test_matched_raise_above_entry_rejects_rsp_underflow(self):
        body = hx("488d442408") + hx("4889c4") + hx("c3")  # lea rax,[rsp+8]; mov rsp,rax; ret
        elf, specs = single_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
            frame_bound=8, pcs=[dict(pc=MAIN, lo=0, hi=0),
                                dict(pc=MAIN + 5, lo=0, hi=0),
                                dict(pc=MAIN + 8, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "rsp_underflow")
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "rsp_underflow")

    def test_unmatched_or_clobbered_restore_rejected(self):
        # lea rax,[rsp-0x20]; mov rax,rcx; mov rsp,rax; ret  (rax clobbered)
        body = hx("488d4424e0") + hx("4889c8") + hx("4889c4") + hx("c3")
        elf, specs = single_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
            frame_bound=32, pcs=[dict(pc=MAIN, lo=0, hi=0),
                                 dict(pc=MAIN + 5, lo=0, hi=0),
                                 dict(pc=MAIN + 8, lo=0, hi=0),
                                 dict(pc=MAIN + 11, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "unsupported_rsp")
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "unsupported_dynamic")
        # plain mov rsp,rax without any lea stays unsupported_rsp
        body2 = hx("4889c4") + hx("c3")
        elf2, specs2 = single_elf(body2)
        cb2 = make_cert_bytes(elf2, [dict(mir_id=0, entry=MAIN, size=len(body2),
            frame_bound=8, pcs=[dict(pc=MAIN, lo=0, hi=0),
                                dict(pc=MAIN + 3, lo=0, hi=0)])])
        self.assertReject(check(elf2, cb2), "unsupported_rsp")
        # lea rax,[rbp+8]; lea rbp,[rsp-16]; mov rsp,rax: rbp changed between
        # the defining lea and the mov, so the match is refused.
        body3 = (hx("488d6c24f8") + hx("488d4508") + hx("488d6c24f0")
                 + hx("4889c4") + hx("c3"))
        elf3, specs3 = single_elf(body3)
        pcs3 = [
            dict(pc=MAIN + 0, lo=0, hi=0),
            dict(pc=MAIN + 5, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
            dict(pc=MAIN + 9, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
            dict(pc=MAIN + 14, lo=0, hi=0, rbp_lo=16, rbp_hi=16),
            dict(pc=MAIN + 17, lo=0, hi=0, rbp_lo=16, rbp_hi=16),
        ]
        cb3 = make_cert_bytes(elf3, [dict(mir_id=0, entry=MAIN, size=len(body3),
            frame_bound=32, pcs=pcs3)])
        self.assertReject(check(elf3, cb3), "unsupported_rsp")
        with self.assertRaises(AnalyzerFailure) as cm3:
            analyze(elf3, specs3, 0)
        self.assertEqual(cm3.exception.cls, "unsupported_dynamic")

    def test_matched_restore_from_rbp_requires_and_uses_rbp_interval(self):
        body = (hx("488d6c24f8") + hx("488d4508") + hx("4889c4")
                + hx("488b6d00") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        pcs = cert.functions[0].pcs
        self.assertAccept(check(elf, cb))
        # rbp intervals are emitted over the live range and dropped after the load
        self.assertIsNone(pcs[0].rbp_lo)
        self.assertEqual((pcs[1].rbp_lo, pcs[1].rbp_hi), (8, 8))
        self.assertEqual((pcs[2].rbp_lo, pcs[2].rbp_hi), (8, 8))
        self.assertIsNone(pcs[4].rbp_lo)
        # manual certificate with rbp Top at mov rsp,rax -> fp_unknown
        cb_top = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
            frame_bound=8, pcs=[dict(pc=MAIN, lo=0, hi=0),
                                dict(pc=MAIN + 5, lo=0, hi=0),
                                dict(pc=MAIN + 9, lo=0, hi=0),
                                dict(pc=MAIN + 12, lo=0, hi=0),
                                dict(pc=MAIN + 16, lo=0, hi=0)])])
        self.assertReject(check(elf, cb_top), "fp_unknown")

    def test_rattle_function_analyzer_and_checker_accept(self):
        for plan_size in (0x20, 0x28, 0x100):
            body = rattle_body(plan_size=plan_size, guarded=True)
            elf, specs = single_elf(body)
            cert, cb = analyze(elf, specs, 0)
            self.assertEqual(cert.functions[0].frame_bound, plan_size + 8)
            v = check(elf, cb)
            self.assertAccept(v, hex(plan_size))
            self.assertEqual(v.meta["w_max"], 0, hex(plan_size))
        # tampering the post-mov depth claim fails edge containment
        body = rattle_body(plan_size=0x20, guarded=True)
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        mov_idx = [i for i, x in enumerate(ins) if x.cls == "NonConstRsp"][0]
        after_pc = ins[mov_idx + 1].pc
        bad_pcs = replace_pc(cert.functions[0].pcs, after_pc, lo=0, hi=0)
        bad = replace(cert, functions=[replace(cert.functions[0], pcs=bad_pcs)])
        self.assertReject(check(elf, ser(bad)), "interval_inconsistent")

    def test_window_reset_and_exceed_for_matched_frame_restore(self):
        # guarded frame > reserve resets s := 0 at the checked mov rsp,rax
        body = rattle_body(plan_size=0x2000, guarded=True)
        elf, specs = single_elf(body, span=0x200)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 0x2008)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 0)

        # unguarded matched lea/mov lowering > reserve counts as a drop
        body2 = rattle_body(plan_size=0x2000, guarded=False)
        elf2, specs2 = single_elf(body2, span=0x200)
        cert2, cb2 = analyze(elf2, specs2, 0)
        self.assertReject(check(elf2, cb2), "window_exceeded")
        self.assertGreater(cert2.functions[0].frame_bound, RESERVE)

    def test_guard_wrong_register_does_not_authorize_matcher(self):
        # lea rax lowers; guard checks rcx; mov rsp,rax is not the checked value
        body = (lea_rax_rsp(-0x28) + hx("4c39f8") + hx("7270")
                + hx("48896c24f8") + hx("488d6c24f8") + hx("4889c4") + hx("c3"))
        # replace cmp rax,r15 with cmp rcx,r15: 4c 39 f9? cmp r/m64,r64: modrm f9 = reg7 r15 rm1 rcx
        body = body.replace(hx("4c39f8"), hx("4c39f9"), 1)
        elf, specs = single_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
            frame_bound=40, pcs=[dict(pc=i.pc, lo=0, hi=(40 if i.cls in ("NonConstRsp", "LeaRspRbp") else 0))
                                 for i in decode_region(MAIN, body)[0]])])
        self.assertReject(check(elf, cb), "decode_mid")

    def test_backend_shaped_analyzer_tracks_rbp(self):
        elf = rf.backend_shaped_elf()
        cert, cb = analyze(elf, [FuncSpec(0, rf.BACKEND_F, len(rf.backend_shaped_bytes()))], 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertTrue(any(p.rbp_lo == 8 and p.rbp_hi == 8 for p in cert.functions[0].pcs))
        self.assertAccept(check(elf, cb))


if __name__ == "__main__":
    unittest.main()
