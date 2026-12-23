"""Lexer, parser and syntactic validation for the closed budget grammar.

Grammar (p0-budget-interface.md section 2, Unicode operators only):

    T ::= numeral | param | w(FunctionId) | ( T ) | T + T | T * numeral
        | numeral * T | param * w(FunctionId) | w(FunctionId) * param | T - T
    F ::= T ≤ T | T < T | T ≥ T | F ∧ F | F → F

Restrictions enforced here:
  * only ``w(FunctionId)`` is a function symbol; tactic tokens are rejected
    anywhere in the input (``E_TACTIC``);
  * products are numeral scaling or a single parameter times a single weight
    symbol (optionally scaled by a numeral as ``c * (x * w(f))``); there are
    no parameter×parameter, weight×weight, or other non-numeral nested products;
  * ``<`` appears only in requires-scope antecedents (left of ``→``, or in a
    requires predicate parsed with :func:`parse_requires`);
  * subtraction is accepted in obligations/requires here only and is
    guard-checked after parsing/normalisation (see ``normalize.py``); a bare
    term may never contain subtraction.
  * weight symbols are not allowed in requires predicates (parameters only).

Precedence (fixed by this prototype, the source document leaves it implicit):
``*`` binds tighter than ``+``/``-``; ``∧`` binds tighter than ``→``; ``→`` is
right-associative; ``+``, ``-`` and ``*`` are left-associative.  Parentheses
group terms only, not formulas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .errors import (
    BudgetError,
    E_BAD_FUNCTION_ID,
    E_CHAINED_COMPARISON,
    E_EMPTY_INPUT,
    E_EXPECTED_FORMULA,
    E_EXPECTED_TERM,
    E_NEGATIVE_LITERAL,
    E_NESTED_PRODUCT,
    E_NUMERAL_RANGE,
    E_PARAM_PRODUCT,
    E_STRICT_LT_OUTSIDE_ANTECEDENT,
    E_TACTIC,
    E_TRAILING_INPUT,
    E_UNCLOSED_PAREN,
    E_UNEXPECTED_CHAR,
    E_UNEXPECTED_TOKEN,
    E_UNGUARDED_SUB,
    E_UNKNOWN_FUNCTION,
    E_UNKNOWN_PARAM,
    E_UNSUPPORTED_OP,
    E_WEIGHT_NOT_ALLOWED,
    E_WEIGHT_PRODUCT,
)

#: Upper bound on input numerals, parameter values and weights: all must be < 2^64.
MAX_BOUND = 1 << 64


# --------------------------------------------------------------------------- AST


@dataclass(frozen=True)
class Num:
    value: int


@dataclass(frozen=True)
class Param:
    name: str


@dataclass(frozen=True)
class Weight:
    fid: int


@dataclass(frozen=True)
class Add:
    left: "Term"
    right: "Term"


@dataclass(frozen=True)
class Sub:
    left: "Term"
    right: "Term"


@dataclass(frozen=True)
class Mul:
    left: "Term"
    right: "Term"


Term = Num | Param | Weight | Add | Sub | Mul


@dataclass(frozen=True)
class Cmp:
    op: str  # '≤' | '<' | '≥'
    left: Term
    right: Term


@dataclass(frozen=True)
class And:
    parts: tuple["Formula", ...]


@dataclass(frozen=True)
class Imp:
    ante: "Formula"
    cons: "Formula"


Formula = Cmp | And | Imp


# ----------------------------------------------------------------------- lexer

TACTIC_TOKENS = frozenset(
    {
        "omega",
        "simp",
        "rfl",
        "refl",
        "induction",
        "decide",
        "norm_num",
        "linarith",
        "nlinarith",
        "ring",
        "subst",
        "exact",
        "apply",
        "intro",
        "intros",
        "cases",
        "rcases",
        "unfold",
        "rewrite",
        "rw",
        "by",
        "trivial",
        "assumption",
        "aesop",
        "grind",
        "sorry",
        "admit",
        "tactic",
    }
)
UNSUPPORTED_FUNCS = frozenset({"max", "min", "div", "mod", "pow", "abs"})

_OP_CHARS = frozenset("+-*()≤<≥∧→")
_BAD_CHARS = frozenset("=≠/%^&|,;:[]{}.~!?")


@dataclass(frozen=True)
class _Tok:
    kind: str  # 'NUM' | 'IDENT' | 'OP' | 'EOF'
    text: str
    pos: int
    value: int = 0


def _is_ident_start(ch: str) -> bool:
    return ch == "_" or ch.isalpha()


def _is_ident_continue(ch: str) -> bool:
    return ch == "_" or ch.isalnum()


def _lex(source: str) -> list[_Tok]:
    toks: list[_Tok] = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch.isspace():
            i += 1
            continue
        if "0" <= ch <= "9":
            j = i
            while j < n and "0" <= source[j] <= "9":
                j += 1
            if j < n and _is_ident_start(source[j]):
                raise BudgetError(
                    E_UNEXPECTED_CHAR,
                    f"malformed numeral starting at '{source[i:j + 2]}'",
                    i,
                )
            text = source[i:j]
            value = int(text)
            if value >= MAX_BOUND:
                raise BudgetError(E_NUMERAL_RANGE, f"numeral {text} must be < 2^64", i)
            toks.append(_Tok("NUM", text, i, value))
            i = j
            continue
        if _is_ident_start(ch):
            j = i + 1
            while j < n and _is_ident_continue(source[j]):
                j += 1
            name = source[i:j]
            if name in TACTIC_TOKENS:
                raise BudgetError(
                    E_TACTIC,
                    f"tactic token '{name}' is not part of the closed budget grammar",
                    i,
                )
            if name == "_":
                raise BudgetError(
                    E_UNEXPECTED_TOKEN,
                    "wildcard '_' is not a named parameter",
                    i,
                )
            toks.append(_Tok("IDENT", name, i))
            i = j
            continue
        if ch in _OP_CHARS:
            if ch == "<" and i + 1 < n and source[i + 1] == "=":
                raise BudgetError(
                    E_UNSUPPORTED_OP, "'<=' is not in the closed grammar; use '≤'", i
                )
            if ch == "-" and i + 1 < n and source[i + 1] == ">":
                raise BudgetError(
                    E_UNSUPPORTED_OP, "'->' is not in the closed grammar; use '→'", i
                )
            toks.append(_Tok("OP", ch, i))
            i += 1
            continue
        if ch == ">":
            if i + 1 < n and source[i + 1] == "=":
                raise BudgetError(
                    E_UNSUPPORTED_OP, "'>=' is not in the closed grammar; use '≥'", i
                )
            raise BudgetError(
                E_UNSUPPORTED_OP, "'>' is not in the closed grammar; use '≥'", i
            )
        if ch in _BAD_CHARS:
            hints = {"&": "use '∧'", "=": "equality is not in the closed grammar"}
            hint = hints.get(ch, "")
            msg = f"unsupported character {ch!r}"
            if hint:
                msg += f" ({hint})"
            code = E_UNSUPPORTED_OP if ch in "=≠/%^" else E_UNEXPECTED_CHAR
            raise BudgetError(code, msg, i)
        if ch == "−":
            raise BudgetError(
                E_UNEXPECTED_CHAR, "Unicode minus is not accepted; use ASCII '-'", i
            )
        raise BudgetError(E_UNEXPECTED_CHAR, f"unexpected character {ch!r}", i)
    toks.append(_Tok("EOF", "", n))
    return toks


# ---------------------------------------------------------------------- parser


class _Parser:
    def __init__(self, toks: list[_Tok]) -> None:
        self.toks = toks
        self.i = 0

    def peek(self) -> _Tok:
        return self.toks[self.i]

    def advance(self) -> _Tok:
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def at_op(self, text: str) -> bool:
        tok = self.peek()
        return tok.kind == "OP" and tok.text == text

    def _describe(self, tok: _Tok) -> str:
        return "end of input" if tok.kind == "EOF" else f"'{tok.text}'"

    # -- formula -----------------------------------------------------------

    def parse_formula(self) -> Formula:
        if self.peek().kind == "EOF":
            raise BudgetError(E_EMPTY_INPUT, "empty obligation", 0)
        formula = self.parse_implication()
        tok = self.peek()
        if tok.kind != "EOF":
            if tok.kind == "OP" and tok.text in ("≤", "<", "≥"):
                raise BudgetError(
                    E_CHAINED_COMPARISON,
                    "chained comparisons are not in the closed grammar",
                    tok.pos,
                )
            raise BudgetError(
                E_TRAILING_INPUT,
                f"unexpected trailing token {self._describe(tok)}",
                tok.pos,
            )
        return formula

    def parse_implication(self) -> Formula:
        left = self.parse_conjunction()
        if self.at_op("→"):
            self.advance()
            right = self.parse_implication()
            return Imp(left, right)
        return left

    def parse_conjunction(self) -> Formula:
        parts = [self.parse_comparison()]
        while self.at_op("∧"):
            self.advance()
            parts.append(self.parse_comparison())
        if len(parts) == 1:
            return parts[0]
        return And(tuple(parts))

    def parse_comparison(self) -> Formula:
        left = self.parse_term()
        tok = self.peek()
        if not (tok.kind == "OP" and tok.text in ("≤", "<", "≥")):
            raise BudgetError(
                E_EXPECTED_FORMULA,
                f"expected a comparison operator (≤, <, ≥), found {self._describe(tok)}",
                tok.pos,
            )
        op = self.advance().text
        right = self.parse_term()
        tok = self.peek()
        if tok.kind == "OP" and tok.text in ("≤", "<", "≥"):
            raise BudgetError(
                E_CHAINED_COMPARISON,
                "chained comparisons are not in the closed grammar",
                tok.pos,
            )
        return Cmp(op, left, right)

    # -- term --------------------------------------------------------------

    def parse_term(self) -> Term:
        return self.parse_additive()

    def parse_additive(self) -> Term:
        left = self.parse_multiplicative()
        while self.peek().kind == "OP" and self.peek().text in ("+", "-"):
            op = self.advance().text
            right = self.parse_multiplicative()
            left = Add(left, right) if op == "+" else Sub(left, right)
        return left

    def parse_multiplicative(self) -> Term:
        left = self.parse_primary()
        while self.at_op("*"):
            self.advance()
            right = self.parse_primary()
            left = Mul(left, right)
        return left

    def parse_primary(self) -> Term:
        tok = self.peek()
        if tok.kind == "EOF":
            raise BudgetError(E_EXPECTED_TERM, "unexpected end of input, expected a term", tok.pos)
        if tok.kind == "NUM":
            self.advance()
            return Num(tok.value)
        if tok.kind == "IDENT":
            name = tok.text
            if name in TACTIC_TOKENS:  # already rejected by _lex; kept defensively
                raise BudgetError(
                    E_TACTIC,
                    f"tactic token '{name}' is not part of the closed budget grammar",
                    tok.pos,
                )
            self.advance()
            if name == "w":
                if not self.at_op("("):
                    raise BudgetError(
                        E_BAD_FUNCTION_ID,
                        "weight symbol must be applied to a concrete FunctionId: w(0)",
                        tok.pos,
                    )
                self.advance()
                idt = self.peek()
                if idt.kind != "NUM":
                    raise BudgetError(
                        E_BAD_FUNCTION_ID,
                        "w(...) requires a concrete decimal numeral FunctionId",
                        idt.pos,
                    )
                self.advance()
                if not self.at_op(")"):
                    t = self.peek()
                    raise BudgetError(
                        E_UNEXPECTED_TOKEN,
                        f"expected ')' after w({idt.value}), found {self._describe(t)}",
                        t.pos,
                    )
                self.advance()
                return Weight(idt.value)
            if self.at_op("("):
                if name in UNSUPPORTED_FUNCS:
                    raise BudgetError(
                        E_UNSUPPORTED_OP,
                        f"function '{name}' is not in the closed grammar",
                        tok.pos,
                    )
                raise BudgetError(
                    E_UNKNOWN_FUNCTION,
                    f"unknown function '{name}'; only w(FunctionId) is allowed",
                    tok.pos,
                )
            if name in UNSUPPORTED_FUNCS:
                raise BudgetError(
                    E_UNSUPPORTED_OP, f"'{name}' is not in the closed grammar", tok.pos
                )
            return Param(name)
        if tok.kind == "OP" and tok.text == "(":
            self.advance()
            inner = self.parse_term()
            t = self.peek()
            if t.kind == "OP" and t.text in ("≤", "<", "≥", "∧", "→"):
                raise BudgetError(
                    E_UNEXPECTED_TOKEN,
                    "parenthesized formulas are not in the closed grammar "
                    f"(found '{t.text}' inside parentheses)",
                    t.pos,
                )
            if t.kind == "EOF":
                raise BudgetError(E_UNCLOSED_PAREN, "unclosed '('", tok.pos)
            if not (t.kind == "OP" and t.text == ")"):
                raise BudgetError(
                    E_UNEXPECTED_TOKEN,
                    f"expected ')' to close term, found {self._describe(t)}",
                    t.pos,
                )
            self.advance()
            return inner
        if tok.kind == "OP" and tok.text == "-":
            nxt = self.toks[self.i + 1] if self.i + 1 < len(self.toks) else self.toks[-1]
            if nxt.kind == "NUM":
                raise BudgetError(
                    E_NEGATIVE_LITERAL, "negative literals are not ℕ", tok.pos
                )
            raise BudgetError(
                E_UNEXPECTED_TOKEN, "unexpected '-': unary minus is not allowed", tok.pos
            )
        if tok.kind == "OP" and tok.text == ")":
            raise BudgetError(E_EXPECTED_TERM, "unexpected ')'", tok.pos)
        raise BudgetError(
            E_UNEXPECTED_TOKEN, f"unexpected token {self._describe(tok)}", tok.pos
        )


# ------------------------------------------------------------------ validation


def validate_term(t: Term) -> None:
    """Enforce the closed product restrictions of p0-budget-interface §2."""
    if isinstance(t, (Num, Param, Weight)):
        return
    if isinstance(t, (Add, Sub)):
        validate_term(t.left)
        validate_term(t.right)
        return
    if isinstance(t, Mul):
        if isinstance(t.left, Num):
            validate_term(t.right)
            return
        if isinstance(t.right, Num):
            validate_term(t.left)
            return
        if isinstance(t.left, Param) and isinstance(t.right, Weight):
            return
        if isinstance(t.left, Weight) and isinstance(t.right, Param):
            return
        if isinstance(t.left, Param) and isinstance(t.right, Param):
            raise BudgetError(
                E_PARAM_PRODUCT,
                "parameter × parameter products are not allowed",
            )
        if isinstance(t.left, Weight) and isinstance(t.right, Weight):
            raise BudgetError(
                E_WEIGHT_PRODUCT, "w(f) × w(g) products are not allowed"
            )
        raise BudgetError(
            E_NESTED_PRODUCT,
            "only 'c * (x * w(f))' is allowed for a parameter×weight product; "
            "no other non-numeral product nesting is permitted",
        )
    raise AssertionError(f"unhandled term node: {t!r}")


def validate_formula(f: Formula, in_antecedent: bool = False) -> None:
    if isinstance(f, Cmp):
        validate_term(f.left)
        validate_term(f.right)
        if f.op == "<" and not in_antecedent:
            raise BudgetError(
                E_STRICT_LT_OUTSIDE_ANTECEDENT,
                "'<' is only allowed in a requires-scope antecedent (left of '→')",
            )
        return
    if isinstance(f, And):
        for part in f.parts:
            validate_formula(part, in_antecedent)
        return
    if isinstance(f, Imp):
        validate_formula(f.ante, True)
        validate_formula(f.cons, False)
        return
    raise AssertionError(f"unhandled formula node: {f!r}")


# ---------------------------------------------------------------- inspection


def _term_walk(t: Term) -> Iterable[Term]:
    yield t
    if isinstance(t, (Add, Sub, Mul)):
        yield from _term_walk(t.left)
        yield from _term_walk(t.right)


def _formula_walk(f: Formula) -> Iterable[Formula]:
    yield f
    if isinstance(f, And):
        for p in f.parts:
            yield from _formula_walk(p)
    elif isinstance(f, Imp):
        yield from _formula_walk(f.ante)
        yield from _formula_walk(f.cons)


def term_params(t: Term) -> set[str]:
    return {n.name for n in _term_walk(t) if isinstance(n, Param)}


def term_weights(t: Term) -> set[int]:
    return {n.fid for n in _term_walk(t) if isinstance(n, Weight)}


def formula_params(f: Formula) -> set[str]:
    out: set[str] = set()
    for node in _formula_walk(f):
        if isinstance(node, Cmp):
            out |= term_params(node.left) | term_params(node.right)
    return out


def formula_weights(f: Formula) -> set[int]:
    out: set[int] = set()
    for node in _formula_walk(f):
        if isinstance(node, Cmp):
            out |= term_weights(node.left) | term_weights(node.right)
    return out


def term_contains_sub(t: Term) -> bool:
    return any(isinstance(n, Sub) for n in _term_walk(t))


def formula_contains_sub(f: Formula) -> bool:
    for node in _formula_walk(f):
        if isinstance(node, Cmp) and (
            term_contains_sub(node.left) or term_contains_sub(node.right)
        ):
            return True
    return False


def check_term_scope(t: Term, scope: Iterable[str]) -> None:
    allowed = set(scope)
    unknown = sorted(term_params(t) - allowed)
    if unknown:
        raise BudgetError(
            E_UNKNOWN_PARAM,
            "parameter(s) not in scope: " + ", ".join(unknown),
        )


def check_formula_scope(f: Formula, scope: Iterable[str]) -> None:
    allowed = set(scope)
    unknown = sorted(formula_params(f) - allowed)
    if unknown:
        raise BudgetError(
            E_UNKNOWN_PARAM,
            "parameter(s) not in scope: " + ", ".join(unknown),
        )


# --------------------------------------------------------------- public API


def parse_term(source: str, scope: Iterable[str] | None = None) -> Term:
    """Parse a closed budget term.  A bare term may not contain subtraction."""
    toks = _lex(source)
    p = _Parser(toks)
    if p.peek().kind == "EOF":
        raise BudgetError(E_EMPTY_INPUT, "empty term", 0)
    term = p.parse_term()
    tok = p.peek()
    if tok.kind != "EOF":
        raise BudgetError(
            E_TRAILING_INPUT,
            f"unexpected trailing token {p._describe(tok)}",
            tok.pos,
        )
    validate_term(term)
    if term_contains_sub(term):
        raise BudgetError(
            E_UNGUARDED_SUB,
            "subtraction requires a syntactic guard in an obligation; "
            "a bare term carries no guard",
        )
    if scope is not None:
        check_term_scope(term, scope)
    return term


def _parse_formula_tokens(source: str) -> Formula:
    toks = _lex(source)
    p = _Parser(toks)
    return p.parse_formula()


def parse_obligation(source: str, scope: Iterable[str] | None = None) -> Formula:
    """Parse a closed obligation formula (guard check happens in normalize.py)."""
    formula = _parse_formula_tokens(source)
    validate_formula(formula)
    if scope is not None:
        check_formula_scope(formula, scope)
    return formula


def parse_requires(source: str, scope: Iterable[str] | None = None) -> Formula:
    """Parse a requires predicate: parameters only, ``<`` allowed throughout.

    A requires predicate is the parameter/antecedent scope under which side
    conditions are checked (``∀ x ⊨ requires. Side(...)``).  Weight symbols are
    rejected because ``w`` belongs to obligations/side conditions only.
    """
    formula = _parse_formula_tokens(source)
    validate_formula(formula, in_antecedent=True)
    weights = formula_weights(formula)
    if weights:
        ids = ", ".join(str(w) for w in sorted(weights))
        raise BudgetError(
            E_WEIGHT_NOT_ALLOWED,
            f"weight symbol(s) w({ids}) are not allowed in a requires predicate",
        )
    if scope is not None:
        check_formula_scope(formula, scope)
    return formula


def parse_expr(source: str, kind: str) -> Term | Formula:
    """Parse ``kind`` in {'term', 'obligation', 'requires'}."""
    if kind == "term":
        return parse_term(source)
    if kind == "obligation":
        return parse_obligation(source)
    if kind == "requires":
        return parse_requires(source)
    raise ValueError(f"unknown expression kind: {kind!r}")


def detect_kind(source: str) -> str:
    """Auto-detect term vs obligation by presence of formula-only operators."""
    return "obligation" if any(c in source for c in "≤<≥∧→") else "term"
