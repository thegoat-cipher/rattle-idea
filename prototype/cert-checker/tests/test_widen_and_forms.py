"""Bounded analyzer widening, remaining decoder/analyzer forms, and
synthetic Rattle-shaped end-to-end fixtures.

Covers:
  * threshold/bounded widening (WIDEN_AFTER / _WIDEN_THRESHOLDS): loops whose
    body keeps rsp depth bounded are accepted (push/pop, sub/add, nested,
    rattle-framed); loops that change depth each iteration still reject;
  * indexed memory operand metadata (index_reg/scale/sib_base_reg) and the
    conservative indexed_stack_access rejection when a stack-derived
    (LeaStackAddr provenance) GPR is used as SIB base or index, including
    no-base [index*scale+disp] forms and indexed push/pop;
  * stack_ptr_escape: non-stack Neutral reads after a stack-derived pointer
    was stored to non-stack (RIP-relative/absolute) memory;
  * neutral codegen: shld/shrd, movbe, crc32 metadata and sound stack-pointer
    / provenance behaviour in analyzer and checker;
  * enter (C8) and ret imm16 (C2) remain rejected (frozen subset contract);
  * synthetic Rattle-shaped end-to-end fixtures accepted by analyzer+checker:
    push rbp / mov rbp,rsp / sub rsp / lea accesses + leave epilogue, spilled
    slot restore with push/pop r/m, jump table with leave epilogue, matched
    mov rsp,reg restore, and a stable loop inside a leave frame.
"""

from __future__ import annotations

import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, PTR_SLOT, hx, make_cert_bytes
from certcheck.analyzer import (
    AnalyzerFailure, FuncSpec, WIDEN_AFTER, _WIDEN_THRESHOLDS, _widen_down,
    _widen_state, _widen_up, analyze,
)
from certcheck.checker import MAX_PHI, check
from certcheck.decode import DecodeError, decode_one, decode_region

SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")
STORE_RAX = hx("488938")        # mov [rax],rdi
LEA_RAX_RSP20 = hx("488d442420")
LEA_RAX_RSP_M16 = hx("488d4424f0")  # lea rax,[rsp-0x10]


def single_elf(body: bytes, span: int = 0x400):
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


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerReject(self, body, cls, msg="", elf_specs=None):
        if elf_specs is None:
            elf, specs = single_elf(body)
        else:
            elf, specs = elf_specs
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def analyze_ok(self, body, msg=""):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v, msg)
        return elf, cert, cb

    def manual_reject(self, body, claims, code, msg="", phi=None):
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, claims, phi=phi)
        self.assertReject(check(elf, cb), code, msg or body.hex())

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


# =========================================================================== B1 widening

class TestBoundedWidening(Base):
    def test_widen_helpers_threshold_ladder(self):
        self.assertEqual(WIDEN_AFTER, 64)
        self.assertEqual(_WIDEN_THRESHOLDS[0], 64)
        self.assertEqual(_WIDEN_THRESHOLDS[-1], MAX_PHI)
        self.assertTrue(all(a < b for a, b in zip(_WIDEN_THRESHOLDS,
                                                  _WIDEN_THRESHOLDS[1:])))
        self.assertEqual(_widen_up(0), 64)
        self.assertEqual(_widen_up(64), 64)
        self.assertEqual(_widen_up(65), 256)
        self.assertEqual(_widen_up(256), 256)
        self.assertEqual(_widen_up(MAX_PHI), MAX_PHI)
        self.assertEqual(_widen_down(0), 0)
        self.assertEqual(_widen_down(63), 0)
        self.assertEqual(_widen_down(100), 64)
        self.assertEqual(_widen_down(MAX_PHI), MAX_PHI)
        self.assertEqual(_widen_down(MAX_PHI - 1), 1 << 32)
        cur = (8, 8, (8, 8))
        self.assertEqual(_widen_state(cur, cur), cur)
        self.assertEqual(_widen_state(cur, (8, 520, (0, 600))),
                         (8, 1024, (0, 1024)))

    def test_stable_push_pop_loop_accepts(self):
        # xor ecx,ecx; L: push rax; inc rcx; pop rdx; cmp rcx,10; jl L; ret
        body = hx("31c9" "50" "48ffc1" "5a" "4883f90a" "7cf5" "c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (8, 8), (8, 8), (0, 0), (0, 0), (0, 0)])

    def test_stable_sub_add_loop_accepts(self):
        # sub rsp,0x10; mov [rsp+8],rdi; add rsp,0x10; inc rcx; cmp rcx,10; jl; ret
        body = hx("4883ec10" "48897c2408" "4883c410" "48ffc1" "4883f90a"
                  "7cea" "c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (16, 16), (16, 16), (0, 0), (0, 0), (0, 0), (0, 0)])

    def test_nested_balanced_loops_accept(self):
        code = bytearray()
        code += b"\x31\xc9"                              # xor ecx,ecx
        l1 = len(code)
        code += b"\x31\xd2"                              # xor edx,edx
        l2 = len(code)
        code += b"\x50"                                  # push rax
        code += b"\xff\xc2"                              # inc edx
        code += b"\x5e"                                  # pop rsi
        code += b"\x83\xfa\x03"                          # cmp edx,3
        jl2 = len(code)
        code += b"\x7c" + bytes([(l2 - (jl2 + 2)) & 0xff])
        code += b"\xff\xc1"                              # inc ecx
        code += b"\x83\xf9\x04"                          # cmp ecx,4
        jl1 = len(code)
        code += b"\x7c" + bytes([(l1 - (jl1 + 2)) & 0xff])
        code += b"\xc3"
        elf, specs = single_elf(bytes(code))
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 16)

    def test_loop_growing_sub_depth_rejected(self):
        # L: sub rsp,8; inc rcx; cmp rcx,10; jl L; ret  (net depth grows per lap)
        body = hx("4883ec08" "48ffc1" "4883f90a" "7cf3" "c3")
        err = self.assertAnalyzerReject(body, "interval")
        self.assertIn("MAX_PHI", err.detail)

    def test_loop_growing_push_depth_rejected(self):
        # L: push rax; inc rcx; cmp rcx,10; jl L; ret
        body = hx("50" "48ffc1" "4883f90a" "7cf6" "c3")
        self.assertAnalyzerReject(body, "rsp_not_exact")

    def test_stable_loop_inside_rattle_leave_frame_accepts(self):
        body = hx("55" "4889e5" "4883ec20"
                  "31c9" "50" "48ffc1" "5a" "4883f908" "7cf5"
                  "c9" "c3")
        # offsets: push(0) mov(1) sub(4) xor(8,2) L=10: push(10) inc(11,3)
        # pop(14) cmp(15,4) jl(19,2)->10 rel -11 = 0xf5; leave(21) ret(22)
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 56)
        pcs = cert.functions[0].pcs
        self.assertEqual((pcs[4].lo, pcs[4].hi), (40, 40))   # loop head XOR
        self.assertEqual((pcs[5].lo, pcs[5].hi), (48, 48))   # push inside loop


# =========================================================================== indexed

class TestIndexedStackDerivedAccess(Base):
    def test_indexed_memory_decode_metadata(self):
        ld = self.dec("488b0448")       # mov rax,[rax+rcx*2]
        self.assertEqual((ld.cls, ld.base_reg, ld.mem_kind, ld.index_reg, ld.scale,
                          ld.sib_base_reg, ld.disp, ld.width, ld.is_read, ld.is_write),
                         ("Neutral", None, None, "rcx", 2, "rax", 0, 8, True, False))
        st = self.dec("488914c8")       # mov [rax+rcx*8],rdx
        self.assertEqual((st.index_reg, st.scale, st.sib_base_reg, st.store_reg,
                          st.is_write, st.is_read, st.width),
                         ("rcx", 8, "rax", "rdx", True, False, 8))
        nb = self.dec("488b048d00204000")   # mov rax,[rcx*4+0x402000]
        self.assertEqual((nb.base_reg, nb.mem_kind, nb.index_reg, nb.scale,
                          nb.sib_base_reg, nb.disp, nb.width, nb.is_read),
                         (None, None, "rcx", 4, None, 0x402000, 8, True))
        # plain non-indexed forms carry no index metadata
        plain = self.dec("488b442410")
        self.assertEqual((plain.base, plain.index_reg, plain.sib_base_reg), ("rsp", None, None))
        # stack base + index register stays unsupported_operand
        with self.assertRaises(DecodeError) as cm:
            decode_one(hx("488944c400"), 0, 0x1000)   # mov [rsp+rax*8],rax
        self.assertEqual(cm.exception.code, "unsupported_operand")

    def test_indexed_stack_derived_base_rejected(self):
        body = SUB20 + LEA_RAX_RSP_M16 + hx("488b0c48") + ADD20 + hx("c3")
        self.assertAnalyzerReject(body, "indexed_stack_access")
        self.manual_reject(body, [(0, 0), (32, 32), (32, 32), (32, 32), (0, 0)],
                           "indexed_stack_access", phi=32)

    def test_indexed_stack_derived_index_rejected(self):
        # lea rdx,[rsp-0x10]; mov rax,[rax+rdx*1]  (rdx in the SIB index slot)
        body = SUB20 + hx("488d5424f0") + hx("488b0410") + ADD20 + hx("c3")
        self.assertAnalyzerReject(body, "indexed_stack_access")
        self.manual_reject(body, [(0, 0), (32, 32), (32, 32), (32, 32), (0, 0)],
                           "indexed_stack_access", phi=32)

    def test_indexed_absolute_sib_stack_derived_index_rejected(self):
        # lea rax,[rsp-0x10]; mov rcx,[rax*4+0x402000]  (no base, index*scale+disp)
        body = SUB20 + LEA_RAX_RSP_M16 + hx("488b0c8500204000") + ADD20 + hx("c3")
        self.assertAnalyzerReject(body, "indexed_stack_access")
        ins = decoded(body)
        self.assertEqual((ins[2].index_reg, ins[2].scale, ins[2].sib_base_reg,
                          ins[2].mem_kind, ins[2].base_reg),
                         ("rax", 4, None, None, None))

    def test_indexed_push_pop_through_provenance_rejected(self):
        push_body = SUB20 + LEA_RAX_RSP_M16 + hx("ff34c8") + ADD20 + hx("c3")
        pop_body = SUB20 + LEA_RAX_RSP_M16 + hx("8f04c8") + ADD20 + hx("c3")
        for body in (push_body, pop_body):
            self.assertAnalyzerReject(body, "indexed_stack_access", body.hex())

    def test_indexed_movbe_crc32_through_provenance_rejected(self):
        for op in (hx("480f38f004c8"),        # movbe rax,[rax+rcx*8]
                   hx("f2480f38f104c8")):     # crc32 rax,[rax+rcx*8]
            body = SUB20 + LEA_RAX_RSP_M16 + op + ADD20 + hx("c3")
            self.assertAnalyzerReject(body, "indexed_stack_access", op.hex())

    def test_indexed_after_provenance_cleared_accepts(self):
        # lea rax,[rsp-0x10]; mov rax,rcx (overwrite); mov rdx,[rax+rcx*8]
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("4889c8") + hx("488b14c8")
                + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_indexed_non_stack_operand_accepts(self):
        elf, cert, cb = self.analyze_ok(hx("488b0448") + hx("c3"))
        self.assertEqual(cert.functions[0].frame_bound, 8)


# =========================================================================== escape

class TestStackPtrEscape(Base):
    def test_rip_store_then_load_after_escape_rejected(self):
        # sub rsp,0x20; lea rax,[rsp-0x10]; mov [rip+0],rax; mov rax,[rip+0];
        # mov [rax],rdi; add rsp,0x20; ret
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("48890500000000")
                + hx("488b0500000000") + STORE_RAX + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")
        self.manual_reject(body, [(0, 0), (32, 32), (32, 32), (32, 32),
                                   (32, 32), (32, 32), (0, 0)],
                           "stack_ptr_escape", phi=32)

    def test_abs_store_then_load_after_escape_rejected(self):
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("4889042500204000")
                + hx("488b042500204000") + STORE_RAX + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")
        self.manual_reject(body, [(0, 0), (32, 32), (32, 32), (32, 32),
                                   (32, 32), (32, 32), (0, 0)],
                           "stack_ptr_escape", phi=32)

    def test_stack_slot_store_is_not_escape(self):
        # stack-slot store then non-stack read stays accepted
        body = (SUB20 + hx("488d442410") + hx("4889442408")
                + hx("488b0500000000") + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_read_before_escape_store_accepts(self):
        # non-stack read before the escape store is fine; no later read
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("488b0d00000000")
                + hx("48890508000000") + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)

    def test_push_memory_read_after_escape_rejected(self):
        # escape store, then push qword [rip+0] reloads the escaped pointer
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("48890500000000")
                + hx("ff3500000000") + hx("59") + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")

    def test_pop_memory_write_is_escape(self):
        # push rax (provenance value); pop qword [rip+0]; mov rcx,[rip+0]
        body = (SUB20 + LEA_RAX_RSP_M16 + hx("50") + hx("8f0500000000")
                + hx("488b0d00000000") + hx("488939") + ADD20 + hx("c3"))
        self.assertAnalyzerReject(body, "stack_ptr_escape")


# =========================================================================== shld/shrd

class TestShldShrd(Base):
    def test_shld_shrd_decode_metadata(self):
        cases = [
            ("480fa4c804", "rax"),    # shld rax, rcx, 4
            ("480fa5c8", "rax"),      # shld rax, rcx, cl
            ("480facc804", "rax"),    # shrd rax, rcx, 4
            ("480fadc8", "rax"),      # shrd rax, rcx, cl
            ("0fa4c804", "rax"),      # shld eax, ecx, 4
            ("660fa4c804", "rax"),    # shld ax, cx, 4
            ("480facc204", "rdx"),    # shrd rdx, rax, 4
        ]
        for h, dest in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.extra_writes), ("Neutral", dest, ()), h)

    def test_shld_shrd_stack_pointer_classes(self):
        rsp = self.dec("480fa4c401")      # shld rsp, rax, 1
        self.assertEqual((rsp.cls, rsp.form), ("NonConstRsp", "alu_rsp_reg"))
        rbp = self.dec("480fa4c501")      # shld rbp, rax, 1
        self.assertEqual((rbp.cls, rbp.store_reg), ("OtherRbpWrite", None))
        mem_rsp = self.dec("480fa444240801")   # shld qword [rsp+8], rax, 1
        self.assertEqual((mem_rsp.cls, mem_rsp.base, mem_rsp.disp, mem_rsp.width,
                          mem_rsp.is_read, mem_rsp.is_write),
                         ("StackOp", "rsp", 8, 8, True, True))
        mem_rbp = self.dec("480fad4df8")       # shrd qword [rbp-8], rcx, cl
        self.assertEqual((mem_rbp.cls, mem_rbp.base, mem_rbp.disp, mem_rbp.width),
                         ("StackOp", "rbp", -8, 8))
        other = self.dec("480fa4480801")       # shld qword [rax+8], rcx, 1
        self.assertEqual((other.cls, other.base_reg, other.disp, other.width,
                          other.is_read, other.is_write),
                         ("Neutral", "rax", 8, 8, True, True))

    def test_shld_shrd_partial_rsp_and_rejections(self):
        ins = self.dec("660fa4c401")      # shld sp, ax, 1
        self.assertEqual((ins.cls, ins.form), ("NonConstRsp", "partial_rsp"))
        with self.assertRaises(DecodeError) as cm:
            decode_one(hx("480fa4e001"), 0, 0x1000)   # shld rax, rsp, 1
        self.assertEqual(cm.exception.code, "unsupported_operand")
        for h in ("f00fa4c804", "f20fa4c804", "f30fa4c804"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_instr", h)

    def test_shld_rsp_dest_rejected_dynamic(self):
        body = hx("480fa4c401") + hx("c3")     # shld rsp, rax, 1; ret
        self.assertAnalyzerReject(body, "unsupported_dynamic")
        self.manual_reject(body, [(0, 0), (0, 0)], "unsupported_rsp", phi=8)

    def test_shld_rbp_dest_clears_rbp(self):
        body = hx("4889e5") + hx("480fa4c501") + hx("488b5d00") + hx("c3")
        # mov rbp,rsp; shld rbp, rax, 1; mov rbx,[rbp]; ret
        self.assertAnalyzerReject(body, "fp_unknown")
        self.manual_reject(body, [(0, 0), (0, 0), (0, 0), (0, 0)],
                           "fp_unknown", phi=8)

    def test_shld_memory_bounds(self):
        # sub rsp,0x10; shld qword [rsp+8], rax, 1; add rsp,0x10; ret
        ok = hx("4883ec10" "480fa444240801" "4883c410" "c3")
        elf, cert, cb = self.analyze_ok(ok)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        # shld qword [rsp+8], rax, 1 at depth 0: read+write above-entry rejected
        bad = hx("480fa444240801") + hx("c3")
        self.assertAnalyzerReject(bad, "access_above_entry")
        self.manual_reject(bad, [(0, 0), (0, 0)], "access_above_entry", phi=8)

    def test_shld_invalidates_lea_provenance(self):
        baseline = SUB20 + LEA_RAX_RSP20 + STORE_RAX + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        body = (SUB20 + LEA_RAX_RSP20 + hx("480fa4c801") + STORE_RAX
                + ADD20 + hx("c3"))
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)


# =========================================================================== movbe/crc32

class TestMovbeCrc32(Base):
    def test_movbe_decode_metadata(self):
        ld = self.dec("480f38f0442410")     # movbe rax,[rsp+0x10]
        self.assertEqual((ld.cls, ld.base, ld.disp, ld.width, ld.is_read, ld.dest_reg),
                         ("StackOp", "rsp", 16, 8, True, "rax"))
        st = self.dec("480f38f1442410")     # movbe [rsp+0x10],rax
        self.assertEqual((st.cls, st.base, st.disp, st.width, st.is_write, st.store_reg),
                         ("StackOp", "rsp", 16, 8, True, "rax"))
        w16 = self.dec("660f38f0442410")    # movbe ax,[rsp+0x10]
        self.assertEqual((w16.width, w16.dest_reg), (2, "rax"))
        w4 = self.dec("0f38f0442410")       # movbe eax,[rsp+0x10]
        self.assertEqual((w4.width, w4.dest_reg), (4, "rax"))
        reg = self.dec("480f38f0c1")        # movbe rax,rcx
        self.assertEqual((reg.cls, reg.dest_reg), ("Neutral", "rax"))
        rbp = self.dec("480f38f0e8")        # movbe rbp,rax
        self.assertEqual(rbp.cls, "OtherRbpWrite")
        rsp = self.dec("480f38f0e0")        # movbe rsp,rax
        self.assertEqual((rsp.cls, rsp.form), ("NonConstRsp", "alu_rsp_reg"))
        rbp_mem = self.dec("480f38f15df8")   # movbe [rbp-8],rbx
        self.assertEqual((rbp_mem.cls, rbp_mem.base, rbp_mem.disp, rbp_mem.store_reg),
                         ("StackOp", "rbp", -8, "rbx"))
        other = self.dec("480f38f15008")    # movbe [rax+8],rdx
        self.assertEqual((other.cls, other.base_reg, other.disp, other.width,
                          other.is_write, other.store_reg),
                         ("Neutral", "rax", 8, 8, True, "rdx"))
        rip = self.dec("480f38f00500000000")
        self.assertEqual((rip.cls, rip.mem_kind, rip.width, rip.is_read, rip.dest_reg),
                         ("Neutral", "mem_rip", 8, True, "rax"))
        absm = self.dec("480f38f1042500204000")
        self.assertEqual((absm.cls, absm.mem_kind, absm.disp, absm.is_write, absm.store_reg),
                         ("Neutral", "abs", 0x402000, True, "rax"))

    def test_movbe_stack_bounds(self):
        # load at depth 0 (above entry) is a read: allowed, bound 16
        ok = hx("4883ec10" "480f38f0442410" "4883c410" "c3")
        elf, cert, cb = self.analyze_ok(ok)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        # movbe [rsp+8],rbp at entry is a legal 8-byte callee-saved frame save
        save = hx("480f38f16c2408") + hx("c3")
        elf2, cert2, cb2 = self.analyze_ok(save)
        self.assertEqual(cert2.functions[0].frame_bound, 8)
        # movbe [rsp+8],rax is a non-save store above entry -> reject
        bad = hx("480f38f1442408") + hx("c3")
        self.assertAnalyzerReject(bad, "access_above_entry")
        self.manual_reject(bad, [(0, 0), (0, 0)], "access_above_entry", phi=8)

    def test_movbe_dest_rsp_rbp_classes(self):
        self.assertAnalyzerReject(hx("480f38f0e0") + hx("c3"), "unsupported_dynamic")
        self.manual_reject(hx("480f38f0e0") + hx("c3"), [(0, 0), (0, 0)],
                           "unsupported_rsp", phi=8)
        body = hx("480f38f0e8") + hx("488b5d00") + hx("c3")   # movbe rbp,rax; mov rbx,[rbp]
        self.assertAnalyzerReject(body, "fp_unknown")

    def test_movbe_invalidates_provenance(self):
        baseline = SUB20 + LEA_RAX_RSP20 + STORE_RAX + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        for op in (hx("480f38f0c1"),              # movbe rax,rcx
                   hx("480f38f0442410")):         # movbe rax,[rsp+0x10]
            body = SUB20 + LEA_RAX_RSP20 + op + STORE_RAX + ADD20 + hx("c3")
            self.analyze_ok(body, op.hex())

    def test_movbe_decode_rejections(self):
        for h, code in (("f30f38f0c1", "unsupported_instr"),
                        ("f00f38f0c1", "unsupported_instr"),
                        ("480f38f2c1", "unsupported_instr"),
                        ("480f38c0c1", "unsupported_instr"),
                        ("480f38f0c4", "unsupported_operand")):   # movbe rax,rsp
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, code, h)

    def test_crc32_decode_metadata(self):
        cases = [
            ("f20f38f0c1", "rax", None, 0),            # crc32 eax, cl (reg form)
            ("f2480f38f0c1", "rax", None, 0),          # crc32 rax, r/m8 (REX.W)
            ("f20f38f1c1", "rax", None, 0),            # crc32 eax, ecx
            ("66f20f38f1c1", "rax", None, 0),          # crc32 eax, cx (16-bit src)
            ("f2480f38f1c1", "rax", None, 0),          # crc32 rax, rcx
        ]
        for h, dest, base, width in cases:
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg, ins.width), ("Neutral", dest, width), h)
        b8 = self.dec("f20f38f0442410")        # crc32 eax, byte [rsp+0x10]
        self.assertEqual((b8.cls, b8.base, b8.disp, b8.width, b8.is_read, b8.dest_reg),
                         ("StackOp", "rsp", 16, 1, True, "rax"))
        w16 = self.dec("66f20f38f1442410")     # crc32 eax, word [rsp+0x10]
        self.assertEqual(w16.width, 2)
        w64 = self.dec("f2480f38f1442410")     # crc32 rax, qword [rsp+0x10]
        self.assertEqual((w64.width, w64.dest_reg), (8, "rax"))
        rsp = self.dec("f2480f38f1e0")         # crc32 rsp, rax
        self.assertEqual((rsp.cls, rsp.form), ("NonConstRsp", "alu_rsp_reg"))
        rbpw = self.dec("f2480f38f16c2408")    # crc32 rbp, [rsp+8]
        self.assertEqual((rbpw.cls, rbpw.base, rbpw.disp, rbpw.writes_rbp),
                         ("StackOp", "rsp", 8, True))
        rbp2 = self.dec("f2480f38f1e8")        # crc32 rbp, rax
        self.assertEqual(rbp2.cls, "OtherRbpWrite")
        rip = self.dec("f20f38f00500000000")
        self.assertEqual((rip.cls, rip.mem_kind, rip.width, rip.is_read, rip.dest_reg),
                         ("Neutral", "mem_rip", 1, True, "rax"))

    def test_crc32_stack_read_bounds_accepts(self):
        body = hx("4883ec10" "f2480f38f1442410" "4883c410" "c3")
        elf, cert, cb = self.analyze_ok(body)
        self.assertEqual(cert.functions[0].frame_bound, 16)

    def test_crc32_dest_rsp_rejected_dynamic(self):
        body = hx("f2480f38f1e0") + hx("c3")
        self.assertAnalyzerReject(body, "unsupported_dynamic")
        self.manual_reject(body, [(0, 0), (0, 0)], "unsupported_rsp", phi=8)

    def test_crc32_dest_rbp_writes_rbp(self):
        body = hx("f2480f38f1e8") + hx("488b5d00") + hx("c3")   # crc32 rbp,rax; mov rbx,[rbp]
        self.assertAnalyzerReject(body, "fp_unknown")
        body2 = (hx("55") + hx("4889e5") + hx("f2480f38f16c2408")
                 + hx("488b5d00") + hx("5d") + hx("c3"))
        # crc32 rbp,[rsp+8] writes rbp -> Top; subsequent [rbp] rejects fp_unknown
        self.assertAnalyzerReject(body2, "fp_unknown")

    def test_crc32_invalidates_provenance(self):
        baseline = SUB20 + LEA_RAX_RSP20 + STORE_RAX + ADD20 + hx("c3")
        self.assertAnalyzerReject(baseline, "access_above_entry")
        for op in (hx("f2480f38f1c1"),          # crc32 rax,rcx
                   hx("f2480f38f1442410")):     # crc32 rax,[rsp+0x10]
            body = SUB20 + LEA_RAX_RSP20 + op + STORE_RAX + ADD20 + hx("c3")
            self.analyze_ok(body, op.hex())

    def test_crc32_decode_rejections(self):
        for h, code in (("f30f38f0c1", "unsupported_instr"),
                        ("f0f20f38f0c1", "unsupported_instr"),
                        ("66f20f38f0c1", "unsupported_instr"),   # 66 + F0 (8-bit) rejected
                        ("f2480f38f2c1", "unsupported_instr"),
                        ("f2480f38f1c4", "unsupported_operand")):  # crc32 rax, rsp
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, code, h)
        with self.assertRaises(DecodeError) as cm:
            decode_one(hx("f20f38f1"), 0, 0x1000)
        self.assertEqual(cm.exception.code, "decode_overrun")


# =========================================================================== frozen forms

class TestEnterRetImm16Frozen(Base):
    def test_enter_and_ret_imm16_decoder_rejected(self):
        # enter imm16,imm8 would be push rbp; mov rbp,rsp; sub rsp,imm16 plus
        # nesting copies of up to (imm8) frame pointers; ret imm16 pops the
        # return address and then adds imm16 to rsp (callee stack cleanup).
        # Both stay unsupported_instr (frozen subset contract, see README).
        for h, code in (("c8000000", "unsupported_instr"),   # enter 0,0
                        ("c81000", "unsupported_instr"),     # enter 0x10,0
                        ("c8100001", "unsupported_instr"),   # enter 0x10,1
                        ("c20800", "unsupported_instr"),     # ret 8
                        ("c20000", "unsupported_instr"),     # ret 0
                        ("ca0000", "unsupported_instr")):    # far ret (truncated ok)
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, code, h)

    def test_enter_and_ret_imm16_checker_analyzer_rejected(self):
        for body in (hx("c8000000"), hx("c20800")):
            elf, specs = single_elf(body)
            with self.assertRaises(AnalyzerFailure, msg=body.hex()) as cm:
                analyze(elf, specs, 0)
            self.assertEqual(cm.exception.cls, "unsupported_instr", body.hex())
            cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                            frame_bound=8,
                                            pcs=[dict(pc=MAIN, lo=0, hi=0)])])
            self.assertReject(check(elf, cb), "unsupported_instr", body.hex())


# =========================================================================== Rattle e2e

def rattle_leave_body() -> bytes:
    # push rbp; mov rbp,rsp; sub rsp,0x30; lea rax,[rbp-0x20]; mov [rax],rdi;
    # lea rcx,[rbp-0x10]; mov [rcx+8],rsi; leave; ret
    return hx("55" "4889e5" "4883ec30"
              "488d45e0" "488938"
              "488d4df0" "48897108"
              "c9" "c3")


def rattle_spilled_restore_body() -> bytes:
    # push rbp; mov rbp,rsp; sub rsp,0x28; push [rsp+0x18]; pop [rsp-8];
    # lea rax,[rsp+0x28]; mov [rsp+0x20],rax (spill); mov [rsp+0x10],rdi;
    # mov rax,[rsp+0x20]; mov rsp,rax (matched restore, disp 0x28); pop rbp; ret
    return hx("55" "4889e5" "4883ec28"
              "ff742418" "8f4424f8"
              "488d442428" "4889442420" "48897c2410"
              "488b442420" "4889c4" "5d" "c3")


def rattle_jump_table_body() -> bytes:
    # push rbp; mov rbp,rsp; sub rsp,0x18; lea rax,[rbp-0x10];
    # mov [rax+8],rdi; jmp [rip+slot]; ret; leave; ret   (slot -> leave)
    jmp_pc = MAIN + 16
    return (hx("55" "4889e5" "4883ec18" "488d45f0" "48897808")
            + hx("ff25") + struct.pack("<i", PTR_SLOT - (jmp_pc + 6))
            + hx("c3" "c9" "c3"))


def rattle_matched_restore_body() -> bytes:
    # push rbp; mov rbp,rsp; sub rsp,0x20; lea rax,[rbp-0x18]; mov [rax],rdi;
    # lea rdx,[rsp+0x20]; mov rsp,rdx (matched restore, disp 0x20); pop rbp; ret
    return hx("55" "4889e5" "4883ec20"
              "488d45e8" "488938"
              "488d542420" "4889d4" "5d" "c3")


class TestRattleEndToEnd(Base):
    def test_rattle_leave_prologue_lea_end_to_end(self):
        body = rattle_leave_body()
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 56)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual(cert.functions[0].probes, [])
        pcs = cert.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs],
                         [(0, 0), (8, 8), (8, 8), (56, 56), (56, 56),
                          (56, 56), (56, 56), (56, 56), (0, 0)])
        # rbp interval tracked after mov rbp,rsp, dropped by leave
        self.assertEqual((pcs[2].rbp_lo, pcs[2].rbp_hi), (8, 8))
        self.assertEqual((pcs[7].rbp_lo, pcs[7].rbp_hi), (8, 8))
        self.assertIsNone(pcs[8].rbp_lo)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 56)

    def test_rattle_spilled_restore_push_pop_rm_end_to_end(self):
        body = rattle_spilled_restore_body()
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 64)
        self.assertEqual(cert.functions[0].dynamic, [])
        f = cert.functions[0]
        self.assertEqual(f.pcs[-2].lo, 8)      # after matched mov rsp,rax (pop rbp)
        self.assertEqual(f.pcs[-1].lo, 0)      # ret at depth 0
        self.assertAccept(check(elf, cb))

    def test_rattle_jump_table_leave_end_to_end(self):
        body = rattle_jump_table_body()
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 23)   # leave pc
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
        specs = [FuncSpec(0, MAIN, len(body))]
        cert, cb = analyze(elf, specs, 0)
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 32)
        self.assertEqual(f.pcs[5].targets, [0])
        self.assertEqual((f.pcs[7].lo, f.pcs[7].hi), (32, 32))
        self.assertAccept(check(elf, cb))

    def test_rattle_matched_restore_lea_end_to_end(self):
        body = rattle_matched_restore_body()
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertEqual(cert.functions[0].dynamic, [])
        f = cert.functions[0]
        self.assertEqual(f.pcs[-2].lo, 8)      # after matched mov rsp,rdx
        self.assertEqual(f.pcs[-1].lo, 0)
        self.assertAccept(check(elf, cb))


if __name__ == "__main__":
    unittest.main()
