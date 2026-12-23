# P0 canonical budget prototype

A self-contained Python 3 (stdlib only) prototype of the closed budget grammar,
normal form, hashing, and side-condition checking described in
[`../../p0-budget-interface.md`](../../p0-budget-interface.md) §2–§3. It is a working
reference implementation for RQ1's `Side(w, B, params)` layer and `phi_hash` — **not** the
Rattle/AnTT integration, and it does not claim to match the (absent) real P0 implementation.

## Layout

| Path | Role |
|---|---|
| `budget/parser.py` | Lexer, AST, parser, syntactic validation (products, `<` scope, tactics, `w(FunctionId)`) |
| `budget/normalize.py` | Normal forms, guarded-subtraction check, canonical serializer |
| `budget/hashing.py` | SHA-256 over canonical bytes; canonical φ table and `phi_hash` |
| `budget/evaluator.py` | Checked `ℕ` evaluation (< 2^64) and obligation checking |
| `budget/cli.py`, `__main__.py` | `python -m budget` CLI |
| `tests/test_budget.py` | `unittest` suite (27 tests) |
| `examples/toy_phi.json` | The toy weight table (`0=64, 1=32, 2=48, 3=32, 4=40, 5=24`) |

## Usage

Run from `prototype/budget/`:

```powershell
python -m budget canon --term "1 + w(0) + x * w(3) + 1"
# 2 + w(0) + x * w(3)

python -m budget canon --obligation "x - 1 ≤ B ∧ x ≥ 1"
# 1 ≤ x ∧ sub(x, 1) ≤ B

python -m budget hash --obligation "w(0) + w(1) ≤ B"

python -m budget table-hash --phi examples/toy_phi.json
# canonical: [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]
# phi_hash: 936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e

python -m budget check --obligation "w(0) + w(1) ≤ B" --params B=96 --phi examples/toy_phi.json
# PASS

python -m budget check --obligation "w(0) + x * w(3) + w(3) ≤ B" `
  --requires "x < 256" --domain x=0..255 --params B=8256 --phi examples/toy_phi.json
# checked: 256, vacuous: 0 -> PASS   (universal P2 threshold)

python -m budget check --obligation "w(0) + w(1) ≤ B" --params B=95 --phi examples/toy_phi.json
# FAIL, exit 1
```

`--phi` accepts a JSON file path, `@path`, or inline JSON. `--json` gives machine-readable
output. Exit codes: `0` pass, `1` obligation false, `2` grammar/scope/table rejection with
`error [CODE]: message` on stderr.

## Grammar and normal form

- Terms: numerals, named parameters, `w(FunctionId)`, parentheses (terms only), `+`,
  numeral scaling `T * numeral` / `numeral * T`, `param * w(id)` / `w(id) * param`, and
  subtraction only under a syntactic guard. Rejected: parameter×parameter, weight×weight,
  other non-numeral nesting, tactics (`omega`, `simp`, …), `max`/`min`/`div`/`mod`/`pow`,
  `<=`/`->`/`>=` spellings, negative literals.
- Obligations: `T ≤ T`, `T < T` (only in a requires antecedent), `T ≥ T`, `∧`, `→`
  (right-associative). There are no formula parentheses.
- Normal form: constants first (the constant's coefficient is its value), then parameters
  (UTF-8 name order), weights (ascending FunctionId), parameter×weight, guarded `sub`
  atoms (sorted by operand canonical text). Coefficients are combined; `+ 0`, `* 1` are
  dropped. `≥` is rewritten to `≤` with swapped operands.
- Subtractions: a subtraction is eliminated when the subtrahend's monomials are covered
  coefficient-wise by the minuend (`(x + 1) - 1 → x`), otherwise it becomes the atom
  `sub(a, b)`. Every subtraction needs a syntactic guard `a ≥ b` / `b ≤ a` in scope: a
  subtraction-free conjunct of the same conjunction, or an assumption from the antecedent
  of an enclosing `→`.
- Hashing: SHA-256 of the UTF-8 canonical text. `phi_hash` is SHA-256 of the compact JSON
  pair list sorted by FunctionId, e.g. `[[0,64],[1,32],...]`.
- Evaluation: all values are natural numbers below 2^64; overflow/underflow are rejections
  (`E_OVERFLOW` / `E_UNDERFLOW`), not wraparound. Requires predicates may not contain
  weight symbols; their parameters are bound by `--params` / `--domain`.

## Ambiguities resolved in the prototype (`[check]` against P0)

1. **Precedence** is fixed as `*` > `+`/`-`, `∧` > `→`, `→` right-associative, `+`/`-`/`*`
   left-associative.
2. **No formula parentheses** (the §2 grammar has none). Right-nesting of `→` is accepted;
   `(A → B) → C` is not expressible.
3. **Canonical monomial order** puts constants first, as implemented; the source lists
   "constants first, then parameter-only, …" and this matches.
4. **`sub` atoms**: kept only when coefficient-wise elimination fails; always sorted after
   the other monomial kinds.
5. **Strict `<` scope**: accepted anywhere inside an antecedent; rejected at top level and
   in consequents.
6. **φ hash format**: sorted compact JSON pair list, not the §3 key/value form; the report
   records this choice.
7. **Universal checks** are explicit domain loops (`--domain x=0..255`), not automatic
   ∀-elimination over a parameter's type.

## Tests

```powershell
python -m unittest discover -s tests -v
```

27 tests pass (thresholds, per-`x` and universal P2, canonical forms, guards, grammar
rejections, hashes, evaluator bounds, CLI exit codes). See
[`../../research/p0-budget-prototype-2026-12-23.md`](../../research/p0-budget-prototype-2026-12-23.md)
for exact output and remaining gaps.
