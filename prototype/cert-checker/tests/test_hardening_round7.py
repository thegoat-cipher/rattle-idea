"""Round-7 sound hardening: folded spilled-slot restores, widening precision,
and analyzer/checker reject-code audit.

Covers:
  * folded const-index spilled-slot restores: a constant-index folded Neutral
    slot store/reload (resolved by the shared lea resolver to an exact rsp/rbp
    slot) feeds the frame-restore matcher like a StackOp slot, with the same
    canonical slot displacement / width / register / provenance / rbp-gap
    rules; positive rsp-base, folded store+load, rbp-base and intervening
    static rsp-drift programs accept; wrong depth, wrong base, clobbered
    origin, clobbered index, mismatched store register and tampered claims
    reject;
  * component-wise rbp snapping in `_widen_state`: only the component that
    moved is widened (lo downward only on decrease, hi upward only on
    increase), so a stabilized endpoint keeps its exact value; widened states
    remain sound over-approximations; random-state monotonicity/soundness and
    stable/growing loop pins;
  * reject-code audit: tooling/canonical/analyzer/checker new paths use frozen
    CODES only, `parse_job_bytes`/`parse_manifest_bytes` raise only
    `malformed`, and checker verdict codes are always in CODES.
"""

from __future__ import annotations

import ast
import os
import random
import sys
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, rebind
from certcheck.analyzer import (
    AnalyzerFailure, FuncSpec, WIDEN_AFTER, _WIDEN_THRESHOLDS, _widen_down,
    _widen_state, _widen_up, analyze,
)
from certcheck.checker import MAX_PHI, check
from certcheck.decode import decode_region
from certcheck.errors import CODES, Reject
from certcheck.tooling import parse_job_bytes, parse_manifest_bytes

RET = hx("c3")
LEA_RAX_RSP = hx("488d0424")         # lea rax,[rsp]
LEA_RBX_RSP = hx("488d1c24")         # lea rbx,[rsp]
LEA_RBX_RSP_P20 = hx("488d5c2420")   # lea rbx,[rsp+0x20]
LEA_RBX_RSP_P28 = hx("488d5c2428")   # lea rbx,[rsp+0x28]
LEA_RBX_RSP_P18 = hx("488d5c2418")   # lea rbx,[rsp+0x18]
MOV_EDX_0 = hx("48c7c200000000")
MOV_EDX_2 = hx("48c7c202000000")
MOV_EDX_4 = hx("48c7c204000000")
MOV_EDX_ECX = hx("89ca")              # mov edx,ecx (unknown)
MOV_RAX_0 = hx("48c7c000000000")
SUB30 = hx("4883ec30")
SUB40 = hx("4883ec40")
ST_RAX_RSP_P20 = hx("4889442420")    # mov [rsp+0x20],rax
RESTORE_RAX = hx("4889c4")           # mov rsp,rax
LD_RAX_IDX1 = hx("488b0413")         # mov rax,[rbx+rdx*1]
LD_RAX_IDX8 = hx("488b04d3")         # mov rax,[rbx+rdx*8]
ST_RAX_IDX8 = hx("488904d3")         # mov [rbx+rdx*8],rax
ST_RAX_IDX1 = hx("48890413")         # mov [rbx+rdx*1],rax
ST_RDI_IDX1 = hx("48893c13")         # mov [rbx+rdx*1],rdi


def single_elf(body: bytes, span: int = 0x300):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def analyze_ok(self, body: bytes, msg=""):
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb), msg)
        return elf, cert, cb

    def assertAnalyzerFail(self, body: bytes, cls: str, msg=""):
        elf, specs = single_elf(body)
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception


# =========================================================================== folded spilled-slot restores

class TestFoldedSpilledRestore(Base):
    def test_stackop_store_folded_reload_accepts(self):
        # lea rax,[rsp]; sub rsp,0x30; mov [rsp+0x20],rax; lea rbx,[rsp+0x20];
        # mov edx,0; mov rax,[rbx+rdx*1]; mov rsp,rax; ret
        body = (LEA_RAX_RSP + SUB30 + ST_RAX_RSP_P20 + LEA_RBX_RSP_P20
                + MOV_EDX_0 + LD_RAX_IDX1 + RESTORE_RAX + RET)
        elf, cert, cb = self.analyze_ok(body, "folded reload")
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 48)
        # origin rax = rsp at depth 0; restore at depth 48 returns to depth 0
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (0, 0), (48, 48), (48, 48), (48, 48),
                          (48, 48), (48, 48), (0, 0)])
        # the folded reload resolves to the exact spilled slot (rsp + 0x20)
        ins, err = decode_region(MAIN, body)
        self.assertIsNone(err)
        # tampered claims: one-short frame bound rejected
        bad = rebind(replace(cert, functions=[replace(f, frame_bound=47)]), elf)
        self.assertReject(check(elf, bad), "interval_domain")

    def test_folded_store_and_folded_reload_accepts(self):
        # lea rax,[rsp]; sub rsp,0x40; lea rbx,[rsp]; mov edx,4;
        # mov [rbx+rdx*8],rax; mov rax,[rbx+rdx*8]; mov rsp,rax; ret
        body = (LEA_RAX_RSP + SUB40 + LEA_RBX_RSP + MOV_EDX_4 + ST_RAX_IDX8
                + LD_RAX_IDX8 + RESTORE_RAX + RET)
        elf, cert, cb = self.analyze_ok(body, "folded store+load")
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 64)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (0, 0), (64, 64), (64, 64), (64, 64),
                          (64, 64), (64, 64), (0, 0)])
        bad = rebind(replace(cert, functions=[replace(f, frame_bound=63)]), elf)
        self.assertReject(check(elf, bad), "interval_domain")

    def test_rbp_base_folded_slots_accept(self):
        # push rbp; mov rbp,rsp; sub rsp,0x30; mov rax,rbp; lea rbx,[rbp-0x10];
        # mov edx,2; mov [rbx+rdx*8],rax; mov rax,[rbx+rdx*8]; mov rsp,rax;
        # pop rbp; ret  -> folded slot = rbp-0x10+2*8 = rbp (eff rsp disp 0x30)
        body = (hx("55") + hx("4889e5") + SUB30 + hx("4889e8") + hx("488d5df0")
                + MOV_EDX_2 + ST_RAX_IDX8 + LD_RAX_IDX8 + RESTORE_RAX
                + hx("5d") + RET)
        elf, cert, cb = self.analyze_ok(body, "rbp folded slot")
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 56)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (8, 8), (8, 8), (56, 56), (56, 56),
                          (56, 56), (56, 56), (56, 56), (56, 56), (8, 8),
                          (0, 0)])

    def test_folded_reload_with_intervening_rsp_drift_accepts(self):
        # lea rax,[rsp]; sub rsp,0x30; mov [rsp+0x20],rax; push rbx;
        # lea rbx,[rsp+0x28]; mov edx,0; mov rax,[rbx+rdx*1]; mov rsp,rax; ret
        body = (LEA_RAX_RSP + SUB30 + ST_RAX_RSP_P20 + hx("53")
                + LEA_RBX_RSP_P28 + MOV_EDX_0 + LD_RAX_IDX1 + RESTORE_RAX + RET)
        elf, cert, cb = self.analyze_ok(body, "drift folded reload")
        f = cert.functions[0]
        self.assertEqual(f.frame_bound, 64)
        self.assertEqual([(p.lo, p.hi) for p in f.pcs],
                         [(0, 0), (0, 0), (48, 48), (48, 48), (56, 56),
                          (56, 56), (56, 56), (56, 56), (0, 0)])

    def test_folded_reload_wrong_depth_unmatched(self):
        # spill rsp+0x20 but folded reload reads rsp+0x18+2*8 = rsp+0x28
        body = (LEA_RAX_RSP + SUB30 + ST_RAX_RSP_P20 + LEA_RBX_RSP_P18
                + MOV_EDX_2 + LD_RAX_IDX1 + RESTORE_RAX + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "wrong depth")

    def test_folded_reload_wrong_base_unmatched(self):
        # rbp slot store at [rbp-8] (eff rsp disp 0x30-8 = 0x28), folded reload
        # from rsp+0x20: canonical slot displacements disagree
        body = (hx("55") + hx("4889e5") + SUB30 + hx("4889e8") + hx("488945f8")
                + LEA_RBX_RSP_P20 + MOV_EDX_0 + LD_RAX_IDX1 + RESTORE_RAX
                + hx("5d") + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "wrong base")

    def test_folded_reload_rbp_without_gap_unmatched(self):
        # rbp provenance base with rbp overwritten (gap reset): folded reload
        # has no known canonical slot; rejected conservatively
        body = (hx("4889e8") + hx("488d5df8") + MOV_EDX_0 + LD_RAX_IDX1
                + RESTORE_RAX + RET)
        e = self.assertAnalyzerFail(body, "fp_unknown", "rbp Top gap")
        self.assertEqual(e.at, (0, MAIN + 3 + 4 + 7))

    def test_clobbered_origin_value_unmatched(self):
        # mov rax,0 overwrites the stack-pointer origin before the spill
        body = (LEA_RAX_RSP + SUB30 + MOV_RAX_0 + hx("4889442420")
                + LEA_RBX_RSP_P20 + MOV_EDX_0 + LD_RAX_IDX1 + RESTORE_RAX + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "clobbered origin")

    def test_clobbered_index_register_not_folded(self):
        # mov edx,0 then mov edx,5 kills the folded index constant
        body = (LEA_RAX_RSP + SUB30 + ST_RAX_RSP_P20 + LEA_RBX_RSP_P20
                + MOV_EDX_0 + MOV_EDX_ECX + LD_RAX_IDX1 + RESTORE_RAX + RET)
        e = self.assertAnalyzerFail(body, "indexed_stack_access", "killed const index")
        ins, _ = decode_region(MAIN, body)
        self.assertEqual(e.at, (0, ins[-3].pc))

    def test_folded_store_wrong_register_unmatched(self):
        # spill rdi but reload rax and restore rsp from rax
        body = (LEA_RAX_RSP + SUB40 + LEA_RBX_RSP + MOV_EDX_0 + ST_RDI_IDX1
                + LD_RAX_IDX1 + RESTORE_RAX + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "store reg mismatch")

    def test_folded_store_overlapping_slot_between_store_and_load_unmatched(self):
        # two folded stores to the same slot; the closer store's register
        # differs from the reloaded register
        body = (LEA_RAX_RSP + SUB40 + LEA_RBX_RSP + MOV_EDX_0 + ST_RAX_IDX1
                + ST_RDI_IDX1 + LD_RAX_IDX1 + RESTORE_RAX + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "overlapping store")

    def test_unfolded_stackop_reload_register_mismatch_stays_unmatched(self):
        # store rax, reload rcx, restore from rcx: store/reload register mismatch
        body = (LEA_RAX_RSP + SUB30 + ST_RAX_RSP_P20 + LEA_RBX_RSP_P20
                + MOV_EDX_0 + hx("488b0c13") + hx("4889cc") + RET)
        self.assertAnalyzerFail(body, "unsupported_dynamic", "register mismatch")


# =========================================================================== widening refinement

class TestWidenRound7(Base):
    def test_component_wise_rbp_snapping_keeps_stable_endpoint(self):
        # only rbp hi grew: lo stays exact 100 instead of widening down to 64
        self.assertEqual(_widen_state((8, 8, (100, 100)), (8, 164, (100, 164))),
                         (8, 256, (100, 256)))
        # only rbp lo moved: hi stays exact 200 instead of widening up to 256
        self.assertEqual(_widen_state((8, 8, (100, 200)), (8, 8, (60, 200))),
                         (8, 8, (0, 200)))
        # rsp lo never widens downward; rsp hi snaps upward only on growth
        self.assertEqual(_widen_state((16, 16, (8, 8)), (16, 24, (8, 8))),
                         (16, 64, (8, 8)))
        self.assertEqual(_widen_state((16, 16, None), (16, 24, None)),
                         (16, 64, None))

    def test_widen_state_sound_over_approximation(self):
        # widened state always contains the joined state component-wise and
        # preserves the unchanged components exactly
        for cur, new in (((8, 8, (8, 8)), (8, 520, (0, 600))),
                         ((8, 8, (100, 100)), (8, 164, (100, 164))),
                         ((8, 8, (100, 200)), (8, 8, (60, 200))),
                         ((0, 0, None), (0, 8, None)),
                         ((8, 264, (120, 120)), (8, 300, (100, 180)))):
            w = _widen_state(cur, new)
            self.assertLessEqual(w[0], new[0])
            self.assertGreaterEqual(w[1], new[1])
            if new[2] is None:
                self.assertIsNone(w[2])
            else:
                self.assertLessEqual(w[2][0], new[2][0])
                self.assertGreaterEqual(w[2][1], new[2][1])
            # unchanged rbp endpoints are preserved exactly
            if cur[2] is not None and new[2] is not None:
                if new[2][0] == cur[2][0]:
                    self.assertEqual(w[2][0], new[2][0])
                if new[2][1] == cur[2][1]:
                    self.assertEqual(w[2][1], new[2][1])
            if new[1] == cur[1]:
                self.assertEqual(w[1], new[1])
            self.assertEqual(w[0], new[0])

    def test_widen_state_fixed_point_and_random_soundness(self):
        rng = random.Random(0x57A7E7)
        for _ in range(400):
            lo = rng.randrange(0, 64)
            hi = lo + rng.randrange(0, 64)
            rlo = rng.randrange(0, 200)
            rhi = rlo + rng.randrange(0, 200)
            cur = (lo, hi, (rlo, rhi))
            nlo = max(0, lo - rng.randrange(0, 64))
            nhi = hi + rng.randrange(0, 600)
            nrlo = max(0, rlo - rng.randrange(0, 200))
            nrhi = rhi + rng.randrange(0, 600)
            new = (nlo, nhi, (nrlo, nrhi))
            w = _widen_state(cur, new)
            self.assertLessEqual(w[0], nlo)
            self.assertGreaterEqual(w[1], nhi)
            self.assertLessEqual(w[2][0], nrlo)
            self.assertGreaterEqual(w[2][1], nrhi)
            # widened values are either untouched or on the ladder
            if w[1] != nhi:
                self.assertIn(w[1], _WIDEN_THRESHOLDS)
            if w[2][0] != nrlo:
                self.assertIn(w[2][0], (0,) + _WIDEN_THRESHOLDS)
            if w[2][1] != nrhi:
                self.assertIn(w[2][1], _WIDEN_THRESHOLDS)
            # widening a state already at fixed ladder points is idempotent
            if w == cur:
                self.assertEqual(_widen_state(w, new), w)
            self.assertEqual(_widen_state(cur, cur), cur)

    def test_widen_helpers_unchanged_ladder(self):
        self.assertEqual(WIDEN_AFTER, 64)
        self.assertEqual(_WIDEN_THRESHOLDS[-1], MAX_PHI)
        self.assertEqual(_widen_up(65), 256)
        self.assertEqual(_widen_down(100), 64)
        self.assertEqual(_widen_state((8, 8, (8, 8)), (8, 520, (0, 600))),
                         (8, 1024, (0, 1024)))

    def test_stable_loops_still_exact_and_growing_loops_reject(self):
        # stable push/pop loop converges to exact claims (no widening artifacts)
        body = hx("31c9" "50" "48ffc1" "5a" "4883f90a" "7cf5" "c3")
        elf, cert, cb = self.analyze_ok(body, "stable loop")
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (8, 8), (8, 8), (0, 0), (0, 0), (0, 0)])
        # growing sub loop still widens to MAX_PHI and rejects
        grow = hx("4883ec08" "48ffc1" "4883f90a" "7cf3" "c3")
        e = self.assertAnalyzerFail(grow, "interval", "growing loop")
        self.assertIn("MAX_PHI", e.detail)


# =========================================================================== reject-code consistency audit

def _literal_raise_codes(filename: str):
    path = os.path.join(ROOT, "certcheck", filename)
    with open(path, "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    calls = {"Reject", "AnalyzerFailure", "DecodeError", "reject"}
    found = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        fname = fn.id if isinstance(fn, ast.Name) else (
            fn.attr if isinstance(fn, ast.Attribute) else None)
        if fname not in calls or not node.args:
            continue
        arg = node.args[0]
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            found.setdefault(arg.value, set()).add(fname)
    return found


class TestRejectCodeConsistencyRound7(unittest.TestCase):
    def test_tooling_and_canonical_only_raise_malformed(self):
        found = _literal_raise_codes("tooling.py")
        self.assertEqual(set(found), {"malformed"})
        self.assertEqual(found["malformed"], {"Reject"})
        found = _literal_raise_codes("canonical.py")
        self.assertEqual(set(found), {"malformed", "resource_limit"})
        self.assertEqual(found["malformed"], {"Reject"})
        self.assertEqual(found["resource_limit"], {"Reject"})

    def test_checker_and_elf_codes_are_frozen(self):
        for name in ("checker.py", "elf.py"):
            found = _literal_raise_codes(name)
            extras = sorted(c for c in found if c not in CODES)
            self.assertEqual(extras, [], name)
            self.assertTrue(all("Reject" in calls for calls in found.values()), name)

    def test_analyzer_failure_classes_are_frozen_or_declared_analyzer_only(self):
        from test_hardening_round3 import ANALYZER_ONLY_CLASSES
        found = _literal_raise_codes("analyzer.py")
        extras = set(found) - set(CODES)
        self.assertLessEqual(extras, set(ANALYZER_ONLY_CLASSES),
                             f"unclassified analyzer classes: {extras - set(ANALYZER_ONLY_CLASSES)}")
        self.assertEqual(found.get("malformed", set()), set())
        self.assertTrue(all(found[c] == {"AnalyzerFailure"} for c in extras))
        # no analyzer-only class shadows a frozen checker code
        self.assertFalse(set(ANALYZER_ONLY_CLASSES) & set(CODES))

    def test_verdict_codes_are_always_frozen(self):
        samples = [b"", b"{", b"[]", b"{}", b"null", b"\xff",
                   b'{"format":"rq1-stack-cert/1"}',
                   b'{"format":"x","format":"y"}']
        for cert_bytes in samples:
            v = check(b"", cert_bytes)
            self.assertFalse(v.accepted)
            self.assertIn(v.code, CODES, cert_bytes)

    def test_job_and_manifest_reject_codes_only_malformed(self):
        for data in (b"", b"{", b"[]", b"null", b"{}", b"\xff",
                     b'{"format":"rq1-stack-cert-job/1","format":"x"}',
                     b'{"format":"rq1-stack-cert-manifest/1","format":"x"}'):
            for fn in (parse_job_bytes, parse_manifest_bytes):
                with self.assertRaises(Reject) as cm:
                    fn(data)
                self.assertEqual(cm.exception.code, "malformed",
                                 f"{fn.__name__} {data!r}")
                self.assertIn(cm.exception.code, CODES)


if __name__ == "__main__":
    unittest.main()
