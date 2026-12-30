"""Adversarial round-10 regression suite (decoder / provenance / window / P3).

Hand-built adversarial encodings and ELFs; deterministic, no external tools.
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
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import decode_one


def _elf(body: bytes, rodata: bytes = b"\x00" * 16):
    return build_elf(text=place_text(0x400, [(MAIN, body)]), rodata=rodata)


def _specs(body: bytes):
    return [FuncSpec(0, MAIN, len(body))]


def _manual(elf: bytes, body: bytes, pcs, phi: int, probes=None, dynamic=None):
    fd = dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=phi, pcs=pcs)
    if probes is not None:
        fd["probes"] = probes
    if dynamic is not None:
        fd["dynamic"] = dynamic
    return make_cert_bytes(elf, [fd])


class TestRexBR13NoBase(unittest.TestCase):
    def test_mod0_rex_b_r13_not_rip_or_abs(self):
        for h in ("498b0500000000", "498b042500000000"):
            ins = decode_one(hx(h), 0, MAIN)
            self.assertEqual((ins.cls, ins.mem_kind, ins.base_reg, ins.disp),
                             ("Neutral", None, "r13", 0), h)
            self.assertIsNone(ins.rip_disp, h)
        st = decode_one(hx("49890500000000"), 0, MAIN)   # mov [r13+0], rax
        self.assertEqual((st.cls, st.mem_kind, st.base_reg, st.is_write),
                         ("Neutral", None, "r13", True))
        ld = decode_one(hx("498b442500"), 0, MAIN)      # SIB base r13 mod 0
        self.assertEqual((ld.cls, ld.mem_kind, ld.base_reg, ld.disp),
                         ("Neutral", None, "r13", 0))
        lea = decode_one(hx("498d0500000000"), 0, MAIN)  # lea rax,[r13+0]
        self.assertEqual((lea.cls, lea.dest_reg, lea.const_src, lea.const_arg),
                         ("Neutral", "rax", "r13", 0))

    def test_r13_store_bounds_and_manual_cert(self):
        body = hx("4c8dac24f0ffffff") + hx("49890500000000") + hx("c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 24)
        self.assertTrue(check(elf, cb).accepted)
        # stale frame_bound 8 must not certify the depth-16 store
        pcs = [dict(pc=MAIN + k, lo=0, hi=0) for k in (0, 8, 15)]
        cb_bad = _manual(elf, body, pcs, 8)
        self.assertFalse(check(elf, cb_bad).accepted)

    def test_r13_lea_copy_propagates_provenance(self):
        body = (hx("4883ec20") + hx("4c8dac2400ffffff")       # lea r13,[rsp-0x100]
                + hx("498d1d00000000")                       # lea rbx,[r13+0]
                + hx("488b03") + hx("4883c420") + hx("c3"))  # mov rax,[rbx]
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 296)
        self.assertTrue(check(elf, cb).accepted)


class TestPushPopLeaBase(unittest.TestCase):
    def test_pop_lea_pointer_to_return_slot_rejected(self):
        body = (hx("4883ec20") + hx("488d5c2420") + hx("8f03")
                + hx("4883c418") + hx("c3"))
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "access_above_entry")
        cb = _manual(elf, body,
                     [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
                      ((0, 0), (4, 32), (9, 32), (11, 24), (15, 0))], 48)
        self.assertEqual(check(elf, cb).code, "access_above_entry")

    def test_pop_lea_pointer_deep_counts_bound(self):
        body = (hx("4883ec20") + hx("488d9c2400ffffff") + hx("8f03")
                + hx("4883c418") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 296)
        self.assertTrue(check(elf, cb).accepted)

    def test_push_lea_pointer_deep_read_counts_bound(self):
        body = (hx("4883ec20") + hx("488d9c2400ffffff") + hx("ff33")
                + hx("4883c428") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 296)
        self.assertTrue(check(elf, cb).accepted)
        cb_bad = _manual(elf, body,
                         [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
                          ((0, 0), (4, 32), (12, 32), (14, 40), (18, 0))], 48)
        self.assertFalse(check(elf, cb_bad).accepted)


class TestLeaProvenancePropagation(unittest.TestCase):
    def test_lea_copy_from_provenance_tracked(self):
        body = (hx("4883ec20") + hx("488d5c24f0") + hx("488d03")
                + hx("488b08") + hx("4883c420") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 56)
        self.assertTrue(check(elf, cb).accepted)

    def test_lea_with_dynamic_index_from_provenance_rejected(self):
        body = (hx("4883ec20") + hx("488d5c24f0") + hx("488d04cb")
                + hx("488b08") + hx("4883c420") + hx("c3"))
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "indexed_stack_access")

    def test_lea_with_constant_index_from_provenance_folds(self):
        body = (hx("4883ec20") + hx("488d5c24f0") + hx("ba02000000")
                + hx("488d0413") + hx("488b08") + hx("4883c420") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        # rbx = rsp-0x10; rax = rbx + 2*1 = rsp-0xe; read depth 32+14+8
        self.assertEqual(cert.functions[0].frame_bound, 54)
        self.assertTrue(check(elf, cb).accepted)


class TestMatcherClobber(unittest.TestCase):
    def test_xchg_other_rbp_extra_write_clobbers_restore(self):
        body = hx("488d4424e0") + hx("4895") + hx("4889c4") + hx("4883c420") + hx("c3")
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "unsupported_dynamic")
        pcs = [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
               ((0, 0), (5, 0), (7, 0), (10, 32), (14, 0))]
        cb = _manual(elf, body, pcs, 32)
        self.assertEqual(check(elf, cb).code, "unsupported_rsp")

    def test_spilled_origin_clobbered_by_other_rbp_extra_write(self):
        body = (hx("4883ec20") + hx("488d4424f0") + hx("4895")
                + hx("4889442410") + hx("488b442410") + hx("4889c4")
                + hx("4883c430") + hx("c3"))
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "unsupported_dynamic")


class TestStackPointerEscapes(unittest.TestCase):
    def _fail(self, body: bytes, cls: str = "stack_ptr_escape"):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls)

    def test_direct_store_rsp_to_nonstack_memory(self):
        body = (hx("4883ec20") + hx("488923") + hx("488b0b")
                + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(body)
        elf = _elf(body)
        pcs = [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
               ((0, 0), (4, 32), (7, 32), (10, 32), (14, 32), (18, 0))]
        cb = _manual(elf, body, pcs, 32)
        self.assertEqual(check(elf, cb).code, "stack_ptr_escape")

    def test_direct_store_rbp_after_mov_rbp_rsp(self):
        body = (hx("4889e5") + hx("4883ec20") + hx("48892f")
                + hx("488b0f") + hx("48898100ffffff") + hx("4883c420") + hx("c3"))
        self._fail(body)

    def test_rmw_cmpxchg_and_xchg_store_stack_pointer(self):
        cmpx = (hx("4883ec20") + hx("48c70300000000") + hx("31c0")
                + hx("480fb123") + hx("488b0b") + hx("48894120")
                + hx("4883c420") + hx("c3"))
        self._fail(cmpx)
        xchg = (hx("4883ec20") + hx("4889e5") + hx("48872b")
                + hx("488b0b") + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(xchg)

    def test_stack_spill_reload_pointer(self):
        lea_spill = (hx("4883ec20") + hx("488d4424f0") + hx("4889442410")
                     + hx("488b4c2410") + hx("488b11") + hx("4883c420") + hx("c3"))
        self._fail(lea_spill)
        rsp_spill = (hx("4883ec20") + hx("4889642410") + hx("488b4c2410")
                     + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(rsp_spill)
        rbp_spill = (hx("4889e5") + hx("4883ec20") + hx("48896c2410")
                     + hx("488b4c2410") + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(rbp_spill)

    def test_push_pop_pointer_transfer(self):
        push_rbp = (hx("4883ec20") + hx("4889e5") + hx("55") + hx("59")
                    + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(push_rbp)
        push_rsp = (hx("4883ec20") + hx("54") + hx("59")
                    + hx("48894120") + hx("4883c420") + hx("c3"))
        self._fail(push_rsp)

    def test_prologue_push_rbp_still_accepted(self):
        body = hx("55") + hx("4889e5") + hx("4883ec20") + hx("48897c2410")
        body += hx("488b5c2408") + hx("4883c420") + hx("5d") + hx("c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


class TestDynamicWitnessShapes(unittest.TestCase):
    def _dyn_cert(self, body: bytes, phi: int = 4096):
        rodata = struct.pack("<Q", 1024) + b"\x00" * 8
        elf = _elf(body, rodata=rodata)
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + len(body) - 2, lo=0, hi=phi)]
        dyn = [dict(pc=MAIN, kind="scope", max_delta=phi,
                    witness="rodata_const", source=PTR_SLOT)]
        return elf, _manual(elf, body, pcs, phi, dynamic=dyn)

    def _body(self, instr: bytes) -> bytes:
        # place PTR_SLOT relative to the instruction end (MAIN + len(instr))
        disp = PTR_SLOT - (MAIN + len(instr))
        return instr[:-4] + struct.pack("<i", disp) + hx("ebfe")

    def test_transformed_rsp_loads_not_witnessed(self):
        for instr in (hx("f20f38f12500000000"),   # crc32 rsp, [rip+slot]
                      hx("f2480f38f12500000000"),  # crc32 rsp64, [rip+slot]
                      hx("480f38f02500000000"),    # movbe rsp, [rip+slot]
                      hx("668b2500000000")):       # mov sp, [rip+slot]
            body = self._body(instr)
            elf, cb = self._dyn_cert(body)
            v = check(elf, cb)
            self.assertFalse(v.accepted, instr.hex())
            self.assertEqual(v.code, "dynamic_witness", instr.hex())
            ins = decode_one(body[:len(instr)], 0, MAIN)
            self.assertNotEqual(ins.form, "mov_rsp_mem_rip", instr.hex())

    def test_plain_full_width_rsp_rip_load_still_witnessed(self):
        for instr in (hx("488b2500000000"), hx("8b2500000000")):
            body = self._body(instr)
            elf, cb = self._dyn_cert(body)
            self.assertTrue(check(elf, cb).accepted, instr.hex())
            self.assertEqual(decode_one(body[:len(instr)], 0, MAIN).form,
                             "mov_rsp_mem_rip")


class TestWindowAndProbePolicy(unittest.TestCase):
    def test_window_bypass_via_rbp_breaking_fallback(self):
        body = (hx("488dac2400e0ffff") + hx("31c0") + hx("488d6500")
                + hx("4881c400200000") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        v = check(elf, cb)
        self.assertFalse(v.accepted)
        self.assertEqual(v.code, "window_exceeded")

    def test_window_bypass_rbp_matched_restore(self):
        # lea rbp,[rsp-0x2000]; jmp next (incoming target clears tracked gap);
        # lea rax,[rbp]; mov rsp,rax; add rsp,0x2000; ret
        body = (hx("488dac2400e0ffff") + hx("eb00") + hx("488d4500")
                + hx("4889c4") + hx("4881c400200000") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        v = check(elf, cb)
        self.assertFalse(v.accepted)
        self.assertEqual(v.code, "window_exceeded")

    def test_explicit_probe_missing_on_rbp_restore_positive_disp(self):
        body = (hx("488dac2400efffff") + hx("488d8500010000")
                + hx("4889c4") + hx("4881c400100000") + hx("c3"))
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb, "claim").accepted)
        v = check(elf, cb, "explicit")
        self.assertFalse(v.accepted)
        self.assertEqual(v.code, "probe_missing")
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0, probe_policy="explicit")
        self.assertEqual(cm.exception.cls, "probe")


if __name__ == "__main__":
    unittest.main()
