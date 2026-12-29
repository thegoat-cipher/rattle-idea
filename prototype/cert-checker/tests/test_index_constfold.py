"""Sound intra-block constant tracking and constant-index stack access folding.

Covers:
  * decoder metadata: full-width register immediate moves (REX.W B8+rd imm64,
    REX.W C7 /0 imm32 sign-extended, 32-bit B8+rd / C7 /0 imm32 zero-extended)
    record the exact 64-bit constant in Instr.const_imm; 16-bit / 8-bit moves,
    reg-reg copies, rsp/rbp destinations and non-immediate forms leave it None;
  * shared resolver (_resolve_lea_accesses): a GPR known to hold an exact
    in-block constant (from full-width mov reg,imm) folds c*scale into an
    indexed [provenance_base + index*scale + disp] access, resolving it as a
    LeaAccess (Neutral load/store, Push memory read, Pop memory write) with
    exact 64-bit signed displacement; the constant state is cleared at
    incoming branch targets, calls/jumps/rets and leave, and killed by any
    write to the register (partial-width included, canonical GPR);
  * checker + analyzer: folded accesses use the existing frame-bound,
    above-entry store and red-zone-with-call rules (pop uses post-pop rsp);
    negative, scale 1/2/4/8, 64-bit wraparound and large constants fold
    exactly; non-constant / killed index registers still reject
    indexed_stack_access; folded spilled-slot restores are not synthesized
    (the restore matcher only recognizes StackOp slot loads) and remain
    unsupported_dynamic;
  * deterministic end-to-end analyzer + checker fixtures (Rattle leave frame,
    two-function call then constant index, explicit probe policy).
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

from elfbuild import build_elf, place_text, TEXT_VA
from fixtures import MAIN, hx, make_cert_bytes, rel32
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import parse_cert, serialize_cert
from certcheck.checker import (
    LeaAccess, _resolve_lea_accesses, _s64, _written_gprs, check,
)
from certcheck.decode import decode_one, decode_region

LEAF = TEXT_VA + 0x100
RET = hx("c3")
SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")
LEA_RAX_RSP_M20 = hx("488d4424e0")   # lea rax,[rsp-0x20]
LEA_RAX_RSP_M16 = hx("488d4424f0")   # lea rax,[rsp-0x10]
LEA_RAX_RSP_P8 = hx("488d442408")    # lea rax,[rsp+0x8]
LEA_RAX_RBP_M20 = hx("488d45e0")     # lea rax,[rbp-0x20]
LEA_RAX_RBP_M18 = hx("488d45e8")     # lea rax,[rbp-0x18]
LD_RCX = hx("488b0cd0")              # mov rcx,[rax+rdx*8]
ST_RCX = hx("48890cd0")              # mov [rax+rdx*8],rcx
MOVBE_LD = hx("480f38f004d0")        # movbe rax,[rax+rdx*8]
MOVBE_ST = hx("480f38f104d0")        # movbe [rax+rdx*8],rax
CRC32_LD = hx("f2480f38f104d0")      # crc32 rax,[rax+rdx*8]
PUSH_IDX = hx("ff34d0")              # push qword [rax+rdx*8]
POP_IDX = hx("8f04d0")               # pop qword [rax+rdx*8]


def mov_rdx_i32(v: int) -> bytes:
    """48 C7 C2 imm32: mov rdx, imm32 (REX.W, sign-extended)."""
    return hx("48c7c2") + (v & 0xFFFFFFFF).to_bytes(4, "little")


def mov_rdx_i64(v: int) -> bytes:
    """48 BA imm64: mov rdx, imm64 (REX.W B8+rd)."""
    return hx("48ba") + (v & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little")


def mov_edx_i32(v: int) -> bytes:
    """BA imm32: mov edx, imm32 (zero-extended to rdx)."""
    return hx("ba") + (v & 0xFFFFFFFF).to_bytes(4, "little")


def call_at(pc: int, target: int = LEAF) -> bytes:
    return hx("e8") + rel32(pc, pc + 5, target)


def single_elf(body: bytes, span: int = 0x300):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def two_elf(body: bytes, span: int = 0x300):
    text = place_text(span, [(MAIN, body), (LEAF, RET)])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]


def decoded(body: bytes):
    ins, err = decode_region(MAIN, body)
    assert err is None, err
    return ins


def manual_cert(elf: bytes, body: bytes, depths, phi: int) -> bytes:
    ins = decoded(body)
    assert len(ins) == len(depths), (len(ins), len(depths))
    pcs = [dict(pc=i.pc, lo=d, hi=d) for i, d in zip(ins, depths)]
    return make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                      frame_bound=phi, pcs=pcs)])


def manual_two_cert(elf: bytes, body: bytes, depths, phi: int) -> bytes:
    ins = decoded(body)
    assert len(ins) == len(depths), (len(ins), len(depths))
    pcs = [dict(pc=i.pc, lo=d, hi=d) for i, d in zip(ins, depths)]
    return make_cert_bytes(elf, [
        dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=phi, pcs=pcs),
        dict(mir_id=1, entry=LEAF, size=1, frame_bound=8,
             pcs=[dict(pc=LEAF, lo=0, hi=0)]),
    ])


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerFail(self, body, cls, msg="", two=False):
        if two:
            elf, specs = two_elf(body)
        else:
            elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def analyze_ok(self, body, msg="", two=False):
        if two:
            elf, specs = two_elf(body)
        else:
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


# =========================================================================== decoder metadata

class TestConstDecode(Base):
    def test_mov_imm_const_metadata(self):
        cases = [
            ("48c7c203000000", 3),                       # REX.W C7 /0 imm32
            ("48c7c2feffffff", 0xFFFFFFFFFFFFFFFE),      # -2 sign-extended
            ("48c7c200000080", 0xFFFFFFFF80000000),      # INT32_MIN sign-extended
            ("48baefcdab8967452301", 0x0123456789ABCDEF),  # B8 imm64
            ("48baffffffffffffffff", 0xFFFFFFFFFFFFFFFF),  # -1 imm64
            ("ba00000080", 0x80000000),                  # r32 zero-extended
            ("c7c2ffffffff", 0xFFFFFFFF),                # C7 r32 zero-extended
        ]
        for h, val in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_imm,
                              ins.arith_op, ins.src_reg),
                             ("Neutral", "rdx", val, None, None), h)

    def test_partial_and_stack_movs_no_const_metadata(self):
        cases = [
            ("66c7c20300", "Neutral", "rdx"),        # mov dx, 3 (partial)
            ("b203", "Neutral", "rdx"),              # mov dl, 3 (partial)
            ("4889ca", "Neutral", "rdx"),            # mov rdx, rcx (copy)
            ("488bca", "Neutral", "rcx"),            # mov rcx, rdx (copy)
            ("48c7c403000000", "NonConstRsp", None),  # mov rsp, 3
            ("48c7c503000000", "OtherRbpWrite", None),  # mov rbp, 3
        ]
        for h, cls, dest in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.const_imm),
                             (cls, dest, None), h)

    def test_non_immediate_forms_no_const_metadata(self):
        for h in ("488b442410", "488d4424f0", "50", "c3",
                  "480f38f0c1", "f2480f38f1c1"):
            ins = self.dec(h)
            self.assertIsNone(ins.const_imm, h)

    def test_written_gprs_covers_const_destinations(self):
        self.assertEqual(_written_gprs(self.dec("48c7c203000000")), ("rdx",))
        self.assertEqual(_written_gprs(self.dec("ba03000000")), ("rdx",))
        self.assertEqual(_written_gprs(self.dec("4889ca")), ("rdx",))
        self.assertEqual(_written_gprs(self.dec("b203")), ("rdx",))
        self.assertEqual(_written_gprs(self.dec("488b0cd0")), ("rcx",))


# =========================================================================== shared resolver

class TestResolverConstFold(Base):
    def test_s64_helper(self):
        self.assertEqual(_s64(0), 0)
        self.assertEqual(_s64(5), 5)
        self.assertEqual(_s64((1 << 63) - 1), (1 << 63) - 1)
        self.assertEqual(_s64(1 << 63), -(1 << 63))
        self.assertEqual(_s64((1 << 64) - 1), -1)
        self.assertEqual(_s64((1 << 64) + 7), 7)

    def test_resolver_folds_constant_indexed_rsp_access(self):
        body = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3) + LD_RCX + ADD20 + RET
        ins = decoded(body)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        # -0x10 + 3*8 = +8 relative to rsp at the access pc
        self.assertEqual(m.get(MAIN + 16),
                         LeaAccess("rsp", 8, 8, False, True, "rcx", None))
        self.assertEqual(len(m), 1)
        self.assertEqual(extra.get("indexed", set()), set())

    def test_resolver_keeps_indexed_without_const(self):
        body = SUB20 + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET
        ins = decoded(body)
        extra = {}
        m = _resolve_lea_accesses(ins, set(), extra)
        self.assertEqual(m, {})
        self.assertEqual(extra.get("indexed"), {MAIN + 9})

    def test_resolver_incoming_branch_clears_const(self):
        body = mov_rdx_i32(3) + LEA_RAX_RSP_M16 + LD_RCX + RET
        ins = decoded(body)
        # incoming at the lea pc clears the rdx constant established before it
        extra = {}
        m = _resolve_lea_accesses(ins, {MAIN + 7}, extra)
        self.assertEqual(m, {})
        self.assertEqual(extra.get("indexed"), {MAIN + 12})
        # control: without the incoming target the access folds
        extra2 = {}
        m2 = _resolve_lea_accesses(ins, set(), extra2)
        self.assertEqual(m2.get(MAIN + 12),
                         LeaAccess("rsp", 8, 8, False, True, "rcx", None))
        self.assertNotIn("indexed", extra2)

    def test_resolver_write_and_partial_write_kill_const(self):
        # round 6 propagates xor-zero/sub-zero, copies and add/sub/inc/dec
        # (see test_index_constprop.py); non-propagated ALU writes still kill.
        for killer in (hx("4889ca"),    # mov rdx, rcx (rcx unknown)
                       hx("89ca"),      # mov edx, ecx (partial, rcx unknown)
                       hx("b203"),      # mov dl, 3 (partial)
                       hx("4801ca"),    # add rdx, rcx (rcx unknown)
                       hx("4829ca")):   # sub rdx, rcx (rcx unknown)
            body = LEA_RAX_RSP_M16 + mov_rdx_i32(3) + killer + LD_RCX + RET
            ins = decoded(body)
            acc_pc = MAIN + 12 + len(killer)
            extra = {}
            m = _resolve_lea_accesses(ins, set(), extra)
            self.assertNotIn(acc_pc, m, killer.hex())
            self.assertIn(acc_pc, extra.get("indexed", set()), killer.hex())


# =========================================================================== folded bounds / accepts

class TestConstFoldBounds(Base):
    def test_fold_read_exact_bounds_and_depth(self):
        # sub rsp,0x20; lea rax,[rsp-0x20]; mov rdx,3; mov rcx,[rax+rdx*8]
        # lea fold: -0x20 + 3*8 = -8 -> access depth 32+8=40, bound 48
        body = SUB20 + LEA_RAX_RSP_M20 + mov_rdx_i32(3) + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 48)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (32, 32), (32, 32), (32, 32), (32, 32), (0, 0)])
        # one byte short of the folded read bound rejects in the checker
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 32, 0], 47))
        self.assertReject(v, "frame_bound")
        self.assertEqual(v.at, (0, f.pcs[3].pc))

    def test_fold_imm_encoding_variants_agree(self):
        # REX.W C7 imm32, B8 imm64, 32-bit B8 and 32-bit C7 all give rdx == 3
        for mov in (mov_rdx_i32(3), mov_rdx_i64(3), mov_edx_i32(3),
                    hx("c7c203000000")):
            body = SUB20 + LEA_RAX_RSP_M16 + mov + LD_RCX + ADD20 + RET
            elf, cert, cb = self.analyze_ok(body, mov.hex())
            # -0x10 + 24 = +8 -> depth 32-8=24, bound 32
            self.assertEqual(cert.functions[0].frame_bound, 32, mov.hex())

    def test_fold_scale_factors_exact_bounds(self):
        # lea rax,[rsp-0x10]; rdx=3; disp = -16 + 3*scale
        sibs = {1: 0x10, 2: 0x50, 4: 0x90, 8: 0xD0}
        expect = {1: 53, 2: 50, 4: 44, 8: 32}
        for scale, sib in sibs.items():
            body = (SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3)
                    + hx("488b0c") + bytes([sib]) + ADD20 + RET)
            elf, cert, cb = self.analyze_ok(body, str(scale))
            self.assertEqual(cert.functions[0].frame_bound, expect[scale],
                             str(scale))

    def test_fold_negative_constant_bounds(self):
        # lea rax,[rsp+8]; rdx=-2; disp = 8 - 16 = -8 -> depth 40, bound 48
        body = SUB20 + LEA_RAX_RSP_P8 + mov_rdx_i32(-2) + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 48)
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 32, 0], 47))
        self.assertReject(v, "frame_bound")

    def test_fold_64bit_wraparound_constant(self):
        # rdx = 0xFFFFFFFFFFFFFFFF (-1 as 64-bit); *8 mod 2^64 = -8;
        # lea rax,[rsp+8] -> [rsp] exactly: depth 32, bound 40
        body = (SUB20 + LEA_RAX_RSP_P8 + mov_rdx_i64(0xFFFFFFFFFFFFFFFF)
                + LD_RCX + ADD20 + RET)
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        # same value via REX.W C7 sign-extended imm32 (-1) folds identically
        body2 = SUB20 + LEA_RAX_RSP_P8 + mov_rdx_i32(-1) + LD_RCX + ADD20 + RET
        elf2, cert2, cb2 = self.analyze_ok(body2)
        self.assertEqual(cert2.functions[0].frame_bound, 40)

    def test_fold_large_constant_read_allowed_store_rejected(self):
        # rdx = 2^32 with scale 1 and lea [rsp-0x10] lands far above entry:
        # reads above entry are allowed and do not grow frame_bound, stores reject
        prefix = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i64(1 << 32)
        ld = hx("488b0c10")   # mov rcx,[rax+rdx*1]
        st = hx("48890c10")   # mov [rax+rdx*1],rcx
        elf, cert, cb = self.analyze_ok(prefix + ld + ADD20 + RET)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        body_st = prefix + st + ADD20 + RET
        self.assertAnalyzerFail(body_st, "access_above_entry")
        elf2, _ = single_elf(body_st)
        v = check(elf2, manual_cert(elf2, body_st, [0, 32, 32, 32, 32, 0], 48))
        self.assertReject(v, "access_above_entry")

    def test_fold_store_within_frame_and_above_entry_rejected(self):
        # rdx=3, lea -0x20: disp -8 -> depth 40, 8-byte store inside frame
        body = SUB20 + LEA_RAX_RSP_M20 + mov_rdx_i32(3) + ST_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 48)
        # rdx=5, lea -0x10: disp 24 -> depth 8 (lowest admissible store slot)
        body5 = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(5) + ST_RCX + ADD20 + RET
        elf5, cert5, cb5 = self.analyze_ok(body5)
        self.assertEqual(cert5.functions[0].frame_bound, 32)
        # rdx=6, lea -0x10: disp 32 -> depth 0 overlaps the return-address slot
        body6 = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(6) + ST_RCX + ADD20 + RET
        self.assertAnalyzerFail(body6, "access_above_entry")
        elf6, _ = single_elf(body6)
        v = check(elf6, manual_cert(elf6, body6, [0, 32, 32, 32, 32, 0], 48))
        self.assertReject(v, "access_above_entry")

    def test_fold_rbp_base_read_accepts(self):
        body = (hx("55") + hx("4889e5") + SUB20 + LEA_RAX_RBP_M20
                + mov_rdx_i32(3) + LD_RCX + ADD20 + hx("5d") + RET)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 40)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (8, 8), (8, 8), (40, 40), (40, 40), (40, 40),
                          (40, 40), (8, 8), (0, 0)])

    def test_fold_rbp_base_pop_write_accepts(self):
        # push rbp; mov rbp,rsp; sub rsp,0x10; lea rax,[rbp-0x18]; rdx=3;
        # pop [rax+rdx*8]; add rsp,8; pop rbp; ret
        body = (hx("55") + hx("4889e5") + hx("4883ec10") + LEA_RAX_RBP_M18
                + mov_rdx_i32(3) + POP_IDX + hx("4883c408") + hx("5d") + RET)
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)


# =========================================================================== killed constants

class TestConstKilledRejected(Base):
    def test_write_kills_const_rejects(self):
        body = (SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3) + hx("4889ca")
                + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")
        elf, _ = single_elf(body)
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 32, 32, 0], 32))
        self.assertReject(v, "indexed_stack_access")

    def test_partial_and_alu_writes_kill_const(self):
        # round 6 propagation handles xor/sub-zero and add/sub/inc/dec
        # (test_index_constprop.py); other ALU writes and partial writes kill.
        for killer in (hx("89ca"),        # mov edx, ecx (32-bit, rcx unknown)
                       hx("66c7c20500"),  # mov dx, 5
                       hx("b205"),        # mov dl, 5
                       hx("0fafd1"),      # imul edx, ecx (rcx unknown)
                       hx("4801ca"),      # add rdx, rcx (rcx unknown)
                       hx("4829ca")):     # sub rdx, rcx (rcx unknown)
            body = (SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3) + killer
                    + LD_RCX + ADD20 + RET)
            self.assertAnalyzerFail(body, "indexed_stack_access", killer.hex())

    def test_branch_target_clears_const(self):
        # mov rdx,2; cmp rcx,0; je +0 -> the lea pc is an incoming target, so
        # the pre-branch rdx constant is gone when the lea establishes provenance
        body = (SUB20 + mov_rdx_i32(2) + hx("4883f900") + hx("7400")
                + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")
        elf, _ = single_elf(body)
        v = check(elf, manual_cert(elf, body,
                                   [0, 32, 32, 32, 32, 32, 32, 0], 40))
        self.assertReject(v, "indexed_stack_access")
        # control without the branch: -0x10 + 2*8 = 0 -> depth 32, bound 40
        ctl = (SUB20 + mov_rdx_i32(2) + hx("4883f900")
               + LEA_RAX_RSP_M16 + LD_RCX + ADD20 + RET)
        elf2, cert2, cb2 = self.analyze_ok(ctl)
        self.assertEqual(cert2.functions[0].frame_bound, 40)

    def test_jump_clears_const(self):
        body = (SUB20 + mov_rdx_i32(3) + hx("eb00") + LEA_RAX_RSP_M16
                + LD_RCX + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")

    def test_call_clears_const(self):
        # mov rdx,3 (before call); sub rsp,0x28; call leaf; lea rax,[rsp-0x10];
        # mov rcx,[rax+rdx*8] -> call cleared the rdx constant
        code = bytearray(mov_rdx_i32(3) + hx("4883ec28"))
        code += call_at(MAIN + len(code))
        code += LEA_RAX_RSP_M16 + LD_RCX + hx("4883c428") + RET
        self.assertAnalyzerFail(bytes(code), "indexed_stack_access", two=True)

    def test_ret_clears_const_in_unreachable_tail(self):
        # ret at depth 0 ends the straight-line segment; the dead tail's
        # lea + indexed access must not reuse the pre-ret rdx constant
        body = mov_rdx_i32(3) + RET + LEA_RAX_RSP_M16 + LD_RCX + RET
        self.assertAnalyzerFail(body, "indexed_stack_access")

    def test_leave_clears_const(self):
        body = (hx("55") + hx("4889e5") + mov_rdx_i32(3) + hx("c9")
                + LEA_RAX_RSP_M16 + LD_RCX + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")


# =========================================================================== movbe/crc32/push/pop

class TestFoldedForms(Base):
    def test_folded_movbe_and_crc32(self):
        base = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3)
        for op in (MOVBE_LD, CRC32_LD, MOVBE_ST):
            elf, cert, cb = self.analyze_ok(base + op + ADD20 + RET, op.hex())
            self.assertEqual(cert.functions[0].frame_bound, 32, op.hex())

    def test_folded_push_indexed_read(self):
        # sub 0x20; lea rax,[rsp-0x10]; rdx=3; push qword [rax+rdx*8]; pop rax
        body = (SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3) + PUSH_IDX + hx("58")
                + ADD20 + RET)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 48)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (32, 32), (32, 32), (32, 32), (40, 40),
                          (32, 32), (0, 0)])

    def test_folded_push_red_zone_with_call_rejected(self):
        # push rbp; sub rsp,0x20; call leaf; lea rax,[rsp+8]; rdx=-2;
        # push qword [rax+rdx*8] -> folded disp -8 is a red-zone read with a call
        code = bytearray(hx("55") + SUB20)
        code += call_at(MAIN + len(code))
        code += (LEA_RAX_RSP_P8 + mov_rdx_i32(-2) + PUSH_IDX
                 + hx("4883c428") + hx("5d") + RET)
        self.assertAnalyzerFail(bytes(code), "red_zone_call", two=True)

    def test_folded_pop_indexed_write(self):
        # push rbp; sub rsp,0x28; lea rax,[rsp-0x10]; rdx=3;
        # pop [rax+rdx*8]; add rsp,0x20; pop rbp; ret
        body = (hx("55") + hx("4883ec28") + LEA_RAX_RSP_M16 + mov_rdx_i32(3)
                + POP_IDX + ADD20 + hx("5d") + RET)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 56)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (8, 8), (48, 48), (48, 48), (48, 48),
                          (40, 40), (8, 8), (0, 0)])
        # pop read needs depth hi+8=56; 55 is one byte short
        v = check(elf, manual_cert(elf, body,
                                   [0, 8, 48, 48, 48, 40, 8, 0], 55))
        self.assertReject(v, "frame_bound")

    def test_folded_pop_post_pop_red_zone_boundary(self):
        # lea rax,[rsp-0x10]; rdx=2: la.disp = 0 relative to pre-pop rsp, but
        # pop evaluates the destination EA after rsp += 8 -> -8 post-pop,
        # i.e. a red-zone write when the function contains a call.
        body = (hx("55") + SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(2) + POP_IDX
                + hx("4883c418") + hx("5d") + RET)
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 48)
        code = bytearray(hx("55") + SUB20)
        code += call_at(MAIN + len(code))
        code += (LEA_RAX_RSP_M16 + mov_rdx_i32(2) + POP_IDX
                 + hx("4883c418") + hx("5d") + RET)
        self.assertAnalyzerFail(bytes(code), "red_zone_call", two=True)
        elf2, _ = two_elf(bytes(code))
        v = check(elf2, manual_two_cert(elf2, bytes(code),
                                        [0, 8, 40, 40, 40, 40, 32, 8, 0], 48))
        self.assertReject(v, "red_zone_call")

    def test_folded_pop_above_entry_rejected(self):
        # pre-pop depth 40; la.disp = -0x10 + 7*8 = 40 -> EA at depth 0
        body = (hx("55") + SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(7) + POP_IDX
                + ADD20 + hx("5d") + RET)
        self.assertAnalyzerFail(body, "access_above_entry")
        elf, _ = single_elf(body)
        v = check(elf, manual_cert(elf, body, [0, 8, 40, 40, 40, 40, 8, 0], 48))
        self.assertReject(v, "access_above_entry")

    def test_folded_provenance_index_and_both_provenance_rejected(self):
        # constant base + provenance index: the offset is still dynamic
        body1 = (SUB20 + hx("488d5424f0") + hx("48c7c005000000")
                 + hx("488b0c10") + ADD20 + RET)
        self.assertAnalyzerFail(body1, "indexed_stack_access",
                                "const base, provenance index")
        # both base and index carry provenance
        body2 = (SUB20 + LEA_RAX_RSP_M16 + hx("488d5424e0") + LD_RCX
                 + ADD20 + RET)
        self.assertAnalyzerFail(body2, "indexed_stack_access",
                                "both provenance")


# =========================================================================== end-to-end

class TestFoldEndToEnd(Base):
    def test_rattle_framed_constant_index_end_to_end(self):
        # push rbp; mov rbp,rsp; sub rsp,0x20; mov rdx,3; lea rax,[rbp-0x20];
        # mov rcx,[rax+rdx*8]; mov [rsp+0x10],rcx; leave; ret
        body = (hx("55") + hx("4889e5") + SUB20 + mov_rdx_i32(3)
                + LEA_RAX_RBP_M20 + LD_RCX + hx("48894c2410") + hx("c9") + RET)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 40)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (8, 8), (8, 8), (40, 40), (40, 40), (40, 40),
                          (40, 40), (40, 40), (0, 0)])
        # deterministic analysis and accepted under the explicit probe policy
        cert2, cb2 = analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cb2, cb)
        self.assertAccept(check(elf, cb, "explicit"))

    def test_two_function_call_constant_index_end_to_end(self):
        # push rbp; mov rbp,rsp; sub rsp,0x20; call leaf; mov rdx,2;
        # lea rax,[rbp-0x20]; mov rcx,[rax+rdx*8]; leave; ret
        code = bytearray(hx("55") + hx("4889e5") + SUB20)
        code += call_at(MAIN + len(code))
        code += mov_rdx_i32(2) + LEA_RAX_RBP_M20 + LD_RCX + hx("c9") + RET
        elf, cert, cb = self.analyze_ok(bytes(code), two=True)
        self.assertEqual([f.frame_bound for f in cert.functions], [48, 8])
        self.assertEqual(check(elf, cb).meta["w_max"], 48)

    def test_fold_manual_cert_claims_containment(self):
        # the analyzer's certificate re-checks; tampering a claim to (0,0)
        # breaks edge containment into the folded access pc
        body = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(3) + LD_RCX + ADD20 + RET
        elf, cert, cb = self.analyze_ok(body)
        parsed = parse_cert(cb)
        f = parsed.functions[0]
        bad = replace(parsed, functions=[replace(f, pcs=[
            replace(p, lo=0, hi=0) if i == 3 else p
            for i, p in enumerate(f.pcs)])])
        v = check(elf, serialize_cert(bad))
        self.assertReject(v, "interval_inconsistent")

    def test_folded_indexed_slot_reload_does_not_match_spilled_restore(self):
        # sub rsp,0x20; lea rax,[rsp]; mov [rsp+8],rax; lea rbx,[rsp+8];
        # mov rdx,0; mov rcx,[rbx+rdx*1]; mov rsp,rcx; ret
        # The folded slot reload is a Neutral LeaAccess, not a StackOp slot
        # load, so the frame-restore matcher does not match it.
        body = (SUB20 + hx("488d0424") + hx("4889442408") + hx("488d5c2408")
                + hx("48c7c200000000") + hx("488b0c13") + hx("4889cc") + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic")


# =========================================================================== round 5: 32-bit imm, negative C7, no-base SIB

class TestRound5ImmIndexAndNoBaseSib(Base):
    def test_fold_32bit_b8_and_c7_imm_index(self):
        # mov edx,2 (B8+rd r32 zero-extended) and mov edx,2 (C7 /0 r32
        # zero-extended) both fold with lea [rsp-0x10] + 2*8 = 0:
        # depth 32, 8-byte read bound 40.
        for mov in (mov_edx_i32(2), hx("c7c202000000")):
            body = SUB20 + LEA_RAX_RSP_M16 + mov + LD_RCX + ADD20 + RET
            ins = decoded(body)
            mov_ins = [i for i in ins if i.dest_reg == "rdx" and i.const_imm is not None]
            self.assertEqual(len(mov_ins), 1, mov.hex())
            self.assertEqual((mov_ins[0].const_imm, mov_ins[0].src_reg,
                              mov_ins[0].arith_op), (2, None, None), mov.hex())
            elf, cert, cb = self.analyze_ok(body, mov.hex())
            f = cert.functions[0]
            self.assertEqual(f.frame_bound, 40, mov.hex())
            self.assertEqual(f.pcs[3].lo, 32, mov.hex())
            self.assertEqual(f.pcs[3].hi, 32, mov.hex())

    def test_fold_32bit_imm_zero_extends_high_bit(self):
        # A 32-bit imm move zero-extends even with bit 31/32 set.  With scale 1
        # and lea [rsp-0x10], 0xFFFFFFFF / 0x80000000 land far above entry:
        # stores must reject access_above_entry (an erroneous sign-extension
        # would fold to a small negative in-frame offset and accept).
        for mov in (mov_edx_i32(0xFFFFFFFF), hx("c7c2ffffffff"),
                    mov_edx_i32(0x80000000), hx("c7c200000080")):
            body = SUB20 + LEA_RAX_RSP_M16 + mov + hx("48890c10") + ADD20 + RET
            self.assertAnalyzerFail(body, "access_above_entry", mov.hex())
            ins = decoded(body)
            m = [i for i in ins if i.dest_reg == "rdx"][0]
            self.assertEqual(m.const_imm,
                             int.from_bytes(mov[1:], "little") if mov[0] == 0xBA
                             else int.from_bytes(mov[2:], "little"),
                             mov.hex())

    def test_fold_c7_64bit_sign_extended_negative_index(self):
        # REX.W C7 /0 rdx, -1 sign-extends to 0xFFFFFFFFFFFFFFFF; scale 8
        # gives -8; lea [rsp-0x10] -> disp -24 -> depth 56, bound 64.
        body = SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i32(-1) + LD_RCX + ADD20 + RET
        ins = decoded(body)
        mov = [i for i in ins if i.dest_reg == "rdx"][0]
        self.assertEqual(mov.const_imm, 0xFFFFFFFFFFFFFFFF)
        elf, cert, cb = self.analyze_ok(body)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 64)
        # one byte short of the folded read bound rejects in the checker
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 32, 0], 63))
        self.assertReject(v, "frame_bound")
        self.assertEqual(v.at, (0, f.pcs[3].pc))
        # same -1 via B8 imm64 folds identically
        body64 = (SUB20 + LEA_RAX_RSP_M16 + mov_rdx_i64(0xFFFFFFFFFFFFFFFF)
                  + LD_RCX + ADD20 + RET)
        elf2, cert2, cb2 = self.analyze_ok(body64)
        self.assertEqual(cert2.functions[0].frame_bound, 64)

    def test_partial_width_writes_kill_new_const(self):
        for killer in (hx("66c7c20500"),   # mov dx,5
                       hx("b205"),         # mov dl,5
                       hx("89ca"),         # mov edx,ecx (32-bit copy)
                       hx("89d1") + hx("4829ca")):  # churn rcx/rdx, then sub rdx,rcx
            body = (SUB20 + LEA_RAX_RSP_M16 + mov_edx_i32(3) + killer
                    + LD_RCX + ADD20 + RET)
            self.assertAnalyzerFail(body, "indexed_stack_access", killer.hex())

    def test_no_base_sib_constant_index_stays_non_stack(self):
        # mov rdx,2; mov rcx,[rdx*8+0x2000]: SIB with no base register and a
        # tracked constant index is an ordinary non-stack access (no lea base,
        # no stack-relative claim, no indexed rejection, does not grow phi).
        ld = hx("488b0cd500200000")
        body = mov_edx_i32(2) + ld + RET
        ins = decoded(body)
        acc = [i for i in ins if i.cls == "Neutral" and i.width == 8][0]
        self.assertEqual((acc.base_reg, acc.sib_base_reg, acc.index_reg,
                          acc.scale, acc.disp, acc.is_read, acc.is_write),
                         (None, None, "rdx", 8, 0x2000, True, False))
        extra = {}
        self.assertEqual(_resolve_lea_accesses(ins, set(), extra), {})
        self.assertNotIn("indexed", extra)
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 8)
        # same for a store with no active stack provenance
        st = hx("488904d500200000")
        body_st = mov_edx_i32(2) + st + RET
        elf2, cert2, cb2 = self.analyze_ok(body_st)
        self.assertEqual(cert2.functions[0].frame_bound, 8)

    def test_no_base_sib_provenance_index_still_rejected(self):
        # lea rdx,[rsp-0x10]; mov rcx,[rdx*8+0x2000]: no SIB base but the
        # index itself carries provenance -> conservative indexed rejection.
        body = (SUB20 + hx("488d5424f0") + hx("488b0cd500200000")
                + ADD20 + RET)
        self.assertAnalyzerFail(body, "indexed_stack_access")
        elf, _ = single_elf(body)
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 0], 40))
        self.assertReject(v, "indexed_stack_access")

    def test_no_base_sib_constant_index_escape_still_tracked(self):
        # Storing a stack pointer through a constant-index no-base SIB is a
        # non-stack store; it must still arm escape tracking, so a following
        # non-stack read rejects stack_ptr_escape.
        st = hx("488904d500200000")   # mov [rdx*8+0x2000],rax
        ld = hx("488b0cd500200000")   # mov rcx,[rdx*8+0x2000]
        body = (SUB20 + LEA_RAX_RSP_M16 + mov_edx_i32(2) + st + ld
                + ADD20 + RET)
        self.assertAnalyzerFail(body, "stack_ptr_escape")
        elf, _ = single_elf(body)
        v = check(elf, manual_cert(elf, body, [0, 32, 32, 32, 32, 32, 0], 40))
        self.assertReject(v, "stack_ptr_escape")
