"""Normal form, guard checking and canonical serialization (p0-budget-interface §3.1).

Term normal form
----------------
A normal term is a sorted tuple of ``(coefficient, atom)`` pairs with coefficient
>= 1 and a unique atom per pair.  Atoms are:

    ('const',)            constant; coefficient is its value (zero is dropped)
    ('param', name)       c * name
    ('weight', fid)       c * w(fid)
    ('pw', name, fid)     c * name * w(fid)
    ('sub', a_nf, b_nf)   c * sub(a_nf, b_nf)   (guarded subtraction atom)

Sort order: constants, parameter-only (by UTF-8 name), weight-only (by ascending
FunctionId), parameter×weight (by UTF-8 name, ascending FunctionId), then
guarded subtraction atoms (by canonical text of operands).  Coefficients are
already combined; scaling distributes over ``+`` and repeated monomials are
merged.

Subtraction elimination: ``a - b`` is eliminated when the normal forms are
equal (to 0) or when every monomial of ``b`` occurs in ``a`` with a coefficient
no larger than in ``a`` (coefficient-wise subtraction, e.g. ``(x + 1) - 1 = x``).
Otherwise it becomes the guarded atom ``sub(a, b)``.  A syntactic guard
``a ≥ b`` (equivalently ``b ≤ a``) is required in every case, including when
the subtraction is eliminated.

Formula normal form
-------------------
``NFAtom(op, left, right)`` with op in {'≤', '<'}; ``a ≥ b`` is canonicalised to
``b ≤ a``.  ``NFAnd(parts)`` is flattened, de-duplicated and sorted by canonical
text of each conjunct.  ``NFImp(ante, cons)`` is right-associative.

Guard rule
----------
A subtraction ``a - b`` is covered only by a guard ``a ≥ b`` / ``b ≤ a`` whose
operands normalise to the same normal forms, and which is in scope:

  * a subtraction-free conjunct of the same conjunction (``... ∧ a ≥ b``), or
  * an assumption from the antecedent of an enclosing ``→`` (or the antecedent
    formula itself when checking that implication's conclusion).

A guard appearing only in a consequent, or under an implication that is itself
only assumed (``(x ≥ 1 → y ≥ 2) → ...``), does not cover a subtraction.  A bare
term can never carry a subtraction (see parser.parse_term).  ``x - b`` is
evaluated as truncated ℕ subtraction, which agrees with guarded semantics
because the guard is itself part of the checked formula.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

from .errors import (
    BudgetError,
    E_UNGUARDED_SUB,
    E_UNKNOWN_PARAM,
)
from .parser import (
    Add,
    And,
    Cmp,
    Formula,
    Imp,
    Mul,
    Num,
    Param,
    Sub,
    Term,
    Weight,
    formula_contains_sub,
    parse_obligation,
    parse_requires,
    parse_term,
)

#: Normal-form term: tuple of (coefficient, atom).
NF = tuple[tuple[int, tuple], ...]
#: Guard pair: (minuend, subtrahend) in normal form.
Guard = tuple[NF, NF]


# ----------------------------------------------------------------- term NF


def _atom_sort_key(item: tuple[int, tuple]) -> tuple:
    _coeff, atom = item
    kind = atom[0]
    if kind == "const":
        return (0,)
    if kind == "param":
        return (1, atom[1].encode("utf-8"))
    if kind == "weight":
        return (2, atom[1])
    if kind == "pw":
        return (3, atom[1].encode("utf-8"), atom[2])
    if kind == "sub":
        return (
            4,
            canon_nf_term(atom[1]).encode("utf-8"),
            canon_nf_term(atom[2]).encode("utf-8"),
        )
    raise AssertionError(f"unknown atom kind: {kind!r}")


def _freeze(mapping: Mapping[tuple, int]) -> NF:
    items = ((coeff, atom) for atom, coeff in mapping.items() if coeff != 0)
    return tuple(sorted(items, key=_atom_sort_key))


def canon_nf_term(nf: NF) -> str:
    """Canonical printed form of a normal-form term."""
    if not nf:
        return "0"
    parts: list[str] = []
    for coeff, atom in nf:
        kind = atom[0]
        if kind == "const":
            parts.append(str(coeff))
        elif kind == "param":
            parts.append(atom[1] if coeff == 1 else f"{coeff} * {atom[1]}")
        elif kind == "weight":
            body = f"w({atom[1]})"
            parts.append(body if coeff == 1 else f"{coeff} * {body}")
        elif kind == "pw":
            body = f"{atom[1]} * w({atom[2]})"
            parts.append(body if coeff == 1 else f"{coeff} * {body}")
        elif kind == "sub":
            body = f"sub({canon_nf_term(atom[1])}, {canon_nf_term(atom[2])})"
            parts.append(body if coeff == 1 else f"{coeff} * {body}")
        else:  # pragma: no cover
            raise AssertionError(f"unknown atom kind: {kind!r}")
    return " + ".join(parts)


def _scale(mapping: Mapping[tuple, int], c: int) -> dict[tuple, int]:
    if c == 0:
        return {}
    return {atom: coeff * c for atom, coeff in mapping.items()}


def _merge(a: Mapping[tuple, int], b: Mapping[tuple, int]) -> dict[tuple, int]:
    out = dict(a)
    for atom, coeff in b.items():
        out[atom] = out.get(atom, 0) + coeff
    return out


def _subtract_maps(a: Mapping[tuple, int], b: Mapping[tuple, int]) -> dict[tuple, int] | None:
    """Coefficient-wise a - b on atom->coefficient maps; None if a coefficient would go negative."""
    out = dict(a)
    for atom, cb in b.items():
        ca = out.get(atom, 0)
        if ca < cb:
            return None
        out[atom] = ca - cb
    return {atom: coeff for atom, coeff in out.items() if coeff != 0}


def _norm_term_map(t: Term) -> dict[tuple, int]:
    if isinstance(t, Num):
        return {("const",): t.value} if t.value != 0 else {}
    if isinstance(t, Param):
        return {("param", t.name): 1}
    if isinstance(t, Weight):
        return {("weight", t.fid): 1}
    if isinstance(t, Add):
        return _merge(_norm_term_map(t.left), _norm_term_map(t.right))
    if isinstance(t, Mul):
        if isinstance(t.left, Num):
            return _scale(_norm_term_map(t.right), t.left.value)
        if isinstance(t.right, Num):
            return _scale(_norm_term_map(t.left), t.right.value)
        if isinstance(t.left, Param) and isinstance(t.right, Weight):
            return {("pw", t.left.name, t.right.fid): 1}
        if isinstance(t.left, Weight) and isinstance(t.right, Param):
            return {("pw", t.right.name, t.left.fid): 1}
        raise AssertionError("product not validated before normalisation")
    if isinstance(t, Sub):
        ma = _norm_term_map(t.left)
        mb = _norm_term_map(t.right)
        a = _freeze(ma)
        b = _freeze(mb)
        if a == b:
            return {}
        diff = _subtract_maps(ma, mb)
        if diff is not None:
            return diff
        return {("sub", a, b): 1}
    raise AssertionError(f"unhandled term node: {t!r}")


def normalize_term(t: Term) -> NF:
    return _freeze(_norm_term_map(t))


# -------------------------------------------------------------- formula NF


@dataclass(frozen=True)
class NFAtom:
    op: str  # '≤' | '<'
    left: NF
    right: NF


@dataclass(frozen=True)
class NFAnd:
    parts: tuple["NFFormula", ...]


@dataclass(frozen=True)
class NFImp:
    ante: "NFFormula"
    cons: "NFFormula"


NFFormula = NFAtom | NFAnd | NFImp


def canon_nf_formula(f: NFFormula) -> str:
    if isinstance(f, NFAtom):
        return f"{canon_nf_term(f.left)} {f.op} {canon_nf_term(f.right)}"
    if isinstance(f, NFAnd):
        parts = []
        for p in f.parts:
            text = canon_nf_formula(p)
            if isinstance(p, NFImp):
                text = f"({text})"
            parts.append(text)
        return " ∧ ".join(parts)
    if isinstance(f, NFImp):
        ante = canon_nf_formula(f.ante)
        if isinstance(f.ante, NFImp):
            ante = f"({ante})"
        return f"{ante} → {canon_nf_formula(f.cons)}"
    raise AssertionError(f"unhandled formula node: {f!r}")


def _mk_and(parts: Iterable[NFFormula]) -> NFFormula:
    children: list[NFFormula] = []
    for part in parts:
        if isinstance(part, NFAnd):
            children.extend(part.parts)
        else:
            children.append(part)
    uniq: dict[str, NFFormula] = {}
    for child in children:
        uniq.setdefault(canon_nf_formula(child), child)
    ordered = [uniq[key] for key in sorted(uniq)]
    if len(ordered) == 1:
        return ordered[0]
    return NFAnd(tuple(ordered))


def _norm_formula(f: Formula) -> NFFormula:
    if isinstance(f, Cmp):
        left = normalize_term(f.left)
        right = normalize_term(f.right)
        if f.op == "≥":
            return NFAtom("≤", right, left)
        return NFAtom(f.op, left, right)
    if isinstance(f, And):
        return _mk_and(_norm_formula(part) for part in f.parts)
    if isinstance(f, Imp):
        return NFImp(_norm_formula(f.ante), _norm_formula(f.cons))
    raise AssertionError(f"unhandled formula node: {f!r}")


# ---------------------------------------------------------------- guard rule


def _term_subs(t: Term, out: set[Guard]) -> None:
    if isinstance(t, Sub):
        out.add((normalize_term(t.left), normalize_term(t.right)))
        _term_subs(t.left, out)
        _term_subs(t.right, out)
    elif isinstance(t, (Add, Mul)):
        _term_subs(t.left, out)
        _term_subs(t.right, out)


def _fmt_sub(a: NF, b: NF) -> str:
    return f"sub({canon_nf_term(a)}, {canon_nf_term(b)})"


def _guards_from_assumption(nf: NFFormula) -> set[Guard]:
    """Atomic ≤ facts derivable from an assumed formula (no implication lifting)."""
    if isinstance(nf, NFAtom):
        if nf.op == "≤":
            # canonical L ≤ R is the guard R ≥ L (minuend R, subtrahend L)
            return {(nf.right, nf.left)}
        return set()
    if isinstance(nf, NFAnd):
        out: set[Guard] = set()
        for part in nf.parts:
            out |= _guards_from_assumption(part)
        return out
    if isinstance(nf, NFImp):
        return set()
    raise AssertionError(f"unhandled formula node: {nf!r}")


def _checked(f: Formula, avail: frozenset[Guard]) -> NFFormula:
    if isinstance(f, Cmp):
        subs: set[Guard] = set()
        _term_subs(f.left, subs)
        _term_subs(f.right, subs)
        missing = subs - avail
        if missing:
            a, b = sorted(
                missing, key=lambda pair: (canon_nf_term(pair[0]), canon_nf_term(pair[1]))
            )[0]
            raise BudgetError(
                E_UNGUARDED_SUB,
                f"unguarded subtraction {_fmt_sub(a, b)}: add the syntactic guard "
                f"'{canon_nf_term(a)} ≥ {canon_nf_term(b)}' "
                f"(equivalently '{canon_nf_term(b)} ≤ {canon_nf_term(a)}') in scope",
            )
        return _norm_formula(f)

    if isinstance(f, And):
        extra: set[Guard] = set()
        for part in f.parts:
            if not formula_contains_sub(part):
                extra |= _guards_from_assumption(_norm_formula(part))
        allowed = avail | frozenset(extra)
        return _mk_and(_checked(part, allowed) for part in f.parts)

    if isinstance(f, Imp):
        nf_ante = _checked(f.ante, avail)
        nf_cons = _checked(f.cons, avail | frozenset(_guards_from_assumption(nf_ante)))
        return NFImp(nf_ante, nf_cons)

    raise AssertionError(f"unhandled formula node: {f!r}")


def normalize_formula(f: Formula) -> NFFormula:
    """Normalise and enforce the scoped syntactic guard rule for all subtractions."""
    return _checked(f, frozenset())


# --------------------------------------------------------------- inspection


def nf_term_params(nf: NF) -> set[str]:
    out: set[str] = set()
    for _coeff, atom in nf:
        if atom[0] == "param":
            out.add(atom[1])
        elif atom[0] == "pw":
            out.add(atom[1])
        elif atom[0] == "sub":
            out |= nf_term_params(atom[1]) | nf_term_params(atom[2])
    return out


def nf_term_weights(nf: NF) -> set[int]:
    out: set[int] = set()
    for _coeff, atom in nf:
        if atom[0] == "weight":
            out.add(atom[1])
        elif atom[0] == "pw":
            out.add(atom[2])
        elif atom[0] == "sub":
            out |= nf_term_weights(atom[1]) | nf_term_weights(atom[2])
    return out


def _nf_formula_terms(f: NFFormula) -> Iterable[NF]:
    if isinstance(f, NFAtom):
        yield f.left
        yield f.right
    elif isinstance(f, NFAnd):
        for p in f.parts:
            yield from _nf_formula_terms(p)
    elif isinstance(f, NFImp):
        yield from _nf_formula_terms(f.ante)
        yield from _nf_formula_terms(f.cons)


def nf_formula_params(f: NFFormula) -> set[str]:
    out: set[str] = set()
    for term in _nf_formula_terms(f):
        out |= nf_term_params(term)
    return out


def nf_formula_weights(f: NFFormula) -> set[int]:
    out: set[int] = set()
    for term in _nf_formula_terms(f):
        out |= nf_term_weights(term)
    return out


def nf_conjuncts(f: NFFormula) -> tuple[NFFormula, ...]:
    """Flatten a top-level conjunction (one-element tuple for non-conjunctions)."""
    if isinstance(f, NFAnd):
        out: list[NFFormula] = []
        for part in f.parts:
            out.extend(nf_conjuncts(part))
        return tuple(out)
    return (f,)


# ------------------------------------------------------------- high-level API


def load_term(source: str, scope: Iterable[str] | None = None) -> NF:
    """Parse, scope-check (optional), normalise and return a guarantee-free term NF."""
    return normalize_term(parse_term(source, scope=scope))


def load_obligation(source: str, scope: Iterable[str] | None = None) -> NFFormula:
    """Parse, validate, normalise and guard-check an obligation."""
    formula = parse_obligation(source, scope=scope)
    return normalize_formula(formula)


def load_requires(source: str, scope: Iterable[str] | None = None) -> NFFormula:
    """Parse, normalise and guard-check a requires predicate (no weights)."""
    formula = parse_requires(source, scope=scope)
    return normalize_formula(formula)


def canonical_term(source: str, scope: Iterable[str] | None = None) -> str:
    return canon_nf_term(load_term(source, scope=scope))


def canonical_obligation(source: str, scope: Iterable[str] | None = None) -> str:
    return canon_nf_formula(load_obligation(source, scope=scope))


def canonical_requires(source: str, scope: Iterable[str] | None = None) -> str:
    return canon_nf_formula(load_requires(source, scope=scope))
