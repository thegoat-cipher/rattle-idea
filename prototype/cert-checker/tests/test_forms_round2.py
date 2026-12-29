"""Round-2 sound extensions: P2 window with calls in loops, 0F AE fences and
clflush, and lzcnt/tzcnt classification.

Covers:
  * P2 window pass: CallRel/CallInd is a transient return-slot push (peak
    s + 8 checked against reserve and recorded in w_max) that propagates the
    incoming s unchanged to the fall-through.  Loops containing a call at
    stable depth are accepted; loops whose own push/sub depth grows each lap
    still reject; consecutive straight-line calls no longer accumulate +8.
  * 0F AE E8/F0/F8 lfence/mfence/sfence: GPR-free Neutral barriers; only the
    exact encodings decode, any prefix/other ModRM form rejects.
  * 0F AE /7 clflush m8: read-class memory operand (StackOp read for rsp/rbp
    bases, metadata-carrying Neutral otherwise); no GPR write; lea-provenance
    and indexed-stack rules apply; rbp Top rejects fp_unknown; red-zone with
    call rejects red_zone_call; frame bound accounts for the access width.
  * lzcnt/tzcnt (F3 0F BD/BC) follow popcnt dest/src classification.
"""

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

from elfbuild import build_elf, place_text, TEXT_VA, RODATA_VA
from fixtures import hx, make_cert_bytes, rel32
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import Budget, serialize_cert
from certcheck.checker import RESERVE, check
from certcheck.decode import DecodeError, decode_one, decode_region

MAIN = TEXT_VA
LEAF = TEXT_VA + 0x100
SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")


def call_at(pc: int, target: int = LEAF) -> bytes:
    return hx("e8") + rel32(pc, pc + 5, target)


def single_elf(body: bytes, span: int = 0x200, rodata: bytes = b"\x00" * 16):
    text = place_text(span, [(MAIN, body)])
    elf = build_elf(text=text, rodata=rodata)
    return elf, [FuncSpec(0, MAIN, len(body))]


def two_func_elf(body: bytes, span: int = 0x300, rodata: bytes = b"\x00" * 16):
    text = place_text(span, [(MAIN, body), (LEAF, hx("c3"))])
    elf = build_elf(text=text, rodata=rodata)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]


def block(depth: int, body: bytes) -> bytes:
    """Wrap `body` in a push rbp / sub rsp,0x10|0x20 / ... / add / pop / ret."""
    sub = hx("4883ec10") if depth == 24 else SUB20
    add = hx("4883c410") if depth == 24 else ADD20
    return hx("55") + hx("4889e5") + sub + body + add + hx("5d") + hx("c3")


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerFail(self, body, cls, msg="", two=False):
        if two:
            elf, specs = two_func_elf(body)
        else:
            elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def analyze_two(self, body, msg=""):
        elf, specs = two_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v, msg)
        return cert, v

    def analyze_one(self, body, msg=""):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v, msg)
        return cert, v

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


# =========================================================================== P2 loop+call

class TestWindowLoopWithCall(Base):
    def test_stable_loop_with_call_accepts(self):
        # push rbp; L: call leaf; inc rcx; cmp rcx,10; jl L; pop rbp; ret
        code = bytearray(hx("55"))
        loop = len(code)
        code += call_at(MAIN + len(code))
        code += hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff])
        code += hx("5d") + hx("c3")
        cert, v = self.analyze_two(bytes(code))
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertEqual(v.meta["w_max"], 16)   # loop head 8, call peak 8+8=16
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (8, 8), (8, 8), (8, 8), (8, 8), (8, 8), (0, 0)])

    def test_stable_sub_add_loop_with_call_accepts(self):
        # push rbp; L: sub rsp,0x10; call leaf; add rsp,0x10; inc; cmp; jl L; pop rbp; ret
        code = bytearray(hx("55"))
        loop = len(code)
        code += hx("4883ec10") + call_at(MAIN + len(code) + 4)
        code += hx("4883c410") + hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff])
        code += hx("5d") + hx("c3")
        cert, v = self.analyze_two(bytes(code))
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertEqual(v.meta["w_max"], 32)   # 8 + 16 lowering, call peak 24+8

    def test_mixed_push_pop_loop_with_call_accepts(self):
        # loop body: call leaf; push rax; pop rdx; inc; cmp; jl (balanced per lap)
        code = bytearray(hx("55"))
        loop = len(code)
        code += call_at(MAIN + len(code)) + hx("50") + hx("5a") + hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff])
        code += hx("5d") + hx("c3")
        cert, v = self.analyze_two(bytes(code))
        # loop body has a push: analyzer frame bound accounts for the +16 slack
        self.assertEqual(cert.functions[0].frame_bound, 24)
        self.assertEqual(v.meta["w_max"], 16)

    def test_stable_loop_with_call_inside_rattle_leave_frame_accepts(self):
        body = bytearray(hx("55") + hx("4889e5") + hx("4883ec10") + hx("31c9"))
        loop = len(body)
        body += call_at(MAIN + len(body)) + hx("48ffc1") + hx("4883f904")
        jl = len(body)
        body += hx("7c") + bytes([(loop - (jl + 2)) & 0xff])
        body += hx("c9") + hx("c3")
        cert, v = self.analyze_two(bytes(body))
        self.assertEqual(cert.functions[0].frame_bound, 32)
        pcs = cert.functions[0].pcs
        self.assertEqual((pcs[4].lo, pcs[4].hi), (24, 24))   # loop head
        self.assertEqual(v.meta["w_max"], 32)

    def test_stable_loop_with_indirect_call_accepts(self):
        # mov rax,[rip+slot]; push rbp; L: call rax; inc rcx; cmp rcx,4; jl L; pop rbp; ret
        ro = struct.pack("<Q", LEAF) + b"\x00" * 8
        code = bytearray()
        code += hx("488b05") + struct.pack("<i", RODATA_VA - (MAIN + 7))
        code += hx("55")
        loop = len(code)
        code += hx("ffd0") + hx("48ffc1") + hx("4883f904")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff])
        code += hx("5d") + hx("c3")
        text = place_text(0x300, [(MAIN, bytes(code)), (LEAF, hx("c3"))])
        elf = build_elf(text=text, rodata=ro)
        specs = [FuncSpec(0, MAIN, len(code)), FuncSpec(1, LEAF, 1)]
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertEqual(v.meta["w_max"], 16)
        target_pcs = [(p.pc, p.targets) for p in cert.functions[0].pcs if p.targets is not None]
        self.assertEqual(target_pcs, [(MAIN + 8, [1])])

    def test_consecutive_calls_do_not_accumulate_window(self):
        # push rbp; call leaf; call leaf; pop rbp; ret  (two calls at depth 8)
        code = bytearray(hx("55"))
        code += call_at(MAIN + len(code))
        code += call_at(MAIN + len(code))
        code += hx("5d") + hx("c3")
        cert, v = self.analyze_two(bytes(code))
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertEqual(v.meta["w_max"], 16)   # was 24 under accumulate-per-call

    def test_call_peak_counts_toward_signal_margin(self):
        # w_max includes the transient call peak (16): E_sig + 16 <= 4112.
        code = bytearray(hx("55"))
        loop = len(code)
        code += call_at(MAIN + len(code)) + hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff]) + hx("5d") + hx("c3")
        elf, specs = two_func_elf(bytes(code))
        cert, _cb = analyze(elf, specs, 0)
        self.assertEqual(check(elf, serialize_cert(cert)).meta["w_max"], 16)
        for esig, ok in ((4096, True), (4097, False)):
            b = Budget(B_root=1 << 20, E_rt=16, E_sig=esig, reserve=RESERVE,
                       threshold=(1 << 20) + 16 + esig)
            cb = serialize_cert(replace(cert, budget=b))
            v = check(elf, cb)
            if ok:
                self.assertAccept(v, f"E_sig={esig}")
            else:
                self.assertReject(v, "window_exceeded", f"E_sig={esig}")

    def test_growing_push_loop_with_call_rejected(self):
        # push rbp; L: call leaf; push rax; inc rcx; cmp rcx,10; jl L; pop rbp; ret
        code = bytearray(hx("55"))
        loop = len(code)
        code += call_at(MAIN + len(code)) + hx("50") + hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff]) + hx("5d") + hx("c3")
        self.assertAnalyzerFail(bytes(code), "rsp_not_exact", "growing push + call", two=True)

    def test_growing_sub_loop_with_call_rejected(self):
        # push rbp; L: sub rsp,0x10; call leaf; inc rcx; cmp rcx,10; jl L; pop rbp; ret
        code = bytearray(hx("55"))
        loop = len(code)
        code += hx("4883ec10") + call_at(MAIN + len(code) + 4)
        code += hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff]) + hx("5d") + hx("c3")
        err = self.assertAnalyzerFail(bytes(code), "interval", "growing sub + call", two=True)
        self.assertIn("MAX_PHI", err.detail)

    def test_manual_cert_stable_call_loop_passes_window(self):
        # Hand-built certificate for the stable loop (independent of analyzer).
        code = bytearray(hx("55"))
        loop = len(code)
        code += call_at(MAIN + len(code)) + hx("48ffc1") + hx("4883f90a")
        jl = len(code)
        code += hx("7c") + bytes([(loop - (jl + 2)) & 0xff]) + hx("5d") + hx("c3")
        elf, specs = two_func_elf(bytes(code))
        ins, err = decode_region(MAIN, bytes(code))
        self.assertIsNone(err)
        # depths: entry 0, after push and throughout the loop 8, after pop 0
        pcs = [dict(pc=i.pc, lo=(8 if 1 <= k <= len(ins) - 2 else 0),
                    hi=(8 if 1 <= k <= len(ins) - 2 else 0))
               for k, i in enumerate(ins)]
        self.assertEqual(len(ins), 7)
        cb = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=len(code), frame_bound=16, pcs=pcs),
            dict(mir_id=1, entry=LEAF, size=1, frame_bound=8,
                 pcs=[dict(pc=LEAF, lo=0, hi=0)]),
        ])
        self.assertAccept(check(elf, cb))


# =========================================================================== fences / clflush

class TestFencesAndClflush(Base):
    def test_fences_decode_as_gpr_free_neutral(self):
        for h in ("0faee8", "0faef0", "0faef8"):
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.extra_writes, i.mem_kind, i.base,
                              i.is_read, i.is_write, i.width),
                             ("Neutral", None, (), None, None, False, False, 0), h)

    def test_fence_only_and_provenance_preserved(self):
        cert, v = self.analyze_one(hx("0faee8") + hx("0faef0") + hx("0faef8") + hx("c3"))
        self.assertEqual(cert.functions[0].frame_bound, 8)
        # lea rax,[rsp-0x10]; lfence; mov [rax],rdi -> provenance survives fences
        body = SUB20 + hx("488d4424f0") + hx("0faee8") + hx("488938") + ADD20 + hx("c3")
        cert, v = self.analyze_one(body)
        self.assertEqual(cert.functions[0].frame_bound, 56)
        # mfence/sfence preserve provenance too
        body2 = (SUB20 + hx("488d4424f0") + hx("0faef0") + hx("0faef8")
                 + hx("488938") + ADD20 + hx("c3"))
        cert2, v2 = self.analyze_one(body2)
        self.assertEqual(cert2.functions[0].frame_bound, 56)

    def test_fence_other_encodings_rejected(self):
        for h in ("660faee8", "480faee8", "f00faee8", "f20faef0", "f30faef8",
                  "0faec0", "0faec8", "0faed0", "0faed8", "0fae20", "0fae08",
                  "0fae0d00000000", "0fae10", "0fae18", "0fae28", "0fae30"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(hx(h), 0, 0x1000)
            self.assertIn(cm.exception.code, ("unsupported_instr", "decode"), h)

    def test_clflush_decode_metadata(self):
        m = self.dec("0fae38")          # clflush [rax]
        self.assertEqual((m.cls, m.base_reg, m.disp, m.width, m.is_read, m.is_write,
                          m.dest_reg, m.extra_writes),
                         ("Neutral", "rax", 0, 1, True, False, None, ()))
        s = self.dec("0fae7c2410")      # clflush [rsp+0x10]
        self.assertEqual((s.cls, s.base, s.disp, s.width, s.is_read, s.is_write),
                         ("StackOp", "rsp", 0x10, 1, True, False))
        r = self.dec("0fae3d00000000")  # clflush [rip+0]
        self.assertEqual((r.cls, r.mem_kind, r.rip_disp, r.width, r.is_read), 
                         ("Neutral", "mem_rip", 0, 1, True))
        a = self.dec("0fae3c2500204000")  # clflush [0x402000]
        self.assertEqual((a.cls, a.mem_kind, a.disp, a.width, a.is_read),
                         ("Neutral", "abs", 0x402000, 1, True))
        i = self.dec("0fae3cc8")        # clflush [rax+rcx*8]
        self.assertEqual((i.cls, i.index_reg, i.scale, i.sib_base_reg, i.width, i.is_read),
                         ("Neutral", "rcx", 8, "rax", 1, True))
        # clflush never writes a GPR: rsp/rbp as base stay stack operands
        rs = self.dec("0fae3c24")       # clflush [rsp]
        self.assertEqual((rs.cls, rs.base, rs.disp, rs.is_read, rs.is_write),
                         ("StackOp", "rsp", 0, True, False))

    def test_clflush_stack_read_bound_accounted(self):
        cert, v = self.analyze_one(SUB20 + hx("0fae7c2418") + ADD20 + hx("c3"))
        self.assertEqual(cert.functions[0].frame_bound, 32)
        # negative displacement extends the frame bound by disp + width
        cert, v = self.analyze_one(SUB20 + hx("0fae7c24e0") + ADD20 + hx("c3"))
        self.assertEqual(cert.functions[0].frame_bound, 65)

    def test_clflush_red_zone_with_call_rejected(self):
        # push rbp; call leaf; sub rsp,0x20; clflush [rsp-0x20]; add; pop; ret
        code = bytearray(hx("55"))
        code += call_at(MAIN + len(code))
        code += SUB20 + hx("0fae7c24e0") + ADD20 + hx("5d") + hx("c3")
        self.assertAnalyzerFail(bytes(code), "red_zone_call", "clflush red zone", two=True)

    def test_clflush_lea_provenance_and_indexed_rejected(self):
        # lea rax,[rsp-0x10]; clflush [rax] resolves as stack read, phi grows
        body = SUB20 + hx("488d4424f0") + hx("0fae38") + ADD20 + hx("c3")
        cert, v = self.analyze_one(body)
        self.assertEqual(cert.functions[0].frame_bound, 49)
        # indexed use of the lea-derived pointer rejects conservatively
        body2 = SUB20 + hx("488d4424f0") + hx("0fae3cc8") + ADD20 + hx("c3")
        self.assertAnalyzerFail(body2, "indexed_stack_access")

    def test_clflush_rbp_top_rejected_and_gap_accepted(self):
        self.assertAnalyzerFail(hx("0fae7d00") + hx("c3"), "fp_unknown")
        body = hx("55") + hx("4889e5") + SUB20 + hx("0fae7df0") + hx("c9") + hx("c3")
        cert, v = self.analyze_one(body)
        # [rbp-0x10] with gap 0x20 resolves to rsp disp 0x10 (depth 24 + 1 byte)
        self.assertEqual(cert.functions[0].frame_bound, 40)

    def test_clflush_extended_base_register_accepted(self):
        # 41 0f ae 38 = clflush [r8] (REX.B only, REX.R clear)
        i = self.dec("410fae38")
        self.assertEqual((i.cls, i.base_reg, i.width, i.is_read), ("Neutral", "r8", 1, True))
        cert, v = self.analyze_one(hx("410fae38") + hx("c3"))
        self.assertEqual(cert.functions[0].frame_bound, 8)


# =========================================================================== lzcnt/tzcnt

class TestLzcntTzcnt(Base):
    def test_lzcnt_tzcnt_decode_metadata(self):
        lz = self.dec("f3480fbdc1")     # lzcnt rax,rcx
        self.assertEqual((lz.cls, lz.dest_reg, lz.extra_writes, lz.form), ("Neutral", "rax", (), None))
        tz = self.dec("f3480fbcc1")     # tzcnt rax,rcx
        self.assertEqual((tz.cls, tz.dest_reg, tz.extra_writes, tz.form), ("Neutral", "rax", (), None))
        # 32-bit forms write the canonical destination too
        lz32 = self.dec("f30fbdc1")     # lzcnt eax,ecx
        self.assertEqual((lz32.cls, lz32.dest_reg), ("Neutral", "rax"))
        tz32 = self.dec("f30fbcc1")     # tzcnt eax,ecx
        self.assertEqual((tz32.cls, tz32.dest_reg), ("Neutral", "rax"))

    def test_lzcnt_tzcnt_stack_pointer_classes(self):
        for h in ("f3480fbdc4", "f3480fbcc4"):   # dest rax, src rsp -> unsupported_operand
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(hx(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)
        for h in ("f3480fbdc5", "f3480fbcc5"):   # dest rax, src rbp -> unsupported_operand
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(hx(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)
        # dest rsp -> NonConstRsp, dest rbp -> OtherRbpWrite
        d_rsp = self.dec("f3480fbde0")   # lzcnt rsp,rax
        self.assertEqual((d_rsp.cls, d_rsp.form), ("NonConstRsp", "alu_rsp_reg"))
        d_rbp = self.dec("f3480fbce8")   # tzcnt rbp,rax
        self.assertEqual(d_rbp.cls, "OtherRbpWrite")

    def test_lzcnt_tzcnt_memory_and_checker(self):
        body = SUB20 + hx("f3480fbd442410") + hx("f3480fbc4c2418") + ADD20 + hx("c3")
        cert, v = self.analyze_one(body)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertAnalyzerFail(SUB20 + hx("f3480fbde0") + ADD20 + hx("c3"),
                                "unsupported_dynamic", "lzcnt rsp")
        # bare 0F BC/BD decode as bsf/bsr (round 8); wrong prefixes stay rejected
        for h in ("f20fbcc1", "660f3b0fbcc1", "f2660fbcc1"):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(hx(h), 0, 0x1000)
            self.assertIn(cm.exception.code, ("unsupported_instr", "decode"), h)


if __name__ == "__main__":
    unittest.main()
