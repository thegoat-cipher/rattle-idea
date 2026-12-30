"""Round 10: rotate, one-operand mul/div, and packed-integer SSE coverage.

New decoder forms:
  * rol/ror (C0/C1/D0/D1/D2/D3 /0 /1, byte/16/32/64 incl. 66 prefix; rcl/rcr
    ext /2 /3 and 16-bit 66 shifts stay rejected);
  * F7 /4-/7 one-operand mul/imul/div/idiv register forms (32/64-bit with
    exact const metadata; 16/8-bit partial kills; rsp/rbp operands rejected);
  * 66 0F 60-6D / 74-76 packed integer two-operand forms and 66 0F 71-73
    packed shift-by-imm8 groups (read-class width 16 memory / XMM-only).

New const propagation:
  * 32/64-bit rol/ror by imm8, by 1, and by CL when CL is a tracked constant
    (imm8/CL counts masked 0x1F/0x3F then modulo operand bits);
  * F7 /4 /5 one-operand mul/imul exact double-width rax/rdx results (32-bit
    halves zero-extend);
  * F7 /6 /7 div/idiv exact quotient/remainder when dividend (rdx:rax) and
    nonzero divisor are tracked, dropping quotient overflow to unknown.

Frozen limits kept (existing tests lock them): 8/16-bit partial-width const
folding, by-CL shifts (D2/D3 /4-/7), xchg constant swap, 66-prefixed shifts.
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
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import LeaAccess, _resolve_lea_accesses, _s64, check
from certcheck.decode import DecodeError, decode_one, decode_region

from test_index_constprop import Base as IndexBase, mov_rcx_i64, mov_edx_i32
from test_index_constfold import (
    ADD20, LD_RCX, LEA_RAX_RSP_M16, RET, SUB20, mov_rdx_i32, mov_rdx_i64,
)

MASK64 = (1 << 64) - 1
LEA_RBX_RSP_M16 = hx("488d5c24f0")    # lea rbx,[rsp-0x10]
LD_RCX_RBX_RDX8 = hx("488b0cd3")      # mov rcx,[rbx+rdx*8]


def mov_eax_i32(v: int) -> bytes:
    return hx("b8") + (v & 0xFFFFFFFF).to_bytes(4, "little")


def mov_ecx_i32(v: int) -> bytes:
    return hx("b9") + (v & 0xFFFFFFFF).to_bytes(4, "little")


def mov_rax_i64(v: int) -> bytes:
    return hx("48b8") + (v & MASK64).to_bytes(8, "little")


class Base(IndexBase):
    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins

    def assertDecodeError(self, hexstr, codes=("unsupported_instr", "decode")):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        with self.assertRaises(DecodeError, msg=hexstr) as cm:
            decode_one(b, 0, 0x1000)
        self.assertIn(cm.exception.code, codes, hexstr)
        return cm.exception

    def assert_indexed_reject(self, seq, msg=""):
        # Base the indexed access on rbx (not rax): mul/div/mov eax sequences
        # legitimately write rax and would invalidate rax-based provenance.
        body = (SUB20 + LEA_RBX_RSP_M16 + seq + LD_RCX_RBX_RDX8
                + ADD20 + RET)
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err, msg)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        acc = MAIN + 4 + 5 + len(seq)
        self.assertIsNone(m.get(acc), f"unexpected fold {msg}")
        self.assertIn(acc, extra.get("indexed", set()), msg)
        self.assertAnalyzerFail(body, "indexed_stack_access", msg)

    def assert_const64(self, seq: bytes, c: int, msg=""):
        lea_rcx = hx("488d4c24f0")
        body = SUB20 + seq + lea_rcx + hx("488b0c11") + ADD20 + RET
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err, msg)
        m = _resolve_lea_accesses(ins, set(), {})
        acc = MAIN + 4 + len(seq) + 5
        la = m.get(acc)
        self.assertIsNotNone(la, f"no fold for c={c:#x} {msg}")
        self.assertEqual((la.disp + 16) & MASK64, c & MASK64,
                         f"fold mismatch for c={c:#x} {msg}")


class TestRound10RotateDecode(Base):
    def test_rol_ror_imm_metadata(self):
        cases = [
            ("c1c201", "rol", "rdx", 4, 1),
            ("c1ca01", "ror", "rdx", 4, 1),
            ("c1c2ff", "rol", "rdx", 4, 255),
            ("48c1c201", "rol", "rdx", 8, 1),
            ("48c1ca02", "ror", "rdx", 8, 2),
            ("d1c2", "rol", "rdx", 4, 1),
            ("d1ca", "ror", "rdx", 4, 1),
            ("48d1c2", "rol", "rdx", 8, 1),
            ("48d1ca", "ror", "rdx", 8, 1),
            ("c1c101", "rol", "rcx", 4, 1),
            ("48c1c701", "rol", "rdi", 8, 1),
            ("48c1ce01", "ror", "rsi", 8, 1),
        ]
        for h, op, dest, w, arg in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_cl, ins.const_width, ins.const_arg),
                             ("Neutral", dest, op, None, w, arg), h)

    def test_rol_ror_cl_metadata(self):
        cases = [
            ("d3c2", "rol", "rdx", 4),
            ("d3ca", "ror", "rdx", 4),
            ("48d3c2", "rol", "rdx", 8),
            ("48d3ca", "ror", "rdx", 8),
            ("d3c1", "rol", "rcx", 4),
            ("48d3c9", "ror", "rcx", 8),
        ]
        for h, op, dest, w in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_cl, ins.const_width, ins.const_arg),
                             ("Neutral", dest, None, op, w, 0), h)

    def test_byte_and_16bit_rotate_only_kill(self):
        for h in ("c0c202", "c0ca02", "c0c101", "d2c2", "d2ca", "d2c1",
                  "66c1c201", "66c1ca01", "66d1c2", "66d1ca", "66d3c2",
                  "66d3ca", "66c1c101"):
            ins = self.dec(h)
            self.assertEqual(ins.cls, "Neutral", h)
            self.assertIsNotNone(ins.dest_reg, h)
            self.assertIsNone(ins.const_op, h)
            self.assertIsNone(ins.const_cl, h)
            self.assertEqual(ins.const_imm, None, h)

    def test_rotate_rsp_rbp_classes(self):
        for h, cls, form in (
                ("c1c401", "NonConstRsp", "alu_rsp_reg"),
                ("c1cd01", "OtherRbpWrite", None),
                ("48c1c401", "NonConstRsp", "alu_rsp_reg"),
                ("48c1cd01", "OtherRbpWrite", None),
                ("d3c4", "NonConstRsp", "alu_rsp_reg"),
                ("d3cd", "OtherRbpWrite", None),
                ("40d2c4", "NonConstRsp", "partial_rsp"),
                ("40d2c5", "OtherRbpWrite", None),
                ("40c0c402", "NonConstRsp", "partial_rsp"),
                ("40c0c502", "OtherRbpWrite", None),
                ("66c1c401", "NonConstRsp", "partial_rsp"),
                ("66c1c501", "OtherRbpWrite", None)):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.form), (cls, form), h)

    def test_rotate_memory_metadata(self):
        rsp4 = self.dec("c1042401")             # rol dword [rsp],1
        self.assertEqual((rsp4.cls, rsp4.base, rsp4.disp, rsp4.width,
                          rsp4.is_read, rsp4.is_write, rsp4.dest_reg),
                         ("StackOp", "rsp", 0, 4, True, True, None))
        rsp8 = self.dec("48c10c2401")           # ror qword [rsp],1
        self.assertEqual((rsp8.cls, rsp8.base, rsp8.disp, rsp8.width,
                          rsp8.is_read, rsp8.is_write),
                         ("StackOp", "rsp", 0, 8, True, True))
        rbp4 = self.dec("c1450001")             # rol dword [rbp+0],1
        self.assertEqual((rbp4.cls, rbp4.base, rbp4.disp, rbp4.width,
                          rbp4.is_read, rbp4.is_write),
                         ("StackOp", "rbp", 0, 4, True, True))
        w2 = self.dec("66c1042401")
        self.assertEqual((w2.cls, w2.base, w2.width, w2.is_read, w2.is_write),
                         ("StackOp", "rsp", 2, True, True))
        w1 = self.dec("c0042402")
        self.assertEqual((w1.cls, w1.base, w1.width, w1.is_read, w1.is_write),
                         ("StackOp", "rsp", 1, True, True))
        oth = self.dec("c10201")                # rol dword [rdx],1
        self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                          oth.is_read, oth.is_write),
                         ("Neutral", "rdx", 0, 4, True, True))
        idx = self.dec("c104c801")              # rol dword [rax+rcx*8],1
        self.assertEqual((idx.cls, idx.base_reg, idx.index_reg, idx.scale,
                          idx.sib_base_reg, idx.width, idx.is_read, idx.is_write),
                         ("Neutral", None, "rcx", 8, "rax", 4, True, True))

    def test_rotate_prefix_and_ext_rejections(self):
        for h in ("c1d001", "d1d0", "d2d0", "c1d801", "d1d8", "d2d8",
                  "48c1d001", "48d2d8"):          # rcl/rcr ext /2 /3
            self.assertDecodeError(h, ("unsupported_instr",))
        for h in ("f0c1c201", "f0c0042401", "f2c1c201", "f3d1c2",
                  "66f2c1c201", "66f3d3c2", "67c1c201", "6666c1c201",
                  "66c1e201", "66d1e2", "66d3e2"):  # frozen 16-bit shifts
            self.assertDecodeError(h)
        self.assertDecodeError("c1c2", ("decode_overrun",))
        # stack base plus index still unsupported_operand
        err = self.assertDecodeError("c104cc01", ("unsupported_operand",))
        self.assertIn("stack base", err.detail)
        # REX.R on group extension is not a valid ext, stays decode error
        self.assertDecodeError("44c1c201", ("decode",))


class TestRound10RotateConstProp(Base):
    def test_rol_ror_imm32_fold(self):
        self.assert_const64(mov_edx_i32(0x80000001) + hx("c1c201"), 3)
        self.assert_const64(mov_edx_i32(1) + hx("c1ca01"), 0x80000000)
        self.assert_const64(mov_edx_i32(0x12345678) + hx("c1c204"), 0x23456781)
        self.assert_const64(mov_edx_i32(0x12345678) + hx("c1ca04"), 0x81234567)
        self.assert_const64(mov_edx_i32(0x80000001) + hx("d1c2"), 3)
        self.assert_const64(mov_edx_i32(1) + hx("d1ca"), 0x80000000)
        # count 0 and masked-to-0 leave the value untouched
        self.assert_const64(mov_edx_i32(0x12345678) + hx("c1c200"), 0x12345678)
        self.assert_const64(mov_edx_i32(0x80000000) + hx("c1c220"), 0x80000000)
        self.assert_const64(mov_edx_i32(0x80000001) + hx("c1c221"), 3)
        # imm8 255 masks to 31 -> rol32 by 31 == ror32 by 1
        self.assert_const64(mov_edx_i32(0x80000001) + hx("c1c2ff"), 0xC0000000)

    def test_rol_ror_imm64_fold(self):
        self.assert_const64(mov_rdx_i64(0x8000000000000000) + hx("48c1c201"), 1)
        self.assert_const64(mov_rdx_i64(1) + hx("48c1ca01"),
                            0x8000000000000000)
        # 64-bit count mask is 0x3F: imm 32 is a real half-swap, not identity
        self.assert_const64(mov_rdx_i64(0x0000000100000000) + hx("48c1c220"), 1)
        self.assert_const64(mov_rdx_i64(1) + hx("48c1ca20"),
                            0x0000000100000000)
        self.assert_const64(mov_rdx_i64(0x8000000000000000) + hx("48c1c240"),
                            0x8000000000000000)
        self.assert_const64(mov_rdx_i64(0x8000000000000000) + hx("48c1c241"), 1)
        self.assert_const64(mov_rdx_i64(0x8000000000000000) + hx("48d1c2"), 1)

    def test_rotate_by_cl_fold_and_masking(self):
        self.assert_const64(mov_ecx_i32(1) + mov_edx_i32(0x80000001)
                            + hx("d3c2"), 3)
        self.assert_const64(mov_ecx_i32(1) + mov_edx_i32(1) + hx("d3ca"),
                            0x80000000)
        # count 0, 32 (masked to 0), 33 (masked to 1), 256/257 (cl low byte)
        self.assert_const64(mov_ecx_i32(0) + mov_edx_i32(0x12345678)
                            + hx("d3c2"), 0x12345678)
        self.assert_const64(mov_ecx_i32(32) + mov_edx_i32(0x80000001)
                            + hx("d3c2"), 0x80000001)
        self.assert_const64(mov_ecx_i32(33) + mov_edx_i32(0x80000001)
                            + hx("d3c2"), 3)
        self.assert_const64(mov_ecx_i32(256) + mov_edx_i32(0x80000001)
                            + hx("d3c2"), 0x80000001)
        self.assert_const64(mov_ecx_i32(257) + mov_edx_i32(0x80000001)
                            + hx("d3c2"), 3)
        self.assert_const64(mov_rcx_i64(1)
                            + mov_rdx_i64(0x8000000000000000) + hx("48d3c2"), 1)
        self.assert_const64(mov_rcx_i64(1) + mov_rdx_i64(1) + hx("48d3ca"),
                            0x8000000000000000)
        self.assert_const64(mov_rcx_i64(64)
                            + mov_rdx_i64(0x8000000000000000) + hx("48d3c2"),
                            0x8000000000000000)
        self.assert_const64(mov_rcx_i64(65)
                            + mov_rdx_i64(0x8000000000000000) + hx("48d3c2"), 1)

    def test_rotate_rcx_destination_uses_old_cl(self):
        # rol ecx,cl with ecx=0x80000001 (cl=1) -> 3
        seq = mov_ecx_i32(0x80000001) + hx("d3c1") + hx("89ca")
        self.assert_const64(seq, 3)
        # ror ecx,cl with cl=1 -> 0xC0000000
        seq = mov_ecx_i32(0x80000001) + hx("d3c9") + hx("89ca")
        self.assert_const64(seq, 0xC0000000)
        # 64-bit rol rcx,cl over rcx=0x8000000000000001 (cl=1) -> 3
        seq = mov_rcx_i64(0x8000000000000001) + hx("48d3c1") + hx("4889ca")
        self.assert_const64(seq, 3)

    def test_rotate_unknown_cl_and_value_kill(self):
        self.assert_indexed_reject(mov_edx_i32(8) + hx("d3c2"))
        self.assert_indexed_reject(mov_edx_i32(8) + hx("48d3c2"))
        # known CL but unknown destination value stays unknown
        self.assert_indexed_reject(mov_ecx_i32(1) + hx("d3c2"))
        # canonical constant wider than operand width drops (conservative)
        self.assert_indexed_reject(mov_rdx_i64(0x100000001)
                                   + mov_ecx_i32(1) + hx("d3c2"))

    def test_rotate_partial_widths_kill(self):
        for sh in ("66c1c201", "66d1c2", "66d3c2", "c0c201", "c0ca02",
                   "d2c2", "d2ca"):
            self.assert_indexed_reject(mov_ecx_i32(1) + mov_edx_i32(3)
                                       + hx(sh), sh)
        # byte rotate of dl with REX high-byte shapes still kills canonical
        self.assert_indexed_reject(mov_edx_i32(3) + hx("40c0c201"),
                                   "40c0c201")

    def test_rotate_memory_end_to_end(self):
        body = SUB20 + hx("c1042401") + ADD20 + RET     # rol dword [rsp],1
        self.analyze_ok(body, "rol [rsp],1")
        # lea-derived stack base still resolves through indexed rules
        body2 = (SUB20 + LEA_RAX_RSP_M16 + hx("c104c801") + ADD20 + RET)
        self.assertAnalyzerFail(body2, "indexed_stack_access")


class TestRound10MulDivDecode(Base):
    def test_one_operand_register_metadata(self):
        cases = [
            ("f7e1", "mul1", "rcx", 4, "rax", ("rdx",)),
            ("f7e2", "mul1", "rdx", 4, "rax", ("rdx",)),
            ("48f7e1", "mul1", "rcx", 8, "rax", ("rdx",)),
            ("f7e9", "imul1", "rcx", 4, "rax", ("rdx",)),
            ("48f7e9", "imul1", "rcx", 8, "rax", ("rdx",)),
            ("f7f1", "div", "rcx", 4, "rax", ("rdx",)),
            ("48f7f1", "div", "rcx", 8, "rax", ("rdx",)),
            ("f7f9", "idiv", "rcx", 4, "rax", ("rdx",)),
            ("48f7f9", "idiv", "rcx", 8, "rax", ("rdx",)),
            ("41f7e4", "mul1", "r12", 4, "rax", ("rdx",)),
        ]
        for h, op, src, w, dest, ex in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes,
                              ins.const_op, ins.const_src, ins.const_width,
                              ins.const_cl),
                             ("Neutral", dest, ex, op, src, w, None), h)

    def test_one_operand_partial_and_byte_forms(self):
        for h in ("66f7e1", "66f7e9", "66f7f1", "66f7f9", "f6e1", "f6e9",
                  "f6f1", "f6f9"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes,
                              ins.const_op, ins.const_src),
                             ("Neutral", None, ("rax", "rdx"), None, None), h)
        # byte high-byte forms (no REX rm 4/5 = ah/ch) stay decodable
        for h in ("f6e4", "f6e5", "f6ec", "f6ed", "f6f4", "f6f5"):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.extra_writes), ("Neutral", ("rax", "rdx")), h)
        # REX spl/bpl byte operands reject as stack-pointer sources
        for h in ("40f6e4", "40f6e5", "40f6ec", "40f6f4", "40f6fd"):
            self.assertDecodeError(h, ("unsupported_operand",))
        # REX.B extends rm to r12b, not spl/bpl
        ins = self.dec("41f6e4")
        self.assertEqual((ins.cls, ins.extra_writes), ("Neutral", ("rax", "rdx")))

    def test_one_operand_memory_metadata(self):
        stk = self.dec("f72424")                # mul dword [rsp]
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write, stk.dest_reg,
                          stk.extra_writes),
                         ("StackOp", "rsp", 0, 4, True, False, None,
                          ("rax", "rdx")))
        stk64 = self.dec("48f72424")
        self.assertEqual((stk64.cls, stk64.width, stk64.is_read,
                          stk64.extra_writes),
                         ("StackOp", 8, True, ("rax", "rdx")))
        rbp = self.dec("f76500")                # mul dword [rbp+0]
        self.assertEqual((rbp.cls, rbp.base, rbp.disp, rbp.width, rbp.is_read,
                          rbp.extra_writes),
                         ("StackOp", "rbp", 0, 4, True, ("rax", "rdx")))
        oth = self.dec("f722")                  # mul dword [rdx]
        self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                          oth.is_read, oth.is_write, oth.extra_writes),
                         ("Neutral", "rdx", 0, 4, True, False, ("rax", "rdx")))
        # div memory forms are read-only too (no memory write)
        divm = self.dec("f731")                 # div dword [rcx]
        self.assertEqual((divm.cls, divm.base_reg, divm.width, divm.is_read,
                          divm.is_write, divm.extra_writes),
                         ("Neutral", "rcx", 4, True, False, ("rax", "rdx")))
        # indexed metadata preserved
        idx = self.dec("f724c8")                # mul dword [rax+rcx*8]
        self.assertEqual((idx.cls, idx.base_reg, idx.index_reg, idx.scale,
                          idx.sib_base_reg, idx.width, idx.is_read,
                          idx.extra_writes),
                         ("Neutral", None, "rcx", 8, "rax", 4, True,
                          ("rax", "rdx")))

    def test_one_operand_stack_pointer_rejections(self):
        for h in ("f7e4", "f7e5", "f7ec", "f7ed", "f7f4", "f7f5",
                  "f7fc", "f7fd", "48f7e4", "48f7ed", "66f7e4",
                  "66f7f5"):
            err = self.assertDecodeError(h, ("unsupported_operand",))
            self.assertIn("stack pointer", err.detail, h)
        # test/not/neg on rsp/rbp are not mul/div operands
        self.assertEqual(self.dec("66f7c41000").cls, "Neutral")
        self.assertEqual(self.dec("f7c400000000").cls, "Neutral")
        self.assertEqual(self.dec("f7d4").cls, "NonConstRsp")
        self.assertEqual(self.dec("48f7dd").cls, "OtherRbpWrite")
        # source register non-stack still decodes
        self.assertEqual(self.dec("f7d9").const_op, "neg")
        self.assertDecodeError("f7", ("decode_overrun",))
        self.assertDecodeError("f7e4", ("unsupported_operand",))


class TestRound10MulDivConstProp(Base):
    def test_mul32_low_high_zero_extend(self):
        seq = mov_eax_i32(0xFFFFFFFF) + mov_ecx_i32(2) + hx("f7e1")
        self.assert_const64(seq, 1)
        self.assert_const64(seq + hx("89c2"), 0xFFFFFFFE)
        seq = mov_eax_i32(0x80000000) + mov_ecx_i32(2) + hx("f7e1")
        self.assert_const64(seq, 1)
        self.assert_const64(seq + hx("89c2"), 0)
        seq = mov_eax_i32(0) + mov_ecx_i32(0xFFFFFFFF) + hx("f7e1")
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 0)

    def test_mul64_low_high_exact(self):
        seq = (mov_rax_i64(0xFFFFFFFFFFFFFFFF) + mov_rcx_i64(2)
               + hx("48f7e1"))
        self.assert_const64(seq, 1)
        self.assert_const64(seq + hx("4889c2"), 0xFFFFFFFFFFFFFFFE)
        seq = mov_rax_i64(1 << 63) + mov_rcx_i64(2) + hx("48f7e1")
        self.assert_const64(seq, 1)
        self.assert_const64(seq + hx("4889c2"), 0)

    def test_mul_self_and_rdx_source(self):
        seq = mov_rax_i64(3) + hx("f7e0")       # mul eax (self)
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 9)
        seq = mov_rax_i64(3) + hx("48f7e0")
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("4889c2"), 9)
        seq = mov_eax_i32(4) + mov_edx_i32(3) + hx("f7e2")  # mul edx
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 12)

    def test_imul32_signed_low_high(self):
        seq = mov_eax_i32(0xFFFFFFFE) + mov_ecx_i32(3) + hx("f7e9")  # -2*3
        self.assert_const64(seq, 0xFFFFFFFF)
        self.assert_const64(seq + hx("89c2"), 0xFFFFFFFA)
        seq = mov_eax_i32(0xFFFFFFFE) + mov_ecx_i32(0xFFFFFFFD) + hx("f7e9")
        self.assert_const64(seq, 0)              # (-2)*(-3)=6
        self.assert_const64(seq + hx("89c2"), 6)
        seq = mov_eax_i32(0x80000000) + mov_ecx_i32(0x80000000) + hx("f7e9")
        self.assert_const64(seq, 0x40000000)     # 2^62
        self.assert_const64(seq + hx("89c2"), 0)
        seq = mov_rax_i64(3) + hx("f7e8")        # imul eax (self)
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 9)

    def test_imul64_signed_low_high(self):
        seq = (mov_rax_i64(0xFFFFFFFFFFFFFFFE) + mov_rcx_i64(3)
               + hx("48f7e9"))
        self.assert_const64(seq, 0xFFFFFFFFFFFFFFFF)
        self.assert_const64(seq + hx("4889c2"), 0xFFFFFFFFFFFFFFFA)
        seq = mov_rax_i64(1 << 63) + mov_rcx_i64(1 << 63) + hx("48f7e9")
        self.assert_const64(seq, 0x4000000000000000)
        self.assert_const64(seq + hx("4889c2"), 0)

    def test_mul_unknown_sources_kill_both(self):
        # unknown rax, known rdx: old rdx constant must be killed
        self.assert_indexed_reject(mov_edx_i32(3) + mov_ecx_i32(2)
                                   + hx("f7e1"))
        # known rax, unknown operand: old rax/rdx constants killed
        seq = mov_eax_i32(2) + mov_edx_i32(3) + hx("f7e7")   # mul edi
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))
        # imul unknown source kills old rdx
        self.assert_indexed_reject(mov_eax_i32(3) + mov_edx_i32(4)
                                   + hx("f7ef"))             # imul edi

    def test_div32_quotient_remainder(self):
        seq = mov_eax_i32(100) + mov_edx_i32(0) + mov_ecx_i32(7) + hx("f7f1")
        self.assert_const64(seq, 2)
        self.assert_const64(seq + hx("89c2"), 14)
        seq = mov_eax_i32(0) + mov_edx_i32(1) + mov_ecx_i32(2) + hx("f7f1")
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 0x80000000)
        # quotient overflow kills old rax/rdx constants
        seq = mov_eax_i32(0) + mov_edx_i32(1) + mov_ecx_i32(1) + hx("f7f1")
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))
        # divide by zero kills and never folds
        seq = mov_eax_i32(5) + mov_edx_i32(0) + mov_ecx_i32(0) + hx("f7f1")
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))

    def test_div64_quotient_remainder(self):
        seq = (mov_rax_i64(100) + mov_rdx_i64(0) + mov_rcx_i64(7)
               + hx("48f7f1"))
        self.assert_const64(seq, 2)
        self.assert_const64(seq + hx("4889c2"), 14)
        seq = (mov_rax_i64(0xFFFFFFFFFFFFFFF0) + mov_rdx_i64(0)
               + mov_rcx_i64(2) + hx("48f7f1"))
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("4889c2"), 0x7FFFFFFFFFFFFFF8)
        seq = (mov_rax_i64(0) + mov_rdx_i64(1) + mov_rcx_i64(1)
               + hx("48f7f1"))
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("4889c2"))
        seq = (mov_rax_i64(5) + mov_rdx_i64(0) + mov_rcx_i64(0)
               + hx("48f7f1"))
        self.assert_indexed_reject(seq)

    def test_idiv32_signed_quotient_remainder(self):
        # edx:eax = -7, divisor 3 -> q=-2, r=-1
        seq = (mov_eax_i32(0xFFFFFFF9) + mov_edx_i32(0xFFFFFFFF)
               + mov_ecx_i32(3) + hx("f7f9"))
        self.assert_const64(seq, 0xFFFFFFFF)
        self.assert_const64(seq + hx("89c2"), 0xFFFFFFFE)
        # +7 / -3 -> q=-2, r=1
        seq = (mov_eax_i32(7) + mov_edx_i32(0) + mov_ecx_i32(0xFFFFFFFD)
               + hx("f7f9"))
        self.assert_const64(seq, 1)
        self.assert_const64(seq + hx("89c2"), 0xFFFFFFFE)
        # INT32_MIN / -1 overflow drops and kills rax/rdx
        seq = (mov_eax_i32(0x80000000) + mov_edx_i32(0xFFFFFFFF)
               + mov_ecx_i32(0xFFFFFFFF) + hx("f7f9"))
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))
        # divide by zero drops
        seq = (mov_eax_i32(5) + mov_edx_i32(0) + mov_ecx_i32(0) + hx("f7f9"))
        self.assert_indexed_reject(seq)

    def test_idiv64_signed_quotient_remainder(self):
        seq = (mov_rax_i64(0xFFFFFFFFFFFFFFF9) + mov_rdx_i64(MASK64)
               + mov_rcx_i64(3) + hx("48f7f9"))
        self.assert_const64(seq, MASK64)
        self.assert_const64(seq + hx("4889c2"), 0xFFFFFFFFFFFFFFFE)
        # INT64_MIN / -1 signed overflow drops (128-bit dividend -2^63)
        seq = (mov_rax_i64(1 << 63) + mov_rdx_i64(MASK64)
               + mov_rcx_i64(MASK64) + hx("48f7f9"))
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("4889c2"))
        seq = (mov_rax_i64(5) + mov_rdx_i64(0) + mov_rcx_i64(0)
               + hx("48f7f9"))
        self.assert_indexed_reject(seq)

    def test_unknown_rdx_dividend_kills_rax(self):
        self.assert_indexed_reject(mov_eax_i32(5) + mov_ecx_i32(2)
                                   + hx("f7f1") + hx("89c2"))
        self.assert_indexed_reject(mov_eax_i32(5) + mov_ecx_i32(2)
                                   + hx("f7f9") + hx("89c2"))

    def test_partial_16_8_muldiv_kill_only(self):
        for h in ("66f7e1", "66f7f1", "f6e1", "f6f1"):
            seq = (mov_edx_i32(3) + mov_eax_i32(2) + mov_ecx_i32(2)
                   + hx(h))
            self.assert_indexed_reject(seq, h)

    def test_memory_muldiv_no_const_fold_and_kills(self):
        seq = (mov_eax_i32(2) + mov_edx_i32(3) + mov_ecx_i32(2)
               + hx("f721"))                    # mul dword [rcx]
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))
        seq = (mov_eax_i32(2) + mov_edx_i32(3) + mov_ecx_i32(2)
               + hx("f72424"))                  # mul dword [rsp]
        self.assert_indexed_reject(seq)


class TestRound10PackedIntegerDecode(Base):
    def test_packed_two_operand_register_and_memory(self):
        for op in tuple(range(0x60, 0x6E)) + (0x74, 0x75, 0x76):
            h = f"660f{op:02x}c1"
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes,
                              ins.is_read, ins.is_write),
                             ("Neutral", None, (), False, False), h)
            stk = self.dec(f"660f{op:02x}442410")
            self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                              stk.is_read, stk.is_write, stk.dest_reg),
                             ("StackOp", "rsp", 0x10, 16, True, False, None), h)
            rbp = self.dec(f"660f{op:02x}4d00")
            self.assertEqual((rbp.cls, rbp.base, rbp.disp, rbp.width, rbp.is_read),
                             ("StackOp", "rbp", 0, 16, True), h)
            oth = self.dec(f"660f{op:02x}4810")
            self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                              oth.is_read, oth.is_write, oth.dest_reg),
                             ("Neutral", "rax", 0x10, 16, True, False, None), h)

    def test_packed_two_operand_prefix_rejections(self):
        ops = tuple(range(0x60, 0x6E)) + (0x74, 0x75, 0x76)
        for op in ops:
            for h in (f"0f{op:02x}c1", f"f20f{op:02x}c1", f"f30f{op:02x}c1",
                      f"f00f{op:02x}c1", f"66f00f{op:02x}c1",
                      f"66480f{op:02x}c1"):
                self.assertDecodeError(h)
        # REX.R/B extend XMM operands and decode; REX.W is rejected
        self.assertEqual(self.dec("66440f60c1").cls, "Neutral")
        self.assertEqual(self.dec("66410f60c8").cls, "Neutral")
        # indexed lea-provenance access still rejects
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("660f6004c8")
                + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")

    def test_packed_shift_group_decode(self):
        cases = [
            "660f71d003", "660f71e003", "660f71f003",
            "660f72d003", "660f72e003", "660f72f003",
            "660f73d003", "660f73d803", "660f73f003", "660f73f803",
            "66410f71d003", "66410f73f803",
        ]
        for h in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes,
                              ins.is_read, ins.is_write, ins.const_op),
                             ("Neutral", None, (), False, False, None), h)
        # imm8 is consumed at the right offset; next byte decodes separately
        body = bytes.fromhex("660f71d003c3")
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        self.assertEqual([i.cls for i in ins], ["Neutral", "Ret"])

    def test_packed_shift_group_rejections(self):
        for h in ("0f71d003", "0f72d003", "0f73d803",
                  "f20f71d003", "f30f72d003", "f00f73d003",
                  "66f00f71d003", "66480f71d003"):
            self.assertDecodeError(h)
        # invalid extension /1, /3 on 71/72 and /4 on 73 are decode errors
        for h in ("660f71c803", "660f71d803", "660f72d803",
                  "660f73e003", "660f73c803"):
            self.assertDecodeError(h, ("decode",))
        # memory operand is not a valid group-shift form
        for h in ("660f71142403", "660f72142403", "660f73142403"):
            self.assertDecodeError(h, ("decode",))
        # REX.R extends opcode extension out of the allowed range
        self.assertDecodeError("66440f71d003", ("decode",))
        # truncated imm8
        self.assertDecodeError("660f71d0", ("decode_overrun",))
        self.assertDecodeError("660f72d0", ("decode_overrun",))

    def test_packed_memory_stack_bounds_end_to_end(self):
        body = SUB20 + hx("660f604424f0") + ADD20 + RET
        self.analyze_ok(body, "punpcklbw xmm0,[rsp-16] read16")
        # memory reads above entry are still allowed (read-only form)
        body2 = SUB20 + hx("660f60442420") + ADD20 + RET
        self.analyze_ok(body2, "read above entry allowed")


class TestRound10RedTeamRegressions(Base):
    def test_mul32_uses_low32_of_wide_operands(self):
        seq = mov_rax_i64(0x100000003) + mov_rcx_i64(0x100000002) + hx("f7e1")
        self.assert_const64(seq, 0)              # high half 0
        self.assert_const64(seq + hx("89c2"), 6)  # 3 * 2 low32

    def test_mul_66_rex_w_is_64bit(self):
        ins = self.dec("6648f7e1")
        self.assertEqual((ins.const_op, ins.const_src, ins.const_width),
                         ("mul1", "rcx", 8))
        seq = mov_rax_i64(0x100000003) + mov_rcx_i64(2) + hx("6648f7e1")
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("4889c2"), 0x200000006)

    def test_div32_ignores_high_bits_of_rdx_rax(self):
        seq = (mov_rax_i64(0x100000064) + mov_rdx_i64(0x100000000)
               + mov_rcx_i64(7) + hx("f7f1"))
        self.assert_const64(seq, 2)
        self.assert_const64(seq + hx("89c2"), 14)

    def test_by_cl_rotate_uses_only_cl_low_byte(self):
        # rcx=0x100000002: cl=2, high bits ignored; rol32(0x80000001,2)=6
        seq = mov_rcx_i64(0x100000002) + mov_edx_i32(0x80000001) + hx("d3c2")
        self.assert_const64(seq, 6)

    def test_operand_overlaps_implicit_result_registers(self):
        # mul edx reads old edx as the source and overwrites rdx with the high
        # half; source and destination alias must use pre-write constants.
        seq = mov_eax_i32(4) + mov_edx_i32(3) + hx("f7e2")
        self.assert_const64(seq, 0)
        self.assert_const64(seq + hx("89c2"), 12)
        # div edx: dividend high == divisor > 0 -> quotient >= 2^32 overflow
        seq = mov_eax_i32(0) + mov_edx_i32(3) + hx("f7f2")
        self.assert_indexed_reject(seq)
        self.assert_indexed_reject(seq + hx("89c2"))

    def test_byte_high_register_not_stack_pointer(self):
        # F6 E4 = mul ah (no REX) is a high-byte register, not rsp/spl
        self.assertEqual(self.dec("f6e4").cls, "Neutral")
        # 66 F7 /4 word form stays kill-only; REX.W overrides 66 to 64-bit
        self.assertIsNone(self.dec("66f7e1").const_op)
        self.assertEqual(self.dec("48f7e1").const_width, 8)


class TestRound10EndToEnd(Base):
    def test_rotate_fold_indexed_access_accept(self):
        seq = mov_edx_i32(1) + hx("c1c201")      # edx -> 2
        body = (SUB20 + LEA_RAX_RSP_M16 + seq + LD_RCX + ADD20 + RET)
        self.analyze_ok(body, "rol index fold")

    def test_mul_fold_indexed_access_accept(self):
        seq = (mov_eax_i32(1) + mov_ecx_i32(2) + hx("f7e1")
               + hx("89c2"))                     # eax=2, edx=2
        body = (SUB20 + LEA_RAX_RSP_M16 + seq + LD_RCX + ADD20 + RET)
        self.analyze_ok(body, "mul index fold")


if __name__ == "__main__":
    unittest.main()
