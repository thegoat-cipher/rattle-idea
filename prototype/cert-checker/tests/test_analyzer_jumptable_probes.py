"""Analyzer jump-table CFG edges and explicit probe witnesses for matched
frame-restore drops."""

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

from elfbuild import PF_R, PF_W, build_elf, place_text
from fixtures import (
    G, MAIN, PTR_SLOT, base_dynamic, base_rodata, hx, make_cert_bytes,
    rel32, simple_one_func_elf,
)
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import serialize_cert
from certcheck.checker import check
from certcheck.decode import decode_region

S1 = 0x402000
S2 = 0x402008


def lea_rax_rsp(disp: int) -> bytes:
    if -128 <= disp <= 127:
        return bytes([0x48, 0x8D, 0x44, 0x24]) + struct.pack("<b", disp)
    return bytes([0x48, 0x8D, 0x84, 0x24]) + struct.pack("<i", disp)


def jt_body(target_slot: int = PTR_SLOT) -> bytes:
    """sub rsp,0x10; jmp [rip+slot]; ret; add rsp,0x10; ret (pc MAIN+11 target)."""
    return (hx("4883ec10") + hx("ff25") + rel32(MAIN + 4, MAIN + 10, target_slot)
            + hx("c3") + hx("4883c410") + hx("c3"))


def jt_pcs(claim_at: int = 16, targets=None):
    return [
        dict(pc=MAIN, lo=0, hi=0),
        dict(pc=MAIN + 4, lo=16, hi=16, targets=targets if targets is not None else [0]),
        dict(pc=MAIN + 10, lo=0, hi=0),
        dict(pc=MAIN + 11, lo=claim_at, hi=claim_at),
        dict(pc=MAIN + 15, lo=0, hi=0),
    ]


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")


class TestAnalyzerJumpTable(Base):
    def test_intra_jump_table_edge_propagates_state(self):
        body = jt_body()
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 11)
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
        specs = [FuncSpec(0, MAIN, len(body))]
        cert, cb = analyze(elf, specs, 0)
        pcs = cert.functions[0].pcs
        self.assertEqual((pcs[1].lo, pcs[1].hi, pcs[1].targets), (16, 16, [0]))
        self.assertEqual((pcs[3].lo, pcs[3].hi), (16, 16))
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertAccept(check(elf, cb))
        # a certificate claiming the jump-table target at depth 0 fails edge containment
        bad_pcs = [replace(p, lo=0, hi=0) if p.pc == MAIN + 11 else p for p in pcs]
        bad = replace(cert, functions=[replace(cert.functions[0], pcs=bad_pcs)])
        self.assertReject(check(elf, serialize_cert(bad)), "interval_inconsistent")

    def test_multiple_intra_jump_table_edges_in_range(self):
        body = (hx("4883ec10") + hx("ff25") + rel32(MAIN + 4, MAIN + 10, S1) + hx("c3")
                + hx("4883c410") + hx("ff25") + rel32(MAIN + 15, MAIN + 21, S2) + hx("c3"))
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 11)
        rodata[8:16] = struct.pack("<Q", MAIN + 21)
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
        cert, cb = analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        pcs = cert.functions[0].pcs
        self.assertEqual(pcs[1].targets, [0])
        self.assertEqual(pcs[4].targets, [0])
        self.assertEqual([(p.pc - MAIN, p.lo, p.hi) for p in pcs],
                         [(0, 0, 0), (4, 16, 16), (10, 0, 0), (11, 16, 16), (15, 0, 0), (21, 0, 0)])
        self.assertAccept(check(elf, cb))

    def test_intra_jump_table_rela_addend_accepted(self):
        body = jt_body()
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]),
                        rodata=base_rodata(slot_value=MAIN + 11), dynamic=base_dynamic())
        cert, cb = analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cert.functions[0].pcs[1].targets, [0])
        self.assertEqual((cert.functions[0].pcs[3].lo, cert.functions[0].pcs[3].hi), (16, 16))
        self.assertAccept(check(elf, cb))

    def test_jump_table_pointer_out_of_range_or_mid_rejected_consistent(self):
        body = jt_body()
        for target in (MAIN + 0x4000, MAIN + 12):   # out of region / mid-instruction
            rodata = bytearray(16)
            rodata[0:8] = struct.pack("<Q", target)
            elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
            with self.assertRaises(AnalyzerFailure, msg=hex(target)) as cm:
                analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
            self.assertEqual(cm.exception.cls, "target_closure", hex(target))
            cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                            frame_bound=32, pcs=jt_pcs())])
            self.assertReject(check(elf, cb), "target_closure", hex(target))

    def test_jump_table_external_entry_tail_jump_checked(self):
        body = jt_body()
        text = place_text(0x300, [(MAIN, body), (G, hx("c3"))])
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", G)
        elf = build_elf(text=text, rodata=bytes(rodata))
        specs = [FuncSpec(0, MAIN, len(body)), FuncSpec(1, G, 1)]
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "tail_call")
        cb = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=32,
                 pcs=jt_pcs(targets=[1])),
            dict(mir_id=1, entry=G, size=1, frame_bound=8, pcs=[dict(pc=G, lo=0, hi=0)]),
        ])
        self.assertReject(check(elf, cb), "tail_call")

        # depth-0 external tail jump through a read-only slot accepts
        tbody = hx("ff25") + rel32(MAIN, MAIN + 6, PTR_SLOT) + hx("c3")
        text2 = place_text(0x300, [(MAIN, tbody), (G, hx("c3"))])
        elf2 = build_elf(text=text2, rodata=bytes(rodata))
        cert, cb2 = analyze(elf2, [FuncSpec(0, MAIN, len(tbody)), FuncSpec(1, G, 1)], 0)
        self.assertEqual(cert.functions[0].pcs[0].targets, [1])
        self.assertAccept(check(elf2, cb2))

    def test_jump_table_target_blocks_matched_restore_incoming(self):
        # lea rax,[rsp-0x20]; mov [rsp-8],rdi; mov rsp,rax; add rsp,0x20; ret;
        # jmp [rip+slot] -> mid-instruction start pc MAIN+5 (inside (lea, mov])
        body = (hx("488d4424e0") + hx("48897c24f8") + hx("4889c4") + hx("4883c420")
                + hx("c3") + hx("ff25") + rel32(MAIN + 18, MAIN + 24, PTR_SLOT))
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 5)
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cm.exception.cls, "unsupported_dynamic")
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        pcs = [dict(pc=i.pc, lo=0, hi=0,
                    **({"targets": [0]} if i.cls == "JmpInd" else {})) for i in ins]
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=32, pcs=pcs)])
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_jump_table_unreadable_slot_stays_unsupported(self):
        # pointer slot lives in a writable PT_LOAD -> _ro_pointer returns None
        body = jt_body()
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 11)
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata),
                        rodata_flags=PF_R | PF_W)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cm.exception.cls, "unsupported_indirect")
        # checker (manual cert, declared targets) applies well-formedness only: no edge
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=32, pcs=jt_pcs())])
        self.assertAccept(check(elf, cb))


class TestExplicitMatchedRestoreProbes(Base):
    def _guarded_probe_body(self, touch_disp: int = -4096, with_touch: bool = True) -> bytes:
        body = lea_rax_rsp(-0x2000) + hx("4c39f8") + hx("7270")
        if with_touch:
            body += hx("4889bc24") + struct.pack("<i", touch_disp)   # mov [rsp+disp],rdi
        body += hx("4889c4") + hx("4881c400200000") + hx("c3")
        return body

    def test_explicit_guarded_matched_restore_with_probe_accepts(self):
        body = self._guarded_probe_body()
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        f = cert.functions[0]
        self.assertEqual(len(f.probes), 1)
        self.assertEqual(f.probes[0].drop_pc, MAIN + 21)
        self.assertEqual(f.probes[0].touch_pcs, [MAIN + 13])
        self.assertEqual(f.probes[0].ks, [4096])
        v = check(elf, cb, probe_policy="explicit")
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 0)
        self.assertReject(check(elf, cb, probe_policy="claim"), "probe_unexpected")
        cclaim, cbclaim = analyze(elf, specs, 0)
        self.assertEqual(cclaim.functions[0].probes, [])
        self.assertAccept(check(elf, cbclaim, probe_policy="claim"))

    def test_explicit_matched_restore_missing_probe_rejected(self):
        body = self._guarded_probe_body(with_touch=False)
        elf, specs = simple_one_func_elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(cm.exception.cls, "probe")
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb, probe_policy="claim"))
        v = check(elf, cb, probe_policy="explicit")
        self.assertReject(v, "probe_missing")
        self.assertEqual(v.at, (0, MAIN + 13))

    def test_explicit_matched_restore_unguarded_over_reserve_rejected(self):
        body = (lea_rax_rsp(-0x2000) + hx("4889bc2400f0ffff") + hx("4889c4")
                + hx("4881c400200000") + hx("c3"))
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(len(cert.functions[0].probes), 1)
        self.assertEqual(cert.functions[0].probes[0].drop_pc, MAIN + 16)
        for pol in ("claim", "explicit"):
            self.assertReject(check(elf, cb, probe_policy=pol), "window_exceeded")
        c2 = replace(cert, functions=[replace(cert.functions[0], probes=[])])
        self.assertReject(check(elf, serialize_cert(c2), probe_policy="explicit"), "window_exceeded")

    def test_explicit_rbp_based_matched_restore_probe_accepts(self):
        # lea rbp,[rsp-8]; lea rax,[rbp-0x2000]; guard rax; touch; mov rsp,rax; lea rsp,[rbp+8]; ret
        body = (hx("488d6c24f8") + hx("488d8500e0ffff") + hx("4c39f8") + hx("7270")
                + hx("4889bc2400f0ffff") + hx("4889c4") + hx("488d6508") + hx("c3"))
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 8200)
        self.assertEqual(len(f.probes), 1)
        self.assertEqual(f.probes[0].drop_pc, MAIN + 25)
        self.assertEqual(f.probes[0].touch_pcs, [MAIN + 17])
        self.assertEqual(f.probes[0].ks, [4096])
        v = check(elf, cb, probe_policy="explicit")
        self.assertAccept(v)
        self.assertEqual(v.meta["w_max"], 0)

    def test_explicit_matched_restore_probe_gap_rejected(self):
        body = self._guarded_probe_body(touch_disp=-2048)   # k=2048, drop=8192 -> gap 6144
        elf, specs = simple_one_func_elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(cm.exception.cls, "probe")
        ins, _ = decode_region(MAIN, body)
        pcs = [
            dict(pc=MAIN, lo=0, hi=0),
            dict(pc=MAIN + 8, lo=0, hi=0),
            dict(pc=MAIN + 11, lo=0, hi=0),
            dict(pc=MAIN + 13, lo=0, hi=0),
            dict(pc=MAIN + 21, lo=0, hi=0),
            dict(pc=MAIN + 24, lo=8192, hi=8192),
            dict(pc=MAIN + 31, lo=0, hi=0),
        ]
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=8192,
                                        pcs=pcs, probes=[dict(drop_pc=MAIN + 21,
                                                              touch_pcs=[MAIN + 13], ks=[2048])])])
        self.assertReject(check(elf, cb, probe_policy="explicit"), "probe_gap")


if __name__ == "__main__":
    unittest.main()
