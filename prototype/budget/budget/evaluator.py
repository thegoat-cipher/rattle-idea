"""Checked evaluation of normalized budget terms and obligations.

All values are natural numbers below 2^64.  Overflow and underflow are
rejections, not wraparound.  Evaluation never mutates its inputs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .errors import (
    BudgetError,
    E_BINDING,
    E_OVERFLOW,
    E_PARAM_RANGE,
    E_PHI_MISSING,
    E_UNDERFLOW,
)
from .normalize import (
    NF,
    NFAnd,
    NFAtom,
    NFFormula,
    NFImp,
    canon_nf_formula,
    canon_nf_term,
    nf_formula_params,
    nf_formula_weights,
)
from .parser import MAX_BOUND


def validate_params(params: Mapping[str, int]) -> dict[str, int]:
    out: dict[str, int] = {}
    for name, value in params.items():
        if not isinstance(name, str) or not name:
            raise BudgetError(E_BINDING, f"invalid parameter name {name!r}")
        if isinstance(value, bool) or not isinstance(value, int):
            raise BudgetError(E_BINDING, f"parameter {name}: value must be an integer")
        if value < 0 or value >= MAX_BOUND:
            raise BudgetError(
                E_PARAM_RANGE, f"parameter {name}={value} must be in [0, 2^64)"
            )
        out[name] = value
    return out


def _checked(value: int, what: str) -> int:
    if value < 0:
        raise BudgetError(E_UNDERFLOW, f"{what} is negative")
    if value >= MAX_BOUND:
        raise BudgetError(E_OVERFLOW, f"{what} exceeds 2^64-1")
    return value


def eval_term(nf: NF, weights: Mapping[int, int], params: Mapping[str, int]) -> int:
    """Evaluate a normalized term under φ and a parameter valuation."""
    total = 0
    for coeff, atom in nf:
        kind = atom[0]
        if kind == "const":
            # The coefficient of a constant atom is the constant itself.
            contribution = coeff
        elif kind == "param":
            name = atom[1]
            if name not in params:
                raise BudgetError(E_BINDING, f"no value bound for parameter '{name}'")
            contribution = coeff * params[name]
        elif kind == "weight":
            fid = atom[1]
            if fid not in weights:
                raise BudgetError(E_PHI_MISSING, f"φ has no entry for FunctionId {fid}")
            contribution = coeff * weights[fid]
        elif kind == "pw":
            name, fid = atom[1], atom[2]
            if name not in params:
                raise BudgetError(E_BINDING, f"no value bound for parameter '{name}'")
            if fid not in weights:
                raise BudgetError(E_PHI_MISSING, f"φ has no entry for FunctionId {fid}")
            contribution = coeff * params[name] * weights[fid]
        elif kind == "sub":
            a = eval_term(atom[1], weights, params)
            b = eval_term(atom[2], weights, params)
            if b > a:
                raise BudgetError(
                    E_UNDERFLOW,
                    f"guarded subtraction sub({canon_nf_term(atom[1])}, "
                    f"{canon_nf_term(atom[2])}) is negative at this valuation",
                )
            contribution = coeff * (a - b)
        else:  # pragma: no cover - normalize guarantees atoms
            raise AssertionError(f"unknown atom kind: {kind!r}")
        total += contribution
        if total >= MAX_BOUND:
            raise BudgetError(E_OVERFLOW, "term value exceeds 2^64-1")
    return total


def _holds(atom: NFAtom, weights: Mapping[int, int], params: Mapping[str, int]) -> bool:
    left = eval_term(atom.left, weights, params)
    right = eval_term(atom.right, weights, params)
    if atom.op == "≤":
        return left <= right
    if atom.op == "<":
        return left < right
    raise AssertionError(f"unexpected comparison operator {atom.op!r}")


def failing_atoms(
    nf: NFFormula, weights: Mapping[int, int], params: Mapping[str, int]
) -> list[str]:
    """Canonical texts of the non-vacuous atoms that are false.

    Implication antecedents are checked by value: a false antecedent makes the
    implication hold (vacuous), and the vacuity is reported separately by the
    caller via ``check_with_requires`` when a requires predicate is supplied.
    """
    if isinstance(nf, NFAtom):
        return [] if _holds(nf, weights, params) else [canon_nf_formula(nf)]
    if isinstance(nf, NFAnd):
        out: list[str] = []
        for part in nf.parts:
            out.extend(failing_atoms(part, weights, params))
        return out
    if isinstance(nf, NFImp):
        if failing_atoms(nf.ante, weights, params):
            return []  # antecedent false: implication holds
        return failing_atoms(nf.cons, weights, params)
    raise AssertionError(f"unhandled formula node: {nf!r}")


def check_formula(
    nf: NFFormula, weights: Mapping[int, int], params: Mapping[str, int]
) -> bool:
    return not failing_atoms(nf, weights, params)


def formula_dependencies(nf: NFFormula) -> tuple[set[str], set[int]]:
    """Parameters and FunctionIds a formula mentions."""
    return nf_formula_params(nf), nf_formula_weights(nf)


def require_bindings(nf: NFFormula, params: Mapping[str, int]) -> None:
    missing = sorted(formula_dependencies(nf)[0] - set(params))
    if missing:
        raise BudgetError(
            E_BINDING, "no value bound for parameter(s): " + ", ".join(missing)
        )


def require_weights(nf: NFFormula, weights: Mapping[int, int]) -> None:
    missing = sorted(formula_dependencies(nf)[1] - set(weights))
    if missing:
        raise BudgetError(
            E_PHI_MISSING,
            "φ has no entry for FunctionId(s): " + ", ".join(str(w) for w in missing),
        )


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    failing: tuple[str, ...]


def check_obligation(
    nf: NFFormula, weights: Mapping[int, int], params: Mapping[str, int]
) -> CheckResult:
    validate_params(params)
    require_bindings(nf, params)
    require_weights(nf, weights)
    failing = failing_atoms(nf, weights, params)
    return CheckResult(ok=not failing, failing=tuple(failing))
