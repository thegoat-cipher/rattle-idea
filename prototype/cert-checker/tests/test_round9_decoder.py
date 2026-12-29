"""Round 9 conservative decoder/checker coverage of additional backend SSE forms.

Covers legacy (non-VEX) packed SSE float arithmetic and logical bitwise ops
(`0F 58/59/5C/5E/51` ps and 66 pd, `0F 5A` cvtps2pd / 66 cvtpd2ps,
`0F 54/55/56/57` andps/andnps/orps/xorps with 66 pd variants,
66 `0F DB/DF/EB/EF` pand/pandn/por/pxor), comiss/comisd (`0F 2F`/`66 0F 2F`),
and rounded float->GPR converts (`F2/F3 0F 2D` cvtsd2si/cvtss2si, GPR dest
kills).  All new forms are read-class memory operands or XMM-only register
operations; no GPR write is left untracked.  Packed mmx/x87/unknown SSE forms
remain rejected.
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

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import serialize_cert
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region


def single_elf(body: bytes, span: int = 0x200):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")
RET = hx("c3")
LEA_RAX_RSP_M16 = hx("488d4424f0")   # lea rax,[rsp-0x10]
MOV_EDX_2 = hx("ba02000000")         # mov edx,2
MOV_EAX_2 = hx("b802000000")         # mov eax,2
LEA_RBX_RSP_M16 = hx("488d5c24f0")   # lea rbx,[rsp-0x10]
LD_RCX_RAX_RDX8 = hx("488b0cd0")     # mov rcx,[rax+rdx*8]
LD_RCX_RBX_RAX8 = hx("488b0cc3")     # mov rcx,[rbx+rax*8]


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerFail(self, body, cls, msg=""):
        elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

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

    def assert_rdx_kill(self, killer, msg=""):
        body = SUB20 + LEA_RAX_RSP_M16 + MOV_EDX_2 + killer + LD_RCX_RAX_RDX8 + ADD20 + RET
        self.assertAnalyzerFail(body, "indexed_stack_access", msg or killer.hex())

    def assert_rax_kill(self, killer, msg=""):
        body = SUB20 + LEA_RBX_RSP_M16 + MOV_EAX_2 + killer + LD_RCX_RBX_RAX8 + ADD20 + RET
        self.assertAnalyzerFail(body, "indexed_stack_access", msg or killer.hex())

    def assert_body_bound(self, body, phi, msg=""):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, phi, msg or body.hex())
        self.assertAccept(check(elf, cb), msg)
        f0 = cert.functions[0]
        bad = replace(cert, functions=[replace(f0, frame_bound=phi - 1)]
                      + list(cert.functions[1:]))
        vbad = check(elf, serialize_cert(bad), "claim")
        self.assertFalse(vbad.accepted, f"tampered frame_bound accepted: {msg or body.hex()}")
        self.assertIn(vbad.code, ("frame_bound", "interval_domain"),
                      f"{vbad.code}: {vbad.detail} {msg or body.hex()}")
        return cert, cb


class TestRound9DecodePackedFloat(Base):
    def test_packed_ps_arithmetic_register_and_memory(self):
        for op in (0x58, 0x59, 0x5C, 0x5E, 0x51):
            h = f"0f{op:02x}c1"
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.extra_writes, i.is_read, i.is_write),
                             ("Neutral", None, (), False, False), h)
            stk = self.dec(f"0f{op:02x}442410")      # xmm0,[rsp+0x10]
            self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                              stk.is_read, stk.is_write, stk.dest_reg),
                             ("StackOp", "rsp", 0x10, 16, True, False, None), h)
            oth = self.dec(f"0f{op:02x}4810")        # xmm1,[rax+0x10]
            self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                              oth.is_read, oth.is_write, oth.dest_reg),
                             ("Neutral", "rax", 0x10, 16, True, False, None), h)
            rbp = self.dec(f"0f{op:02x}4d00")        # xmm1,[rbp+0]
            self.assertEqual((rbp.cls, rbp.base, rbp.disp, rbp.width, rbp.is_read),
                             ("StackOp", "rbp", 0, 16, True), h)

    def test_packed_pd_arithmetic_register_and_memory(self):
        for op in (0x58, 0x59, 0x5C, 0x5E, 0x51):
            h = f"660f{op:02x}c1"
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.extra_writes), ("Neutral", None, ()), h)
            stk = self.dec(f"660f{op:02x}4c2418")    # xmm1,[rsp+0x18]
            self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                              stk.is_read, stk.is_write, stk.dest_reg),
                             ("StackOp", "rsp", 0x18, 16, True, False, None), h)
            rip = self.dec(f"660f{op:02x}0d10000000")  # xmm1,[rip+0x10]
            self.assertEqual((rip.cls, rip.mem_kind, rip.rip_disp, rip.disp,
                              rip.width, rip.is_read, rip.is_write),
                             ("Neutral", "mem_rip", 0x10, 0x10, 16, True, False), h)

    def test_scalar_f2_f3_forms_unchanged(self):
        for h, w in (("f20f58c1", 0), ("f30f59c1", 0)):
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg), ("Neutral", None), h)
        for h, w in (("f20f5c442410", 8), ("f30f5e442410", 4),
                     ("f20f51442410", 8), ("f30f51442410", 4)):
            i = self.dec(h)
            self.assertEqual((i.cls, i.base, i.disp, i.width, i.is_read),
                             ("StackOp", "rsp", 0x10, w, True), h)
        # F2/F3 0F 5A converts stay scalar widths (8 / 4)
        self.assertEqual(self.dec("f20f5a442410").width, 8)
        self.assertEqual(self.dec("f30f5a442410").width, 4)
        self.assertEqual(self.dec("f20f5ac1").cls, "Neutral")

    def test_packed_converts_0f5a_widths(self):
        # bare 0F 5A cvtps2pd xmm, xmm/m64: read width 8
        r = self.dec("0f5ac1")
        self.assertEqual((r.cls, r.dest_reg), ("Neutral", None))
        stk = self.dec("0f5a4424f0")                 # [rsp-0x10]
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write),
                         ("StackOp", "rsp", -0x10, 8, True, False))
        oth = self.dec("0f5a5010")                   # xmm2,[rax+0x10]
        self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width, oth.is_read),
                         ("Neutral", "rax", 0x10, 8, True))
        # 66 0F 5A cvtpd2ps xmm, xmm/m128: read width 16
        p = self.dec("660f5ac1")
        self.assertEqual((p.cls, p.dest_reg), ("Neutral", None))
        pstk = self.dec("660f5a4424f0")
        self.assertEqual((pstk.cls, pstk.base, pstk.disp, pstk.width,
                          pstk.is_read, pstk.is_write),
                         ("StackOp", "rsp", -0x10, 16, True, False))

    def test_packed_float_prefix_rejections(self):
        self.assertDecodeError("f0660f58c1", ("unsupported_instr",))  # LOCK
        # accepted scalar/packed siblings decode through the same branch
        for h, cls in (("f30f58c1", "Neutral"), ("660f58c1", "Neutral"),
                       ("f20f5ac1", "Neutral"), ("660f5ac1", "Neutral"),
                       ("0f5a4424f0", "StackOp"), ("660f5a4424f0", "StackOp")):
            self.assertEqual(self.dec(h).cls, cls, h)
        # 66 with F2/F3 on packed opcodes rejects (66 F3 globally; 66 F2 local)
        self.assertDecodeError("66f30f58c1", ("unsupported_instr",))
        self.assertDecodeError("66f20f58c1", ("unsupported_instr",))
        # stack base plus index rejects unsupported_operand for every op
        for h in ("0f580c14", "660f580c14", "0f5a0c14", "660f5a0c14",
                  "0f590c14", "660f5c0c14", "0f5e0c14", "660f510c14"):
            self.assertDecodeError(h, ("unsupported_operand",))


class TestRound9DecodeLogicalAndCompare(Base):
    def test_logical_ps_pd_register_and_memory(self):
        for op in (0x54, 0x55, 0x56, 0x57):
            for pre in ("", "66"):
                h = f"{pre}0f{op:02x}c1"
                i = self.dec(h)
                self.assertEqual((i.cls, i.dest_reg, i.extra_writes), ("Neutral", None, ()), h)
                stk = self.dec(f"{pre}0f{op:02x}442418")   # [rsp+0x18]
                self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                                  stk.is_read, stk.is_write, stk.dest_reg),
                                 ("StackOp", "rsp", 0x18, 16, True, False, None), h)
                oth = self.dec(f"{pre}0f{op:02x}4810")     # [rax+0x10]
                self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                                  oth.is_read, oth.is_write),
                                 ("Neutral", "rax", 0x10, 16, True, False), h)
        rip = self.dec("0f570510000000")                  # xorps xmm0,[rip+0x10]
        self.assertEqual((rip.cls, rip.mem_kind, rip.rip_disp, rip.width,
                          rip.is_read, rip.is_write),
                         ("Neutral", "mem_rip", 0x10, 16, True, False))

    def test_packed_int_logical_66_forms(self):
        for op in (0xDB, 0xDF, 0xEB, 0xEF):
            h = f"660f{op:02x}c1"
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.extra_writes), ("Neutral", None, ()), h)
            stk = self.dec(f"660f{op:02x}4c24f0")      # [rsp-0x10]
            self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                              stk.is_read, stk.is_write, stk.dest_reg),
                             ("StackOp", "rsp", -0x10, 16, True, False, None), h)
            absm = self.dec(f"660f{op:02x}042520002000")  # [0x200020] SIB no-base
            self.assertEqual((absm.cls, absm.mem_kind, absm.disp, absm.width,
                              absm.is_read, absm.is_write),
                             ("Neutral", "abs", 0x200020, 16, True, False), h)

    def test_logical_rejections_mmx_and_prefixes(self):
        # bare DB/DF/EB/EF are MMX forms, outside the subset
        for h in ("0fdbc1", "0fdfc1", "0febc1", "0fefc1"):
            self.assertDecodeError(h, ("unsupported_instr",))
        # LOCK/F2/F3 prefixes reject on xx logical ops
        for h in ("f00f57c1", "f20f54c1", "f30f55c1", "f00fefc1",
                  "f20fefc1", "f30fefc1"):
            self.assertDecodeError(h, ("unsupported_instr",))
        # stack base + index rejects unsupported_operand
        for h in ("0f570c14", "660fef0c14", "660fdb0c14", "660fdf0c14",
                  "660feb0c14", "660f540c14"):
            self.assertDecodeError(h, ("unsupported_operand",))

    def test_comiss_comisd_decode(self):
        for h, w in (("0f2fc1", 0), ("660f2fc1", 0)):
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.is_write), ("Neutral", None, False), h)
        self.assertEqual((self.dec("0f2f442410").cls, self.dec("0f2f442410").width,
                          self.dec("0f2f442410").is_read),
                         ("StackOp", 4, True))
        cd = self.dec("660f2f4424f0")                    # [rsp-0x10]
        self.assertEqual((cd.cls, cd.base, cd.disp, cd.width, cd.is_read, cd.is_write),
                         ("StackOp", "rsp", -0x10, 8, True, False))
        oth = self.dec("0f2f4810")                       # xmm1,[rax+0x10]
        self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width, oth.is_read),
                         ("Neutral", "rax", 0x10, 4, True))
        for h in ("f20f2fc1", "f30f2fc1", "f00f2fc1", "660f2f0c14"):
            self.assertDecodeError(h, ("unsupported_instr", "unsupported_operand"))


class TestRound9DecodeCvtToGpr(Base):
    def test_cvtsi_register_and_memory_metadata(self):
        r = self.dec("f20f2dd0")                         # cvtsd2si rdx,xmm0
        self.assertEqual((r.cls, r.dest_reg, r.is_read, r.is_write),
                         ("Neutral", "rdx", False, False))
        r64 = self.dec("f2480f2dd0")                     # REX.W dest r64
        self.assertEqual((r64.cls, r64.dest_reg), ("Neutral", "rdx"))
        f3 = self.dec("f30f2dd0")                        # cvtss2si rdx,xmm0
        self.assertEqual((f3.cls, f3.dest_reg), ("Neutral", "rdx"))
        stk = self.dec("f20f2d542410")                   # rdx,[rsp+0x10]
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write, stk.dest_reg),
                         ("StackOp", "rsp", 0x10, 8, True, False, "rdx"))
        stk32 = self.dec("f30f2d542410")
        self.assertEqual((stk32.width, stk32.dest_reg), (4, "rdx"))
        oth = self.dec("f20f2d5010")                     # rdx,[rax+0x10]
        self.assertEqual((oth.cls, oth.base_reg, oth.disp, oth.width,
                          oth.is_read, oth.is_write, oth.dest_reg),
                         ("Neutral", "rax", 0x10, 8, True, False, "rdx"))
        rip = self.dec("f20f2d1510000000")              # rdx,[rip+0x10]
        self.assertEqual((rip.cls, rip.mem_kind, rip.rip_disp, rip.disp,
                          rip.width, rip.is_read, rip.dest_reg),
                         ("Neutral", "mem_rip", 0x10, 0x10, 8, True, "rdx"))

    def test_cvtsi_stack_pointer_destination_classes(self):
        a = self.dec("f20f2de0")                         # cvtsd2si rsp,xmm0
        self.assertEqual((a.cls, a.form), ("NonConstRsp", "alu_rsp_reg"))
        b = self.dec("f20f2de8")                         # cvtsd2si rbp,xmm0
        self.assertEqual((b.cls, b.dest_reg), ("OtherRbpWrite", None))
        c = self.dec("f20f2d642410")                     # cvtsd2si rsp,[rsp+0x10]
        self.assertEqual((c.cls, c.form, c.base, c.disp, c.width, c.is_read),
                         ("NonConstRsp", "alu_rsp_reg", "rsp", 0x10, 8, True))
        d = self.dec("f20f2d6c2410")                     # cvtsd2si rbp,[rsp+0x10]
        self.assertEqual((d.cls, d.base, d.disp, d.width, d.is_read),
                         ("OtherRbpWrite", "rsp", 0x10, 8, True))
        e = self.dec("f20f2de4")                         # cvtsd2si rsp,rsp is invalid xmm
        self.assertEqual(e.cls, "NonConstRsp")

    def test_truncating_2c_and_cvtsi_prefix_rejections(self):
        t = self.dec("f20f2cd0")                         # cvttsd2si rdx,xmm0
        self.assertEqual((t.cls, t.dest_reg), ("Neutral", "rdx"))
        for h in ("0f2dc1", "660f2dc1", "660f2cc1",
                  "f00f2dc1", "f00f2cc1",
                  "66f20f2dc1", "66f20f2cc1"):
            self.assertDecodeError(h, ("unsupported_instr",))
        # bare 0F 2C/2D would be MMX cvtpd2pi/cvttpd2pi: rejected above
        # stack base + index rejects unsupported_operand
        for h in ("f20f2d0c14", "f30f2d0c14"):
            self.assertDecodeError(h, ("unsupported_operand",))


class TestRound9BoundsAndKills(Base):
    def test_packed_read_bounds_and_tamper(self):
        # sub rsp,0x20; <packed 16-byte read [rsp+0x10]>; add rsp,0x20; ret
        self.assert_body_bound(SUB20 + hx("660f584c2410") + ADD20 + RET, 32,
                               "addpd [rsp+0x10] width 16")
        # [rsp-0x10] width 16 at depth 32 -> [48,64)
        self.assert_body_bound(SUB20 + hx("0f584424f0") + ADD20 + RET, 64,
                               "addps [rsp-0x10] width 16")
        self.assert_body_bound(SUB20 + hx("660fef4424f0") + ADD20 + RET, 64,
                               "pxor [rsp-0x10] width 16")
        self.assert_body_bound(SUB20 + hx("0f574424f0") + ADD20 + RET, 64,
                               "xorps [rsp-0x10] width 16")
        self.assert_body_bound(SUB20 + hx("660f574c24f0") + ADD20 + RET, 64,
                               "xorpd [rsp-0x10] width 16")
        self.assert_body_bound(SUB20 + hx("0f5a4424f0") + ADD20 + RET, 56,
                               "cvtps2pd [rsp-0x10] width 8")
        self.assert_body_bound(SUB20 + hx("660f5a4424f0") + ADD20 + RET, 64,
                               "cvtpd2ps [rsp-0x10] width 16")
        self.assert_body_bound(SUB20 + hx("0f2f4424f0") + ADD20 + RET, 52,
                               "comiss [rsp-0x10] width 4")
        self.assert_body_bound(SUB20 + hx("660f2f4424f0") + ADD20 + RET, 56,
                               "comisd [rsp-0x10] width 8")

    def test_cvtsi_memory_read_bounds_and_kill(self):
        self.assert_body_bound(SUB20 + hx("f20f2d5424f0") + ADD20 + RET, 56,
                               "cvtsd2si rdx,[rsp-0x10] width 8")
        self.assert_body_bound(SUB20 + hx("f30f2d5424f0") + ADD20 + RET, 52,
                               "cvtss2si rdx,[rsp-0x10] width 4")
        self.assert_rdx_kill(hx("f20f2dd0"), "cvtsd2si rdx,xmm0 kills const")
        self.assert_rdx_kill(hx("f30f2dd0"), "cvtss2si rdx,xmm0 kills const")
        self.assert_rdx_kill(hx("f2480f2dd0"), "cvtsd2si r64,xmm0 kills const")
        self.assert_rdx_kill(hx("f20f2d5010"), "cvtsd2si rdx,[rax+0x10] kills const")
        self.assert_rax_kill(hx("f20f2dc2"), "cvtsd2si rax,xmm2 kills const")
        self.assert_rax_kill(hx("f30f2dc2"), "cvtss2si rax,xmm2 kills const")
        self.assert_rax_kill(hx("f20f2d442420"), "cvtsd2si rax,[rsp+0x20] kills const")
        # existing 2C truncating form still kills too
        self.assert_rdx_kill(hx("f20f2cd0"), "cvttsd2si rdx,xmm0 kills const")

    def test_non_xmm_dest_absent_for_packed_ops(self):
        # packed/logical/compare ops must never report a GPR dest or extra write
        for h in ("0f58c1", "660f59c1", "0f5cc1", "660f5ec1",
                  "0f51c1", "660f5ac1", "0f5ac1",
                  "0f54c1", "660f55c1", "0f56c1", "660f57c1",
                  "660fdbc1", "660fdfc1", "660febc1", "660fefc1",
                  "0f2fc1", "660f2fc1"):
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg, i.extra_writes, i.src_reg),
                             ("Neutral", None, (), None), h)

    def test_indexed_provenance_rejected_for_new_forms(self):
        pref = SUB20 + LEA_RAX_RSP_M16
        succ = ADD20 + RET
        cases = (
            ("660f580cd0", "addpd xmm1,[rax+rdx*8]"),
            ("0f570cd0", "xorps xmm1,[rax+rdx*8]"),
            ("660fef0cd0", "pxor xmm1,[rax+rdx*8]"),
            ("660fdb0cd0", "pand xmm1,[rax+rdx*8]"),
            ("0f2f0cd0", "comiss xmm1,[rax+rdx*8]"),
            ("f20f2d0cd0", "cvtsd2si rcx,[rax+rdx*8]"),
        )
        for hx_str, label in cases:
            body = pref + hx(hx_str) + succ
            e = self.assertAnalyzerFail(body, "indexed_stack_access", label)
            self.assertEqual(e.at, (0, MAIN + len(pref)), label)

    def test_lea_provenance_packed_read_resolves_stack_access(self):
        # sub rsp,0x20; lea rax,[rsp-0x10]; addpd xmm0,[rax]; add rsp,0x20; ret
        body = SUB20 + LEA_RAX_RSP_M16 + hx("660f5800") + ADD20 + RET
        self.assert_body_bound(body, 64, "provenance addpd read width 16")
        # non-stack [rax] with no provenance is not a stack access: the read
        # does not raise the frame bound above the minimum 8.
        body2 = hx("660f5800") + RET
        elf, specs = single_elf(body2)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 8)

    def test_packed_read_above_entry_allowed_store_still_rejected(self):
        # read [rsp+0x8] width 16 at depth 0: loads above entry remain allowed
        body = hx("660f58442408") + RET
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 8)
        # stack base + index is rejected at decode (analyzer failure class decode)
        e = self.assertAnalyzerFail(SUB20 + hx("660f580c14") + ADD20 + RET,
                                    "unsupported_operand", "addpd stack base + index")
        self.assertIn("stack base", e.detail)

    def test_cvtsi_stack_pointer_dest_unmatched_rsp_rejected(self):
        # cvtsd2si writes rsp: NonConstRsp with no matched restore -> dynamic
        e = self.assertAnalyzerFail(SUB20 + hx("f20f2de0") + ADD20 + RET,
                                    "unsupported_dynamic", "cvtsd2si rsp,xmm0")
        self.assertEqual(e.at, (0, MAIN + len(SUB20)))


if __name__ == "__main__":
    unittest.main()
