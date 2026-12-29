"""Hardening tests: decoder extension, P2 policy, dynamic sites, realistic ELF."""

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

import elfbuild
import fixtures
import realfixtures as rf
from elfbuild import build_elf, place_text
from fixtures import (
    MAIN, F, G, G2, F44, PTR_SLOT, RELA_VA, RODATA_LEN,
    hx, rel32, make_cert_bytes, rebind, cert_with_byte_rebind,
    simple_one_func_elf, p_one_touch_elf, p_two_touch_elf, p_plain_drop_elf,
    dynamic_site_elf, make_room_elf,
)
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import (
    Budget, DynEntry, FuncCert, PcEntry, ProbeWitness, parse_cert, serialize_cert,
)
from certcheck.checker import check, MAX_PHI, RESERVE
from certcheck.decode import DecodeError, decode_one, decode_region
from certcheck.elf import parse_elf


def ser(c):
    return serialize_cert(c)


def modify_func(cert, mid, fn):
    return replace(cert, functions=[fn(f) if f.mir_id == mid else f for f in cert.functions])


def set_pc(cert, mid, pc_addr, **kw):
    def fn(f):
        pcs = list(f.pcs)
        for i, p in enumerate(pcs):
            if p.pc == pc_addr:
                pcs[i] = replace(p, **kw)
                break
        else:
            raise KeyError(hex(pc_addr))
        return replace(f, pcs=pcs)
    return modify_func(cert, mid, fn)


def set_budget(cert, **kw):
    return replace(cert, budget=replace(cert.budget, **kw))


def set_dynamic(cert, mid, entries):
    return modify_func(cert, mid, lambda f: replace(f, dynamic=entries))


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")


# =========================================================================== decoder

class TestDecoderHardening(Base):
    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins

    def test_backend_forms_classification(self):
        cases = [
            ("f30f1efa", "Neutral", {}),
            ("f390", "Neutral", {}),
            ("6690", "Neutral", {}),
            ("660f1f440000", "Neutral", {}),
            ("48896c24f8", "StackOp", dict(base="rsp", disp=-8, width=8, is_write=True, is_read=False)),
            ("488d6c24f8", "LeaRbp", dict(imm=-8)),
            ("488d6508", "LeaRspRbp", dict(imm=8)),
            ("488b6d00", "StackOp", dict(base="rbp", disp=0, width=8, is_read=True, writes_rbp=True)),
            ("4889c4", "NonConstRsp", dict(form="mov_rsp_reg", reg="rax")),
            ("4c39f8", "Guard", dict(reg="rax")),
            ("4c39fc", "Guard", dict(reg="rsp")),
            ("4939c7", "Guard", dict(reg="rax")),
            ("66480f6ec0", "Neutral", {}),
            ("66480f7ec0", "Neutral", {}),
            ("66480f7ec4", "NonConstRsp", dict(form="mov_rsp_reg")),
            ("f20f10442410", "StackOp", dict(base="rsp", disp=16, width=8, is_read=True)),
            ("f20f11442418", "StackOp", dict(base="rsp", disp=24, width=8, is_write=True)),
            ("f30f105c2490", "StackOp", dict(base="rsp", disp=-112, width=4, is_read=True)),
            ("0f10542480", "StackOp", dict(base="rsp", disp=-128, width=16, is_read=True)),
            ("f30f6f442450", "StackOp", dict(base="rsp", disp=80, width=16, is_read=True)),
            ("660f6f4c2470", "StackOp", dict(base="rsp", disp=112, width=16, is_read=True)),
            ("f20f58c1", "Neutral", {}),
            ("660f2ec1", "Neutral", {}),
            ("660f3a0bc100", "Neutral", {}),
            ("660f70c11b", "Neutral", {}),
            ("480f45c1", "Neutral", {}),
            ("480f45e0", "NonConstRsp", dict(form="alu_rsp_reg")),
            ("0f94c0", "Neutral", {}),
            ("400f94c4", "NonConstRsp", dict(form="partial_rsp")),
            ("486bc105", "Neutral", {}),
            ("486be105", "NonConstRsp", dict(form="alu_rsp_reg")),
            ("f3480fb8c1", "Neutral", {}),
            ("c5f877", "Neutral", {}),
            ("c57c107c2420", "StackOp", dict(base="rsp", disp=32, width=32, is_read=True)),
            ("c57c117c2420", "StackOp", dict(base="rsp", disp=32, width=32, is_write=True)),
            ("c4e2f9b9c1", "Neutral", {}),
            ("c4e3fbf0c007", "Neutral", {}),
            ("c4e2fbf6c1", "Neutral", {}),
            ("c4c17d50c7", "Neutral", {}),
            ("c4627d59c7", "Neutral", {}),
            ("c4620529c7", "Neutral", {}),
            ("c4e1f96ec0", "Neutral", {}),
            ("c4e1f97ec0", "Neutral", {}),
            ("f0480fc1442420", "StackOp", dict(base="rsp", disp=32, width=8, is_read=True, is_write=True)),
            ("f0480fb14c2428", "StackOp", dict(base="rsp", disp=40, width=8, is_read=True, is_write=True)),
            ("4887542430", "StackOp", dict(base="rsp", disp=48, width=8, is_read=True, is_write=True)),
            ("4887c1", "Neutral", {}),
            ("4887c4", "NonConstRsp", dict(form="xchg_rsp")),
            ("6689442440", "StackOp", dict(base="rsp", disp=64, width=2, is_write=True)),
            ("668b442440", "StackOp", dict(base="rsp", disp=64, width=2, is_read=True)),
            ("6681ec1000", "NonConstRsp", dict(form="partial_rsp")),
            ("66c7c41000", "NonConstRsp", dict(form="partial_rsp")),
            ("66f7c41000", "Neutral", {}),
            ("480fc8", "Neutral", {}),
            ("480fcc", "NonConstRsp", dict(form="alu_rsp_reg")),
            ("0f18442420", "StackOp", dict(base="rsp", disp=32, width=1,
                                            is_read=True, is_write=False)),
            ("480fa3c1", "Neutral", {}),
            ("480fabc1", "Neutral", {}),
            ("480fbbc1", "Neutral", {}),
            ("480fb1c1", "Neutral", {}),
            ("480fc1c1", "Neutral", {}),
        ]
        for h, cls, attrs in cases:
            ins = self.dec(h)
            self.assertEqual(ins.cls, cls, h)
            for k, v in attrs.items():
                self.assertEqual(getattr(ins, k), v, f"{h} {k}")

    def test_frozen_rejections_preserved(self):
        for h, code in (
            ("0f12c0", "unsupported_instr"),      # movhlps outside subset
            ("660f12c0", "unsupported_instr"),    # 66 movhlps outside subset
            ("0f6bc0", "unsupported_instr"),      # MMX packssdw
            ("6650", "unsupported_instr"),        # 66 push
            ("f30f1efb", "unsupported_instr"),    # not endbr64
            ("f090", "unsupported_instr"),        # LOCK nop
            ("c4e2f9b8c1", "unsupported_instr"),  # VEX opcode outside subset
            ("06", "decode"),
            ("ffd8", "decode"),
        ):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, code, h)

    def test_stack_pointer_escapes_rejected(self):
        for h in (
            "89e8",            # mov eax,ebp (32-bit ebp copy still unsupported)
            "66480f6ec4",      # movq xmm0,rsp
            "480f45c4",        # cmovne rax,rsp
            "486bc405",        # imul rax,rsp,5
            "6689e0",          # mov ax,sp
            "488944c400",      # mov [rsp+rax*8],rax
        ):
            with self.assertRaises(DecodeError, msg=h) as cm:
                decode_one(bytes.fromhex(h), 0, 0x1000)
            self.assertEqual(cm.exception.code, "unsupported_operand", h)

    def test_decode_region_new_stream(self):
        body = rf.backend_shaped_bytes()
        ins, err = decode_region(rf.BACKEND_F, body)
        self.assertIsNone(err)
        self.assertEqual([i.cls for i in ins],
                         ["StackOp", "LeaRbp", "SubRspImm", "StackOp", "Neutral",
                          "StackOp", "LeaRspRbp", "StackOp", "Ret"])


# =========================================================================== P2 policy

class TestP2Policy(Base):
    def test_explicit_guard_reset_accepts_and_claim_rejects_probes(self):
        body = (hx("4889bc2400f0ffff")      # mov [rsp-4096],rdi
                + hx("4881ec00100000")      # sub rsp,4096
                + hx("4c39fc")              # cmp rsp,r15
                + hx("7208")                # jb outside (pc18+2+8=28)
                + hx("4881c400100000")      # add rsp,4096
                + hx("c3"))
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        specs = [FuncSpec(0, MAIN, len(body))]
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(len(cert.functions[0].probes), 1)
        self.assertEqual(cert.functions[0].probes[0].ks, [4096])
        v = check(elf, cb, probe_policy="explicit")
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 4096)
        self.assertReject(check(elf, cb, probe_policy="claim"), "probe_unexpected")

    def test_explicit_policy_still_enforces_p2_window(self):
        body = (hx("4881ec00100000") + hx("4881ec00100000")
                + hx("4881c400100000") + hx("4881c400100000") + hx("c3"))
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertReject(check(elf, cb, probe_policy="claim"), "window_exceeded")
        # P2 runs before P3: no probe_missing is reported for the large drops.
        self.assertReject(check(elf, cb, probe_policy="explicit"), "window_exceeded")

    def test_explicit_policy_esig_plus_wmax(self):
        elf, specs = p_one_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertAccept(check(elf, cb, probe_policy="explicit"))
        c = set_budget(cert, E_sig=RESERVE - 10,
                       threshold=cert.budget.B_root + 16 + RESERVE - 10)
        self.assertReject(check(elf, ser(c), probe_policy="explicit"), "window_exceeded")

    def test_test_first_guard_shape(self):
        # cmp rax,r15; jb outside; mov rsp,rax; ret
        body = hx("4c39f8") + hx("7204") + hx("4889c4") + hx("c3")
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 3, lo=0, hi=0),
               dict(pc=MAIN + 5, lo=0, hi=0), dict(pc=MAIN + 8, lo=0, hi=0)]
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=8, pcs=pcs)])
        # Guard recognized; mov rsp,rax is a dynamic site without DynEntry.
        self.assertReject(check(elf, cb), "unsupported_rsp")
        cb2 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
            frame_bound=8, pcs=pcs,
            dynamic=[dict(pc=MAIN + 5, kind="scope", max_delta=8, witness="literal")])])
        self.assertReject(check(elf, cb2), "dynamic_witness")

        # cmp rax,r15; jb outside; ret is not a LowerStack shape -> decode_mid
        body2 = hx("4c39f8") + hx("7202") + hx("c3")
        elf2 = build_elf(text=place_text(0x100, [(MAIN, body2)]), rodata=b"\x00" * 16)
        pcs2 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 3, lo=0, hi=0),
                dict(pc=MAIN + 5, lo=0, hi=0)]
        cb2 = make_cert_bytes(elf2, [dict(mir_id=0, entry=MAIN, size=len(body2),
                                          frame_bound=8, pcs=pcs2)])
        self.assertReject(check(elf2, cb2), "decode_mid")

        # cmp rsp,r15; jb outside; ret is the classic check_stack guard.
        body3 = hx("4c39fc") + hx("7202") + hx("c3")
        elf3 = build_elf(text=place_text(0x100, [(MAIN, body3)]), rodata=b"\x00" * 16)
        cb3 = make_cert_bytes(elf3, [dict(mir_id=0, entry=MAIN, size=len(body3),
                                          frame_bound=8, pcs=pcs2)])
        self.assertAccept(check(elf3, cb3))

    def test_window_follows_intra_jump_table(self):
        body = (hx("ff25") + rel32(MAIN, MAIN + 6, PTR_SLOT)
                + hx("4881ec00200000") + hx("4881c400200000") + hx("c3"))
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 6)
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=8192, pcs=[
            dict(pc=MAIN, lo=0, hi=0, targets=[0]),
            dict(pc=MAIN + 6, lo=0, hi=0),
            dict(pc=MAIN + 13, lo=8192, hi=8192),
            dict(pc=MAIN + 20, lo=0, hi=0),
        ])])
        v = check(elf, cb)
        self.assertReject(v, "window_exceeded")
        self.assertEqual(v.at, (0, MAIN + 6))


# =========================================================================== dynamic sites

class TestDynamicSites(Base):
    def _literal_elf(self, imm=0x400):
        body = hx("48c7c4") + struct.pack("<i", imm) + hx("ebfe")
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        return elf, body

    def test_literal_witness_accepts_and_bounds(self):
        elf, body = self._literal_elf(0x400)
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024)]
        d = dict(pc=MAIN, kind="scope", max_delta=1024, witness="literal")
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=1024, pcs=pcs, dynamic=[d])])
        self.assertAccept(check(elf, cb))
        d2 = dict(d, max_delta=1023)
        cb2 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                         frame_bound=1024, pcs=pcs, dynamic=[d2])])
        self.assertReject(check(elf, cb2), "dynamic_witness")
        # negative immediate must not pass as a lowering amount
        elf_neg, body_neg = self._literal_elf(-1)
        pcs_neg = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=4096)]
        dneg = dict(pc=MAIN, kind="scope", max_delta=4096, witness="literal")
        cb_neg = make_cert_bytes(elf_neg, [dict(mir_id=0, entry=MAIN, size=len(body_neg),
                                                frame_bound=4096, pcs=pcs_neg, dynamic=[dneg])])
        self.assertReject(check(elf_neg, cb_neg), "dynamic_witness")
        # rodata_const witness on an immediate mov is rejected
        drod = dict(pc=MAIN, kind="scope", max_delta=1024, witness="rodata_const", source=PTR_SLOT)
        cb_rod = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                            frame_bound=1024, pcs=pcs, dynamic=[drod])])
        self.assertReject(check(elf, cb_rod), "dynamic_witness")

    def test_rodata_const_widths(self):
        ro = bytearray(0x20)
        ro[0x10:0x18] = struct.pack("<Q", 1024)
        ro[0x18:0x1C] = struct.pack("<I", 512)
        # 8-byte load at MAIN: 48 8b 25 disp32; next pc MAIN+7
        disp8 = (elfbuild.RODATA_VA + 0x10) - (MAIN + 7)
        body8 = hx("488b25") + struct.pack("<i", disp8) + hx("ebfe")
        elf8 = build_elf(text=place_text(0x100, [(MAIN, body8)]), rodata=bytes(ro))
        pcs8 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024)]
        d8 = dict(pc=MAIN, kind="alloc", max_delta=1024, witness="rodata_const",
                  source=elfbuild.RODATA_VA + 0x10)
        cb8 = make_cert_bytes(elf8, [dict(mir_id=0, entry=MAIN, size=len(body8),
                                          frame_bound=1024, pcs=pcs8, dynamic=[d8])])
        self.assertAccept(check(elf8, cb8))
        d8bad = dict(d8, max_delta=1023)
        cb8bad = make_cert_bytes(elf8, [dict(mir_id=0, entry=MAIN, size=len(body8),
                                             frame_bound=1024, pcs=pcs8, dynamic=[d8bad])])
        self.assertReject(check(elf8, cb8bad), "dynamic_witness")

        # 4-byte load at MAIN: 8b 25 disp32; next pc MAIN+6
        disp4 = (elfbuild.RODATA_VA + 0x18) - (MAIN + 6)
        body4 = hx("8b25") + struct.pack("<i", disp4) + hx("ebfe")
        elf4 = build_elf(text=place_text(0x100, [(MAIN, body4)]), rodata=bytes(ro))
        pcs4 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 6, lo=0, hi=512)]
        d4 = dict(pc=MAIN, kind="scope", max_delta=512, witness="rodata_const",
                  source=elfbuild.RODATA_VA + 0x18)
        cb4 = make_cert_bytes(elf4, [dict(mir_id=0, entry=MAIN, size=len(body4),
                                          frame_bound=512, pcs=pcs4, dynamic=[d4])])
        self.assertAccept(check(elf4, cb4))
        d4bad = dict(d4, max_delta=511)
        cb4bad = make_cert_bytes(elf4, [dict(mir_id=0, entry=MAIN, size=len(body4),
                                             frame_bound=512, pcs=pcs4, dynamic=[d4bad])])
        self.assertReject(check(elf4, cb4bad), "dynamic_witness")

        # 8-byte load whose source has only 4 bytes left in the read-only segment
        ro_short = bytearray(0x1C)
        ro_short[0x18:0x1C] = struct.pack("<I", 512)
        disp_short = (elfbuild.RODATA_VA + 0x18) - (MAIN + 7)
        body_short = hx("488b25") + struct.pack("<i", disp_short) + hx("ebfe")
        elf_short = build_elf(text=place_text(0x100, [(MAIN, body_short)]), rodata=bytes(ro_short))
        pcs_short = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=512)]
        d_short = dict(pc=MAIN, kind="scope", max_delta=512, witness="rodata_const",
                       source=elfbuild.RODATA_VA + 0x18)
        cb_short = make_cert_bytes(elf_short, [dict(mir_id=0, entry=MAIN, size=len(body_short),
                                                    frame_bound=512, pcs=pcs_short, dynamic=[d_short])])
        self.assertReject(check(elf_short, cb_short), "dynamic_witness")

    def test_hull_and_edge_cases(self):
        elf, specs = dynamic_site_elf(word_value=1024)
        size = specs[0].size
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024)]
        d = dict(pc=MAIN, kind="scope", max_delta=1024, witness="rodata_const", source=PTR_SLOT)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=1024,
                                        pcs=pcs, dynamic=[d])])
        self.assertAccept(check(elf, cb))
        # hull exceeds next claim -> interval_inconsistent
        pcs_small = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=512)]
        cb2 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=1024,
                                         pcs=pcs_small, dynamic=[d])])
        self.assertReject(check(elf, cb2), "interval_inconsistent")
        # hull exceeds MAX_PHI -> interval_overflow
        pcs_hi = [dict(pc=MAIN, lo=0, hi=1), dict(pc=MAIN + 7, lo=0, hi=0)]
        d_hi = dict(d, max_delta=MAX_PHI)
        cb3 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=MAX_PHI,
                                         pcs=pcs_hi, dynamic=[d_hi])])
        self.assertReject(check(elf, cb3), "interval_overflow")
        # max_delta 0 with rodata word 0 accepts
        elf0, specs0 = dynamic_site_elf(word_value=0)
        pcs0 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=0)]
        d0 = dict(pc=MAIN, kind="alloc", max_delta=0, witness="rodata_const", source=PTR_SLOT)
        cb0 = make_cert_bytes(elf0, [dict(mir_id=0, entry=MAIN, size=specs0[0].size,
                                          frame_bound=8, pcs=pcs0, dynamic=[d0])])
        self.assertAccept(check(elf0, cb0))
        # tls is rejected before witness verification
        dtls = dict(pc=MAIN, kind="tls", max_delta=1024, witness="literal")
        cb_tls = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=1024,
                                            pcs=pcs, dynamic=[dtls])])
        self.assertReject(check(elf, cb_tls), "tls_charge")
        # source present with literal -> malformed; rodata_const without source -> malformed
        dsrc = dict(pc=MAIN, kind="scope", max_delta=1024, witness="literal", source=PTR_SLOT)
        cb_src = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=1024,
                                            pcs=pcs, dynamic=[dsrc])])
        self.assertReject(check(elf, cb_src), "malformed")
        dnosrc = dict(pc=MAIN, kind="scope", max_delta=1024, witness="rodata_const")
        cb_nosrc = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=1024,
                                              pcs=pcs, dynamic=[dnosrc])])
        self.assertReject(check(elf, cb_nosrc), "malformed")

    def test_dynamic_structural_edges(self):
        # dynamic site as last instruction -> decode_overrun
        body = hx("48c7c400040000")
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=1024,
            pcs=[dict(pc=MAIN, lo=0, hi=0)],
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=1024, witness="literal")])])
        self.assertReject(check(elf, cb), "decode_overrun")
        # DynEntry on a non-dynamic instruction -> dynamic_witness
        body2 = hx("90c3")
        elf2 = build_elf(text=place_text(0x100, [(MAIN, body2)]), rodata=b"\x00" * 16)
        cb2 = make_cert_bytes(elf2, [dict(mir_id=0, entry=MAIN, size=2, frame_bound=8,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=0, hi=0)],
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=0, witness="literal")])])
        self.assertReject(check(elf2, cb2), "dynamic_witness")
        # DynEntry pc not an instruction start -> dynamic_uncovered
        elf3, body3 = self._literal_elf(0x400)
        pcs3 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024)]
        cb3 = make_cert_bytes(elf3, [dict(mir_id=0, entry=MAIN, size=len(body3), frame_bound=1024,
            pcs=pcs3,
            dynamic=[dict(pc=MAIN + 1, kind="scope", max_delta=1024, witness="literal")])])
        self.assertReject(check(elf3, cb3), "dynamic_uncovered")
        # unsorted dynamic entries -> malformed
        body4 = hx("48c7c400040000") + hx("48c7c400040000") + hx("ebfe")
        elf4 = build_elf(text=place_text(0x100, [(MAIN, body4)]), rodata=b"\x00" * 16)
        pcs4 = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024),
                dict(pc=MAIN + 14, lo=0, hi=2048)]
        d1 = dict(pc=MAIN, kind="scope", max_delta=1024, witness="literal")
        d2 = dict(pc=MAIN + 7, kind="scope", max_delta=1024, witness="literal")
        cb4 = make_cert_bytes(elf4, [dict(mir_id=0, entry=MAIN, size=len(body4), frame_bound=2048,
                                          pcs=pcs4, dynamic=[d2, d1])])
        self.assertReject(check(elf4, cb4), "malformed")


# =========================================================================== real ELF

class TestRealElf(Base):
    def test_realistic_pie_analyzer_and_checker(self):
        elf = rf.build_realistic_pie_elf()
        cert, cb = rf.analyze(elf, rf.realistic_specs(), 0)
        self.assertEqual({f.mir_id: f.frame_bound for f in cert.functions},
                         {0: 48, 1: 64, 2: 8})
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["phi"], {0: 48, 1: 64, 2: 8})
        self.assertEqual(v.meta["w_max"], 64)
        # deterministic emission and checking
        cert2, cb2 = rf.analyze(elf, rf.realistic_specs(), 0)
        self.assertEqual(cb, cb2)
        self.assertEqual(check(elf, cb2).meta, v.meta)
        img = parse_elf(elf)
        self.assertEqual(len(img.load_segments), 3)
        self.assertEqual(img.relative_by_offset[rf.PTR_SLOT].r_addend, rf.G)
        self.assertEqual(img.relative_by_offset[rf.DATA_PTR_SLOT].r_addend, rf.SIZE_SLOT)
        # both indirect call sites (mem_rip and register provenance) list target id 2
        main = [f for f in cert.functions if f.mir_id == 0][0]
        indirect = [p for p in main.pcs if p.targets is not None]
        self.assertEqual(len(indirect), 2)
        for p in indirect:
            self.assertEqual(p.targets, [2])

    def test_realistic_pie_closure_and_elf_mutations(self):
        elf, cert, cb = rf.realistic_elf_and_cert()
        self.assertAccept(check(elf, cb))
        main = [f for f in cert.functions if f.mir_id == 0][0]
        ins, err = decode_region(main.entry, elf[0x1000:0x1000 + main.size])
        self.assertIsNone(err)
        memcall_pc = [i.pc for i in ins if i.cls == "CallInd" and i.mem_kind == "mem_rip"][0]
        # slot points to G (id 2); listing only id 1 -> target_closure
        c = set_pc(cert, 0, memcall_pc, targets=[1])
        self.assertReject(check(elf, ser(c)), "target_closure")
        # ET_EXEC is outside the static-pie subset
        e_exec = rf.build_realistic_pie_elf(e_type=2)
        self.assertReject(check(e_exec, cert_with_byte_rebind(cb, e_exec)), "elf_header")
        # writable text
        e_wx = rf.build_realistic_pie_elf(text_flags=elfbuild.PF_R | elfbuild.PF_W | elfbuild.PF_X)
        self.assertReject(check(e_wx, cert_with_byte_rebind(cb, e_wx)), "writable_text")

    def test_realistic_pie_dynamic_site(self):
        disp = rf.SIZE_SLOT - (rf.MAIN + 7)
        body = hx("488b25") + struct.pack("<i", disp) + hx("ebfe")
        text = place_text(0x100, [(rf.MAIN, body)])
        ro = bytearray(0x20)
        ro[0x10:0x18] = struct.pack("<Q", 1024)
        loads = [
            dict(flags=rf.PF_R | rf.PF_X, offset=0x1000, vaddr=rf.TEXT_VA, data=text),
            dict(flags=rf.PF_R, offset=0x2000, vaddr=rf.RODATA_VA, data=bytes(ro)),
        ]
        elf = rf.build_elf_multi(loads)
        pcs = [dict(pc=rf.MAIN, lo=0, hi=0), dict(pc=rf.MAIN + 7, lo=0, hi=1024)]
        d = dict(pc=rf.MAIN, kind="scope", max_delta=1024, witness="rodata_const",
                 source=rf.SIZE_SLOT)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=rf.MAIN, size=len(body),
                                        frame_bound=1024, pcs=pcs, dynamic=[d])],
                             root_entry=rf.MAIN)
        self.assertAccept(check(elf, cb))

    def test_backend_shaped_elf_and_analyzer_gap(self):
        elf = rf.backend_shaped_elf()
        cb = rf.backend_shaped_cert_bytes(elf)
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["phi"], {0: 32})
        self.assertEqual(v.meta["w_max"], 32)
        # analyzer now tracks rbp intervals and emits the backend frame shape
        cert, cb2 = analyze(elf, [FuncSpec(0, rf.BACKEND_F, len(rf.backend_shaped_bytes()))], 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertTrue(any(p.rbp_lo is not None for p in cert.functions[0].pcs))
        self.assertAccept(check(elf, cb2))

    def test_lea_rsp_rbp_edges(self):
        # lea rsp,[rbp+8] with rbp Top -> fp_unknown
        body = hx("488d6508") + hx("c3")
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=8,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 4, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "fp_unknown")
        # lea rbp,[rsp-8]; lea rsp,[rbp+16] raises rsp above entry -> rsp_underflow
        body2 = hx("488d6c24f8") + hx("488d6510") + hx("c3")
        elf2 = build_elf(text=place_text(0x100, [(MAIN, body2)]), rodata=b"\x00" * 16)
        cb2 = make_cert_bytes(elf2, [dict(mir_id=0, entry=MAIN, size=len(body2), frame_bound=16,
            pcs=[dict(pc=MAIN, lo=0, hi=0),
                 dict(pc=MAIN + 5, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
                 dict(pc=MAIN + 9, lo=0, hi=0, rbp_lo=8, rbp_hi=8)])])
        v = check(elf2, cb2)
        self.assertReject(v, "rsp_underflow")
        self.assertEqual(v.at, (0, MAIN + 5))


if __name__ == "__main__":
    unittest.main()
