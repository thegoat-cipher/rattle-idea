"""Sound intra-block constant propagation (round 6).

Extends the shared resolver's constant state beyond full-width immediate moves:
  * 64/32-bit reg-reg mov copies (32-bit copies zero-extend the low 32 bits);
  * xor/sub same-register zero idioms (32/64-bit);
  * add/sub reg,imm8/imm32 (plus rax/eax accumulator forms) and inc/dec reg;
  * shl/shr reg,imm8 and the D1 shift-by-1 forms;
  * conservative drops on overflow/underflow/wrapped results, out-of-width
    shifts, partial-width writes, unknown ALU writes, unknown copies, loop
    back-edges and control transfers.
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

from elfbuild import build_elf, place_text, TEXT_VA
from fixtures import MAIN, hx, rel32
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import LeaAccess, _resolve_lea_accesses, _s64, check
from certcheck.decode import decode_one, decode_region

from test_index_constfold import (
    ADD20, LD_RCX, LEA_RAX_RBP_M20, LEA_RAX_RSP_M16, LEA_RAX_RSP_M20, RET,
    ST_RCX, SUB20,
    mov_edx_i32, mov_rdx_i32, mov_rdx_i64,
)


def mov_rcx_i64(v: int) -> bytes:
    """48 B9 imm64: mov rcx, imm64."""
    return hx("48b9") + (v & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little")


def mov_eax_i32(v: int) -> bytes:
    return hx("b8") + (v & 0xFFFFFFFF).to_bytes(4, "little")


def add_imm8(op: str, reg: str, imm: int) -> bytes:
    """83 /0 (add) or /5 (sub) reg32/64, imm8."""
    ext = 0 if op == "add" else 5
    modrm = 0xC0 | (ext << 3) | 0x2  # rdx
    assert reg == "rdx"
    return hx("4883") + bytes([modrm, imm & 0xFF])


def add_imm8_32(op: str, imm: int) -> bytes:
    ext = 0 if op == "add" else 5
    return hx("83") + bytes([0xC0 | (ext << 3) | 0x2, imm & 0xFF])


def add_imm32_64(op: str, imm: int) -> bytes:
    ext = 0 if op == "add" else 5
    return hx("4881") + bytes([0xC0 | (ext << 3) | 0x2]) + (imm & 0xFFFFFFFF).to_bytes(4, "little")


def fold_body(seq: bytes) -> bytes:
    return SUB20 + LEA_RAX_RSP_M16 + seq + LD_RCX + ADD20 + RET


def decoded(body: bytes):
    ins, err = decode_region(MAIN, body)
    assert err is None, err
    return ins


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def single_elf(self, body: bytes):
        elf = build_elf(text=place_text(0x300, [(MAIN, body)]), rodata=b"\x00" * 16)
        return elf, [FuncSpec(0, MAIN, len(body))]

    def analyze_ok(self, body: bytes, msg=""):
        elf, specs = self.single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v, msg)
        return elf, cert, cb

    def assertAnalyzerFail(self, body: bytes, cls: str, msg=""):
        elf, specs = self.single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def resolver_fold(self, seq: bytes):
        body = fold_body(seq)
        ins = decoded(body)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        acc_pc = MAIN + 9 + len(seq)
        return m.get(acc_pc), acc_pc, extra

    def assert_folded_disp(self, seq: bytes, c: int, msg=""):
        la, pc, extra = self.resolver_fold(seq)
        self.assertIsNotNone(la, f"no fold for c={c} {msg}")
        self.assertNotIn("indexed", extra, msg)
        self.assertEqual(la, LeaAccess("rsp", -16 + 8 * c, 8, False, True, "rcx", None),
                         f"c={c} {msg}")

    def assert_indexed_reject(self, seq: bytes, msg=""):
        body = fold_body(seq)
        la, pc, extra = self.resolver_fold(seq)
        self.assertIsNone(la, f"unexpected fold {msg}")
        self.assertIn(pc, extra.get("indexed", set()), msg)
        self.assertAnalyzerFail(body, "indexed_stack_access", msg)


class TestDecodeConstOpMeta(Base):
    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins

    def test_const_op_metadata_shapes(self):
        cases = [
            ("4889ca", "mov", "rcx", 8, 0),
            ("89ca", "mov", "rcx", 4, 0),
            ("4889d2", "mov", "rdx", 8, 0),
            ("31d2", "zero", None, 4, 0),
            ("4829d2", "zero", None, 8, 0),
            ("4883c201", "add", None, 8, 1),
            ("83c2fb", "add", None, 4, -5),
            ("4883ea03", "sub", None, 8, 3),
            ("4881c2fbffffff", "add", None, 8, -5),
            ("4805ffffffff", "add", None, 8, -1),
            ("2d01000000", "sub", None, 4, 1),
            ("48ffc2", "inc", None, 8, 1),
            ("ffca", "dec", None, 4, 1),
            ("48c1e203", "shl", None, 8, 3),
            ("c1ea02", "shr", None, 4, 2),
            ("d1e2", "shl", None, 4, 1),
        ]
        for h, op, src, w, arg in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.const_op, ins.const_src,
                              ins.const_width, ins.const_arg),
                             ("Neutral", op, src, w, arg), h)

    def test_frozen_fields_unchanged_on_new_forms(self):
        ins = self.dec("4889ca")
        self.assertEqual((ins.dest_reg, ins.src_reg, ins.const_imm, ins.arith_op),
                         ("rdx", "rcx", None, None))
        ins = self.dec("89ca")
        self.assertEqual((ins.dest_reg, ins.src_reg, ins.const_imm, ins.arith_op),
                         ("rdx", None, None, None))
        ins = self.dec("31d2")
        self.assertEqual((ins.dest_reg, ins.src_reg, ins.const_imm, ins.arith_op),
                         ("rdx", None, None, None))
        ins = self.dec("4883c201")
        self.assertEqual((ins.dest_reg, ins.arith_op, ins.arith_imm,
                          ins.const_imm),
                         ("rdx", "add", 1, None))
        ins = self.dec("83c201")
        self.assertEqual((ins.dest_reg, ins.arith_op, ins.const_imm),
                         ("rdx", None, None))

    def test_untracked_forms_have_no_const_op(self):
        for h in ("80c201",      # add dl,1
                  "6683c201",    # add dx,1
                  "d0e2",        # shl dl,1 (byte form)
                  "d3fa",        # sar edx,cl (by-CL)
                  "d3e2",        # shl edx,cl
                  "c0e201",      # shl dl,1
                  "30d2",        # xor dl,dl
                  "6631d2",      # xor dx,dx
                  "4883e201",    # and rdx,1
                  "48f7da",      # neg rdx
                  "48f7d2",      # not rdx
                  "92"):         # xchg eax,edx
            ins = self.dec(h)
            self.assertIsNone(ins.const_op, h)


class TestCopyPropagation(Base):
    def test_64bit_mov_copy_chain(self):
        seq = mov_edx_i32(3) + hx("89d1") + hx("4889ca")  # ecx=edx; rdx=rcx
        self.assert_folded_disp(seq, 3)
        body = fold_body(seq)
        _elf, cert, _cb = self.analyze_ok(body)
        f = cert.functions[0]
        acc = MAIN + 9 + len(seq)
        p = [p for p in f.pcs if p.pc == acc][0]
        self.assertEqual((p.lo, p.hi, f.frame_bound), (32, 32, 32))

    def test_32bit_mov_copy_and_self_copy(self):
        seq = hx("b9") + (3).to_bytes(4, "little") + hx("89ca") + hx("89d2")
        self.assert_folded_disp(seq, 3)                 # edx=ecx; edx=edx
        seq2 = mov_rdx_i32(3) + hx("4889d2")            # rdx=rdx
        self.assert_folded_disp(seq2, 3)
        seq3 = mov_rcx_i64(3) + hx("4889ca") + hx("89ca")
        self.assert_folded_disp(seq3, 3)

    def test_32bit_copy_zero_extends(self):
        # rcx = -1; mov edx,ecx -> rdx = 0xFFFFFFFF (not -1)
        store_body = SUB20 + LEA_RAX_RSP_M16 + mov_rcx_i64(-1) + hx("89ca") + ST_RCX + ADD20 + RET
        self.assertAnalyzerFail(store_body, "access_above_entry", "32-bit copy")
        # 64-bit copy keeps -1: lea [rsp-0x10] + (-1)*8 = -24 inside frame
        body64 = SUB20 + LEA_RAX_RSP_M16 + mov_rcx_i64(-1) + hx("4889ca") + ST_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body64, "64-bit copy")
        self.assertEqual(cert.functions[0].frame_bound, 64)

    def test_copy_from_unknown_kills(self):
        self.assert_indexed_reject(mov_edx_i32(3) + hx("4889ca"), "rcx unknown")

    def test_copy_chain_branch_target_clears(self):
        # mov ecx,2; mov rdx,rcx; mov eax,0; cmp eax,0; je +0 (target = lea)
        # the incoming target at the lea pc clears the propagated constant
        body = (SUB20 + hx("b9") + (2).to_bytes(4, "little") + hx("4889ca")
                + mov_eax_i32(0) + hx("4883f800") + hx("7400")
                + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")
        # control without the branch folds c=2 exactly
        ctl = (SUB20 + hx("b9") + (2).to_bytes(4, "little") + hx("4889ca")
               + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET)
        _elf, cert, _cb = self.analyze_ok(ctl)
        self.assertEqual(cert.functions[0].frame_bound, 40)


class TestZeroIdiom(Base):
    def test_xor_and_sub_self_zero_32_64(self):
        for zero in (hx("31d2"), hx("4831d2"), hx("29d2"), hx("4829d2")):
            self.assert_folded_disp(mov_edx_i32(3) + zero, 0, zero.hex())
            self.assert_folded_disp(zero, 0, "from unknown " + zero.hex())

    def test_zero_then_add_and_copy(self):
        seq = hx("31c9") + hx("4889ca") + add_imm8("add", "rdx", 3)  # ecx=0; rdx=rcx; rdx+=3
        self.assert_folded_disp(seq, 3)

    def test_zero_then_fold_exact_bounds(self):
        body = fold_body(mov_edx_i32(3) + hx("31d2"))
        _elf, cert, _cb = self.analyze_ok(body)
        f = cert.functions[0]
        acc = MAIN + 9 + len(mov_edx_i32(3) + hx("31d2"))
        p = [p for p in f.pcs if p.pc == acc][0]
        # claim depth stays 32; folded disp -16 at rsp depth 32 -> read bound 56
        self.assertEqual((p.lo, p.hi, f.frame_bound), (32, 32, 56))


class TestArithmeticPropagation(Base):
    def test_add_sub_inc_dec_32bit_chain(self):
        seq = (mov_edx_i32(1) + add_imm8_32("add", 1) + hx("ffc2")
               + add_imm8_32("sub", 1) + hx("ffca"))  # 1+1+1-1-1 = 1
        self.assert_folded_disp(seq, 1)
        seq32 = (mov_edx_i32(2) + add_imm8_32("add", 3)
                 + add_imm8_32("sub", 1) + hx("ffc2"))  # 2+3-1+1 = 5
        self.assert_folded_disp(seq32, 5)

    def test_add_sub_inc_dec_64bit_chain(self):
        seq = (mov_rdx_i32(2) + hx("4883c201")  # add rdx,1 -> 3
               + hx("4883eafe")               # sub rdx,-2 -> 5
               + hx("48ffc2")                 # inc rdx -> 6
               + hx("48ffca")                 # dec rdx -> 5
               + add_imm32_64("sub", 2))      # sub rdx,2 -> 3
        self.assert_folded_disp(seq, 3)

    def test_accumulator_add_sub_forms(self):
        # mov eax,2; add eax,-1 (05); sub eax,-2 (2D) -> eax=3; mov edx,eax
        # (arithmetic runs before the lea because it clobbers rax)
        seq = (mov_eax_i32(2) + hx("05") + (0xFFFFFFFF).to_bytes(4, "little")
               + hx("2d") + (0xFFFFFFFE).to_bytes(4, "little") + hx("89c2"))
        body = SUB20 + seq + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET
        ins = decoded(body)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        acc_pc = MAIN + 4 + len(seq) + 5
        self.assertEqual(m.get(acc_pc),
                         LeaAccess("rsp", -16 + 8 * 3, 8, False, True, "rcx", None))
        self.assertNotIn("indexed", extra)

    def test_32bit_result_zero_extends(self):
        # edx = 0x7fffffff + 1 = 0x80000000 zero-extended into rdx: a store
        # with scale 8 lands far above entry (sign-extension would be in-frame)
        seq = mov_edx_i32(0x7FFFFFFF) + add_imm8_32("add", 1)
        store = SUB20 + LEA_RAX_RSP_M16 + seq + ST_RCX + ADD20 + RET
        self.assertAnalyzerFail(store, "access_above_entry")
        # 64-bit add keeps the same unsigned pattern as 0x80000000
        la, _pc, _extra = self.resolver_fold(mov_rdx_i32(0x7FFFFFFF) + hx("4883c201"))
        self.assertIsNotNone(la)
        self.assertEqual(la.disp, _s64(-16 + 8 * 0x80000000))

    def test_negative_imm_add_sub(self):
        self.assert_folded_disp(mov_edx_i32(1) + add_imm8_32("add", -1), 0)
        self.assert_folded_disp(mov_edx_i32(1) + add_imm8("sub", "rdx", -2), 3)
        self.assert_folded_disp(mov_edx_i32(3) + add_imm8("add", "rdx", -1), 2)

    def test_overflow_and_wrap_drop_to_unknown(self):
        cases = [
            mov_edx_i32(0xFFFFFFFF) + add_imm8_32("add", 1),          # 32-bit wrap
            mov_edx_i32(0) + add_imm8_32("sub", 1),                   # underflow
            mov_edx_i32(0) + add_imm8_32("add", -1),                  # negative
            mov_rdx_i64(0xFFFFFFFFFFFFFFFF) + hx("48ffc2"),           # 64-bit wrap
            mov_rdx_i64(0) + hx("48ffca"),                            # underflow
            mov_rdx_i64(0xFFFFFFFFFFFFFFF0) + add_imm32_64("add", 0xF)
            + hx("4883c201"),                                         # final wrap
            mov_rdx_i64(0) + add_imm32_64("sub", 1) + hx("48ffca"),
        ]
        for seq in cases:
            self.assert_indexed_reject(seq, seq.hex())
        # without the final overflowing step the intermediate stays exact
        seq = mov_rdx_i64(0xFFFFFFFFFFFFFFF0) + add_imm32_64("add", 0xF)
        la, _pc, _extra = self.resolver_fold(seq)
        self.assertIsNotNone(la)
        self.assertEqual(la.disp, -24)  # _s64(-16 + 0xffffffffffffffff*8)

    def test_64bit_add_overflow_final_step_unknown(self):
        seq = mov_rdx_i64(0xFFFFFFFFFFFFFFF0) + hx("4883c210") + hx("4883c201")
        self.assert_indexed_reject(seq)


class TestShiftPropagation(Base):
    def test_shl_and_shr_imm(self):
        self.assert_folded_disp(mov_edx_i32(1) + hx("c1e201"), 2)     # shl edx,1
        self.assert_folded_disp(mov_edx_i32(8) + hx("c1ea02"), 2)     # shr edx,2
        self.assert_folded_disp(mov_rdx_i32(0x10) + hx("48c1ea02"), 4)  # shr rdx,2
        self.assert_folded_disp(mov_rdx_i32(3) + hx("48c1e201"), 6)   # shl rdx,1
        self.assert_folded_disp(mov_edx_i32(2) + hx("d1e2"), 4)       # shl edx,1
        self.assert_folded_disp(mov_rdx_i32(4) + hx("48d1ea"), 2)     # shr rdx,1

    def test_shift_by_zero_keeps_value(self):
        self.assert_folded_disp(mov_edx_i32(3) + hx("c1e200"), 3)
        self.assert_folded_disp(mov_edx_i32(3) + hx("c1ea00"), 3)

    def test_shift_overflow_or_wide_count_unknown(self):
        cases = [
            mov_edx_i32(0x80000000) + hx("c1e201"),       # 32-bit bit shifted out
            mov_rdx_i64(0x4000000000000000) + hx("48c1e202"),  # 64-bit overflow
            mov_edx_i32(1) + hx("c1e220"),               # count 32 (mask would be 0)
            mov_edx_i32(1) + hx("c1e2ff"),               # count 255
        ]
        for seq in cases:
            self.assert_indexed_reject(seq, seq.hex())

    def test_untracked_shifts_kill(self):
        for sh in (hx("d3fa"),     # sar edx,cl (by-CL)
                   hx("d3e2"),     # shl edx,cl
                   hx("c0e201")):  # shl dl,1
            self.assert_indexed_reject(mov_edx_i32(8) + sh, sh.hex())


class TestKillsAndPartialWrites(Base):
    def test_partial_width_ops_kill(self):
        for killer in (hx("80c201"),      # add dl,1
                       hx("6683c201"),    # add dx,1
                       hx("fec2"),        # inc dl
                       hx("66ffc2"),      # inc dx
                       hx("30d2"),        # xor dl,dl
                       hx("6631d2")):     # xor dx,dx
            self.assert_indexed_reject(mov_edx_i32(3) + killer, killer.hex())

    def test_unknown_alu_and_other_writes_kill(self):
        for killer in (hx("4883e201"),    # and rdx,1
                       hx("4883ca01"),    # or rdx,1
                       hx("48f7d2"),      # not rdx
                       hx("48f7da"),      # neg rdx
                       hx("4801ca"),      # add rdx,rcx
                       hx("4829ca"),      # sub rdx,rcx
                       hx("4831ca"),      # xor rdx,rcx
                       hx("4887ca")):     # xchg rdx,rcx writes rdx
            self.assert_indexed_reject(mov_edx_i32(3) + killer, killer.hex())

    def test_copy_after_kill_stays_unknown(self):
        seq = mov_edx_i32(3) + hx("4883e201") + hx("89d1") + hx("4889ca")
        self.assert_indexed_reject(seq)

    def test_silent_kill_on_unknown_add_imm(self):
        # add rdx,1 with unknown rdx then copy: stays unknown
        self.assert_indexed_reject(hx("4883c201") + hx("4889d1") + hx("4889ca"))


class TestLoopAndControlFlow(Base):
    def test_loop_variable_back_edge_clears_const(self):
        # mov edx,1; L: lea rax,[rsp-0x10]; mov rcx,[rax+rdx*8]; inc edx;
        # cmp edx,4; jne L; add rsp,0x20; ret
        code = bytearray(mov_edx_i32(1) + LEA_RAX_RSP_M16 + LD_RCX + hx("ffc2")
                         + hx("83fa04"))
        jne_pc = MAIN + len(code)
        code += hx("75") + bytes([(MAIN + 5 - (jne_pc + 2)) & 0xFF])
        code += ADD20 + RET
        self.assertAnalyzerFail(bytes(code), "indexed_stack_access")
        # control without the loop folds c=1 exactly
        ctl = SUB20 + mov_edx_i32(1) + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(ctl)
        self.assertEqual(cert.functions[0].frame_bound, 48)

    def test_loop_var_not_const_rejected(self):
        # ecx is not a constant; inc ecx keeps it unknown, rdx = rcx stays unknown
        seq = hx("ffc1") + hx("89ca")
        self.assert_indexed_reject(seq)
        # known constant copied into a register that is then incremented in a
        # loop-like chain without a back edge is still exact per straight line
        seq2 = hx("31c9") + hx("ffc1") + hx("89ca")  # ecx=0; inc ecx; rdx=rcx
        self.assert_folded_disp(seq2, 1)

    def test_call_clears_propagated_const(self):
        # mov ecx,2; mov rdx,rcx; call leaf (two-function) clears
        LEAF = TEXT_VA + 0x100
        body = bytearray(mov_edx_i32(2) + hx("89d1") + hx("4883ec28"))
        call_pc = MAIN + len(body)
        body += hx("e8") + rel32(call_pc, call_pc + 5, LEAF)
        body += LEA_RAX_RSP_M16 + LD_RCX + hx("4883c428") + RET
        text = place_text(0x300, [(MAIN, bytes(body)), (LEAF, hx("c3"))])
        elf = build_elf(text=text, rodata=b"\x00" * 16)
        specs = [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "indexed_stack_access")


class TestPropEndToEnd(Base):
    def test_rattle_framed_prop_chain_end_to_end(self):
        # push rbp; mov rbp,rsp; sub rsp,0x20; mov ecx,2; mov rdx,rcx;
        # add rdx,1; lea rax,[rbp-0x20]; mov rcx,[rax+rdx*8];
        # mov [rsp+0x10],rcx; leave; ret
        body = (hx("55") + hx("4889e5") + SUB20
                + hx("b9") + (2).to_bytes(4, "little") + hx("4889ca")
                + hx("4883c201") + LEA_RAX_RBP_M20 + LD_RCX
                + hx("48894c2410") + hx("c9") + RET)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 40)
        cert2, cb2 = analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cb2, cb)
        self.assertAccept(check(elf, cb, "explicit"))

    def test_checker_rejects_frame_bound_one_short(self):
        # sub rsp,0x20; lea rax,[rsp-0x20]; mov ecx,2; mov rdx,rcx; add rdx,1;
        # mov rcx,[rax+rdx*8]; add rsp,0x20; ret
        # folded disp -0x20 + 3*8 = -8 -> read bound 48; 47 must reject
        seq = hx("b9") + (2).to_bytes(4, "little") + hx("4889ca") + hx("4883c201")
        body = SUB20 + LEA_RAX_RSP_M20 + seq + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 48)
        depths = [p.lo for p in f.pcs]
        from test_index_constfold import manual_cert
        v = check(elf, manual_cert(elf, body, depths, 47))
        self.assertReject(v, "frame_bound")
        self.assertEqual(v.at, (0, f.pcs[5].pc))

    def test_two_function_call_copy_chain_end_to_end(self):
        # push rbp; mov rbp,rsp; sub rsp,0x20; call leaf; mov ecx,1;
        # mov rdx,rcx; add rdx,1; lea rax,[rbp-0x20]; mov rcx,[rax+rdx*8];
        # leave; ret
        LEAF = TEXT_VA + 0x100
        body = bytearray(hx("55") + hx("4889e5") + SUB20)
        call_pc = MAIN + len(body)
        body += hx("e8") + rel32(call_pc, call_pc + 5, LEAF)
        body += (hx("b9") + (1).to_bytes(4, "little") + hx("4889ca")
                 + hx("4883c201") + LEA_RAX_RBP_M20 + LD_RCX + hx("c9") + RET)
        text = place_text(0x300, [(MAIN, bytes(body)), (LEAF, hx("c3"))])
        elf = build_elf(text=text, rodata=b"\x00" * 16)
        specs = [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual([f.frame_bound for f in cert.functions], [48, 8])
