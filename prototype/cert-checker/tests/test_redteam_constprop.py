"""Red-team soundness regressions for round-7 constant propagation.

Adversarial encodings probing REX extension bits, high-byte registers, SIB/ModRM
decoding, 32-bit lea truncation and constant-kill interactions.  Every test
asserts either a conservative rejection or a sound decoding/acceptance.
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

from test_index_constprop import (
    Base, fold_body, mov_edx_i32, mov_rcx_i64, mov_rdx_i64,
)
from test_index_constfold import (
    ADD20, LD_RCX, LEA_RAX_RSP_M16, RET, SUB20,
)


def dec(hexstr: str):
    b = bytes.fromhex(hexstr.replace(" ", ""))
    ins = decode_one(b, 0, 0x1000)
    assert ins.length == len(b), hexstr
    return ins


class TestRound7Extensions(Base):
    def test_lea_rex_x_index_and_rex_b_base(self):
        # 4a 8d 14 0d 01000000: REX.W+X, SIB no base, index r9, scale 1
        ins = dec("4a8d140d01000000")
        self.assertEqual((ins.cls, ins.dest_reg, ins.const_op, ins.const_width,
                          ins.const_src, ins.const_index, ins.const_scale,
                          ins.const_arg),
                         ("Neutral", "rdx", "lea", 8, None, "r9", 1, 1))
        # 49 8d 54 e9 01: REX.W+B, lea rdx,[r9+rbp*8+1] (rbp index not folded)
        ins = dec("498d54e901")
        self.assertEqual((ins.cls, ins.dest_reg, ins.const_op, ins.const_src,
                          ins.const_index, ins.const_scale, ins.const_arg),
                         ("Neutral", "rdx", "lea", "r9", "rbp", 8, 1))
        # 4a 8d 14 25 01000000: REX.X selects r12 as index (not "no index")
        ins = dec("4a8d142501000000")
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_src,
                          ins.const_index, ins.const_scale),
                         ("rdx", "lea", None, "r12", 1))

    def test_lea_index_rbp_never_constant(self):
        # rcx=2, lea rdx,[rcx+rbp*2] with rbp unknown -> reject
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("488d546900")
        self.assert_indexed_reject(seq, "rbp index")

    def test_lea_rex_b_32bit_dest_fold(self):
        # mov r8d,2; lea edx,[r8+3] -> 5
        seq = hx("41b802000000") + hx("418d5003")
        ins = dec("418d5003")
        self.assertEqual((ins.const_op, ins.const_src, ins.const_width,
                          ins.const_arg),
                         ("lea", "r8", 4, 3))
        self.assert_folded_disp(seq, 5)

    def test_movx_rex_ext_dest_and_source(self):
        # 41 0f b6 c4: movzx eax,r12b
        ins = dec("410fb6c4")
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_src,
                          ins.const_width, ins.const_arg),
                         ("rax", "movzx", "r12", 4, 8))
        # 45 0f be cc: movsx r9d,r12b
        ins = dec("450fbecc")
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_src,
                          ins.const_width, ins.const_arg),
                         ("r9", "movsx", "r12", 4, 8))
        # 48 0f b7 c4: movzx rax,sp -> rsp source never tracked
        self.assertIsNone(dec("480fb7c4").const_op)
        # 4c 63 c4: movsxd r8,esp -> source rsp never tracked
        self.assertIsNone(dec("4c63c4").const_op)

    def test_movsxd_rex_rb(self):
        # 4d 63 c4: movsxd r8,r12d
        ins = dec("4d63c4")
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_src,
                          ins.const_width, ins.const_arg),
                         ("r8", "movsx", "r12", 8, 32))

    def test_shifts_rex_b_extension(self):
        ins = dec("41c1e002")          # shl r8d,2
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_width,
                          ins.const_arg), ("r8", "shl", 4, 2))
        ins = dec("49c1f803")          # sar r8,3
        self.assertEqual((ins.dest_reg, ins.const_op, ins.const_width,
                          ins.const_arg), ("r8", "sar", 8, 3))

    def test_highbyte_movsx_movzx_untracked(self):
        for h in ("0fbec4", "0fbec5", "0fbec6", "0fbec7",
                  "0fbfc4", "0fb6c5"):
            self.assertIsNone(dec(h).const_op, h)
        # 66-prefixed ALU/mov/inc forms never carry const_op
        for h in ("6683c201", "6689ca", "66ffc2"):
            self.assertIsNone(dec(h).const_op, h)


class TestLea32StackBaseRegression(Base):
    """32-bit lea with an rsp/rbp base truncates to 32 bits; it must not be
    modeled as a 64-bit stack pointer/address computation."""

    def test_decode_not_stack_provenance(self):
        for h, cls, dest in (
            ("8d442408", "Neutral", "rax"),
            ("8d4c2408", "Neutral", "rcx"),
            ("8d4508", "Neutral", "rax"),
            ("8d6c2408", "OtherRbpWrite", None),
            ("8d642408", "NonConstRsp", None),
            ("8d6508", "NonConstRsp", None),
            ("8d4424f0", "Neutral", "rax"),
        ):
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.is_read, ins.is_write), (cls, dest, None,
                                                            False, False), h)
            self.assertNotEqual(ins.cls, "LeaStackAddr", h)

    def test_lea32_rsp_dest_rejected(self):
        body = SUB20 + hx("8d642408") + ADD20 + RET
        self.assertAnalyzerFail(body, "unsupported_dynamic", "lea esp,[rsp+8]")

    def test_store_through_lea32_not_stack_resolved(self):
        # sub rsp,0x20; lea eax,[rsp+8]; mov [rax],rcx; add rsp,0x20; ret
        body = SUB20 + hx("8d442408") + hx("488908") + ADD20 + RET
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        store_pc = MAIN + 4 + 4
        self.assertNotIn(store_pc, m)
        # The store is a non-stack access and not resolved as a stack one.
        store = [i for i in ins if i.pc == store_pc][0]
        self.assertEqual((store.cls, store.base_reg, store.is_write),
                         ("Neutral", "rax", True))


class TestHighByteDestRegression(Base):
    """8-bit memory loads/ALU with no REX and reg 4..7 (ah/ch/dh/bh) must
    report the canonical GPR (rax/rcx/rdx/rbx), so constants and provenance
    on those GPRs are killed."""

    def test_mov_load_stack_dest_canonical(self):
        for h, dest in (("8a642408", "rax"), ("8a6c2408", "rcx"),
                        ("8a742408", "rdx"), ("8a7c2408", "rbx")):
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.base, ins.width),
                             ("StackOp", dest, "rsp", 1), h)

    def test_mov_store_highbyte_store_reg(self):
        ins = dec("882424")            # mov [rsp],ah
        self.assertEqual((ins.cls, ins.store_reg, ins.width),
                         ("StackOp", "rax", 1))
        ins = dec("8830")              # mov [rax],dh
        self.assertEqual(ins.store_reg, "rdx")

    def test_alu_mem_source_dest_canonical(self):
        for h, cls, dest in (("02642408", "StackOp", "rax"),
                             ("026c2408", "StackOp", "rcx"),
                             ("02742408", "StackOp", "rdx"),
                             ("027c2408", "StackOp", "rbx"),
                             ("0230", "Neutral", "rdx"),
                             ("0a31", "Neutral", "rdx")):
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg), (cls, dest), h)
        # stack byte ALU must not claim to write rbp
        self.assertFalse(dec("02742408").writes_rbp)
        self.assertFalse(dec("02442408").writes_rbp)

    def test_ah_load_kills_rax_provenance(self):
        # lea rax,[rsp-16]; mov ah,[rsp-16]; mov rax,[rax]
        # The second load must not resolve through stale rax provenance.
        body = SUB20 + LEA_RAX_RSP_M16 + hx("8a6424f0") + hx("488b00") + ADD20 + RET
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        m = _resolve_lea_accesses(ins, set(), {})
        load_pc = MAIN + 4 + 5 + 4
        self.assertNotIn(load_pc, m)
        load = [i for i in ins if i.pc == load_pc][0]
        self.assertEqual((load.cls, load.base_reg), ("Neutral", "rax"))

    def test_dh_load_kills_rdx_const(self):
        seq = mov_edx_i32(3) + hx("8a7424f0")
        self.assert_indexed_reject(seq, "dh stack load")

    def test_ch_load_kills_rcx_const(self):
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("b903000000") + hx("8a6c24f0")
                + hx("488b04c8") + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access", "ch stack load")

    def test_bh_load_kills_rbx_const(self):
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("bb03000000") + hx("8a7c24f0")
                + hx("488b04d8") + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access", "bh stack load")

    def test_ah_load_kills_rax_const(self):
        # lea r8,[rsp-16]; mov eax,3; mov ah,[rsp-16]; mov rcx,[r8+rax*8]
        body = (SUB20 + hx("4c8d4424f0") + hx("b803000000") + hx("8a6424f0")
                + hx("498b0cc0") + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access", "ah stack load")

    def test_alu_mem_source_kills_dh_const(self):
        seq = mov_edx_i32(3) + hx("027424f0")
        self.assert_indexed_reject(seq, "add dh,[rsp-16]")
        seq2 = mov_edx_i32(3) + hx("0a31")     # or dh,[rcx]
        self.assert_indexed_reject(seq2, "or dh,[rcx]")


if __name__ == "__main__":
    unittest.main()
