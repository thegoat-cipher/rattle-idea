"""Round 7: sound constant propagation through lea, movzx/movsx/movsxd, sar/sal.

Accepted forms (exact, conservative width/overflow rules consistent with
round 6):
  * lea reg,[base+disp], lea reg,[base+index*scale+disp] and no-base SIB
    lea reg,[index*scale+disp] over known GPR base/index constants (64-bit
    result; 32-bit results zero-extend and require the exact sum to fit);
  * movzx/movsx r32/r64 from a register source (0F B6/B7/BE/BF) and REX.W
    movsxd r64,r32 (63), with correct zero/sign extension; high-byte sources
    (ah/ch/dh/bh without REX) are not tracked;
  * shl/sal/shr/sar reg,imm8 or by 1 (C1/D1 /4 /5 /6 /7), 32/64-bit only;
    sar only propagates non-negative bit patterns; count >= width and
    shifted-out shl/sal bits drop to unknown.

Rejected/unsupported:
  * 16-bit 66-prefixed partial-write forms (and 8-bit forms, shift-by-CL,
    rotate) carry no const_op and only kill; 66 on shifts is unsupported_instr;
  * lea arithmetic wrap/underflow, index*scale overflow, unknown sources,
    movx from unknown/high-byte/source rsp/rbp kill the destination;
  * partial-width writes and arithmetic wrap/underflow remain unknown.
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
from fixtures import MAIN, hx
from fixtures_elf import rattle_pie as rp
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import LeaAccess, _s64, check
from certcheck.decode import DecodeError, decode_one, decode_region

from test_index_constprop import (
    Base as _Base, fold_body, decoded, mov_edx_i32, mov_eax_i32,
    mov_rcx_i64, mov_rdx_i32, mov_rdx_i64,
)
from test_index_constfold import (
    ADD20, LD_RCX, LEA_RAX_RSP_M16, LEA_RAX_RSP_M20, RET, ST_RCX, SUB20,
)


def dec(hexstr: str):
    b = bytes.fromhex(hexstr.replace(" ", ""))
    ins = decode_one(b, 0, 0x1000)
    assert ins.length == len(b), hexstr
    return ins


def lea_rdx_rcx(disp: int) -> bytes:
    """48 8d 51 disp8 or disp32: lea rdx,[rcx+disp]."""
    if -128 <= disp <= 127:
        return hx("488d51") + bytes([disp & 0xFF])
    return hx("488d91") + (disp & 0xFFFFFFFF).to_bytes(4, "little")


def lea_rdx_rdx(disp: int) -> bytes:
    """48 8d 52 disp8: lea rdx,[rdx+disp]."""
    return hx("488d52") + bytes([disp & 0xFF])


class Base(_Base):
    def assert_disp(self, seq: bytes, c: int, msg=""):
        la, pc, extra = self.resolver_fold(seq)
        self.assertIsNotNone(la, f"no fold for c={c} {msg}")
        self.assertNotIn("indexed", extra, msg)
        self.assertEqual(la,
                         LeaAccess("rsp", _s64(-16 + 8 * c), 8, False, True,
                                   "rcx", None),
                         f"c={c} {msg}")


class TestDecodeRound7(Base):
    def test_lea_const_metadata(self):
        cases = [
            ("488d5101", "lea", "rcx", 8, 1, None, 1, None),
            ("488d5201", "lea", "rdx", 8, 1, None, 1, "lea"),
            ("8d5101", "lea", "rcx", 4, 1, None, 1, None),
            ("488d544901", "lea", "rcx", 8, 1, "rcx", 2, None),
            ("488d144d01000000", "lea", None, 8, 1, "rcx", 2, None),
            ("488d145500000000", "lea", None, 8, 0, "rdx", 2, None),
        ]
        for h, op, src, w, arg, idx, scale, arith in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width, ins.const_arg,
                              ins.const_index, ins.const_scale, ins.arith_op),
                             ("Neutral", "rdx", op, src, w, arg, idx, scale,
                              arith), h)

    def test_lea_rip_and_abs_no_const_op(self):
        self.assertIsNone(dec("488d0500000000").const_op)      # lea rax,[rip+0]
        self.assertIsNone(dec("488d042500000000").const_op)    # lea rax,[disp32]

    def test_movx_metadata(self):
        cases = [
            ("0fb6c2", "movzx", "rdx", 4, 8),
            ("400fb6c2", "movzx", "rdx", 4, 8),
            ("480fb6c2", "movzx", "rdx", 8, 8),
            ("0fb7c2", "movzx", "rdx", 4, 16),
            ("480fb7c2", "movzx", "rdx", 8, 16),
            ("0fbec2", "movsx", "rdx", 4, 8),
            ("480fbec2", "movsx", "rdx", 8, 8),
            ("0fbfc2", "movsx", "rdx", 4, 16),
            ("480fbfc2", "movsx", "rdx", 8, 16),
            ("4863c2", "movsx", "rdx", 8, 32),
        ]
        for h, op, src, w, bits in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width, ins.const_arg),
                             ("Neutral", "rax", op, src, w, bits), h)

    def test_movx_untracked_sources(self):
        self.assertIsNone(dec("63c2").const_op)          # non-REX.W 63
        self.assertIsNone(dec("0fb6ce").const_op)        # movzx ecx,dh (high byte)
        self.assertIsNone(dec("0fb6cc").const_op)        # movzx ecx,ah
        self.assertIsNone(dec("0fb6c4").const_op)        # movzx eax,ah
        self.assertIsNone(dec("0fb6e0").const_op)        # movzx esp,eax -> NonConstRsp dst
        self.assertIsNone(dec("0fb7e4").const_op)        # movzx esp,sp -> NonConstRsp
        # REX-present byte source spl is canonical rsp and never tracked
        ins = dec("400fb6c4")                            # movzx eax,spl
        self.assertEqual((ins.cls, ins.const_op), ("Neutral", None))

    def test_shift_metadata(self):
        cases = [
            ("c1fa01", "sar", 4, 1),
            ("48c1fa02", "sar", 8, 2),
            ("d1fa", "sar", 4, 1),
            ("48d1fa", "sar", 8, 1),
            ("c1f201", "sal", 4, 1),
            ("48c1f202", "sal", 8, 2),
            ("d1f2", "sal", 4, 1),
            ("48d1f2", "sal", 8, 1),
            ("c1e203", "shl", 4, 3),
            ("c1ea02", "shr", 4, 2),
        ]
        for h, op, w, arg in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_width, ins.const_arg),
                             ("Neutral", "rdx", op, w, arg), h)

    def test_byte_and_by_cl_shifts_untracked(self):
        for h in ("d0e2", "d0fa", "d3e2", "d3fa", "c0e201", "c0fa01"):
            self.assertIsNone(dec(h).const_op, h)

    def test_16bit_66_forms_no_const_metadata(self):
        cases = [
            "6683c201",       # add dx,1
            "6689ca",         # mov dx,cx
            "6681c20100",     # add dx,1 (imm16 form)
            "66ffc2",         # inc dx
            "6631d2",         # xor dx,dx
            "66c7c20300",     # mov dx,3
        ]
        for h in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.const_imm, ins.const_op),
                             ("Neutral", None, None), h)
        for h in ("66c1e201", "66d1e2", "66b80100"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)


class TestLeaConstFold(Base):
    def test_lea_self_and_base_const(self):
        self.assert_disp(mov_edx_i32(2) + lea_rdx_rdx(1), 3)
        # rcx=2; lea rdx,[rcx+1] -> rdx=3 (non-self base copy)
        self.assert_disp(hx("b9") + (2).to_bytes(4, "little") + lea_rdx_rcx(1), 3)
        # rdx=5; lea rdx,[rdx-2] -> 3
        self.assert_disp(mov_edx_i32(5) + lea_rdx_rdx(-2), 3)

    def test_lea_base_index_scale_const(self):
        # rcx=2; lea rdx,[rcx+rcx*2+1] = 2+4+1 = 7
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("488d544901")
        self.assert_disp(seq, 7)

    def test_lea_no_base_index_const(self):
        # rcx=2; lea rdx,[rcx*2+1] = 5
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("488d144d01000000")
        self.assert_disp(seq, 5)

    def test_lea_32bit_zero_extends(self):
        # ecx=2; lea edx,[rcx+1] -> edx=3 zero-extended
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("8d5101")
        self.assert_disp(seq, 3)
        # ecx=0xffffffff; lea edx,[rcx+1] would wrap 32 bits -> unknown
        seq_wrap = (hx("b9") + (0xFFFFFFFF).to_bytes(4, "little")
                    + hx("8d5101"))
        self.assert_indexed_reject(seq_wrap, "32-bit lea wrap")

    def test_lea_overflow_and_underflow_unknown(self):
        cases = [
            (mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + lea_rdx_rdx(1), "64 wrap"),
            (mov_rdx_i64(0) + lea_rdx_rdx(-1), "underflow"),
            (hx("b9") + (0xFFFFFFFF).to_bytes(4, "little") + hx("8d5101"),
             "32-bit base sum over width"),
            # rdx=2^63; lea rdx,[rdx*2+0] index*scale overflow
            (mov_rdx_i64(1 << 63) + hx("488d145500000000"), "scale overflow"),
        ]
        for seq, msg in cases:
            self.assert_indexed_reject(seq, msg)
        # without overflow the intermediate stays exact
        self.assert_disp(mov_edx_i32(2) + lea_rdx_rdx(1), 3)

    def test_lea_unknown_source_kills(self):
        # lea rdx,[rcx+1] with unknown rcx, then copy into index
        self.assert_indexed_reject(lea_rdx_rcx(1), "unknown base")
        # rcx=2 but index ecx? test indexed lea with unknown base register
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("488d54c801")
        # wait 488d54c801: lea rdx,[rax+rcx*2+1]? rax unknown -> unknown
        self.assert_indexed_reject(seq, "unknown lea base/index")

    def test_lea_folded_stack_access_end_to_end(self):
        # sub rsp,0x20; mov ecx,1; mov edx,ecx; add rdx,1; movzx eax,dl;
        # lea rdx,[rax+1]; lea rax,[rsp-0x20]; mov rcx,[rax+rdx*8];
        # add rsp,0x20; ret -> index 3 -> disp -8, access depth 40, bound 48
        seq = (hx("b9") + (1).to_bytes(4, "little") + hx("89ca")
               + hx("4883c201") + hx("0fb6c2") + hx("488d5001"))
        body = SUB20 + seq + LEA_RAX_RSP_M20 + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 48)
        acc = MAIN + 4 + len(seq) + 5
        p = [p for p in f.pcs if p.pc == acc][0]
        self.assertEqual((p.lo, p.hi), (32, 32))


class TestMovxConstFold(Base):
    def test_movzx_8_and_16(self):
        # edx=0xff; movzx ecx,dl -> ecx=255; mov edx,ecx -> rdx=255
        self.assert_disp(mov_edx_i32(0xFF) + hx("0fb6ca") + hx("89ca"), 255)
        # edx=0x1234; movzx ecx,dx -> 0x1234
        self.assert_disp(mov_edx_i32(0x1234) + hx("0fb7ca") + hx("89ca"),
                         0x1234)
        # edx=0xffffffff; movzx ecx,dx -> 0xffff (low 16 bits)
        self.assert_disp(mov_edx_i32(0xFFFFFFFF) + hx("0fb7ca") + hx("89ca"),
                         0xFFFF)
        # REX.W movzx rcx,dl -> same zero-extended 8-bit value
        self.assert_disp(mov_edx_i32(0xFF) + hx("480fb6ca") + hx("4889ca"),
                         255)

    def test_movsx_8_and_16_to_32(self):
        # movsx ecx,dl with dl=0xff -> ecx=0xffffffff (zero-extended to rcx)
        self.assert_disp(mov_edx_i32(0xFF) + hx("0fbeca") + hx("89ca"),
                         0xFFFFFFFF)
        # movsx ecx,dx with dx=0x8000 -> 0xffff8000
        self.assert_disp(mov_edx_i32(0x8000) + hx("0fbfca") + hx("89ca"),
                         0xFFFF8000)

    def test_movsx_8_and_16_to_64(self):
        # movsx rcx,dl with dl=0xff -> rcx=-1 (all ones)
        self.assert_disp(mov_edx_i32(0xFF) + hx("480fbeca") + hx("4889ca"),
                         -1)
        # movsx rcx,dx with dx=0x8000 -> 0xffffffffffff8000
        self.assert_disp(mov_edx_i32(0x8000) + hx("480fbfca") + hx("4889ca"),
                         _s64(0xFFFFFFFFFFFF8000))

    def test_movsxd_rex_w_and_non_rex(self):
        # movsxd rcx,edx with edx=0xffffffff -> rcx=-1
        self.assert_disp(mov_edx_i32(0xFFFFFFFF) + hx("4863ca") + hx("4889ca"),
                         -1)
        # movsxd rcx,edx with edx=2 -> 2
        self.assert_disp(mov_edx_i32(2) + hx("4863ca") + hx("4889ca"), 2)
        # non-REX.W 63 has no const_op (kills): mov ecx,edx; copy to index
        self.assert_indexed_reject(mov_edx_i32(2) + hx("63ca") + hx("89ca"),
                                   "non-REX 63")

    def test_movx_unknown_and_high_byte_sources_kill(self):
        self.assert_indexed_reject(mov_edx_i32(0xFF) + hx("0fb6ce") + hx("89ca"),
                                   "movzx from unknown rsi")
        # dh is the high byte of rdx (no REX): low-byte constant tracking
        # must not see it as a low-byte source
        self.assert_indexed_reject(mov_edx_i32(0xAB00) + hx("0fb6ce") + hx("89ca"),
                                   "high-byte dh source")
        # byte load from memory is not a constant
        self.assert_indexed_reject(mov_edx_i32(3) + hx("0fb612"),
                                   "memory load source")


class TestSarSalConstFold(Base):
    def test_sar_nonnegative(self):
        self.assert_disp(mov_edx_i32(8) + hx("c1fa01"), 4)
        self.assert_disp(mov_edx_i32(8) + hx("d1fa"), 4)
        self.assert_disp(mov_rdx_i32(0x10) + hx("48c1fa02"), 4)
        self.assert_disp(mov_edx_i32(8) + hx("c1fa00"), 8)
        # 32-bit sar writes zero-extended 32-bit result
        self.assert_disp(mov_edx_i32(0x7FFFFFFF) + hx("c1fa1f"), 0)

    def test_sar_negative_unknown(self):
        self.assert_indexed_reject(mov_edx_i32(0x80000000) + hx("c1fa01"),
                                   "32-bit sign bit set")
        self.assert_indexed_reject(mov_rdx_i64(1 << 63) + hx("48c1fa01"),
                                   "64-bit sign bit set")
        self.assert_indexed_reject(mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + hx("48d1fa"),
                                   "64-bit negative pattern")

    def test_sar_count_at_or_above_width_unknown(self):
        for count in (0x20, 0x3F, 0xFF):
            self.assert_indexed_reject(
                mov_edx_i32(8) + hx("c1fa") + bytes([count]), f"32 count {count}")
        self.assert_indexed_reject(
            mov_rdx_i32(8) + hx("48c1fa40"), "64 count 64")

    def test_sal_and_shl_forms(self):
        self.assert_disp(mov_edx_i32(3) + hx("c1f201"), 6)
        self.assert_disp(mov_edx_i32(3) + hx("d1f2"), 6)
        self.assert_disp(mov_rdx_i32(3) + hx("48c1f202"), 12)
        self.assert_disp(mov_edx_i32(3) + hx("c1e201"), 6)
        # sal by zero keeps the value
        self.assert_disp(mov_edx_i32(3) + hx("c1f200"), 3)

    def test_sal_shifted_out_unknown(self):
        self.assert_indexed_reject(mov_edx_i32(0x80000000) + hx("c1f201"),
                                   "32-bit sal overflow")
        self.assert_indexed_reject(mov_edx_i32(0x40000000) + hx("c1f202"),
                                   "32-bit sal overflow 2")
        self.assert_indexed_reject(mov_rdx_i64(1 << 63) + hx("48c1f201"),
                                   "64-bit sal overflow")

    def test_by_cl_and_byte_shifts_kill(self):
        # sar edx,cl / shl edx,cl / sal dl,1 keep no metadata
        for sh in (hx("d3fa"), hx("d3e2"), hx("c0f201")):
            self.assert_indexed_reject(mov_edx_i32(8) + sh, sh.hex())


class TestRound7KillsAndLimits(Base):
    def test_16bit_forms_kill(self):
        for killer in ("6683c201",    # add dx,1
                       "66c7c20300",  # mov dx,3
                       "66ffc2",      # inc dx
                       "6631d2",      # xor dx,dx
                       "b205"):       # mov dl,5
            self.assert_indexed_reject(mov_edx_i32(3) + hx(killer), killer)

    def test_arith_wrap_and_underflow_still_unknown(self):
        cases = [
            mov_edx_i32(0xFFFFFFFF) + hx("83c201"),  # add edx,1 wrap
            mov_edx_i32(0) + hx("83ea01"),           # sub edx,1 underflow
            mov_rdx_i64(0) + hx("4883ea01"),         # 64-bit sub underflow
            mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + hx("4883c201"),  # 64-bit wrap
        ]
        for seq in cases:
            self.assert_indexed_reject(seq, seq.hex())

    def test_partial_write_kills(self):
        for killer in ("b205",        # mov dl,5
                       "66c7c20300"): # mov dx,3
            self.assert_indexed_reject(mov_edx_i32(3) + hx(killer), killer)
        # partial rax write kills the rax chain used as index source
        body = (SUB20 + mov_eax_i32(3) + hx("b002") + hx("89c2")
                + LEA_RAX_RSP_M20 + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access", "partial rax")

    def test_lea_provenance_not_const_and_const_provenance(self):
        # lea rdx,[rax+1] where rax carries stack provenance after lea
        # must not produce a constant index
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("488d5001")
                + hx("4889e1") + hx("89ca") + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access",
                                "lea from provenance not constant")


class TestRound7Fixture(Base):
    def test_fixture_const_prop_chain_function(self):
        elf = rp.build_rattle_pie()
        specs = [FuncSpec(f["mir_id"], f["entry"], f["size"])
                 for f in rp.build_plan_obj()["functions"]]
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual([f.frame_bound for f in cert.functions],
                         [64, 24, 72, 40, 40, 48, 56, 4104, 40, 40, 32, 80, 72,
                          72, 72])
        f = [f for f in cert.functions if f.mir_id == 12][0]
        entry = rp.FUNCS[12][2]
        self.assertEqual(len(f.pcs), 12)
        acc_pc = entry + 0x1F   # mov rcx,[rax+rdx*8]
        p = [p for p in f.pcs if p.pc == acc_pc][0]
        self.assertEqual((p.lo, p.hi), (56, 56))

    def test_fixture_decode_const_prop_chain(self):
        body = rp.function_bodies()[12]
        ins, err = decode_region(rp.FUNCS[12][2], body)
        self.assertIsNone(err)
        self.assertEqual([i.const_op for i in ins
                          if i.const_op is not None],
                         ["mov", "add", "movzx", "lea"])
        self.assertEqual([i.cls for i in ins],
                         ["Push", "MovRbpRsp", "SubRspImm", "Neutral",
                          "Neutral", "Neutral", "Neutral", "Neutral",
                          "LeaStackAddr", "Neutral", "Leave", "Ret"])

    def test_fixture_wrap_probe_rejected(self):
        elf = rp.build_rattle_pie()
        extra = {mid: (entry, len(rp.function_bodies()[mid]))
                 for mid, _name, entry in rp.EXTRA_FUNCS}
        self.assertEqual(extra[22][0], rp.TEXT_VA + 0x760)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, [FuncSpec(22, extra[22][0], extra[22][1])], 22)
        self.assertEqual(cm.exception.cls, "indexed_stack_access")
        self.assertEqual(cm.exception.at, (22, rp.TEXT_VA + 0x760 + 0x11))


if __name__ == "__main__":
    unittest.main()
