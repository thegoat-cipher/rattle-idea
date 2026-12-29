"""Red-team round 8: adversarial soundness regressions.

Two real unsound accepts were found and fixed:

  * 0F A3/AB/BB BT/BTS/BTC with a *register* bit offset and a memory
    operand: x86 computes EA + (bit_offset / operand_bits) * width, so a
    register value of 64 turns ``bts qword [rsp], rcx`` into a write at
    [rsp+8] (return-address slot) while the fixed [base+disp] model checked
    [rsp].  Memory forms are now rejected; register and imm8 (0F BA) forms
    wrap the bit offset modulo the operand width and stay modeled.
  * OtherRbpWrite memory operands (loads/ALU/IMUL/CMOV/BSF/BSR/MOVZX/...,
    xchg/xadd with rbp) dropped base_reg/index/read/write metadata, so a
    stack-derived pointer load/store into/through rbp bypassed bounds and
    frame_bound accounting.  Metadata is preserved and checked like Neutral
    memory accesses; frame_bound now covers those accesses.

The rest of the suite asserts conservative rejections / exact width and
sign behaviour for the round-8 constprop and decoder forms (including
malformed/truncated encodings that must raise DecodeError, never crash).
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
from certcheck.checker import _resolve_lea_accesses, check
from certcheck.decode import DecodeError, decode_one, decode_region

from test_constprop_round8 import Base as _Round8Base
from test_constprop_round7 import Base as _Round7Base
from test_index_constprop import mov_edx_i32, mov_rcx_i64, mov_rdx_i64
from test_index_constfold import ADD20, LEA_RAX_RSP_M16, RET, SUB20

MASK64 = (1 << 64) - 1


def dec(hexstr: str):
    b = bytes.fromhex(hexstr.replace(" ", ""))
    ins = decode_one(b, 0, 0x1000)
    assert ins.length == len(b), hexstr
    return ins


def mov_rax_i64(v: int) -> bytes:
    return hx("48b8") + (v & MASK64).to_bytes(8, "little")


def mov_ecx_i32(v: int) -> bytes:
    return hx("b9") + (v & 0xFFFFFFFF).to_bytes(4, "little")


class Base(_Round7Base):
    def assertDecodeError(self, hexstr, codes=("unsupported_instr", "decode")):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        with self.assertRaises(DecodeError, msg=hexstr) as cm:
            decode_one(b, 0, 0x1000)
        self.assertIn(cm.exception.code, codes, hexstr)
        return cm.exception


class ConstBase(_Round8Base):
    def assert_const64(self, seq: bytes, c: int, msg=""):
        # Fold through [rcx + rdx*1] so the full 64-bit constant is
        # recovered without the scale-8 top-bit loss and rax can be the
        # accumulator destination of seq.
        lea_rcx = hx("488d4c24f0")    # lea rcx,[rsp-0x10]
        body = SUB20 + seq + lea_rcx + hx("488b0c11") + ADD20 + RET
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err, msg)
        m = _resolve_lea_accesses(ins, set(), {})
        acc = MAIN + 4 + len(seq) + 5
        la = m.get(acc)
        self.assertIsNotNone(la, f"no fold for c={c:#x} {msg}")
        self.assertEqual(la.base, "rsp", msg)
        self.assertEqual((la.disp + 16) & MASK64, c & MASK64,
                         f"fold mismatch for c={c:#x} {msg}")


# =========================================================================
# bit test / set / reset / complement memory forms
# =========================================================================


class TestBitTestRegisterOffsetMemory(Base):
    def test_memory_forms_rejected_decode(self):
        cases = [
            "0fa308",            # bt [rax],ecx
            "480fa308",          # bt qword [rax],rcx
            "660fa308",          # bt word [rax],cx
            "0fab08",            # bts [rax],ecx
            "480fab0c24",        # bts qword [rsp],rcx
            "0fbb08",            # btc [rax],ecx
            "660fbb08",          # btc word [rax],cx
            "480fa30500000000",  # bt qword [rip+0],rax
            "480fab05ffffffff",  # bts qword [rip-1],rax
            "660fbb0c24",        # btc word [rsp],cx
            "480fa30c24",        # bt qword [rsp],rcx
            "0fbb0c24",          # btc dword [rsp],ecx
        ]
        for h in cases:
            b = bytes.fromhex(h)
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(b, 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)

    def test_register_forms_still_decode(self):
        for h in ("480fa3c1", "480fabc1", "480fbbc1",
                  "0fa3c1", "0fabc1", "0fbbc1"):
            ins = dec(h)
            self.assertEqual(ins.cls, "Neutral", h)
        # 16-bit write forms stay partial-write kills
        bts = dec("660fabca")
        self.assertEqual((bts.cls, bts.dest_reg), ("Neutral", "rdx"))
        bt = dec("660fa3ca")
        self.assertEqual((bt.cls, bt.dest_reg), ("Neutral", None))

    def test_register_offset_memory_exploits_rejected_end_to_end(self):
        sub8 = hx("4883ec08")
        add8 = hx("4883c408")
        for name, insn in (
            ("bts qword [rsp],rcx with rcx=64", hx("480fab0c24")),
            ("bt qword [rsp],rcx with rcx=64", hx("480fa30c24")),
            ("btc qword [rsp],rcx with rcx=64", hx("480fbb0c24")),
        ):
            body = sub8 + mov_ecx_i32(64) + insn + add8 + RET
            self.assertAnalyzerFail(body, "unsupported_operand", name)

    def test_imm8_bit_forms_still_modeled_and_bounds_checked(self):
        # Register immediate wraps modulo width, so address stays [base+disp].
        ins = dec("480fba6c240840")   # bts qword [rsp+8],64
        self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                          ins.is_read, ins.is_write),
                         ("StackOp", "rsp", 8, 8, True, True))
        bt = dec("480fba242440")      # bt qword [rsp],0x40
        self.assertEqual((bt.cls, bt.base, bt.disp, bt.width,
                          bt.is_read, bt.is_write),
                         ("StackOp", "rsp", 0, 8, True, False))
        # In-frame immediate BTS accepted with sound frame_bound.
        body = SUB20 + hx("480fba6c24103f") + ADD20 + RET
        elf, specs = self.single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 32)
        # Above-entry return-slot store rejected.
        self.assertAnalyzerFail(SUB20 + hx("480fba6c242003") + ADD20 + RET,
                                "access_above_entry")


# =========================================================================
# OtherRbpWrite memory metadata and bounds accounting
# =========================================================================


class TestOtherRbpWriteMemory(Base):
    def _assert_rbp_mem(self, h, *, base_reg="rbx", width=8, is_read=True,
                        is_write=False):
        ins = dec(h)
        self.assertEqual(ins.cls, "OtherRbpWrite", h)
        self.assertEqual((ins.base_reg, ins.width, ins.is_read, ins.is_write),
                         (base_reg, width, is_read, is_write), h)
        return ins

    def test_decode_preserves_metadata_all_dest_rbp_memory_forms(self):
        for h in ("488b2b",       # mov rbp,[rbx]
                  "480f452b",     # cmovne rbp,[rbx]
                  "486b2b07",     # imul rbp,[rbx],7
                  "480faf2b",     # imul rbp,[rbx]
                  "480fbc2b",     # bsf rbp,[rbx]
                  "480fbd2b",     # bsr rbp,[rbx]
                  "48032b"):      # add rbp,[rbx]
            ins = self._assert_rbp_mem(h)
            self.assertEqual(ins.disp, 0, h)
            self.assertEqual(ins.mem_kind, None, h)
        self._assert_rbp_mem("408a2b", width=1)       # mov bpl,[rbx]
        self._assert_rbp_mem("480fb62b", width=1)     # movzx rbp,byte [rbx]
        self._assert_rbp_mem("48632b", width=4)       # movsxd rbp,dword [rbx]
        self._assert_rbp_mem("f3480f2c2b", width=4)
        self._assert_rbp_mem("48872b", is_write=True)
        self._assert_rbp_mem("480fc12b", is_write=True)
        # disp and indexed metadata
        ins = dec("488b6b10")
        self.assertEqual(ins.disp, 0x10)
        idx = dec("480f452cd0")   # cmovne rbp,[rax+rdx*8]
        self.assertEqual((idx.cls, idx.base_reg, idx.index_reg,
                          idx.sib_base_reg, idx.scale, idx.width, idx.is_read),
                         ("OtherRbpWrite", None, "rdx", "rax", 8, 8, True))
        rip = dec("488b2d00000000")
        self.assertEqual((rip.cls, rip.mem_kind, rip.width, rip.is_read),
                         ("OtherRbpWrite", "mem_rip", 8, True))

    def test_provenance_loads_and_stores_counted_in_frame_bound(self):
        lea_low = hx("488d9c2400ffffff")      # lea rbx,[rsp-0x100]
        forms = [
            (hx("488b2b"), 296),          # mov rbp,[rbx] width 8
            (hx("480f452b"), 296),        # cmovne rbp,[rbx]
            (hx("486b2b07"), 296),        # imul rbp,[rbx],7
            (hx("480fbc2b"), 296),        # bsf rbp,[rbx]
            (hx("480fbd2b"), 296),        # bsr rbp,[rbx]
            (hx("48032b"), 296),          # add rbp,[rbx]
            (hx("48632b"), 292),          # movsxd rbp,dword [rbx] width 4
            (hx("408a2b"), 289),          # mov bpl,[rbx] width 1
            (hx("48872b"), 296),          # xchg rbp,[rbx]
            (hx("480fc12b"), 296),        # xadd [rbx],rbp
        ]
        for insn, expect_bound in forms:
            body = SUB20 + lea_low + insn + ADD20 + RET
            elf, specs = self.single_elf(body)
            cert, cb = analyze(elf, specs, 0)
            self.assertAccept(check(elf, cb),
                              f"{insn.hex()} should be accounted/accept")
            self.assertEqual(cert.functions[0].frame_bound, expect_bound,
                             insn.hex())

    def test_provenance_store_above_entry_rejected(self):
        lea_entry = hx("488d5c2420")          # lea rbx,[rsp+0x20]
        for insn in (hx("48872b"), hx("480fc12b")):
            body = SUB20 + lea_entry + insn + ADD20 + RET
            self.assertAnalyzerFail(body, "access_above_entry", insn.hex())

    def test_indexed_provenance_dest_rbp_rejected(self):
        lea_rax = hx("488d4424f0")            # lea rax,[rsp-0x10]
        for insn in (hx("480f452cd0"),        # cmovne rbp,[rax+rdx*8]
                     hx("486b2cd007"),        # imul rbp,[rax+rdx*8],7
                     hx("480fbc2cd0"),        # bsf rbp,[rax+rdx*8]
                     hx("48872cd0"),          # xchg rbp,[rax+rdx*8]
                     hx("480fc12cd0")):       # xadd [rax+rdx*8],rbp
            body = SUB20 + lea_rax + insn + ADD20 + RET
            self.assertAnalyzerFail(body, "indexed_stack_access", insn.hex())

    def test_constant_index_dest_rbp_still_folds_soundly(self):
        # cmovne rbp,[rax+rcx*8] with rcx=2, rax=lea [rsp-16]:
        # effective disp = -16 + 16 = 0, access [rsp] width 8 after sub 0x20.
        body = (SUB20 + hx("488d4424f0") + mov_ecx_i32(2)
                + hx("480f452c08") + ADD20 + RET)
        elf, specs = self.single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertGreaterEqual(cert.functions[0].frame_bound, 40)

    def test_stack_base_dest_rbp_forms_stay_stackop_writes_rbp(self):
        for h, w in (("480f456c2410", 8),   # cmovne rbp,[rsp+0x10]
                     ("480faf6c2410", 8),   # imul rbp,[rsp+0x10]
                     ("480fbc6c2410", 8),   # bsf rbp,[rsp+0x10]
                     ("480fbd6c2410", 8)):  # bsr rbp,[rsp+0x10]
            ins = dec(h)
            self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                              ins.is_read, ins.is_write, ins.writes_rbp),
                             ("StackOp", "rsp", 0x10, w, True, False, True), h)

    def test_stack_base_xchg_xadd_rbp_still_rejected(self):
        for h in ("48876c2410", "480fc16c2410"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)

    def test_mulx_rbp_destination_keeps_other_write_kill(self):
        # mulx rbp, rdx, [rsp] (VEX.F2.0F38.F6 /r, vvvv=rdx)
        ins = dec("c4e2ebf62c24")
        self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                          ins.is_read, ins.is_write, ins.extra_writes),
                         ("OtherRbpWrite", "rsp", 0, 8, True, False,
                          ("rbp", "rdx")))
        # mulx rbp, rdx, rcx (register form) kills both rbp and rdx
        ins2 = dec("c4e2ebf6ea")
        self.assertEqual((ins2.cls, ins2.extra_writes),
                         ("OtherRbpWrite", ("rbp", "rdx")))
        # rbp is cleared by the mulx write: a later [rbp+8] store must not
        # reuse the stale lea rbp interval.
        body = (SUB20 + hx("488d6c2410") + hx("c4e2ebf62c24")
                + hx("48894508") + ADD20 + RET)
        self.assertAnalyzerFail(body, "fp_unknown")
        # mulx rbp,rdx,rcx writes BOTH rbp (high) and rdx (low): the old rdx
        # constant must be killed, not used to fold a stack index.
        body2 = (SUB20 + LEA_RAX_RSP_M16 + mov_edx_i32(2)
                 + hx("c4e2ebf6e9") + hx("488b0cd0") + ADD20 + RET)
        self.assertAnalyzerFail(body2, "indexed_stack_access")


# =========================================================================
# round-8 constprop edge semantics
# =========================================================================


class TestRound8ConstEdges(ConstBase):
    def test_bitwise_32bit_uses_low_bits_and_zero_extends(self):
        # mov rdx,0x10000000f; and edx,0xff -> 0x0f (zero-extended)
        self.assert_const64(mov_rdx_i64(0x10000000F)
                            + hx("81e2ff000000"), 0x0F)
        # not edx of low 0x0f -> 0xfffffff0 zero-extended
        self.assert_const64(mov_rdx_i64(0x10000000F)
                            + hx("f7d2"), 0xFFFFFFF0)
        # neg edx of low 1 -> 0xffffffff zero-extended
        self.assert_const64(mov_rdx_i64(0x100000001)
                            + hx("f7da"), 0xFFFFFFFF)
        # and edx,edx clears high bits (32-bit self AND is not identity on rdx)
        self.assert_const64(mov_rdx_i64(0xFFFFFFFFFFFFFFFF)
                            + hx("21d2"), 0xFFFFFFFF)
        # reg-reg 32-bit reads only low 32 of both operands
        self.assert_const64(mov_rcx_i64(0x10000000F)
                            + mov_edx_i32(0xFFFFFFFF)
                            + hx("21ca"), 0x0F)
        # reg-reg 64-bit keeps high bits
        self.assert_const64(mov_rcx_i64(0x10000000F)
                            + mov_rdx_i64(0x1FFFFFFFF)
                            + hx("4821ca"), 0x10000000F)
        # accumulator 32-bit OR zero-extends; copy eax to edx for the fold
        self.assert_const64(mov_rax_i64(0xFFFFFFFF00000000)
                            + hx("0d01000000") + hx("89c2"), 1)

    def test_bitwise_sign_extended_imm8_64(self):
        self.assert_const64(mov_rdx_i64(0xFFFFFFFFFFFFFFFF)
                            + hx("4883e280"), 0xFFFFFFFFFFFFFF80)
        self.assert_const64(mov_rdx_i64(0)
                            + hx("4883ca80"), 0xFFFFFFFFFFFFFF80)
        self.assert_const64(mov_rdx_i64(0)
                            + hx("4883f280"), 0xFFFFFFFFFFFFFF80)
        self.assert_const64(mov_rdx_i64(0x1234)
                            + hx("4881e2f0ffffff"), 0x1230)

    def test_neg_min_int_and_edges(self):
        self.assert_indexed_reject(mov_edx_i32(0x80000000) + hx("f7da"))
        self.assert_indexed_reject(mov_rdx_i64(1 << 63) + hx("48f7da"))
        self.assert_const64(mov_edx_i32(0x80000001) + hx("f7da"), 0x7FFFFFFF)
        self.assert_const64(mov_rdx_i64(1 << 63) + hx("48f7d2"), (1 << 63) - 1)

    def test_imul_sign_and_overflow_edges(self):
        # imul rdx,rdx,-5 on 3 -> -15 (64-bit two's complement sign bits)
        self.assert_const64(mov_rdx_i64(3) + hx("486bd2fb"),
                            0xFFFFFFFFFFFFFFF1)
        # (2^63-1) * -1 fits exactly in signed64
        self.assert_const64(mov_rdx_i64((1 << 63) - 1) + hx("486bd2ff"),
                            0x8000000000000001)
        # INT64_MIN * -1 and (2^63-1)*2 overflow -> unknown
        self.assert_indexed_reject(mov_rdx_i64(1 << 63) + hx("486bd2ff"))
        self.assert_indexed_reject(mov_rdx_i64((1 << 63) - 1)
                                   + hx("486bd202"))
        # 32-bit signed overflow drops; (-1)*(-1)=1 and 0x7fff*0x10000 fit
        self.assert_indexed_reject(mov_edx_i32(0x80000000) + hx("0fafd2"))
        self.assert_const64(mov_edx_i32(0xFFFFFFFF) + hx("0fafd2"), 1)
        self.assert_const64(mov_ecx_i32(0x7FFF) + mov_edx_i32(0x10000)
                            + hx("0fafd1"), 0x7FFF0000)
        # imul3 with imm32 sign-extension on 64-bit: 5 * 0x80000000
        self.assert_const64(mov_rcx_i64(5) + hx("4869d100000080"),
                            0xFFFFFFFD80000000)
        # imul3 imm8 sign-extension on 32-bit: 7 * -5 -> low32 zero-extended
        self.assert_const64(mov_edx_i32(7) + hx("6bd2fb"), 0xFFFFFFDD)

    def test_high_byte_and_partial_bitwise_kill(self):
        for h in ("80e6ff", "80ce55", "80f6aa", "f6d6", "f6de"):
            self.assert_indexed_reject(mov_edx_i32(0x0F) + hx(h), h)
        # 16-bit and 8-bit forms only kill (never keep old constant)
        for h in ("6681e2ff00", "6683e20f", "80e20f"):
            self.assert_indexed_reject(mov_edx_i32(0x0F) + hx(h), h)


# =========================================================================
# round-8 decoder forms: widths, writes, prefix separation, malformed input
# =========================================================================


class TestRound8DecoderEdges(Base):
    def test_accumulator_alu_forms_metadata(self):
        cases = [
            ("04 05", "rax", None, 0),
            ("05 05000000", "rax", "add", 4),
            ("4805 05000000", "rax", "add", 8),
            ("0c 05", "rax", None, 0),
            ("0d 05000000", "rax", "or", 4),
            ("480d 05000000", "rax", "or", 8),
            ("14 05", "rax", None, 0),
            ("15 05000000", "rax", None, 0),
            ("1c 05", "rax", None, 0),
            ("1d 05000000", "rax", None, 0),
            ("24 05", "rax", None, 0),
            ("25 05000000", "rax", "and", 4),
            ("4825 05000000", "rax", "and", 8),
            ("2c 05", "rax", None, 0),
            ("2d 05000000", "rax", "sub", 4),
            ("482d 05000000", "rax", "sub", 8),
            ("34 05", "rax", None, 0),
            ("35 05000000", "rax", "xor", 4),
            ("4835 05000000", "rax", "xor", 8),
            ("3c 05", None, None, 0),
            ("3d 05000000", None, None, 0),
        ]
        for h, dest, cop, w in cases:
            ins = dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_op,
                              ins.const_width), ("Neutral", dest, cop, w), h)
        # REX.W add/sub also carry exact provenance self-adjust metadata
        ins = dec("482d 05000000")
        self.assertEqual((ins.arith_op, ins.arith_imm), ("sub", -5))
        # 66 accumulator forms are conservatively rejected by the prefix gate
        for h in ("6605 0500", "660d 0500", "663d 0500"):
            self.assertDecodeError(h, ("unsupported_instr",))

    def test_cmov_and_setcc_prefix_width_edges(self):
        for h in ("660f45c1", "f20f45c1", "f30f45c1", "f00f45c1"):
            self.assertDecodeError(h, ("unsupported_instr",))
        # setcc high-byte vs REX spl selection
        ah = dec("0f95c4")            # setne ah -> canonical rax kill
        self.assertEqual((ah.cls, ah.dest_reg), ("Neutral", "rax"))
        spl = dec("400f95c4")         # setne spl -> partial rsp write
        self.assertEqual((spl.cls, spl.form), ("NonConstRsp", "partial_rsp"))
        r8b = dec("410f95c0")         # setne r8b (REX.B)
        self.assertEqual((r8b.cls, r8b.dest_reg), ("Neutral", "r8"))
        mem = dec("0f954308")         # setne byte [rbx+8]
        self.assertEqual((mem.cls, mem.base_reg, mem.disp, mem.width,
                          mem.is_read, mem.is_write),
                         ("Neutral", "rbx", 8, 1, False, True))
        self.assertDecodeError("660f95c0", ("unsupported_instr",))
        # cmov destination rbp writes_rbp on stack form
        cmov = dec("480f456c2410")    # cmovne rbp,[rsp+0x10]
        self.assertTrue(cmov.writes_rbp)
        self.assertEqual((cmov.dest_reg, cmov.is_read), (None, True))

    def test_bsf_bsr_widths_and_stack_pointer_rejections(self):
        for h, w in (("0fbc442410", 4), ("480fbc442410", 8),
                     ("660fbc442410", 2), ("0fbd442410", 4),
                     ("480fbd442410", 8), ("660fbd442410", 2)):
            ins = dec(h)
            self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                              ins.is_read, ins.dest_reg),
                             ("StackOp", "rsp", 0x10, w, True, "rax"), h)
        for h in ("480fbcc4", "480fbdc4", "480fbcc5", "480fbdc5"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)
        rsp = dec("480fbce0")         # bsf rsp,rax
        self.assertEqual((rsp.cls, rsp.form), ("NonConstRsp", "alu_rsp_reg"))
        rbp = dec("480fbde8")         # bsr rbp,rax
        self.assertEqual(rbp.cls, "OtherRbpWrite")
        for h in ("f20fbcc1", "0fb8c1", "f30fbdc5", "f30fb8c1"):
            # f30fbdc5: src rbp rejected; f30fb8c1: src rcx popcnt allowed? ensure error class
            if h == "f30fb8c1":
                ins = dec(h)
                self.assertEqual((ins.cls, ins.dest_reg), ("Neutral", "rax"))
            else:
                self.assertDecodeError(h, ("unsupported_instr", "unsupported_operand"))

    def test_movq_forms_and_rsp_destination_rejection(self):
        rsp = dec("66480f7ec4")       # movq rsp,xmm0
        self.assertEqual((rsp.cls, rsp.form, rsp.reg),
                         ("NonConstRsp", "mov_rsp_reg", None))
        body = SUB20 + hx("66480f7ec4") + ADD20 + RET
        self.assertAnalyzerFail(body, "unsupported_dynamic")
        d32 = dec("660f7e4c2410")     # movd [rsp+0x10],xmm1
        self.assertEqual((d32.cls, d32.base, d32.disp, d32.width,
                          d32.is_read, d32.is_write),
                         ("StackOp", "rsp", 0x10, 4, False, True))
        d64 = dec("66480f7e4c2410")   # movq [rsp+0x10],xmm1
        self.assertEqual((d64.width, d64.is_write), (8, True))
        ld = dec("f30f7e542420")      # movq xmm2,[rsp+0x20]
        self.assertEqual((ld.cls, ld.width, ld.is_read), ("StackOp", 8, True))
        st = dec("660fd64c2418")      # movq [rsp+0x18],xmm1
        self.assertEqual((st.cls, st.width, st.is_write), ("StackOp", 8, True))
        for h in ("f20f7ec1", "66f20fd6c1", "f30fd6c1", "660f6ec4"):
            # 660f6ec4 %rsp? actually REX absent rm=4 selects esp (GPR) -> rejected
            self.assertDecodeError(h, ("unsupported_instr", "unsupported_operand"))

    def test_prefetch_extensions_and_metadata(self):
        for ext in range(4):
            modrm = 0x44 | (ext << 3)  # mod01 reg=ext rm=4 SIB
            h = "0f18" + bytes([modrm, 0x24, 0x10]).hex()
            ins = dec(h)
            self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                              ins.is_read, ins.is_write),
                             ("StackOp", "rsp", 0x10, 1, True, False), h)
        for ext in range(4, 8):
            modrm = 0x44 | (ext << 3)
            h = "0f18" + bytes([modrm, 0x24, 0x10]).hex()
            self.assertDecodeError(h, ("unsupported_instr",))
        self.assertDecodeError("0f18c0", ("unsupported_instr",))
        # indexed prefetch preserves index metadata
        ins = dec("0f180c10")
        self.assertEqual((ins.cls, ins.base_reg, ins.index_reg,
                          ins.sib_base_reg, ins.scale, ins.width, ins.is_read),
                         ("Neutral", None, "rdx", "rax", 1, 1, True))

    def test_bt_ba_immediate_widths_and_extensions(self):
        for h, w, r, wr in (
            ("0fba2c2403", 4, True, True),      # bts dword [rsp],3
            ("660fba2c2403", 2, True, True),    # bts word [rsp],3
            ("480fba2c2403", 8, True, True),    # bts qword [rsp],3
            ("480fba242403", 8, True, False),   # bt qword [rsp],3
            ("480fba3c2403", 8, True, True),    # btc qword [rsp],3
            ("480fba342403", 8, True, True),    # btr qword [rsp],3
        ):
            ins = dec(h)
            self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                              ins.is_read, ins.is_write),
                             ("StackOp", "rsp", 0, w, r, wr), h)
        for ext in (4, 5, 6, 7):
            modrm = 0xC0 | (ext << 3)          # mod3 rm=rax
            ins = dec("480fba" + bytes([modrm, 5]).hex())
            if ext == 4:
                self.assertEqual((ins.cls, ins.dest_reg), ("Neutral", None))
            else:
                self.assertEqual((ins.cls, ins.dest_reg),
                                 ("Neutral", "rax"))
        for ext in (0, 1, 2, 3):
            modrm = 0xC0 | (ext << 3)
            self.assertDecodeError("480fba" + bytes([modrm, 5]).hex(),
                                   ("decode",))
        # 16-bit immediate write is a partial kill
        ins = dec("660fbae805")
        self.assertEqual((ins.cls, ins.dest_reg), ("Neutral", "rax"))

    def test_truncated_and_malformed_new_forms_raise_not_crash(self):
        complete = [
            "0f95c0", "400f95c4", "480f45c1", "480f456c2410",
            "480fbc442410", "0fbcc1", "660fbcd0",
            "0f18442410", "480fba6c240803", "480fba242403",
            "486bd2fb", "4869d100000080", "6bd2fb",
            "f30f7e542420", "f6d6", "660fd64c2418", "66480f7ec4",
            "0505000000", "4825ff000000", "81e2ff000000",
            "83e20f", "f7d2", "48f7da", "0fafd2", "480fafd2",
        ]
        for h in complete:
            b = bytes.fromhex(h)
            decode_one(b, 0, 0x1000)  # sanity: complete form decodes
            for k in range(1, len(b)):
                with self.assertRaises(DecodeError, msg=f"{h}[:{k}]") as cm:
                    decode_one(b[:k], 0, 0x1000)
                self.assertIn(cm.exception.code,
                              ("decode_overrun", "decode", "unsupported_instr",
                               "unsupported_operand"))

    def test_bad_modrm_and_prefix_combinations_rejected(self):
        # malformed/unsupported combinations (each must raise DecodeError)
        for h in ("660f18442410",      # 66 prefix on prefetch
                  "f30f18442410",      # F3 on prefetch
                  "480f18c0",          # prefetch register operand
                  "480fba2424",        # missing imm8
                  "480fbac005",        # /0 invalid for 0F BA
                  "660fbac005"):       # /0 still invalid with 66
            self.assertDecodeError(h, ("decode", "decode_overrun",
                                       "unsupported_instr"))


if __name__ == "__main__":
    unittest.main()
