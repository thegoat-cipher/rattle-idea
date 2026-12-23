"""Tests for the P0 canonical budget prototype."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from budget.errors import (  # noqa: E402
    BudgetError,
    E_BINDING,
    E_CHAINED_COMPARISON,
    E_OVERFLOW,
    E_PARAM_PRODUCT,
    E_PHI_FORMAT,
    E_PHI_MISSING,
    E_STRICT_LT_OUTSIDE_ANTECEDENT,
    E_TACTIC,
    E_UNGUARDED_SUB,
    E_UNSUPPORTED_OP,
    E_WEIGHT_PRODUCT,
)
from budget.evaluator import check_obligation  # noqa: E402
from budget.hashing import (  # noqa: E402
    canonical_table_json,
    hash_obligation,
    hash_term,
    parse_phi_text,
    phi_hash,
)
from budget.normalize import (  # noqa: E402
    canonical_obligation,
    canonical_requires,
    canonical_term,
    load_obligation,
    load_term,
)

TOY_PHI = {0: 64, 1: 32, 2: 48, 3: 32, 4: 40, 5: 24}
TOY_JSON = json.dumps({str(k): v for k, v in TOY_PHI.items()})


def check(source: str, **params: int) -> bool:
    return check_obligation(load_obligation(source), TOY_PHI, params).ok


class ThresholdTests(unittest.TestCase):
    def test_p0(self) -> None:
        self.assertTrue(check("w(0) + w(1) ≤ B", B=96))
        self.assertFalse(check("w(0) + w(1) ≤ B", B=95))
        self.assertFalse(check("w(0) + w(1) ≤ B", B=64))

    def test_p1(self) -> None:
        self.assertTrue(check("w(0) + w(2) ≤ B", B=112))
        self.assertFalse(check("w(0) + w(2) ≤ B", B=111))

    def test_p3(self) -> None:
        self.assertTrue(check("w(0) + w(4) ≤ B ∧ w(0) + w(5) ≤ B", B=104))
        self.assertFalse(check("w(0) + w(4) ≤ B ∧ w(0) + w(5) ≤ B", B=103))

    def test_p2_per_x(self) -> None:
        src = "x < 256 → w(0) + x * w(3) + w(3) ≤ B"
        self.assertTrue(check(src, x=3, B=192))
        self.assertFalse(check(src, x=3, B=191))
        self.assertTrue(check(src, x=0, B=96))
        # x = 1 at B = 96 is the round-0 counterexample: vacuous antecedent at
        # x >= 256, but at x = 1 the implication must fail.
        self.assertFalse(check(src, x=1, B=96))

    def test_p2_universal(self) -> None:
        src = "x < 256 → w(0) + x * w(3) + w(3) ≤ B"
        self.assertTrue(check(src, x=255, B=8256))
        self.assertFalse(check(src, x=255, B=8255))
        for x in range(256):
            self.assertTrue(check(src, x=x, B=8256), msg=f"x={x}")
        # Requires-scope vacuity: x = 256 makes the antecedent false.
        self.assertTrue(check(src, x=256, B=0))

    def test_requires_scope(self) -> None:
        self.assertEqual(canonical_requires("x < 256"), "x < 256")
        req = canonical_requires("x < 256")
        # A requires predicate may not carry weight symbols.
        with self.assertRaises(BudgetError) as ctx:
            canonical_requires("x < w(0)")
        self.assertEqual(ctx.exception.code, "E_WEIGHT_NOT_ALLOWED")
        self.assertEqual(req, "x < 256")


class CanonicalTests(unittest.TestCase):
    def test_term_normal_forms(self) -> None:
        self.assertEqual(canonical_term("w(0) + 2"), "2 + w(0)")
        self.assertEqual(canonical_term("1 + x * w(3) + 1 + w(0)"), "2 + w(0) + x * w(3)")
        self.assertEqual(canonical_term("2 * (w(1) + x)"), "2 * x + 2 * w(1)")
        self.assertEqual(canonical_term("(x * w(3)) * 2"), "2 * x * w(3)")
        self.assertEqual(canonical_term("0 + 0 * w(0)"), "0")
        self.assertEqual(canonical_term("(a + b) + a"), "2 * a + b")

    def test_obligation_normal_forms(self) -> None:
        self.assertEqual(canonical_obligation("x ≥ 1"), "1 ≤ x")
        self.assertEqual(canonical_obligation("w(1) + w(0) ≤ B"), "w(0) + w(1) ≤ B")
        self.assertEqual(
            canonical_obligation("x - 1 ≤ B ∧ x ≥ 1"),
            "1 ≤ x ∧ sub(x, 1) ≤ B",
        )
        self.assertEqual(
            canonical_obligation("(x + 1) - 1 ≤ B ∧ x + 1 ≥ 1"),
            "1 ≤ 1 + x ∧ x ≤ B",
        )
        self.assertEqual(
            canonical_obligation("b ≤ a → a ≥ b"), "b ≤ a → b ≤ a"
        )

    def test_guard_order_and_implication(self) -> None:
        # Guard after the subtraction in a conjunction is accepted.
        canonical_obligation("x - 1 ≤ B ∧ 1 ≤ x")
        # Guard as an implication antecedent is accepted.
        canonical_obligation("x ≥ 1 → x - 1 ≤ B")
        # Right-nested implication: an outer antecedent guard is in scope.
        canonical_obligation("x ≥ 1 → y ≥ 2 → x - 1 ≤ B")
        # A guard in the antecedent of a separate implication does not scope a
        # conjunction outside it: the grammar has no formula parentheses, so
        # the only way to write that is a top-level conjunction.
        with self.assertRaises(BudgetError) as ctx:
            canonical_obligation("x - 1 ≤ B ∧ (x ≥ 1 → y ≥ 2)")
        self.assertEqual(ctx.exception.code, "E_UNEXPECTED_TOKEN")
        # Guard only in the consequent is not in scope.
        with self.assertRaises(BudgetError) as ctx:
            canonical_obligation("x - 1 ≤ B → x ≥ 1")
        self.assertEqual(ctx.exception.code, E_UNGUARDED_SUB)
        # Wrong guard does not cover the subtraction.
        with self.assertRaises(BudgetError) as ctx:
            canonical_obligation("x - 1 ≤ B ∧ x ≥ 2")
        self.assertEqual(ctx.exception.code, E_UNGUARDED_SUB)

    def test_guarded_subtraction_evaluates(self) -> None:
        self.assertTrue(check("x - 1 ≤ B ∧ x ≥ 1", x=3, B=2))
        self.assertFalse(check("x - 1 ≤ B ∧ x ≥ 1", x=3, B=1))


class GrammarRejectionTests(unittest.TestCase):
    def assertCode(self, code: str, source: str, kind: str = "obligation") -> None:
        with self.assertRaises(BudgetError) as ctx:
            if kind == "term":
                load_term(source)
            else:
                load_obligation(source)
        self.assertEqual(ctx.exception.code, code, msg=f"{source!r}: {ctx.exception}")

    def test_products(self) -> None:
        self.assertCode(E_PARAM_PRODUCT, "x * x ≤ B")
        self.assertCode(E_WEIGHT_PRODUCT, "w(0) * w(1) ≤ B")
        self.assertCode(E_PARAM_PRODUCT, "2 * (x * y) ≤ B")

    def test_tactics_and_unsupported(self) -> None:
        self.assertCode(E_TACTIC, "omega")
        self.assertCode(E_TACTIC, "w(0) ≤ B ∧ sorry")
        self.assertCode(E_UNSUPPORTED_OP, "max(x) ≤ B")
        self.assertCode(E_UNSUPPORTED_OP, "x <= 1")
        self.assertCode(E_UNSUPPORTED_OP, "mod(x) ≤ B")

    def test_comparison_rules(self) -> None:
        self.assertCode(E_STRICT_LT_OUTSIDE_ANTECEDENT, "x < 3")
        self.assertCode(E_CHAINED_COMPARISON, "x < 3 ≤ B")
        self.assertCode(E_UNSUPPORTED_OP, "x = 3")

    def test_subtraction_bare_term(self) -> None:
        self.assertCode(E_UNGUARDED_SUB, "x - 1", kind="term")
        self.assertCode(E_UNGUARDED_SUB, "x - 1 ≤ B")

    def test_function_ids(self) -> None:
        self.assertCode("E_UNKNOWN_FUNCTION", "f(0) ≤ B")
        self.assertCode("E_BAD_FUNCTION_ID", "w(x) ≤ B")

    def test_unknown_scope(self) -> None:
        with self.assertRaises(BudgetError) as ctx:
            load_obligation("x ≤ B", scope=["y"])
        self.assertEqual(ctx.exception.code, "E_UNKNOWN_PARAM")


class HashTests(unittest.TestCase):
    def test_hash_stability(self) -> None:
        a = hash_obligation(load_obligation("w(0) + w(1) ≤ B"))
        b = hash_obligation(load_obligation("(w(1)) + (w(0)) ≤ B"))
        self.assertEqual(a, b)
        self.assertEqual(len(a), 64)
        self.assertNotEqual(a, hash_obligation(load_obligation("w(0) ≤ B")))
        self.assertEqual(
            hash_term(load_term("w(0) + w(1)")), hash_term(load_term("w(1) + w(0)"))
        )

    def test_phi_hash(self) -> None:
        pairs = [[0, 64], [1, 32], [2, 48], [3, 32], [4, 40], [5, 24]]
        self.assertEqual(canonical_table_json(TOY_PHI), json.dumps(pairs, separators=(",", ":")))
        self.assertEqual(phi_hash(TOY_PHI), phi_hash(pairs))
        self.assertEqual(phi_hash(TOY_PHI), phi_hash(parse_phi_text(TOY_JSON)))
        self.assertNotEqual(
            phi_hash(TOY_PHI, reachable=[0]), phi_hash(TOY_PHI)
        )
        self.assertEqual(canonical_table_json(TOY_PHI, reachable=[0]), "[[0,64]]")

    def test_phi_validation(self) -> None:
        for bad, code in (
            ([[0, 64], [0, 32]], E_PHI_FORMAT),
            ([[0, True]], E_PHI_FORMAT),
            ([[0, -1]], "E_PHI_RANGE"),
            ("nonsense", E_PHI_FORMAT),
        ):
            with self.assertRaises(BudgetError) as ctx:
                phi_hash(bad)
            self.assertEqual(ctx.exception.code, code)
        with self.assertRaises(BudgetError) as ctx:
            canonical_table_json(TOY_PHI, reachable=[6])
        self.assertEqual(ctx.exception.code, E_PHI_MISSING)


class EvaluatorTests(unittest.TestCase):
    def test_missing_binding_and_phi(self) -> None:
        with self.assertRaises(BudgetError) as ctx:
            check_obligation(load_obligation("w(0) ≤ B"), TOY_PHI, {})
        self.assertEqual(ctx.exception.code, E_BINDING)
        with self.assertRaises(BudgetError) as ctx:
            check_obligation(load_obligation("w(9) ≤ B"), TOY_PHI, {"B": 1})
        self.assertEqual(ctx.exception.code, E_PHI_MISSING)

    def test_overflow(self) -> None:
        phi = {0: (1 << 63)}
        with self.assertRaises(BudgetError) as ctx:
            check_obligation(load_obligation("w(0) + w(0) ≤ B"), phi, {"B": 1})
        self.assertEqual(ctx.exception.code, E_OVERFLOW)

    def test_param_range(self) -> None:
        with self.assertRaises(BudgetError) as ctx:
            check_obligation(load_obligation("x ≤ B"), TOY_PHI, {"x": -1, "B": 1})
        self.assertEqual(ctx.exception.code, "E_PARAM_RANGE")


class CliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["PYTHONPATH"] = ROOT
        return subprocess.run(
            [sys.executable, "-m", "budget", *args],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_canon(self) -> None:
        proc = self.run_cli("canon", "--term", "1 + w(0) + x * w(3) + 1")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "2 + w(0) + x * w(3)")

    def test_check_pass_fail(self) -> None:
        good = self.run_cli(
            "check", "--obligation", "w(0) + w(1) ≤ B", "--params", "B=96",
            "--phi", TOY_JSON, "--json",
        )
        self.assertEqual(good.returncode, 0, good.stderr)
        payload = json.loads(good.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["checked"], 1)
        bad = self.run_cli(
            "check", "--obligation", "w(0) + w(1) ≤ B", "--params", "B=95",
            "--phi", TOY_JSON, "--json",
        )
        self.assertEqual(bad.returncode, 1)
        payload = json.loads(bad.stdout)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["first_failure"]["valuation"], {"B": 95})

    def test_domain_and_requires(self) -> None:
        proc = self.run_cli(
            "check", "--obligation", "w(0) + x * w(3) + w(3) ≤ B",
            "--requires", "x < 256", "--domain", "x=0..255", "--params", "B=8256",
            "--phi", TOY_JSON, "--json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["checked"], 256)
        self.assertEqual(payload["vacuous"], 0)

        proc = self.run_cli(
            "check", "--obligation", "w(0) + x * w(3) + w(3) ≤ B",
            "--requires", "x < 256", "--domain", "x=0..300", "--params", "B=8256",
            "--phi", TOY_JSON, "--json",
        )
        self.assertEqual(proc.returncode, 0)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["checked"], 256)
        self.assertEqual(payload["vacuous"], 45)

    def test_errors_exit_2(self) -> None:
        proc = self.run_cli("check", "--obligation", "x - 1 ≤ B", "--params", "x=2,B=1",
                            "--phi", TOY_JSON)
        self.assertEqual(proc.returncode, 2)
        self.assertIn(E_UNGUARDED_SUB, proc.stderr)
        proc = self.run_cli("canon", "--term", "omega")
        self.assertEqual(proc.returncode, 2)
        self.assertIn(E_TACTIC, proc.stderr)

    def test_table_hash(self) -> None:
        proc = self.run_cli("table-hash", "--phi", TOY_JSON, "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(
            payload["canonical"], "[[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]"
        )
        self.assertEqual(len(payload["phi_hash"]), 64)


if __name__ == "__main__":
    unittest.main()
