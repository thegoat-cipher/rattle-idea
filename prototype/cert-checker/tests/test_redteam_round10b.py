"""Adversarial round-10b regression suite (integrated round-10 + red-team tree).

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


class TestXchgProvenanceSwap(unittest.TestCase):
    def _fail(self, body: bytes, cls: str = "stack_ptr_escape"):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls)

    def test_xchg_read_now_resolved(self):
        body = hx("4883ec20 488d4424f0 4887c3 488b0b 4883c420 c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        # rbx = rsp-0x10; [rbx] read depth 32+16+8 = 56
        self.assertEqual(cert.functions[0].frame_bound, 56)
        self.assertTrue(check(elf, cb).accepted)

    def test_xchg_above_entry_store_rejected(self):
        body = hx("4883ec20 488d442430 4887c3 488913 4883c420 c3")
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "access_above_entry")
        # stale phi 32 manual cert must not certify the above-entry store
        pcs = [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
               ((0, 0), (4, 32), (9, 32), (12, 32), (15, 32), (19, 0))]
        cb = _manual(elf, body, pcs, 32)
        self.assertEqual(check(elf, cb).code, "access_above_entry")

    def test_xchg32_kill_is_conservative_control(self):
        body = hx("4883ec20 488d4424f0 488d4c24f0 91 488b0b 4883c420 c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


class TestTransformLoadStoreNotRawMov(unittest.TestCase):
    def _fail_dynamic(self, body: bytes):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, "unsupported_dynamic")
        return elf

    def test_movbe_store_restore_not_matched(self):
        body = hx("4883ec20 488d4424f0 480f38f1442410 488b442410 4889c4 4883c430 c3")
        elf = self._fail_dynamic(body)
        pcs = [dict(pc=MAIN + k, lo=d, hi=d) for k, d in
               ((0, 0), (4, 32), (9, 32), (16, 32), (21, 32), (24, 48), (28, 0))]
        cb = _manual(elf, body, pcs, 48)
        self.assertEqual(check(elf, cb).code, "unsupported_rsp")

    def test_movbe_load_restore_not_matched(self):
        body = hx("4883ec20 488d4424f0 4889442410 480f38f0442410 4889c4 4883c430 c3")
        self._fail_dynamic(body)

    def test_popcnt_imul_cvtsi_load_restores_not_matched(self):
        for h in ("f3480fb8442410", "486b44241001", "f2480f2d442410"):
            body = hx("4883ec20 488d4424f0 4889442410 " + h + " 4889c4 4883c430 c3")
            self._fail_dynamic(body)

    def test_plain_mov_spill_restore_control(self):
        body = hx("4883ec20 488d4424f0 4889442410 488b442410 4889c4 4883c430 c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertEqual(cert.functions[0].frame_bound, 48)
        self.assertTrue(check(elf, cb).accepted)


class TestLeaRspRbpProbeRequired(unittest.TestCase):
    def _bodies(self):
        return (hx("488dac24f0efffff 488d6500 4881c410100000 c3"),
                hx("488dac2400f0ffff 488d6500 4881c400100000 c3"))

    def test_explicit_probe_missing_lea_rsp_rbp(self):
        for body in self._bodies():
            elf = _elf(body)
            cert, cb = analyze(elf, _specs(body), 0)
            self.assertTrue(check(elf, cb).accepted)
            with self.assertRaises(AnalyzerFailure) as cm:
                analyze(elf, _specs(body), 0, probe_policy="explicit")
            self.assertEqual(cm.exception.cls, "probe")
            v = check(elf, cb, probe_policy="explicit")
            self.assertEqual(v.code, "probe_missing")


class TestRbpSpillLaundering(unittest.TestCase):
    def _fail(self, body: bytes, cls: str = "stack_ptr_escape"):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls)

    def test_rbp_nonstack_store_reload(self):
        self._fail(hx("48892b 488b0b 488b5108 c3"))

    def test_push_rbp_pop_other_register(self):
        self._fail(hx("55 59 488b5108 c3"))

    def test_rbp_stack_spill_reload(self):
        self._fail(hx("4883ec20 48892c24 488b4c2400 488b5108 4883c420 c3"))

    def test_push_memory_of_tainted_slot(self):
        self._fail(hx("55 ff3424 59 488b4108 5d c3"))

    def test_xmm_laundering(self):
        self._fail(hx("55 f30f7e0424 660fd603 488b0b 488b5108 5d c3"))
        self._fail(hx("55 488b0c24 660f6ec1 660fd603 488b0b 488b5108 5d c3"))

    def test_cmov_laundering(self):
        self._fail(hx("55 488b0c24 31c0 480f44d1 488b4208 5d c3"))

    def test_normal_prologue_with_arg_read_still_accepted(self):
        body = hx("55 4889e5 4883ec20 488b07 4883c420 5d c3")
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


if __name__ == "__main__":
    unittest.main()
