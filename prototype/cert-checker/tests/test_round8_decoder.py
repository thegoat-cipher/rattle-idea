"""Round 8 conservative decoder/checker coverage of common backend forms.

Covers cmovcc/setcc/imul/not/neg/adc/sbb/bt* (reg, mem, imm8), bare bsf/bsr,
prefetch read-class metadata, xadd/cmpxchg read-write + extra GPR writes,
movd/movq and packed SSE moves (movdqu/movdqa, F3 0F 7E, 66 0F D6), GPR
constant/provenance write kills (including partial 8/16-bit writes and
conditional cmov writes), and the fixture's 14th certified function
`backend_ops_round8` (mir 14).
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
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region


def single_elf(body: bytes, span: int = 0x200):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


SUB20 = hx("4883ec20")
ADD20 = hx("4883c420")
RET = hx("c3")
LEA_RAX_RSP_M16 = hx("488d4424f0")   # lea rax,[rsp-0x10]
LEA_RBX_RSP_M16 = hx("488d5c24f0")   # lea rbx,[rsp-0x10]
LD_RCX_RAX_RDX8 = hx("488b0cd0")     # mov rcx,[rax+rdx*8]
LD_RCX_RBX_RAX8 = hx("488b0cc3")     # mov rcx,[rbx+rax*8]
MOV_EDX_2 = hx("ba02000000")         # mov edx,2
MOV_EAX_2 = hx("b802000000")         # mov eax,2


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


class TestDecodeRound8(Base):
    def test_cmovcc_reg_and_memory_metadata(self):
        reg = self.dec("480f45c1")            # cmovne rax,rcx
        self.assertEqual((reg.cls, reg.dest_reg, reg.is_read, reg.is_write),
                         ("Neutral", "rax", False, False))
        stk = self.dec("480f45442410")        # cmovne rax,[rsp+0x10]
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write, stk.dest_reg),
                         ("StackOp", "rsp", 0x10, 8, True, False, "rax"))
        other = self.dec("480f4505ffffffff")  # cmovne rax,[rip-1]
        self.assertEqual((other.cls, other.mem_kind, other.is_read, other.dest_reg),
                         ("Neutral", "mem_rip", True, "rax"))

    def test_setcc_byte_partial_write_users(self):
        al = self.dec("0f95c0")               # setne al
        self.assertEqual((al.cls, al.dest_reg), ("Neutral", "rax"))
        mem = self.dec("0f95442410")          # setne byte [rsp+0x10]
        self.assertEqual((mem.cls, mem.base, mem.disp, mem.width,
                          mem.is_read, mem.is_write),
                         ("StackOp", "rsp", 0x10, 1, False, True))

    def test_bsf_bsr_bare_and_prefix_separation(self):
        for h, cls in (("0fbcc1", "Neutral"), ("0fbdc1", "Neutral"),
                       ("480fbcc1", "Neutral"), ("480fbdc1", "Neutral")):
            i = self.dec(h)
            self.assertEqual((i.cls, i.dest_reg), (cls, "rax"), h)
        dx = self.dec("660fbcd0")             # bsf dx,ax (partial dest)
        self.assertEqual((dx.cls, dx.dest_reg, dx.width), ("Neutral", "rdx", 0))
        mem = self.dec("480fbc442410")        # bsf rax,[rsp+0x10]
        self.assertEqual((mem.cls, mem.base, mem.disp, mem.width,
                          mem.is_read, mem.dest_reg),
                         ("StackOp", "rsp", 0x10, 8, True, "rax"))
        for h in ("f20fbcc1", "0fb8c1"):
            self.assertDecodeError(h, ("unsupported_instr", "decode"))

    def test_bt_ba_immediate_forms(self):
        bt = self.dec("480fbae005")           # bt rax,5
        self.assertEqual((bt.cls, bt.dest_reg, bt.is_read, bt.is_write),
                         ("Neutral", None, False, False))
        bts = self.dec("480fbae805")          # bts rax,5
        self.assertEqual((bts.cls, bts.dest_reg), ("Neutral", "rax"))
        btr = self.dec("480fbaf005")          # btr rax,5
        btc = self.dec("480fbaf805")          # btc rax,5
        self.assertEqual((btr.dest_reg, btc.dest_reg), ("rax", "rax"))
        stk = self.dec("480fba6c242803")      # bts qword [rsp+0x28],3
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write),
                         ("StackOp", "rsp", 0x28, 8, True, True))
        btc_mem = self.dec("480fba7c242803")  # btc qword [rsp+0x28],3
        self.assertEqual((btc_mem.is_read, btc_mem.is_write), (True, True))
        self.assertDecodeError("480fbac005", ("decode",))   # /0 invalid

    def test_prefetch_is_read_class_memory(self):
        stk = self.dec("0f18442410")          # prefetcht0 [rsp+0x10]
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write, stk.dest_reg),
                         ("StackOp", "rsp", 0x10, 1, True, False, None))
        other = self.dec("0f184810")          # prefetcht0 [rax+0x10]
        self.assertEqual((other.cls, other.base_reg, other.disp, other.width,
                          other.is_read, other.is_write),
                         ("Neutral", "rax", 0x10, 1, True, False))
        self.assertDecodeError("0f18c0")      # register operand invalid
        self.assertDecodeError("f30f18442410")

    def test_xadd_cmpxchg_memory_read_write_and_extra_writes(self):
        xa = self.dec("480fc1542430")         # xadd [rsp+0x30],rdx
        self.assertEqual((xa.cls, xa.base, xa.disp, xa.width,
                          xa.is_read, xa.is_write, xa.extra_writes),
                         ("StackOp", "rsp", 0x30, 8, True, True, ("rdx",)))
        xar = self.dec("480fc1d1")            # xadd rcx,rdx (dest rcx, src rdx)
        self.assertEqual((xar.cls, xar.dest_reg, xar.extra_writes),
                         ("Neutral", "rcx", ("rdx",)))
        cx = self.dec("480fb1742438")         # cmpxchg [rsp+0x38],rsi
        self.assertEqual((cx.cls, cx.base, cx.disp, cx.width,
                          cx.is_read, cx.is_write, cx.extra_writes),
                         ("StackOp", "rsp", 0x38, 8, True, True, ("rax",)))
        cxr = self.dec("480fb1d1")            # cmpxchg rcx,rdx
        self.assertEqual((cxr.dest_reg, cxr.extra_writes), ("rcx", ("rax",)))
        self.assertDecodeError("f0480fc1d1", ("decode",))  # LOCK on register

    def test_adc_sbb_and_accumulator_forms(self):
        acc = self.dec("1405")                # adc al,5
        self.assertEqual((acc.cls, acc.dest_reg), ("Neutral", "rax"))
        acc64 = self.dec("481505000000")      # adc rax,5
        self.assertEqual((acc64.cls, acc64.dest_reg, acc64.const_op),
                         ("Neutral", "rax", None))
        sbb64 = self.dec("481d05000000")      # sbb rax,5
        self.assertEqual((sbb64.dest_reg, sbb64.arith_op), ("rax", None))
        cmp32 = self.dec("3d05000000")        # cmp eax,5
        self.assertEqual((cmp32.cls, cmp32.dest_reg), ("Neutral", None))
        stk = self.dec("48111424")            # adc [rsp],rdx
        self.assertEqual((stk.cls, stk.base, stk.disp, stk.width,
                          stk.is_read, stk.is_write),
                         ("StackOp", "rsp", 0, 8, True, True))
        stk_sbb = self.dec("48191424")        # sbb [rsp],rdx
        self.assertEqual((stk_sbb.cls, stk_sbb.is_read, stk_sbb.is_write),
                         ("StackOp", True, True))

    def test_imul_imm_stack_memory_rbp_dest(self):
        i = self.dec("486b6c241007")          # imul rbp,[rsp+0x10],7
        self.assertEqual((i.cls, i.base, i.disp, i.width, i.is_read,
                          i.writes_rbp, i.dest_reg),
                         ("StackOp", "rsp", 0x10, 8, True, True, None))
        reg = self.dec("486bde07")            # imul rbx,rsi,7
        self.assertEqual((reg.cls, reg.dest_reg), ("Neutral", "rbx"))

    def test_sse_movd_movq_and_packed_moves(self):
        # 66 0F 6E: xmm <- GPR/m; 66 0F 7E: GPR/m <- xmm
        m_in = self.dec("66480f6ec8")         # movq xmm1,rax
        self.assertEqual((m_in.cls, m_in.dest_reg), ("Neutral", None))
        m_out = self.dec("66480f7ec2")        # movq rdx,xmm0
        self.assertEqual((m_out.cls, m_out.dest_reg), ("Neutral", "rdx"))
        d_out = self.dec("660f7ec2")          # movd edx,xmm0
        self.assertEqual((d_out.cls, d_out.dest_reg), ("Neutral", "rdx"))
        stk_out = self.dec("66480f7e4c2410")  # movq [rsp+0x10],xmm1
        self.assertEqual((stk_out.cls, stk_out.base, stk_out.disp, stk_out.width,
                          stk_out.is_read, stk_out.is_write),
                         ("StackOp", "rsp", 0x10, 8, False, True))
        # F3 0F 7E movq xmm, xmm/m64 load; 66 0F D6 movq xmm/m64, xmm store
        ld = self.dec("f30f7e542420")         # movq xmm2,[rsp+0x20]
        self.assertEqual((ld.cls, ld.base, ld.disp, ld.width, ld.is_read),
                         ("StackOp", "rsp", 0x20, 8, True))
        ld_reg = self.dec("f30f7ec2")         # movq xmm0,xmm2
        self.assertEqual(ld_reg.cls, "Neutral")
        st = self.dec("660fd64c2418")         # movq [rsp+0x18],xmm1
        self.assertEqual((st.cls, st.base, st.disp, st.width,
                          st.is_read, st.is_write),
                         ("StackOp", "rsp", 0x18, 8, False, True))
        st_reg = self.dec("660fd6c1")         # movq xmm1,xmm0
        self.assertEqual(st_reg.cls, "Neutral")
        # packed 16-byte moves
        dqa = self.dec("660f6f442410")        # movdqa xmm0,[rsp+0x10]
        self.assertEqual((dqa.cls, dqa.disp, dqa.width, dqa.is_read),
                         ("StackOp", 0x10, 16, True))
        dqu = self.dec("f30f7f442420")        # movdqu [rsp+0x20],xmm0
        self.assertEqual((dqu.cls, dqu.disp, dqu.width, dqu.is_write),
                         ("StackOp", 0x20, 16, True))


class TestRound8KillsAndBounds(Base):
    def test_cmov_conditional_destination_kills_const(self):
        self.assert_rdx_kill(hx("480f45d1"), "cmovne rdx,rcx")   # reg form
        self.assert_rdx_kill(hx("480f451424"), "cmovne rdx,[rsp]")  # mem form

    def test_setcc_byte_write_kills_full_register(self):
        self.assert_rdx_kill(hx("0f95c2"), "setne dl")

    def test_bsf_bsr_imul_not_neg_adc_sbb_kill(self):
        for killer in ("480fbcd1",       # bsf rdx,rcx
                       "480fbdd1",       # bsr rdx,rcx
                       "660fbcd0",       # bsf dx,ax (16-bit partial kill)
                       "486bd607",       # imul rdx,rsi,7
                       "480fafd1",       # imul rdx,rcx (unknown src kills)
                       "0fb6d1",         # movzx edx,cl (unknown src kills)
                       "4811f2",         # adc rdx,rsi
                       "4819f2"):        # sbb rdx,rsi
            self.assert_rdx_kill(hx(killer), killer)

    def test_xadd_and_cmpxchg_kill_extra_written_registers(self):
        # xadd rcx,rdx writes rcx and rdx; rdx must lose its constant
        self.assert_rdx_kill(hx("480fc1d1"), "xadd rcx,rdx kills rdx")
        # cmpxchg memory destination conditionally writes rax (extra write)
        self.assert_rax_kill(hx("480fb10c24"), "cmpxchg [rsp],rcx kills rax")
        self.assert_rax_kill(hx("480fb1d1"), "cmpxchg rcx,rdx kills rax")

    def test_rax_writing_forms_kill_const(self):
        for killer in ("480f45c1",       # cmovne rax,rcx
                       "0f95c0",         # setne al
                       "480fbcc1",       # bsf rax,rcx
                       "486bc607",       # imul rax,rsi,7
                       "480fafc1",       # imul rax,rcx (unknown src kills)
                       "0fb6c1",         # movzx eax,cl (unknown src kills)
                       "4811f0",         # adc rax,rsi
                       "4819f0",         # sbb rax,rsi
                       "660f7ec0",       # movd eax,xmm0
                       "66480f7ec0"):    # movq rax,xmm0
            self.assert_rax_kill(hx(killer), killer)

    def test_stack_write_forms_above_entry_rejected(self):
        for body in ("0f95442408",        # setne byte [rsp+8]
                     "480fba6c240803",    # bts qword [rsp+8],3
                     "480fc1542408",      # xadd [rsp+8],rdx
                     "480fb1742408",      # cmpxchg [rsp+8],rsi
                     "660fd64c2408"):     # movq [rsp+8],xmm1
            self.assertAnalyzerFail(hx(body), "access_above_entry", body)

    def test_prefetch_indexed_provenance_rejected(self):
        body = SUB20 + LEA_RAX_RSP_M16 + hx("0f180cd0") + ADD20 + RET
        e = self.assertAnalyzerFail(body, "indexed_stack_access",
                                    "prefetch through lea-derived base + index")
        self.assertEqual(e.at, (0, MAIN + len(SUB20) + len(LEA_RAX_RSP_M16)))

    def test_prefetch_stack_read_bound_accounted(self):
        # prefetcht0 [rsp-0x20] after sub rsp,0x20: read width 1 at depth 64
        body = SUB20 + hx("0f184424e0") + ADD20 + RET
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 65)

    def test_sse_stack_access_bounds(self):
        # movdqu stack store width 16 after sub rsp,0x20: store depth 16..32
        body = SUB20 + hx("f30f7f442410") + ADD20 + RET
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 32)
        # [rsp+0x18] + width 16 reaches depth 8..24; max depth 32 -> bound 32
        body2 = SUB20 + hx("f30f6f442418") + ADD20 + RET
        elf2, specs2 = single_elf(body2)
        cert2, cb2 = analyze(elf2, specs2, 0)
        self.assertAccept(check(elf2, cb2))
        self.assertEqual(cert2.functions[0].frame_bound, 32)

    def test_accepts_combined_integer_sse_frame(self):
        body = (hx("55") + hx("4889e5") + hx("4883ec40")
                + hx("48897c2410")
                + hx("f30f6f442410")       # movdqu read 16 at [rsp+0x10]
                + hx("66480f6ec8")         # movq xmm1,rax
                + hx("660fd64c2418")       # movq store [rsp+0x18]
                + hx("480f45c1")           # cmovne rax,rcx
                + hx("0f95c0")             # setne al
                + hx("4c0fbcc0")           # bsf r8,rax
                + hx("480fbae005")         # bt rax,5
                + hx("480fba6c242803")     # bts [rsp+0x28],3
                + hx("480fc1542430")       # xadd [rsp+0x30],rdx
                + hx("480fb1742438")       # cmpxchg [rsp+0x38],rsi
                + hx("4d11ca")             # adc r9,r10
                + hx("486bde07")           # imul rbx,rsi,7
                + hx("48f7d2")             # not rdx
                + hx("48f7d9")             # neg rcx
                + hx("f390")               # pause
                + hx("0f18442410")         # prefetcht0 [rsp+0x10]
                + hx("0f1f440000")         # nop dword [rax+rax]
                + hx("c9") + RET)
        elf, specs = single_elf(body, span=0x200)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        self.assertEqual(cert.functions[0].frame_bound, 72)


class TestRound8Fixture(Base):
    def test_fixture_backend_ops_round8_function(self):
        elf = rp.build_rattle_pie()
        specs = [FuncSpec(f["mir_id"], f["entry"], f["size"])
                 for f in rp.build_plan_obj()["functions"]]
        self.assertEqual(len(specs), 15)
        self.assertEqual(specs[-1].mir_id, 14)
        self.assertEqual(specs[-1].entry, rp.TEXT_VA + 0x780)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        phi = {f.mir_id: f.frame_bound for f in cert.functions}
        self.assertEqual(phi, {0: 64, 1: 24, 2: 72, 3: 40, 4: 40, 5: 48, 6: 56,
                               7: 4104, 8: 40, 9: 40, 10: 32, 11: 80, 12: 72,
                               13: 72, 14: 72})
        self.assertIn(14, phi)

    def test_fixture_backend_ops_round8_decode(self):
        body = rp.function_bodies()[14]
        entry = rp.FUNCS[-1][2]
        ins, err = decode_region(entry, body)
        self.assertIsNone(err)
        self.assertEqual(len(body), 98)
        self.assertEqual([i.cls for i in ins],
                         ["Push", "MovRbpRsp", "SubRspImm", "StackOp",
                          "StackOp", "Neutral", "StackOp", "StackOp",
                          "Neutral", "Neutral", "Neutral", "Neutral",
                          "StackOp", "StackOp", "StackOp", "Neutral",
                          "Neutral", "Neutral", "Neutral", "Neutral",
                          "StackOp", "Neutral", "Leave", "Ret"])
        stack = [(i.base, i.disp, i.width, i.is_read, i.is_write) for i in ins
                 if i.cls == "StackOp"]
        self.assertEqual(stack, [
            ("rsp", 0x10, 8, False, True),
            ("rsp", 0x10, 16, True, False),
            ("rsp", 0x18, 8, False, True),
            ("rsp", 0x20, 8, True, False),
            ("rsp", 0x28, 8, True, True),
            ("rsp", 0x30, 8, True, True),
            ("rsp", 0x38, 8, True, True),
            ("rsp", 0x10, 1, True, False),
        ])
        dests = [i.dest_reg for i in ins if i.cls == "Neutral" and i.dest_reg]
        self.assertEqual(dests, ["rax", "rax", "r8", "r10", "rbx",
                                 "rdx", "rcx"])


if __name__ == "__main__":
    unittest.main()
