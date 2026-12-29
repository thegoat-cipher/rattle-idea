"""Round 8: bitwise/logical + imul constant propagation.

Accepted forms (exact width rules, conservative signed overflow):
  * and/or/xor reg,imm8/imm32 (81/83 /1 /4 /6) and accumulator
    0D/25/35 (+ REX.W), w=4/8; immediate is sign-extended as x86 does then
    masked to the operand width; 32-bit results zero-extend;
  * and/or/xor reg,reg (09/0B/21/23/31/33) with both operands tracked;
  * not (F7 /2) exact width-wise complement, 32-bit results zero-extend;
  * neg (F7 /3) exact two's-complement modulo width except min-int
    (0x80000000 / 1<<63) which is dropped to unknown as signed overflow;
  * imul r,r/m,imm (69/6B) with known source and signed imm8/imm32;
  * imul r,r/m (0F AF) with both dest and source tracked;
    imul results are kept only when the signed product fits the operand
    width (signed overflow/wrap drops to unknown), then masked/zero-extended.

Dropped (documented limits): 8/16-bit partial-write ALU/imul/not/neg forms
and 66-prefixed forms stay untracked and only kill; shift-by-CL (D3) stays
untracked; xchg reg-reg is not constant-tracked; F7 /4 /5 one-operand
mul/imul and division are untouched.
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

from fixtures import MAIN, hx
from fixtures_elf import rattle_pie as rp
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import LeaAccess, _resolve_lea_accesses, _s64, check
from certcheck.decode import DecodeError, decode_one, decode_region

from test_constprop_round7 import Base as _Round7Base
from test_index_constprop import (
    mov_edx_i32, mov_rcx_i64, mov_rdx_i32, mov_rdx_i64,
)
from test_index_constfold import (
    ADD20, LD_RCX, LEA_RAX_RSP_M16, RET, SUB20,
)


def dec(hexstr: str):
    b = bytes.fromhex(hexstr.replace(" ", ""))
    ins = decode_one(b, 0, 0x1000)
    assert ins.length == len(b), hexstr
    return ins


def mov_rax_i64(v: int) -> bytes:
    return hx("48b8") + (v & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little")


class Base(_Round7Base):
    def assert_accum_fold(self, seq: bytes, c: int, msg=""):
        # arithmetic over rax runs before the lea establishes the base in rax;
        # the final index is copied to rdx (mov edx,eax / mov rdx,rax)
        body = SUB20 + seq + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        acc = MAIN + 4 + len(seq) + 5
        self.assertNotIn("indexed", extra, msg)
        self.assertEqual(m.get(acc),
                         LeaAccess("rsp", _s64(-16 + 8 * c), 8, False, True,
                                   "rcx", None), f"c={c} {msg}")


class TestDecodeRound8(Base):
    def test_group1_bitwise_imm_metadata(self):
        cases = [
            ("83ca05", "or", "rdx", 4, 5),
            ("83e21f", "and", "rdx", 4, 0x1F),
            ("83f215", "xor", "rdx", 4, 0x15),
            ("4883ca05", "or", "rdx", 8, 5),
            ("4883e21f", "and", "rdx", 8, 0x1F),
            ("4883f2f0", "xor", "rdx", 8, -16),
            ("81ca01000000", "or", "rdx", 4, 1),
            ("81e2f0ffffff", "and", "rdx", 4, -16),
            ("81f201000000", "xor", "rdx", 4, 1),
            ("4881ca01000000", "or", "rdx", 8, 1),
            ("4881e2f0ffffff", "and", "rdx", 8, -16),
            ("4881f201000000", "xor", "rdx", 8, 1),
        ]
        for h, op, dest, w, arg in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width, ins.const_arg),
                             ("Neutral", dest, op, None, w, arg), h)

    def test_accumulator_bitwise_metadata(self):
        cases = [
            ("0d01000000", "or", 4, 1),
            ("250f000000", "and", 4, 0x0F),
            ("3501000000", "xor", 4, 1),
            ("480d00010000", "or", 8, 0x100),
            ("4825ff000000", "and", 8, 0xFF),
            ("4835ffffffff", "xor", 8, -1),
        ]
        for h, op, w, arg in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width, ins.const_arg,
                              ins.arith_op),
                             ("Neutral", "rax", op, None, w, arg, None), h)

    def test_reg_reg_bitwise_metadata(self):
        cases = [
            ("4821ca", "and", "rdx", "rcx", 8),
            ("4809ca", "or", "rdx", "rcx", 8),
            ("4831ca", "xor", "rdx", "rcx", 8),
            ("4823ca", "and", "rcx", "rdx", 8),
            ("4833ca", "xor", "rcx", "rdx", 8),
            ("21ca", "and", "rdx", "rcx", 4),
            ("09ca", "or", "rdx", "rcx", 4),
            ("31ca", "xor", "rdx", "rcx", 4),
            ("23ca", "and", "rcx", "rdx", 4),
            ("33ca", "xor", "rcx", "rdx", 4),
        ]
        for h, op, dest, src, w in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width),
                             ("Neutral", dest, op, src, w), h)
        # same-register xor/sub stay the zero idiom
        self.assertEqual(dec("4831d2").const_op, "zero")
        self.assertEqual(dec("4829d2").const_op, "zero")
        # same-register and carries both-known and metadata
        ins = dec("4821d2")
        self.assertEqual((ins.const_op, ins.const_src, ins.const_width),
                         ("and", "rdx", 8))

    def test_not_neg_metadata(self):
        cases = [
            ("f7d2", "not", "rdx", 4),
            ("48f7d2", "not", "rdx", 8),
            ("f7da", "neg", "rdx", 4),
            ("48f7da", "neg", "rdx", 8),
        ]
        for h, op, dest, w in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_width, ins.const_src, ins.const_arg),
                             ("Neutral", dest, op, w, None, 0), h)

    def test_imul_imm_metadata(self):
        cases = [
            ("6bd103", "imul3", "rdx", "rcx", 4, 3),
            ("6bd1fb", "imul3", "rdx", "rcx", 4, -5),
            ("486bd103", "imul3", "rdx", "rcx", 8, 3),
            ("69d103000000", "imul3", "rdx", "rcx", 4, 3),
            ("69d1fdffffff", "imul3", "rdx", "rcx", 4, -3),
            ("4869d103000000", "imul3", "rdx", "rcx", 8, 3),
        ]
        for h, op, dest, src, w, arg in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width, ins.const_arg),
                             ("Neutral", dest, op, src, w, arg), h)

    def test_imul_reg_metadata(self):
        cases = [
            ("0fafd1", "imul2", "rdx", "rcx", 4),
            ("480fafd1", "imul2", "rdx", "rcx", 8),
            ("0fafd2", "imul2", "rdx", "rdx", 4),
            ("480fafd2", "imul2", "rdx", "rdx", 8),
        ]
        for h, op, dest, src, w in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_src, ins.const_width),
                             ("Neutral", dest, op, src, w), h)

    def test_untracked_and_stack_forms(self):
        # byte / 16-bit partial-write forms carry no const metadata
        for h in ("80e201", "80ca02", "80f203", "80da01", "80d201",
                  "66f7d2", "66f7da", "6681e20100", "6683e201"):
            ins = dec(h)
            self.assertIsNone(ins.const_op, h)
            self.assertIsNone(ins.const_imm, h)
        # memory and stack operands carry no const metadata
        self.assertIsNone(dec("6b1003").const_op)       # imul edx,[rax],3
        self.assertIsNone(dec("0faf10").const_op)       # imul edx,[rax]
        self.assertIsNone(dec("812201000000").const_op)  # and dword [rdx],1
        # dest rsp stack class preserved without metadata
        self.assertEqual(dec("0fafe1").cls, "NonConstRsp")   # imul esp,ecx
        # imul src rsp into non-stack dest rejects unsupported_operand
        with self.assertRaises(DecodeError) as cm:
            decode_one(bytes.fromhex("0fafd4"), 0, 0x1000)
        self.assertEqual(cm.exception.code, "unsupported_operand")
        # by-CL shifts and xchg stay untracked
        for h in ("d3e2", "d3fa", "4887ca"):
            self.assertIsNone(dec(h).const_op, h)


class TestBitwisePropagation(Base):
    def test_and_or_xor_imm32(self):
        seq = mov_edx_i32(0x1234) + hx("81e20f000000")  # 0x1234 & 0x0f = 4
        self.assert_disp(seq, 4)
        seq = mov_edx_i32(0x1234) + hx("83e20f") + hx("83ca03") + hx("83f20f")
        # 0x1234 & 15 = 4; | 3 = 7; ^ 15 = 8
        self.assert_disp(seq, 8)

    def test_and_or_xor_imm64(self):
        seq = mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + hx("4881e2ff000000")
        self.assert_disp(seq, 0xFF)
        # 83 imm8 sign-extends: and rdx,-1 keeps all bits
        seq = mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + hx("4883e2ff")
        self.assert_disp(seq, 0xFFFFFFFFFFFFFFFF)
        seq = mov_rdx_i64(0xFF) + hx("4883ca10") + hx("4883f201")
        # 0xff | 0x10 = 0xff; ^ 1 = 0xfe
        self.assert_disp(seq, 0xFE)
        # 64-bit immediate is sign-extended: and rdx,-16 keeps high bits
        seq = mov_rdx_i64(0x1234) + hx("4881e2f0ffffff")
        self.assert_disp(seq, 0x1230)

    def test_accumulator_bitwise(self):
        seq = (hx("b8") + (0xF0).to_bytes(4, "little")
               + hx("0d") + (0x0F).to_bytes(4, "little")      # or eax,0x0f -> 0xff
               + hx("25") + (0x3C).to_bytes(4, "little")      # and eax,0x3c -> 0x3c
               + hx("35") + (0x0F).to_bytes(4, "little")      # xor eax,0x0f -> 0x33
               + hx("89c2"))                                   # mov edx,eax
        self.assert_accum_fold(seq, 0x33)

    def test_accumulator_bitwise_64(self):
        seq = (mov_rax_i64(0xF0) + hx("480d") + (0x0F).to_bytes(4, "little")
               + hx("4825") + (0x3C).to_bytes(4, "little")
               + hx("4835") + (0x0F).to_bytes(4, "little")
               + hx("4889c2"))                                 # mov rdx,rax
        self.assert_accum_fold(seq, 0x33)

    def test_reg_reg_bitwise_32_64(self):
        seq = (hx("b9") + (0x0F).to_bytes(4, "little")
               + mov_edx_i32(0x33) + hx("21ca") + hx("09ca") + hx("31ca"))
        # 0x33 & 0x0f = 3; | 0x0f = 0x0f; ^ 0x0f = 0
        self.assert_disp(seq, 0)
        seq64 = (mov_rcx_i64(0xFF) + mov_rdx_i64(0x1234)
                 + hx("4821ca") + hx("4809ca") + hx("4831ca"))
        self.assert_disp(seq64, 0)
        # reverse directions: xor ecx,edx (33 /r) then copy rcx -> rdx
        seq_rev = (mov_rcx_i64(3) + mov_edx_i32(5) + hx("33ca") + hx("4889ca"))
        self.assert_disp(seq_rev, 6)

    def test_bitwise_32bit_zero_extends(self):
        # not edx of 0 -> 0xffffffff zero-extended (not sign-extended)
        seq = mov_edx_i32(0) + hx("f7d2") + hx("4889d1") + hx("89ca")
        # edx=0xffffffff; mov ecx,edx; mov edx,ecx -> 0xffffffff
        self.assert_disp(seq, 0xFFFFFFFF)

    def test_not_and_neg(self):
        self.assert_disp(mov_edx_i32(2) + hx("f7d2") + hx("f7da"), 3)
        self.assert_disp(mov_rdx_i64(2) + hx("48f7d2") + hx("48f7da"), 3)
        self.assert_disp(mov_edx_i32(0) + hx("f7da"), 0)
        self.assert_disp(mov_edx_i32(0x1234) + hx("f7d2") + hx("81e20f000000"),
                         0xB)
        # neg of a value with the high bit set but not min-int is exact
        self.assert_disp(mov_edx_i32(0x80000001) + hx("f7da"), 0x7FFFFFFF)


class TestImulPropagation(Base):
    def test_imul3_imm(self):
        self.assert_disp(hx("b9") + (7).to_bytes(4, "little") + hx("6bd103"), 21)
        self.assert_disp(hx("b9") + (7).to_bytes(4, "little") + hx("6bd1fb"),
                         0xFFFFFFDD)  # 7 * -5 = -35 -> low32 0xffffffdd
        self.assert_disp(mov_rcx_i64(5) + hx("486bd103"), 15)
        self.assert_disp(hx("b9") + (0x100).to_bytes(4, "little")
                         + hx("69d100010000"), 0x10000)

    def test_imul2_reg(self):
        self.assert_disp(hx("b9") + (4).to_bytes(4, "little")
                         + mov_edx_i32(5) + hx("0fafd1"), 20)
        self.assert_disp(mov_rcx_i64(0x100000000) + mov_rdx_i64(3)
                         + hx("480fafd1"), 0x300000000)
        # signed 32-bit wrap interpreted then rejected only on overflow
        self.assert_disp(hx("b9") + (0xFFFFFFFF).to_bytes(4, "little")
                         + mov_edx_i32(2) + hx("0fafd1"), 0xFFFFFFFE)
        # self multiply
        self.assert_disp(mov_edx_i32(9) + hx("0fafd2"), 81)

    def test_imul_overflow_drops_unknown(self):
        cases = [
            mov_edx_i32(0x10000) + hx("0fafd2"),       # 2^32 overflow
            mov_edx_i32(0x80000000) + hx("0fafd2"),    # (-2^31)^2 overflow
            mov_rdx_i64(1 << 32) + hx("480fafd2"),     # 2^64 overflow
            mov_rdx_i64(1 << 63) + hx("480fafd2"),
            # 0x10000 * 0x8000 = 2^31 exceeds signed32 max
            hx("b9") + (0x8000).to_bytes(4, "little")
            + mov_edx_i32(0x10000) + hx("0fafd1"),
            # imul3 immediate signed overflow
            mov_rcx_i64(1 << 62) + hx("486bd102"),
        ]
        for seq in cases:
            self.assert_indexed_reject(seq, seq.hex())

    def test_neg_min_int_and_unknown_sources_drop(self):
        cases = [
            mov_edx_i32(0x80000000) + hx("f7da"),
            mov_rdx_i64(1 << 63) + hx("48f7da"),
            mov_edx_i32(5) + hx("4821ca"),          # and rdx,rcx unknown src
            mov_edx_i32(5) + hx("0fafd1"),          # imul edx,ecx unknown src
            hx("6bd103"),                           # imul edx,ecx,3 unknown
            hx("f7d2"),                             # not edx unknown
        ]
        for seq in cases:
            self.assert_indexed_reject(seq, seq.hex())

    def test_partial_and_untracked_forms_kill(self):
        for h in ("80e201", "80ca02", "80f203", "6683e201"):
            self.assert_indexed_reject(mov_edx_i32(0xF) + hx(h), h)
        # D3 shift by CL is still untracked even with a known CL
        self.assert_indexed_reject(hx("b9") + (1).to_bytes(4, "little")
                                   + mov_edx_i32(8) + hx("d3e2"), "shl edx,cl")
        # xchg reg-reg is not tracked, kills both operands
        self.assert_indexed_reject(mov_rcx_i64(1) + mov_edx_i32(2)
                                   + hx("4887ca"), "xchg rdx,rcx")


class TestRound8Fixture(Base):
    def test_fixture_bitwise_const_chain_function(self):
        elf = rp.build_rattle_pie()
        specs = [FuncSpec(f["mir_id"], f["entry"], f["size"])
                 for f in rp.build_plan_obj()["functions"]]
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual([f.frame_bound for f in cert.functions],
                         [64, 24, 72, 40, 40, 48, 56, 4104, 40, 40, 32, 80,
                          72, 72, 72])
        self.assertEqual(rp.FUNCS[13][2], rp.TEXT_VA + 0x6C0)
        f = [f for f in cert.functions if f.mir_id == 13][0]
        entry = rp.FUNCS[13][2]
        self.assertEqual(len(f.pcs), 14)
        acc_pc = entry + 0x22   # mov rcx,[rax+rdx*8]
        p = [p for p in f.pcs if p.pc == acc_pc][0]
        self.assertEqual((p.lo, p.hi), (56, 56))

    def test_fixture_decode_bitwise_const_chain(self):
        body = rp.function_bodies()[13]
        ins, err = decode_region(rp.FUNCS[13][2], body)
        self.assertIsNone(err)
        self.assertEqual([i.const_op for i in ins
                          if i.const_op is not None],
                         ["imul3", "and", "or", "xor", "not", "neg"])
        self.assertEqual([i.cls for i in ins],
                         ["Push", "MovRbpRsp", "SubRspImm", "Neutral",
                          "Neutral", "Neutral", "Neutral", "Neutral",
                          "Neutral", "Neutral", "LeaStackAddr", "Neutral",
                          "Leave", "Ret"])

    def test_fixture_imul_overflow_probe_rejected(self):
        elf = rp.build_rattle_pie()
        extra = {mid: (entry, len(rp.function_bodies()[mid]))
                 for mid, _name, entry in rp.EXTRA_FUNCS}
        self.assertEqual(extra[23][0], rp.TEXT_VA + 0x800)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, [FuncSpec(23, extra[23][0], extra[23][1])], 23)
        self.assertEqual(cm.exception.cls, "indexed_stack_access")
        self.assertEqual(cm.exception.at, (23, rp.TEXT_VA + 0x800 + 0x11))


if __name__ == "__main__":
    unittest.main()
