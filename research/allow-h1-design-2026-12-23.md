# Allow / H1 ghost-cell guard — design investigation (2026-12-23)

Work tree: `D:\rq1-work\draft-allow` (byte copy of `D:\rq1-work\rattle-src\rattle`; copied first). Checker:
`D:\rq1-work\target\debug\antt.exe`. No trusted file under `logic\sep`, `logic\triples`, or
`logic\semantics` was edited; no `axiom`, `postulate`, `opaque`, `sorry`, or `admit` was added. All
checks below use the requested command from `D:\rq1-work\draft-allow`:

```powershell
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

## Verdict

`H1` has two separate parts, and they have different answers.

1. **Free restore is fixable inside `logic\stack`, without axioms or trusted edits.** The exploit in the
   current `Allow.antt` is not a property of every possible `Allow` definition; it is a consequence of
   `Allow T n = variable T 0 whole n`, a single whole cell that `RattleSep.Ghost.change` can rewrite to
   any value. Replacing the single cell by a **pile of whole cells**
   (`Allow T n = each_below n (λ i. variable T i whole zero)`) blocks restore: `change` can only rewrite
   the value of an existing cell at its fixed name, and no trusted law creates new cells out of a pile
   (or out of `emp` without `supply`). The checked draft (`research\drafts\Allow.antt`) keeps the public
   `Allow` / `allow_spend` types identical, makes `allow_spend` consume the `w ≤ m` guard structurally,
   removes the `RattleSep.Ghost` dependency, and still checks:
   `221 declaration(s) admitted, 0 not` (was `220` before adding the private `drop_cells` helper; 126
   dependency modules instead of 137). Against this draft the old restore term
   `change T 0 (m - w) m` is rejected with `TypeMismatch` (exact output below).

2. **A primitive-enforced guarded value cell is impossible in AnTT as-is.** `Table.change` is an
   unconditional field of the trusted `Table` record, `RattleSep.Ghost.change` is a public unconditional
   lemma for every `Table X`, and every definition in `logic\stack` is transparent. Therefore any
   `Allow` whose unfolding is a single `variable T γ whole n` can be restored/inflated by any client that
   imports `RattleSep.Ghost.change`; a wrapper or comment cannot hide it. A primitive conditional update
   would require a trusted `Ghost`/`Table` API change (recorded as a request in §6(c), not done).

What the pile construction does **not** do: it does not make `d_call.spend` load-bearing in the current
inversion/soundness lemmas. `ResJudge.antt:45` and every `Res_at_*`/`res_root` lemma still ignore the
`spend` field; `has_res` is still unproved. That remains a soundness-plan item (§5, fallback (b)).

## 1. Trusted signatures and what they allow

All paths relative to the trusted tree `D:\rq1-work\rattle-src\rattle`; the copy
`D:\rq1-work\draft-allow` is byte-identical for these files.

### `RattleSep.Ghost.change` — `logic\sep\src\Ghost.antt:98-101`

```antt
  pub change : {X : Type 0} (T : Table X) (γ : ℕ) (x y : X)
      → variable T γ whole x ⊢ upd (variable T γ whole y)
  unfolding variable
  change T γ x y = named_change _ _ _ _ λ _ _. becomes
```

Its underlying table axiom is the `change` field of `Table`, `logic\assertions\src\Ghost.antt:33-34`
(record starts at `:19-20`):

```antt
    pub change :
        (r s : Pieces X) → ((i j k : ℕ) → Changes (r i j k) (s i j k)) → owns r ⊢ upd (owns s)
```

and the only value-change constructor is `logic\assertions\src\Shares.antt:24-27`:

```antt
-- Only the owner of a whole cell can change it.
pub data Changes {X : Type 0} : Piece X → Piece X → Type 0 where
  stays : {a : Piece X} → Changes a a
  becomes : {x y : X} → Changes (some (whole, x)) (some (whole, y))
```

`named_change` (`logic\sep\src\Ghost.antt:62-70`) lifts `Changes` pointwise through `named`, and
`change` instantiates every non-empty cell as `becomes`, with **no side condition on `x` or `y`**. There
is no numeric relation, no monotonicity, and no `w ≤ m` premise anywhere in this chain.

`variable` itself, `logic\assertions\src\Ghost.antt:59-60`:

```antt
  -- A share of the variable γ, whose value is x.
  unfoldable pub variable : {X : Type 0} → Table X → ℕ → Share → X → Assertion
  variable T γ q x = named T γ λ _ _. some (q, x)
```

Related laws that do **not** add a numeric guard:

- `halve` (`logic\sep\src\Ghost.antt:74-77`): `variable T γ q x ⊢ variable T γ (half q) x ∗ variable T γ (half q) x`.
- `exclusive` (`:91-96`): `variable T γ whole x ∗ variable T γ q y ⊢ never` — ownership exclusion only.
- `reset` (`:104-113`): needs **both** halves of a cell and sets both halves to any `z`; it is not
  guarded by any numeric relation either.
- `next_name` / `fresh_name` (`:123-138`) create a fresh whole cell only from `supply T blank n`, not
  from an existing allowance.

`upd`, `Assertion`, and `⊢` are transparent records: `logic\assertions\src\Assertion.antt:102-106`
(`upd P = record { at_view = ...BUpd.bupd...; grows = ... }`), `:30-32` (`Assertion { at_view : View → Base;
grows : ... }`), `:34-36` (`P ⊢ Q = record { at_view : (V) → Entails (P.at_view V) (Q.at_view V) }`).
`Resources` is at `:18-20`. Because there is no `opaque`/sealing boundary in AnTT surface modules, any
`Allow` defined as a `variable` cell is unfolded by clients and the imported `change` applies directly.

`each_below` is the trusted finite-product combinator used by the replacement:
`logic\assertions\src\Ghost.antt:62-64`:

```antt
  abbrev pub each_below : ℕ → (ℕ → Assertion) → Assertion
  each_below zero P = emp
  each_below (suc n) P = P n ∗ each_below n P
```

Trusted `each_below` splitting lemmas exist at `logic\sep\src\Places\Runs.antt:49-91`
(`each_split`, `each_join`, `one_below`, `each_cut`, `each_append`, `each_free`, etc.); the final draft
does not import that module (it would add 43 dependency modules) and instead proves its own private
`drop_cells` by recursion on the guard.

## 2. What is derivable with the current `Allow.antt`, and why

With `Allow T n = variable T 0 whole n`, a client derives a restore-like update in one line:

```antt
  restore_probe :
      (T : Table ℕ) {m w : ℕ}
      → Allow T (m - w) ⊢ upd (Allow T m)
  restore_probe T {m} {w} = change T 0 (m - w) m
```

I added this probe to the original `Allow.antt` in the draft copy and checked it. Exact excerpt (exit 0):

```text
logic\stack\src\Allow.antt: 3 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s), 221 declaration(s) admitted, 0 not, with 137 ...
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 221 declaration(s) admitted, 0 not, in 113.76 s
```

The same term proves inflation to any `k : ℕ` (`change T 0 x k`), not just to the previous `m`. The
`w ≤ m` argument of `allow_spend` is never used in its body (`Allow.antt:27` original:
`allow_spend T {m} {w} le = change T 0 m (m - w)`), and `d_call.spend` (`ResJudge.antt:45`) is not
projected by `res_root`, `Res_at_reserve`, `Res_at_call`, `Res_at_call_full`, or `Res_at_choose_zero`
(`Toy.antt:329-521`); those only use `le`. This confirms audit H1.

## 3. Attempted construction: monotone allowance pile

### Definition and spend law (checked draft)

`D:\rq1-work\draft-allow\logic\stack\src\Allow.antt` (also copied to `research\drafts\Allow.antt`):

```antt
mod Allow {𝓁} where
from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌, ◌-◌
from RattleAssertions.Assertion {𝓁} use Assertion, Resources, upd, ◌⊢◌
from RattleAssertions.Ghost {𝓁} use Table, each_below, variable
from RattleAssertions.Shares use whole
from RattleSpecs.Proofs.SepAssertion {𝓁} use along, second, unchanged, ◌⨾◌

mod _ ⦃R : Resources⦄ where
  abbrev pub Allow : Table ℕ → ℕ → Assertion
  Allow T n = each_below n (λ i. variable T i whole zero)

  drop_cells : (P : ℕ → Assertion) (m w : ℕ)
      → w ≤ m
      → each_below m P ⊢ each_below (m - w) P
  drop_cells P m zero le =
    along (λ x. each_below x P) (omega)
  drop_cells P zero (suc w) le = absurd (omega le)
  drop_cells P (suc m) (suc w) le =
    second (P m) ⨾ drop_cells P m w (omega le)
      ⨾ along (λ x. each_below x P) (omega)

  pub allow_spend :
      (T : Table ℕ) {m w : ℕ}
      → w ≤ m
      → Allow T m ⊢ upd (Allow T (m - w))
  allow_spend T {m} {w} le =
    let P : ℕ → Assertion = λ i. variable T i whole zero in
    drop_cells P m w le ⨾ unchanged
```

Why this blocks restore and uses the guard:

- `Allow T m` is the product of `m` whole cells at names `0 .. m-1` (each holding `zero`). It is not a
  single `variable` cell, so `RattleSep.Ghost.change` cannot apply to it as a whole.
- `drop_cells` recurses on `m` and `w`. In the `suc m` / `suc w` case the recursive call needs
  `w ≤ m`, obtained from `le : suc w ≤ suc m` by `omega le`; in the `zero` / `suc w` case `omega le`
  produces `⊥`. Thus the proof term genuinely consumes the guard rather than ignoring it.
- Spending is only weakening: `second (P m)` forgets the top cell; no law strengthens a product or
  introduces a new `variable T i whole zero`. `change` can rewrite the *value* of an existing whole
  cell, but every cell in the target top slice `m - w .. m-1` would still have to exist; changing a
  value cannot change the cell's name or turn `none` into `some (whole, zero)`.
  `Splits` (`to_first`, `to_second`, `in_halves`) and `Changes` (`stays`, `becomes`) are the only
  piece-level constructors; none creates a `some` piece at a fresh name from `none`. `fresh_name`
  requires `supply T blank`, which is not derivable from `Allow`.
- Semantically, in the standard `RattleSep.Proofs.Model` table model there is a ghost state with cells
  `0 .. m-w-1` set to `some (whole, zero)` and names `>= m-w` set to `none`; that state satisfies
  `Allow T (m - w)` but not `Allow T m`. So `Allow T (m-w) ⊢ upd (Allow T m)` is not valid and should
  not be derivable.
- Any holder of `Allow T m` can still derive a weakening to any `k ≤ m` (the same recursion does not
  need the exact `w`; `k = m - w` with `w > m` is `0`, which is harmless). The property that is
  enforced is **no increasing update / no free restore**, not "only the exact `m - w` target is
  reachable".

### Check outputs

First pile attempt using trusted `RattleSep.Places.Runs.each_cut` instead of local `drop_cells`
checked with `Allow.antt` 2 declarations admitted and the library at 220 declarations admitted, 0 not,
but it pulled in 180 dependency modules (vs 137). Replaced by the local `drop_cells` above to avoid
importing the heavy `Places.Runs` dependency.

Final draft, exact requested command (exit 0):

```text
logic\stack\src\Allow.antt: 3 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 81 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 56 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:11:44: warning: 6 names that this file's `use` lines bring in are used by nothing in it: `Invocation`, `Room`, `Allow` and 3 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 77 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s), 221 declaration(s) admitted, 0 not, with 126 module(s) of its dependencies (126 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1166 kernel item(s) of this library or of what it reaches; each task was allowed 32GiB of values (--memory-limit; the default is 8GiB)
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 221 declaration(s) admitted, 0 not, in 9.25 s
```

`ResJudge.antt` and `Toy.antt` are unchanged; `Toy.antt` still constructs every `d_call` via
`allow_spend T {m = n} {w = ...} h`, so the public surface type is unchanged and the toy compiles
through `P0`–`P3`, thresholds, negatives and `HasRes`.

### Restore probe against the pile

Added temporarily to the draft `Allow.antt` (with the old `change` import restored):

```antt
  restore_attempt :
      (T : Table ℕ) {m w : ℕ}
      → Allow T (m - w) ⊢ upd (Allow T m)
  restore_attempt T {m} {w} = change T 0 (m - w) m
```

Exact check excerpt (exit 1):

```text
logic\stack\src\Allow.antt:50:31: TypeMismatch: in `restore_attempt`: expected type `Allow T (m - w) ⊢ upd (Allow T m)`, but this has type `variable T 0 0 (m - w) ⊢ upd (variable T 0 0 m)`
logic\stack\src\Allow.antt:47:3: note: the last of 3 trial runs of this declaration was refused too. (in `restore_attempt`)
logic\stack\src\Allow.antt: 3 declaration(s) admitted, 1 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s) (1 with errors), 221 declaration(s) admitted, 1 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1231 kernel item(s) of this library or of what it reaches; each task was allowed 32GiB of values (--memory-limit; the default is 8GiB)
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 1 with errors, 221 declaration(s) admitted, 1 not, in 12.93 s
```

(A second natural route, building the missing top slice with `each_free`/`each_append`, is blocked at
its base case: it needs `emp ⊢ variable T i whole zero`, which has no trusted introduction without
`supply`. The semantic countermodel above is the general argument.)

### Bound-tag variant (considered, rejected)

`Allow T B n = variable T 0 whole n ∗ truth₁ (n ≤ B)` was considered. It blocks the symbolic
`Allow T (m - w) ⊢ Allow T m` term (since `m ≤ B` is not implied by `m - w ≤ B`), but the variable
component can still be changed by `change` to any `k` for which the client has `k ≤ B`; for concrete
or initial values (e.g. `k = B - 64`, proved by `omega`) restore to a much larger allowance is
derivable. It is strictly weaker than the pile and was not put in the draft.

## 4. Recommended design

Adopt the pile for `Allow` (`research\drafts\Allow.antt`), and make the accounting load-bearing in the
soundness plan, not only in the ghost algebra. Concretely:

### 4.1 Keep `Allow` as the checked pile; keep `allow_spend` as the public move

```antt
abbrev pub Allow : Table ℕ → ℕ → Assertion
Allow T n = each_below n (λ i. variable T i whole zero)

pub allow_spend :
    (T : Table ℕ) {m w : ℕ}
    → w ≤ m
    → Allow T m ⊢ upd (Allow T (m - w))
```

This is the smallest fix for the "free restore" half of H1: no new axiom, no trusted edit, no
`RattleSep.Ghost` import, and the old restore term no longer typechecks.

### 4.2 Add a split/rejoin pair for restore-with-saved-frame (proposed; not in the checked draft)

The checked draft's `spend` is a pure weakening; a program logic that literally consumes it at a call
cannot recover the caller's full `Allow n` on return. The linear way to restore is to **keep the top
`w` cells as a caller frame** and rejoin them on return. Concrete signatures:

```antt
-- The top `w` cells of a budget whose active part is `k` (cells k .. k+w-1).
abbrev Top : Table ℕ → ℕ → ℕ → Assertion
Top T k w = each_below w (λ j. variable T (k + j) whole zero)

pub allow_split :
    (T : Table ℕ) {m w : ℕ}
    → w ≤ m
    → Allow T m ⊢ upd (Allow T (m - w) ∗ Top T (m - w) w)

pub allow_rejoin :
    (T : Table ℕ) {k w : ℕ}
    → Allow T k ∗ Top T k w ⊢ Allow T (k + w)
```

`allow_split` is `each_cut (m - w) w P` after transporting `m` to `(m - w) + w` with `omega le`;
`allow_rejoin` is `each_append k w P`. (Both `each_cut` and `each_append` are public in
`logic\sep\src\Places\Runs.antt:77-87`; they can also be copied locally if importing the whole
`Places.Runs` dependency is undesirable.) `Top` is the saved residual: it is produced by the split,
kept by the caller across the callee, and consumed by `allow_rejoin`; without holding it, the caller
cannot rebuild the higher cells. This keeps the "no free restore" property while making return-time
restoration derivable from the saved frame rather than from an unconditional update.

### 4.3 `d_call.spend`, `ResProof`, and the soundness plan

- **`d_call.spend` (`ResJudge.antt:45`)** — in the checked draft its type is unchanged
  (`Allow T n ⊢ upd (Allow T (n - w callee.id))`) and it is still ignored by every current
  `Res_at_*`/`res_root` lemma. To make it load-bearing, strengthen it to the split form (keeping the
  same field name/arity so existing `d_call` patterns need no change in shape):

  ```antt
  (spend : Allow T n ⊢ upd (Allow T (n - w callee.id)
                               ∗ Top T (n - w callee.id) (w callee.id)))
  ```

  and replace the `Toy.antt` call sites' `allow_spend T ... le` with the corresponding
  `allow_split T ... le` term (same arguments; `allow_split` already returns the `upd` product).
  The alternative is to leave `spend` as weakening and add a separate `save` field; adding a field
  changes the `d_call` pattern arity in `Toy.antt` and is more churn.

- **`ResProof` (`ResJudge.antt:62-67`)** — H1 does not force a type change: `entry_le : w 0 ≤ B`,
  `row`, and `entry_need` remain. The soundness proof should derive the root split
  `Allow T B ⊢ upd (Allow T (B - w 0) ∗ Top T (B - w 0) (w 0))` from `entry_le` (via `allow_split`)
  and keep the `Top` slice as the root caller frame; the derivation's body allowance is
  `B - w 0`, matching `entry_need`. `ResProof` still needs the audit's independent R1–R4 repairs
  (`RequiresToy`/args binding, per-argument family or per-args `Keep_B`, `InToy`, `ResFuel`, `K`
  content) before `has_res` can be stated; H1 is orthogonal to those.

- **Soundness plan (`step_match` / `has_res`, audit f.4 Stages 3–6)** — add a residual field to the
  caller context (in `ResCtx`/`MatchState`, alongside `Credit`) carrying `Top T (n - w) w` for each
  active call, or generalize `MatchState`'s allowance invariant to `Allow T n ∗ saved-shells`:
  - at `calls`, use `spend`/`allow_split` to produce `Allow T (n - w) ∗ Top ...`; pass
    `Allow T (n - w)` to the callee and push `Top` in the context; the machine's guard
    `st.used + w callee.id ≤ B` follows from `le : w callee.id ≤ n` and `Credit` (`used + n = B`);
  - at `returns`, pop the saved `Top` and apply `allow_rejoin` back to `Allow T n`; the machine's
    `fr.1 ≤ st.used` supplies the arithmetic, and the continuation `then_ok` is at `n`;
  - at `calls_fault`, the same `Credit` + `le` arithmetic contradicts `over : B < st.used + w callee.id`;
  - at `chooses`/`reserves`/`halts`/`table_exhausts`, allowance is unchanged (weakening or `itself`).
  This makes the numeric `le` and the `spend`/split term both appear in `step_match`, not just in the
  type of `d_call`. Without such a context, keeping `spend` in `Res` is still decorative even with
  the pile.

### 4.4 Fallback ranking / trusted request

- **Primary (done in draft):** pile `Allow` + its use in `allow_spend`; this alone removes the H1
  restore exploit and makes the guard structural in the spend proof.
- **(b) Smallest soundness plan addition:** split/rejoin pair (§4.2–4.3) and residual-carrying
  `ResCtx`/`MatchState`, so `d_call.spend` is consumed by `step_match`/`has_res`.
- **(a) If neither is adopted:** stop claiming a guarded ghost algebra; document `Allow` as an
  ordinary ghost counter whose soundness depends on an unstated global invariant, and remove/demote
  `spend` in the soundness path. That is honest but leaves H1's exploit live.
- **(c) Trusted-surface request (not done):** if a primitive guarded value cell is required, replace
  or supplement the public unconditional `RattleSep.Ghost.change` with a monotone/guarded change law
  for a table ordered by `ℕ` (or a `Table` variant whose `change` field requires a relation), e.g.

  ```antt
  -- requested shape, not present in trusted files
  pub change_le : {X : Type 0} (T : Table X) (γ : ℕ) (x y : X)
      → y ≼ x → variable T γ whole x ⊢ upd (variable T γ whole y)
  ```

  with `change` (arbitrary `y`) removed/unexported for allowance tables. This is a trusted API change
  and is outside this investigation's allowed edits.

## 5. Files changed

- `D:\rq1-work\draft-allow\logic\stack\src\Allow.antt` — replaced with the pile draft
  (`Allow`, private `drop_cells`, `allow_spend`); `ResJudge.antt`, `Toy.antt`, and all other toy files
  unchanged in the copy. (Temporary restore probes were added and removed; the final copy is the clean
  draft.)
- `C:\Users\Avi\Documents\Default Project\research\drafts\Allow.antt` — copy of the checked draft.
- `C:\Users\Avi\Documents\Default Project\research\allow-h1-design-2026-12-23.md` — this file.
- No file in `D:\rq1-work\rattle-src\rattle` or the main repo library was modified.
