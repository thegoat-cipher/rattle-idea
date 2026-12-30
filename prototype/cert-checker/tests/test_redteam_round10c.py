"""Adversarial round-10c regression suite (round-10b tree audit).

Hand-built adversarial encodings/ELFs; deterministic, no external tools.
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
from fixtures import MAIN, hx, make_cert_bytes
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check


def _elf(body: bytes, rodata: bytes = b"\x00" * 16):
    return build_elf(text=place_text(0x400, [(MAIN, body)]), rodata=rodata)


def _specs(body: bytes):
    return [FuncSpec(0, MAIN, len(body))]


def _manual(elf: bytes, body: bytes, pcs, phi: int):
    fd = dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=phi, pcs=pcs)
    return make_cert_bytes(elf, [fd])


class TestXchgRbpProvenance(unittest.TestCase):
    def _fail(self, body: bytes, cls: str):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls)

    def test_xchg_rax_rbp_read_uses_rbp_base(self):
        self._fail(hx("4895 488b4808 c3"), "fp_unknown")

    def test_xchg_rax_rbp_store_uses_rbp_base(self):
        self._fail(hx("4895 48894808 c3"), "fp_unknown")

    def test_xchg87_rcx_rbp_read_and_store(self):
        self._fail(hx("4887cd 488b4908 c3"), "fp_unknown")
        self._fail(hx("4887cd 48894908 c3"), "fp_unknown")

    def test_xchg87_rbp_rcx_reversed_fields(self):
        self._fail(hx("4887e9 488b4908 c3"), "fp_unknown")
        self._fail(hx("4887e9 48894908 c3"), "fp_unknown")

    def test_xchg_rex_b_r8_rbp(self):
        self._fail(hx("4987e8 498b5008 c3"), "fp_unknown")
        self._fail(hx("4987e8 49895008 c3"), "fp_unknown")

    def test_xchg32_rbp_still_conservative_control(self):
        body = hx("95 488b4808 c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


class TestRbpSlotTaint(unittest.TestCase):
    def _fail(self, body: bytes, cls: str = "stack_ptr_escape"):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls)

    def test_rbp_reads_saved_rbp_slot(self):
        self._fail(hx("55 4889e5 488b4d00 488b5108 5d c3"))

    def test_rbp_relative_slot_tainted_spill_reload(self):
        self._fail(hx("55 4889e5 4883ec20 488b4c2420 48894df8 "
                      "488b55f8 488b4208 4883c420 5d c3"))

    def test_push_memory_from_rbp_slot(self):
        self._fail(hx("55 4889e5 ff7500 59 488b5108 5d c3"))

    def test_resolved_rbp_provenance_slot_taint(self):
        self._fail(hx("55 4889e5 4883ec20 488b4c2420 488d55f8 "
                      "48890a 488b02 488b5008 4883c420 5d c3"))

    def test_lea_rsp_rbp_keeps_depth_for_slot_tracking(self):
        self._fail(hx("55 4889e5 4883ec20 488b4c2420 488d6500 "
                      "48894df8 488b55f8 488b4208 5d c3"))

    def test_pop_after_lea_rsp_rbp_tainted(self):
        self._fail(hx("55 4889e5 488d6500 59 488b5108 c3"))

    def test_clean_rbp_local_still_accepted(self):
        body = hx("55 4889e5 4883ec20 48894424f8 488b4424f8 "
                  "488b08 4883c420 5d c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


class TestTaintArithmeticLaundering(unittest.TestCase):
    def _fail(self, body: bytes):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "stack_ptr_escape")

    def test_imul_one_and_source_taint(self):
        self._fail(hx("55 488b0c24 486bc901 488b5108 5d c3"))
        self._fail(hx("55 488b0c24 486bd101 488b5208 5d c3"))

    def test_add_sub_dest_and_source_taint(self):
        for op in ("4801d1", "4829d1", "4801ca", "4829ca"):
            self._fail(hx("55 488b0c24 " + op + " 488b5108 5d c3"))
        self._fail(hx("55 488b0c24 4801ca 488b5208 5d c3"))
        self._fail(hx("55 488b0c24 4829ca 488b5208 5d c3"))

    def test_and_xor_zero_shift_rotate_not_neg_preserve_taint(self):
        ops = ("4883e1f0", "4883f100", "48c1e100", "48c1c100",
               "48f7d9", "48f7d1")
        for op in ops:
            self._fail(hx("55 488b0c24 " + op + " 488b5108 5d c3"))
        self._fail(hx("55 488b0c24 4821ca 488b5208 5d c3"))

    def test_cmov_dest_tainted_source_clean(self):
        self._fail(hx("55 488b0c24 31d2 480f45ca 488b5108 5d c3"))

    def test_clean_overwrites_still_accepted(self):
        for op in ("31c9", "4831c9"):
            body = hx("55 488b0c24 " + op + " 488b5108 5d c3")
            elf = _elf(body)
            cert, cb = analyze(elf, _specs(body), 0)
            self.assertTrue(check(elf, cb).accepted)


if __name__ == "__main__":
    unittest.main()
