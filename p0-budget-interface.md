# P0 budget interface — canonical budget syntax and weight symbols (D6 reconciliation)

Status: **proposed interface request to the P0 dependency; P0 does not exist as specified
here.** P0 is not present in this repository or in the inspected Rattle tree at `3237c14`.
This note reconciles the P0 interface required by [`design-decisions.md`](design-decisions.md)
D6 with what the M1 AnTT toy actually checks (`m1/rattle/logic/stack/src/ResJudge.antt`,
`Toy.antt`) and with what [`STACK-BOUNDED.md`](STACK-BOUNDED.md) needs to hash (`phi_hash`,
`side_condition_hash`). Everything below marked **[proposed]** is an interface request;
**[check]** marks items that depend on P0's actual format or later M1/post-gate M2 work. Do not read
this document as a claim that P0 accepts any of it.

## 1. What RQ1 needs from P0 (D6 recap)

1. A `stack` clause on function contracts and on `main`'s claim: closed arithmetic over
   **named parameters only**, with `+`, `*` by numerals (and a single parameter times one
   weight symbol — or one parameter times a numeral — in symbolic side conditions; no
   parameter×parameter products), `≤`, explicit `ℕ`, and subtraction only under a syntactic
   `a ≥ b` guard.
2. A distinguished set of **weight symbols** `w(f)` (resolved at link to `φ(f)`) for
   allowance-indexed obligations. If P0 cannot represent weight symbols, the contract clause
   is supplied as an abstract predicate parameter instead and weights stay implicit in the
   proof judgment (a table parameter to the stack logic).
3. Stable canonical serialization so `phi_hash`, budget terms and side conditions are
   hashable in `STACK-BOUNDED` and reproducible across builds.

RQ1 must not re-open trusted frontend/elaboration inside RQ1; P0's status is a `[check]`
dependency.

---

## 2. Closed budget grammar [proposed]

Terms are typed `ℕ`; there are no other types, no coercions, and no untyped numerals.

```text
-- Closed budget term over named parameters
T ::= numeral                        -- decimal ℕ literal (0, 32, 64, 4096, ...)
    | param                          -- named parameter in scope (source input, function param)
    | w(FunctionId)                  -- distinguished weight symbol; FunctionId is a concrete ℕ id
    | ( T )
    | T + T
    | T * numeral                    -- numeral scaling (numeral * T symmetric)
    | numeral * T
    | param * w(FunctionId)          -- one parameter times one weight symbol
    | w(FunctionId) * param
    | T - T                          -- ONLY inside a context carrying syntactic guard a ≥ b
                                     -- with a := minuend, b := subtrahend

-- Obligation / side-condition formula
F ::= T ≤ T
    | T < T                          -- strict comparison; only in requires-scope antecedents (e.g. x < 256)
    | T ≥ T
    | F ∧ F
    | F → F                          -- only for parameter typing side conditions such as x < 256
```

Well-formedness restrictions [proposed]:

- **Named parameters only.** Every `param` is a named parameter in scope: for a function
  contract, one of the function's parameters (or an explicitly bound bound-parameter); for
  `main`, a named input of `requires`. No tactics, no implicits, no unqualified/global names,
  no definitions to unfold.
- **Explicit `ℕ`.** All numerals, parameters, weights, and terms are `ℕ`. No negative
  literals, division, modulo, `max`, exponentiation, or weights on other types.
- **Product restrictions.** Allowed products are (i) numeral scaling of any additive term
  (`c * (a + b)`), and (ii) one parameter times one weight symbol (`x * w(f)`), optionally
  with a numeral coefficient (`c * (x * w(f))`). There are **no** parameter×parameter
  products, no `w(f) * w(g)` products, no parameter×parameter×weight products, and no
  non-numeral product nested inside another product.
- **No unguarded subtraction.** `a - b` may appear only in a clause whose syntax includes
  the guard `a ≥ b` (equivalently `b ≤ a`) covering that occurrence. D6's example is
  `a ≥ b` guard; side conditions prefer rewriting `c ≤ B - w 0` to `w 0 + c ≤ B` under an
  explicit `w 0 ≤ B` guard, avoiding subtraction entirely. Parameter arithmetic in call
  arguments (e.g. P2's `x - 1`) uses the same guard (`x ≥ 1` under `x ≠ 0`).
- **Weight symbols only in obligations/side conditions** (and internal proof clauses). D5:
  user-facing budget expressions use source parameters and closed arithmetic, not `φ`
  names, unless the build tool exposes them; `w(f)` is the symbolic proof's symbol,
  resolved to `φ(f)` at instantiation under `TableAgree(φ, w, p)`.

The grammar deliberately excludes anything that would require a tactic, unification, or
computation during side-condition checking: side conditions are closed `ℕ` arithmetic under
the parameter scope of `requires`. Note `max` is unnecessary: P3's two branches become two
side conditions `w(0) + w(4) ≤ B` and `w(0) + w(5) ≤ B` (conjunction).

### Example side conditions (symbolic shape)

| Case | Symbolic side conditions (over concrete ids 0–5) | Toy literal instantiation (`toy_w`) |
|---|---|---|
| P0 | `w(0) + w(1) ≤ B` (entry guard `w(0) ≤ B` follows) | `96 ≤ B` |
| P1 | `w(0) + w(2) ≤ B` | `112 ≤ B` |
| P2 | `x < 256 → w(0) + x * w(3) + w(3) ≤ B` | `x < 256 → 64 + (x + 1) * 32 ≤ B` |
| P3 | `w(0) + w(4) ≤ B ∧ w(0) + w(5) ≤ B` | `104 ≤ B` (with `w(4) = 40`, `w(5) = 24`) |

`w(f)` in these side conditions is a symbol of a distinguished weight table
`w : FunctionId → ℕ`, not a user parameter. The file-local `w(f)` ids in the toy are
numerals (`FunctionId = ℕ`); for real code the ids are the MIR function ids of `p`, and
`TableAgree(φ, w, p)` restricts agreement to reachable ids `[check]`.

---

## 3. Canonical serialization and hashing [proposed]

Canonicalization must be deterministic and injective on the intended normal form so that
two builds with the same budget/table produce the same bytes (`STACK-BOUNDED` hash chain:
binary → cert → `φ` → symbolic proof → side conditions → manifest).

### 3.1 Term normal form

- Eliminate subtraction after discharging its guard: replace `a - b` (guard `b ≤ a`) by a
  guarded atom `sub(a, b)` only if elimination is impossible, where the canonical
  serialization includes the guard `b ≤ a` together with the atom. Otherwise represent the
  term without `-` (for the call-side rewrite `c ≤ B - w 0` becomes `w 0 + c ≤ B`).
- Expand numeral scaling over `+` into a sum of monomials with numeral coefficients; drop
  `+ 0`, drop `* 1`, flatten nested `+`, and merge repeated monomials by adding coefficients.
- A monomial is one of: `c` (constant), `c * x` (parameter), `c * w(i)` (weight), or
  `c * x * w(i)`. Coefficients are decimal numerals `≥ 1`.
- Sort monomials by a fixed total order, e.g. constants first, then parameter-only by
  parameter name (lexicographic UTF-8), then weight-only by ascending `FunctionId`, then
  parameter×weight by (parameter name, ascending `FunctionId`).
- Parenthesization/whitespace in the canonical printed form is fixed (e.g. single spaces
  around `+`, `*` written `c * x`); the canonical AST or canonical byte encoding is what is
  hashed, not an arbitrary pretty-print. The exact normal form/ordering is `[check]` against
  P0's actual serializer.

For example, `64 + (x + 1) * 32` has the normal form `64 + 32 + 32 * x` (merged constant
monomials) or `96 + 32 * x`; either deterministic rule is acceptable, but it must be fixed.
Do not rely on this example's exact spelling until aligned with P0.

### 3.2 Weight table `w : FunctionId → ℕ` and table hash

- `FunctionId = ℕ` (`language/src/Syntax.antt`). A finite concrete table `φ` is serialized
  as the sorted list of `[fn_id, bytes]` pairs for reachable functions, matching
  `evaluation-plan.md` §11 `phi_values_sorted`:
  `[[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]` (toy ids shown). Sort ascending by
  `fn_id`, include each reachable id once, values as decimal `ℕ` bytes.
- **`phi_hash`** = SHA-256 over the canonical bytes of that sorted table (e.g. compact
  UTF-8 JSON with no spaces, or a P0 canonical byte encoding `[check]`). It is a hash of
  final-binary-derived `φ`, not of the symbolic proof table. If `φ` is total on all
  `FunctionId`s, normalize to the reachable domain before hashing `[check]` domain with the
  checker/certificate.
- A symbolic weight table `w` is an AnTT function parameter `(w : FunctionId → ℕ)`; its
  symbolic uses `w(i)` are serialized as symbols `w(i)` with concrete decimal ids in side
  conditions. `TableAgree(φ, w, p)` binds those symbols to `φ` on reachable ids; `w` itself
  has no `phi_hash`. The manifest stores the symbolic proof hash
  (`proof_manifest_sha256`) and the instantiated `phi_hash` separately (D5).
- **`side_condition_hash`** = SHA-256 over the canonical serialization of the complete
  ordered/conjoined `Side(w, B, params)` formula (or `Side(φ, B, params)` at the concrete
  instance) together with its parameter scope / canonical claim hash and the `requires`
  predicate it is checked under `[check]`. `side_conditions_ok` records the checked result
  of `∀ x ⊨ requires. Side(φ, B, params(x))`; `side_condition_scope` is
  `"forall x satisfying requires"` (evaluation-plan §11).

---

## 4. `need_f(params)` vs the allowance-indexed clause [proposed]

D4 leaves two contract forms; D6 supplies the closed syntax for them.

1. **Closed input-dependent expression `need_f(params)`.** A function's stack clause
   exposes a closed budget term `need_f : params → T` naming the **additional body allowance
   after `f`'s own frame `w(f)` is paid** (D4's M1 convention). A caller calling `f` with
   arguments `a` needs `w(f) + need_f(a) ≤ m` before the call; the callee body is checked at
   allowance `n = m - w(f)` with `need_f(a) ≤ n`.

2. **Allowance-indexed clause.** A function contract can instead expose the family
   `∀ n. n ≥ need_f(args) → { Allow(n) } body_f(args) { Allow(n) }`. In AnTT this is the
   `ResRow` shape `body : (n : ℕ) → need ≤ n → Res ... n (code f args)`. If the threshold
   cannot be expressed in the closed grammar (e.g. generic code or an abstract bound), the
   clause is supplied as an abstract predicate/ghost parameter rather than a concrete
   `need_f` term.

Root/entry convention (D4): `main`'s caller pays `w(main)`; verified `main` body gets
`Allow(B_root - w(main))`, with root conditions `w(0) ≤ B_root` and
`need_main(args) ≤ B_root - w(main)` (equivalently `w(0) + need_main(args) ≤ B_root` under
the guard). For the toy, `B = B_root`, `ResProof.entry_le` is `w 0 ≤ B` and
`entry_need` (round 1; see §5 note) is pointwise `(row args h).need ≤ B - w 0`.

Weight symbols enter through `need_f`: e.g. P2's recursive need is `need_rec(x) = x * w(3)`
and the call cost is `w(3) + need_rec(x) = x * w(3) + w(3)`. A generic function passes its own
allowance `n` and bound parameters through to callees unchanged (`E10`).

---

## 5. What the AnTT toy actually uses (exact)

The toy is **not** a P0 implementation. It uses literal thresholds and a concrete weight
table, while keeping `w` as a function parameter in the logic shapes. **2026-12-23 update:**
the round-1 library (2026-12-22, 220 declarations; `m1-status.md`) replaced round 0's
single-`args` `ResProof` with the `Admitted`-indexed family below and added `ToyArgs`,
`P2Args`, universal P0/P1/P3 positives, per-`x` P2 plus universal `P2_threshold` at
`B ≥ 8256`, and stored negatives; the rest of the interface shape (below) is unchanged.

- `ResJudge.Res` is indexed by `(w : FunctionId → ℕ) (code : CodeTable)`, function `g`,
  allowance `n : ℕ`, and tree `t`.
- `ResJudge.ResRow (w) (code) (g) (args)` has fields:
  - `need : ℕ` — a single numeral per argument list, **not** a `need_f : List Value → ℕ`
    function; the row itself is indexed by `args : List Value` because toy code tables match
    on argument constructors (`codeP2` matches `Value.int u8 (pos x)`).
  - `body : (n : ℕ) → need ≤ n → Res w code g n (code g args)` — the allowance-indexed
    clause.
- `ResJudge.ResProof (w) (code) (K) (Admitted : List Value → Type 0) (B)` has fields
  (round 1, 2026-12-22; the round-0 single `args` and `row0` fields are gone — 2026-12-23
  update):
  - `entry_le : w 0 ≤ B`;
  - `row : (args : List Value) → Admitted args → ResRow w code 0 args` — a row family for
    every admitted root argument list (`Admitted := ToyArgs` in `Toy.antt`);
  - `entry_need : (args : List Value) → (h : Admitted args) → (row args h).need ≤ B - w 0`
    (subtraction paired with the separate `entry_le` guard premise).
- `ResJudge.Res.d_call` carries:
  - `le : w callee.id ≤ n` (the allowance guard);
  - `spend : Allow T n ⊢ upd (Allow T (n - w callee.id))` (built by `allow_spend T {m=n}
    {w = w callee.id} le`);
  - `callee_ok : Res w code callee.id (n - w callee.id) (code callee.id args)`;
  - `then_ok : (v : Value) → Res w code g n (next v)`.
- `StackMachine.StackStep.calls` gates capacity with `st.used + w callee.id ≤ B`;
  `calls_fault` with `B < st.used + w callee.id`; `returns` with `fr.1 ≤ st.used`.
  `Keep_B` and `StackStep` take `(w : FunctionId → ℕ)`.
- `Toy.antt` fixes the literal table:

  ```text
  toy_w 0 = 64; toy_w 1 = 32; toy_w 2 = 48; toy_w 3 = 32; toy_w 4 = 40; toy_w 5 = 24;
  toy_w _ = 0
  ```

  and proves with concrete thresholds (round 1; see `m1-status.md` for the 220-declaration
  status):
  - `P0 B = ... : 96 ≤ B → ResProof T toy_w codeP0 K_toy ToyArgs B` (`rowP0.need = 32`);
  - `P1 B = ... : 112 ≤ B → ResProof T toy_w codeP1 K_toy ToyArgs B` (`rowP1.need = 48`);
  - `P2 x hx B = ... : x < 256 → 64 + (x + 1) * 32 ≤ B → ResProof T toy_w codeP2 K_toy (P2Args x) B`
    (the per-`x` family under `Admitted := P2Args x`; `rowP2 x .need = 32 + rec_need x`;
    `rec_need zero = zero`, `rec_need (suc k) = 32 + rec_need k`;
    `rec_need_eq : rec_need x ≡ 32 * x`; `entry_need` rewritten with `subst`
    and closed by `omega`). A universal `P2_universal`/`P2_threshold` at `B ≥ 8256` over
    `ToyArgs` also exists (round 1);
  - `P3 B = ... : 104 ≤ B → ResProof T toy_w codeP3 K_toy ToyArgs B` (`rowP3.need = 40`;
    `p3_branch_res` proves both branches at the same `n` from `40 ≤ n`; the 24 branch uses
    `omega`).
- All numeric side conditions in `Toy.antt` are hypotheses/premises `≤` on `ℕ` and `omega`
  goals; there is no `Side` record, no `params` list, no canonical serializer, no
  `phi_hash`/`side_condition_hash`, and no symbolic theorem of the form
  `(w) → Side w B params → ResProof ...` (the `≤` hypotheses are already instantiated
  numerals). `w` remains a parameter in `Res`/`ResProof`/`Keep_B`, so the shapes are
  symbolic, but only `toy_w` is instantiated.

---

## 6. What remains `[check]`

- **P0 existence/format.** P0 is not in this repository or the inspected Rattle tree at
  `3237c14`; whether P0 exists elsewhere, its actual budget-clause surface syntax, whether it
  already produces a canonical serializer, and whether it can represent `stack` clauses at
  all are `[check]`. This document is an interface request, not a claim.
- **Weight symbols in P0.** Whether P0 permits distinguished `w(f)` symbols. Fallback per
  D6: keep them implicit in the proof judgment (a table parameter to the stack logic), let
  P0 handle only user-side numerals/closed expressions, and supply the clause as an abstract
  predicate parameter when the closed grammar suffices. No trusted frontend/elaboration work
  inside RQ1.
- **Canonical form + hashes.** Exact normal-form ordering/spelling, hash input encoding,
  parameter-scope/`requires` binding in `side_condition_hash`, and `φ` domain (reachable ids
  vs total table) must be aligned with the checker/certificate (`L2.agree`, `V`) and with
  `STACK-BOUNDED` §11 fields (`phi_hash`, `side_condition_hash`, `side_conditions_ok`,
  `side_condition_scope`). None is implemented.
- **AnTT encoding of `Side(w, B, params)`.** How symbolic side conditions are represented
  and checked (`Side(w,B,params)` record vs function premises vs obligations list), and the
  mechanized `L1.instantiate : (∀ x ⊨ requires. Side(φ,B,params(x))) ∧ TableAgree(φ,w,p) ⇒`
  concrete instance, remain obligations. The toy only has literal `≤` premises.
- **Subtraction.** Guard syntax/placement for `a - b` in P0, including P2's `x - 1` call
  argument and the preference to rewrite `c ≤ B - w 0` to `w 0 + c ≤ B`; `[check]`.
- **`need_f(params)` exposure.** Whether P0's contract clause is the closed expression
  `need_f(params)` form, the allowance-indexed triple form, or both; and how generic code
  passes bound parameters (`E10`).
- **Optimization/inlining.** `φ` is per final image (post-inlining, D5/E6); `Side(φ,B,params)`
  rechecks per build while the symbolic proof with `w` stays unchanged. The canonical `w`
  table hash/instantiation pipeline is post-gate M2/build-side work.
