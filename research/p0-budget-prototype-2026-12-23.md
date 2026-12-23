# P0 canonical budget prototype — report (2026-12-23)

Status: working Python 3.13 prototype at [`../prototype/budget/`](../prototype/budget/).
Stdlib only. Not the Rattle/AnTT integration and not a claim about the absent P0
implementation; every ambiguity below is marked `[check]` against P0's eventual format.

## Files

| File | Lines | Role |
|---|---:|---|
| `prototype/budget/budget/errors.py` | 53 | `BudgetError` + stable code constants (incl. `E_OVERFLOW`, `E_UNDERFLOW`) |
| `prototype/budget/budget/parser.py` | 673 | lexer, AST, parser, product/tactic/`<` scope validation |
| `prototype/budget/budget/normalize.py` | 433 | term/formula normal forms, guard rule, canonical text |
| `prototype/budget/budget/hashing.py` | 152 | SHA-256 over canonical text; canonical φ table and `phi_hash` |
| `prototype/budget/budget/evaluator.py` | 169 | checked ℕ evaluation (< 2^64), obligation checking |
| `prototype/budget/budget/cli.py` | 322 | `python -m budget canon|hash|check|table-hash` |
| `prototype/budget/tests/test_budget.py` | 285 | 27 `unittest` tests |
| `prototype/budget/examples/toy_phi.json` | 8 | toy weight table |
| `prototype/budget/README.md` | — | usage, grammar, ambiguities, limitations |

The first four modules were started by an earlier agent; `evaluator.py`, `cli.py`,
`__init__.py`, `__main__.py`, the tests, README, and this report were finished after that
agent's run was lost to a host spawn failure. One normalizer bug was found by the tests and
fixed: `_subtract_maps` iterated frozen `(coeff, atom)` pairs as `(atom, coeff)`; it now
takes the atom→coefficient maps directly.

## Verification

### Tests

Command (from `prototype/budget/`):

```powershell
python -m unittest discover -s tests
```

Output (exit 0):

```text
...........................
----------------------------------------------------------------------
Ran 27 tests in 0.907s

OK
exit=0
```

What the 27 tests cover:

- **Thresholds:** P0 `w(0)+w(1) ≤ B` passes at 96, fails at 95 and 64; P1 112/111;
  P3 conjunction 104/103; P2 per-`x` (`x < 256 → w(0)+x*w(3)+w(3) ≤ B`) at `x=3`:
  B=192 pass, 191 fail; the round-0 counterexample `x=1, B=96` fails.
- **Universal P2:** the same obligation passes for every `x` in `0..255` at B=8256, fails
  at B=8255 and `x=255`; the `--domain x=0..300` CLI loop checks 256 points and counts 45
  vacuous (requires false).
- **Canonical forms:** `w(0)+2 → 2 + w(0)`; `1 + x*w(3) + 1 + w(0) → 2 + w(0) + x*w(3)`;
  `2*(w(1)+x) → 2 * x + 2 * w(1)`; `(x+1)-1` eliminates to `x`; `≥` becomes `≤`; `sub`
  atoms sorted last.
- **Guards:** guard after the subtraction in a conjunction accepted; implication-antecedent
  guard accepted and scoped into the conclusion; consequent-only guard rejected
  (`E_UNGUARDED_SUB`); wrong guard rejected; bare-term subtraction rejected.
- **Grammar rejections:** `x*x`, `w(0)*w(1)`, `2*(x*y)` products; `omega`, `sorry`;
  `max(x)`, `mod(x)`, `x <= 1`; top-level `x < 3`; chained comparisons; `x = 3`;
  `f(0)`, `w(x)`; scope violation.
- **Hashes:** canonical commutativity; `phi_hash` equal for dict/pairs/parsed JSON,
  changes under `reachable=[0]`; malformed/duplicate/boolean/negative φ entries rejected;
  missing reachable id rejected.
- **Evaluator:** missing binding (`E_BINDING`), missing φ entry (`E_PHI_MISSING`),
  2^63+2^63 overflow (`E_OVERFLOW`), negative parameter (`E_PARAM_RANGE`).
- **CLI:** `canon`, `check` pass/fail exit codes, `--domain`/`--requires` vacuity counting,
  grammar error exit 2 with code on stderr, `table-hash`.

### CLI examples

```text
> python -m budget canon --term "1 + w(0) + x * w(3) + 1"
2 + w(0) + x * w(3)

> python -m budget table-hash --phi examples/toy_phi.json
canonical: [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]
phi_hash: 936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e

> python -m budget check --obligation "w(0) + x * w(3) + w(3) ≤ B" --requires "x < 256" --domain x=0..255 --params B=8256 --phi examples/toy_phi.json
obligation: w(0) + w(3) + x * w(3) ≤ B
checked: 256, vacuous: 0
result: PASS
exit=0

> python -m budget check --obligation "w(0) + w(1) ≤ B" --params B=95 --phi examples/toy_phi.json
obligation: w(0) + w(1) ≤ B
checked: 1, vacuous: 0
result: FAIL
  valuation: {"B": 95}
  fails: w(0) + w(1) ≤ B
exit=1
```

Note: to keep the CLI usable, `main()` reconfigures stdout/stderr to UTF-8 with
`errors="replace"`; JSON output is ASCII-escaped.

## Ambiguities in `p0-budget-interface.md` resolved here (`[check]`)

1. **Precedence** was implicit: fixed `*` > `+`/`-`, `∧` > `→`, `→` right-associative,
   `+`/`-`/`*` left-associative.
2. **Formula parentheses** are absent from §2's grammar; parser accepts only term
   parentheses, so `(A → B) → C` is rejected as `E_UNEXPECTED_TOKEN`. Right-nesting works.
3. **Canonical monomial order** puts constants first; matches the §3 list. `sub(...)` atoms
   are a fifth kind sorted last by operand canonical text.
4. **Subtraction elimination:** apart from the zero/as-equal case, the prototype eliminates
   when every monomial of the subtrahend is covered coefficient-wise; otherwise it builds a
   `sub(a, b)` atom. The §3 draft allows either "eliminate or guarded atom"; this choice
   must be reconciled with P0's serializer.
5. **Strict `<` scope:** accepted anywhere in an implication antecedent, rejected at top
   level and in consequents (`E_STRICT_LT_OUTSIDE_ANTECEDENT`).
6. **`phi_hash` serialization:** SHA-256 of compact UTF-8 JSON pair list
   `[[id,weight],...]` sorted by `FunctionId`; the §3 draft text did not fix a byte format.
7. **Universal side conditions** are checked by explicit domain enumeration
   (`--domain x=0..255`), not automatic ∀-elimination over parameter types.

## Limitations / remaining gaps

- Prototype only: no Rattle/AnTT import, no P0 frontend, no `STACK-BOUNDED` manifest wiring.
- The parser rejects formula parentheses and function-style `max/min`; if P0 needs nested
  formula grouping, extend `parse_primary`/`parse_formula`.
- `check` over a large domain is naive Cartesian enumeration (capped at 1,000,000 points);
  it does not use interval/symbolic reasoning to prove ∀x.
- `sub` atoms are evaluated directly with a runtime underflow check; the syntactic guard is
  still required by normalization, so underflow indicates a caller bypassing the checker.
- No signed 64-bit flag; the prototype rejects values ≥ 2^64 rather than checking a target
  arithmetic width.
- Hashing is not yet verified against `STACK-BOUNDED.md`'s `phi_hash` (no real manifest).
