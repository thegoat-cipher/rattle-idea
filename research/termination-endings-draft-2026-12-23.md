# Termination, endings and total-clause layer — draft (2026-12-23)

Isolated copy: `D:\rq1-work\draft-term` (copy of `D:\rq1-work\rattle-src\rattle`).
Shared checker tree `D:\rq1-work\rattle-src\rattle` was not modified; the main repo library was not modified.
Draft file delivered: `research\drafts\Term.antt` (byte-identical to the checked
`D:\rq1-work\draft-term\logic\stack\src\Term.antt`, LF-only, no BOM, 50,769 bytes, **70 declarations**).
No `axiom`/`postulate`/`opaque`/`sorry`/`admit` was added.

## (a) Verdict

**Green in the isolated copy at 349 declarations, 0 rejected, 0 holes** (baseline 279 +
70 in `Term.antt`). The finite-fuel termination layer is mechanized and checked end to end
for the generic toy `ResProof` *plus a root fuel certificate* `RootFuel`:

- exact fuel-indexed finite mirror `FDeriv` of `Res` and `FCtx` context fuel; `LiveFuel`;
  `FuelState` with `fuel_state`; `step_fuel_enter` / `stepB_fuel` prove every actual
  stack step strictly decreases live fuel; `run_fuel` / `run_fuel_from` carry it along
  `RunB`.
- `FairB` progress lemmas (`fair_move_later`, `fair_no_infinite_stutter`,
  `terminates_from_fuel`, `run_terminates`), `ends_exists`, start-fuel construction
  (`starts_fuel`), and concrete run-termination theorems for P0, P1, P3
  (`run_terminates_P0/P1/P3`, with `rootfuel_P0/P1/P3`, `loop1_fd..loop3_fd`,
  `p3_call4_fd/p3_call5_fd/p3_branch_fd`).
- `RunB` first-actual-move wrapper (`first_actual`, `first_actual_root`) with least
  actual move, stutter-prefix proof `stutter_prefix_eq`, state-equality preservation
  `r.state u ≡ r.state zero`, and `root_first_step` (root `calls` kind = 2, pushed frame
  `(zero, w zero)`).
- `K_toy` ending witnesses: `may_end_as_ret0`, `may_end_as_table`,
  `ending_clause_ret0`, `ending_clause_table`, `ne_table_stack`,
  `halts_live_returned`.

**Not proved / open:** a `ToyRes` predicate on `Res` derivations (indexed data attempt
OOM-crashed the checker; see (f)); propagation of a toy-return invariant through steps;
the full ending classification (`returned ret0v` or `aborted table_overflow` only) and
assembly of `Keep_B`/`HasRes` (O7). `RootFuel` is a **separate** certificate for the same
`w/code/B/Admitted` (it is not tied to `rp.row`'s actual derivation body — see (e)).
P2 has no concrete `RootFuel` certificate yet (per-`x` `P2` only proves rows for
`P2Args x`, while `Keep_B`/`RootFuel` quantify over `ToyArgs`; the universal route needs
`P2_universal` + a fuel proof for `rowP2_any`/`rec_body`).

The P0–P3 **termination hypothesis is therefore an extra premise** (`RootFuel`), not yet
derivable from the current `ResProof`; `has_res` is still not claimed.

## (b) Copy-only edits outside `Term.antt` (visibility only)

- `logic\stack\src\Lib.antt`: added `pub mod Term` (0 new declarations).
- `logic\stack\src\Toy.antt`: added `pub` to existing declarations consumed from `Term.antt`
  (no type/body changes): top-level `u8c, ret0v, ret0, callee_of, call_tree, frame, toy_w,
  K_toy, loop_step, loop1, loop2, loop3, p3_at, p3_next, codeP0..codeP3`; inner-module
  `rowP0..rowP3, P0..P3, rec_body, P2Args, ResMatch, ResCtx, LiveMatch, MatchState,
  step_match_enter, stepB_match_enter, run_match_enter, resmatch_of_res, root_lm,
  init_match, starts_match, start_thread_eq, ending_ret_cases, halts_ne_stack, step_match,
  stepB_match, run_match, no_calls_fault, no_stack_fault, no_stack_abort, keep_no_faults,
  HasResNoFaults, has_res_no_faults`.
- `Term.antt` is new. `Allow`, `Check`, `ResJudge`, `StackMachine` are byte-identical
  to the repo copies.

A real integration should either land `Term.antt` with these visibility changes or keep the
new proofs in `Toy.antt`'s inner module where the names are already in scope.

## (c) Main checked definitions / lemma signatures (in `Term.antt`)

All inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`; `𝓁` is the module level.

```text
-- finite fuel mirror of Res
pub data FDeriv (w code) : (fuel : ℕ) → (g) → (n : ℕ) → Tree (Op ⊕ Call) Value → Type (𝓁 + 2)
  fd_ret     : FDeriv w code 1 g n (pure v)
  fd_reserve : FDeriv w code f g n (next tt) → FDeriv w code (suc f) g n (node (op (inl (reserve room)) next))
  fd_choose  : ((c : Choice arity) → FDeriv w code f g n (next c)) → FDeriv w code (suc f) g n (node (choose arity next))
  fd_call    : (le) (spend) (callee_ok : FDeriv fc …) (then_ok : (v) → FDeriv ft …)
               → FDeriv w code (suc (fc + ft)) g n (node (op (inr (call callee args result)) next))

pub data FCtx (w code) : (cf : ℕ) → (n : ℕ) → List Caller → List ActiveFrame → Type (𝓁 + 2)
  fc_nil  : FCtx w code zero n [] []
  fc_cons : ((v) → FDeriv ft g n (next v)) → (n' + w callee.id ≡ n) → FCtx fr rest
            → FCtx w code (ft + fr) n' (next ∷ callers) ((callee.id, w callee.id) ∷ frames)

pub data LiveFuel (w code B) : (fuel : ℕ) → Thread → frames → used → Type (𝓁 + 2)
  lf_ret     : FCtx cf … → used + n ≡ B → LiveFuel w code B (suc zero + cf) (at_node (ret v) callers) frames used
  lf_reserve : FDeriv f … → … → LiveFuel w code B (suc f + cf) (at_node (op (inl (reserve room)) next) callers) …
  lf_choose  : ((c) → FDeriv f …) → … → LiveFuel w code B (suc f + cf) (at_node (choose arity next) callers) …
  lf_call    : FDeriv fc … → ((v) → FDeriv ft …) → FCtx cf … → used + n ≡ B
               → LiveFuel w code B (suc (fc + ft) + cf) (at_node (op (inr (call …)) next) callers) …

abbrev FuelState w code B : StackState → Type
  live st world  ↦ (fuel : ℕ) × LiveFuel w code B fuel st.thread st.frames st.used
  halted _ _     ↦ Unit
  stack_fault _  ↦ Lift {0} ⊥
abbrev fuel_state : (s) → FuelState s → ℕ
```

Core step/run lemmas (all checked):

```text
step_fuel_enter : henter → (step : StackStep p w B s s') → FuelState s
  → (fs' : FuelState s') × (Live s' → fuel_state s' fs' < fuel_state s fs)
stepB_fuel : henter → (sb : StepB p w B s s') → FuelState s
  → (fs' : FuelState s') × (Live s' → fuel_state s' fs' ≤ fuel_state s fs)
run_fuel : henter → (r : RunB p w B inv) → FuelState (r.state 0) → (t)
  → (fs : FuelState (r.state t)) × (fuel_state (r.state t) fs ≤ fuel_state (r.state 0) fs0)
run_fuel_from : henter → (t) → FuelState (r.state t) → (k)
  → (fs : FuelState (r.state (nadd t k))) × (fuel_state … ≤ fuel_state (r.state t) …)
live_fuel_pos : (s) → (fs : FuelState s) → Live s → 1 ≤ fuel_state s fs
```

Fairness / termination:

```text
fair_move_later : FairB r → (now) → ((t) → Live (r.state t))
  → (later) × (now ≤ later) × IsMove (r.step later)
fair_no_infinite_stutter : FairB r → ¬ ((t) → Live (r.state t) × IsStutter (r.step t))
terminates_from_fuel : henter → FairB r → (m : ℕ) → (t) → (fs : FuelState (r.state t))
  → fuel_state (r.state t) fs ≤ m → (u) × (t ≤ u) × ¬ Live (r.state u)
run_terminates : henter → FairB r → (fs0 : FuelState (r.state 0))
  → (t : ℕ) × ¬ Live (r.state t)
ends_exists : ((t) × ¬ Live (r.state t)) → NoStackFault r
  → (o : Outcome) × (tr : List Event) × Ends r o tr
```

Root-call fuel/start and RunB-level wrapper:

```text
abbrev pub RootFuel w code K B (Admitted : List Value → Type 0) (rp : ResProof T w code K Admitted B)
  = (args) (h : Admitted args) → (f : ℕ) × FDeriv w code f zero (B - w zero) (code zero args)
starts_fuel : (adm : (args) → ToyArgs args → Admitted args) → (rp : ResProof … Admitted B)
  → (rfuel : RootFuel w code K B Admitted rp) → (inv) → RequiresToy inv → (r : RunB p w B inv)
  → Starts_B p inv (r.state 0) → FuelState w code B (r.state 0)
run_terminates_toy : InToy p code → adm → rp → RootFuel … rp → inv → RequiresToy inv
  → (r : RunB p w B inv) → Runs_B p w B inv r → (t : ℕ) × ¬ Live (r.state t)
ends_exists_toy : … → Runs_B … → NoStackFault r → (o) × (tr) × Ends r o tr
first_actual : Starts_B p inv (r.state 0) → FairB r
  → (u : ℕ) × IsMove (r.step u) × ((j) → j < u → IsStutter (r.step j)) × (r.state u ≡ r.state 0)
root_first_step : RequiresToy inv → (hthread : st.thread ≡ new_thread inv) → (hused : st.used ≡ zero)
  → (hentry : w zero ≤ B) → (step : StackStep p w B (live st world) s')
  → (step_kind step ≡ 2) × (step_head step ≡ some (head_frame w zero))
first_actual_root : Starts_B … → FairB r → RequiresToy inv → w zero ≤ B
  → (u) × (hm : IsMove (r.step u)) × stutter-prefix × (r.state u ≡ r.state 0)
    × st × world × (e : r.state u ≡ live st world) × (st.thread ≡ new_thread inv)
    × (st.used ≡ zero) × (step_kind of transported step ≡ 2)
    × (step_head of transported step ≡ some (head_frame w zero))
```

Concrete certificates / corollaries:

```text
rootfuel_P0 : (B) → 96 ≤ B → RootFuel toy_w codeP0 K_toy B ToyArgs (P0 T B hB)      -- f = 5, then_ok = fd_ret ret0v
rootfuel_P1 : (B) → 112 ≤ B → RootFuel toy_w codeP1 K_toy B ToyArgs (P1 T B hB)     -- f = 8
rootfuel_P3 : (B) → 104 ≤ B → RootFuel toy_w codeP3 K_toy B ToyArgs (P3 T B hB)     -- f = 6
run_terminates_P0 / _P1 / _P3 : InToy p codePi → (B) → threshold_i ≤ B → inv → RequiresToy inv
  → (r : RunB p toy_w B inv) → Runs_B … → (t) × ¬ Live (r.state t)
```

`K_toy` / ending content (O2/O6 partial):

```text
halts_live_returned : LiveMatch … st.thread … → ending zero st.thread ≡ some outcome
  → (v : Value) × (outcome ≡ returned v)
may_end_as_ret0 : (trace) → ∥ MayEndAs K_toy (returned ret0v) trace ∥₁
may_end_as_table : (trace) → ∥ MayEndAs K_toy (aborted table_overflow) trace ∥₁
ne_table_stack : ¬ (aborted table_overflow ≡ aborted stack_overflow)
ending_clause_ret0 : o ≡ returned ret0v → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K_toy o trace ∥₁
ending_clause_table : o ≡ aborted table_overflow → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K_toy o trace ∥₁
```

## (d) Exact check

Command in the copy (180 s budget, 8 GiB, no cache):

```powershell
Set-Location D:\rq1-work\draft-term
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Exit code 0, elapsed 9.52 s. Exact output:

```text
logic\stack\src\Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\Check.antt: 81 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 120 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 7 module(s), 349 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1387 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 7 module(s), 349 declaration(s) admitted, 0 not, in 9.33 s
```

Per-module admitted: Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 120,
Term 70 (sum 349). Warnings are unused imports only.

## (e) Proved vs open

Proved (checked):

1. **Finite fuel certificate and "terminates within fuel".** `FDeriv`/`FCtx`/`LiveFuel`/
   `FuelState` form an exact-height fuel-indexed copy of `Res` with uniform bounds over
   branches and continuations; `step_fuel_enter` gives strict decrease on every live-target
   `StackStep`, `stepB_fuel` gives ≤ across `StepB` (stutters unchanged), `run_fuel` carries
   it along an arbitrary `RunB`. `terminates_from_fuel`/`run_terminates` prove: from a
   fuel-carrying start, a fair run reaches a non-live state; `ends_exists` turns it into
   `(o, tr, Ends r o tr)` when `NoStackFault r`. `fair_no_infinite_stutter` and
   `fair_move_later` are checked.
2. **Root fuel and P0/P1/P3.** `RootFuel` predicate, `starts_fuel` (constructs the initial
   `LiveFuel` at the root call node from `RootFuel` + `Starts_B`, using `start_thread_eq`
   and `fderiv_subst_g/n/t`), `run_terminates_toy`, and concrete `rootfuel_P0/P1/P3` +
   `run_terminates_P0/P1/P3`.
3. **First-actual-move wrapper.** `first_actual` gives the least actual move `u` with
   all earlier steps stutters, `IsMove (r.step u)`, and `r.state u ≡ r.state 0`;
   `stutter_prefix_eq` builds the state equality; `first_actual_root` adds start-thread
   data, the transported step, and applies `root_first_step` (root `calls` kind 2, head
   `(0, w 0)`). Note: the checked statement returns the transported step's `step_kind`/
   `step_head` (transport along `r.state u ≡ live st world`), not the untransported
   `r.step u`; transporting `step_kind` back along a state equality was not proved.
4. **K_toy / ending content.** `halts_live_returned` extracts `(v, outcome ≡ returned v)`
   from a halting `LiveMatch`; `may_end_as_ret0` supplies `status = zero` (so
   `K_toy.ensures zero _` is `zero ≡ zero`); `may_end_as_table` supplies `Unit`;
   `ending_clause_ret0` / `ending_clause_table` combine this with `¬ aborted stack_overflow`
   and `ne_table_stack`.

Open:

- **`ToyRes` on `Res` derivations** (O2): not mechanized. The indexed data type over `Res`
  crashed the checker (OOM abort; see (f)). Consequently the invariant "the active
  derivation is toy-shaped, so its `d_ret` carries `ret0v`" is not available during a run;
  `halts_live_returned` gives an arbitrary `v`, and `ending_clause_ret0` needs
  `v ≡ ret0v` (the missing `hval`).
- **Ending classification and assembly (O6/O7):** no theorem yet says every ending is
  `returned ret0v` or `aborted table_overflow`; hence no full `(o)(tr) → Ends → MayEndAs`
  clause, no total-clause assembly, no `Keep_B`/`HasRes`.
- **`RootFuel` is not tied to `ResProof` content.** `RootFuel w code K B Admitted rp`
  depends on `rp` only through its type; it is an independent certificate for the same
  `w/code/B/Admitted`. Either `ResProof` must carry fuel (R4: a `fuel_ok` field on rows /
  a strengthened `ResProof` with `FDeriv` bodies), or an erasure equality
  `eraseF rfuel ≡ rp.row` must be added. `eraseF : FDeriv → Res` was not written here
  (though `FDeriv` mirrors `Res` constructors one-for-one, so it should be direct modulo
  the `le`/`spend` proofs).
- **P2 termination certificate**: no `rootfuel_P2`. `P2` per-`x` is indexed by `P2Args x`
  while `RootFuel` quantifies over `ToyArgs`; a per-args `Keep_B`/`RootFuel` or the
  universal `P2_universal` + `rec_body`/`rowP2_any` fuel proof (fuel `2 + 3x` per rec
  call, row body `3 + rec_fuel x`) is needed.
- **`RootFuel` fuel extraction for starts:** `starts_fuel` picks the derivation's fuel
  from `RootFuel`; the fuel value is `suc (f + suc zero)` (root call wrapper) plus context.
- **`may_end_as` for stopped/faulted/user_abort:** not handled beyond the two clauses;
  `stopped` is unreachable through `StackStep.halts` (`ending` never returns `stopped`);
  `faulted` has no `ResMatch` root; `user_abort` requires an abort node excluded by
  `ResMatch`.

## (f) Failed attempts / reverted work (all in the copy)

1. **`ResFuel` as a data indexed by `(r : Res) (f : ℕ)`** (and matching it together with
   `ResMatch` in `step_fuel_enter`): rejected with `IndexEquationNotSolved` naming
   `RattleTrees.Tree.node` (raw `M.hold` equality between `node (choose arity next)` terms
   is stuck). Adding impossible-clause coverage did not help.
2. **`FShape` (root-shape data indexed by `node` and the tree)** plus `FDeriv`: same
   `IndexEquationNotSolved` on `node (choose …).raw` with a `Mutation`/coverage failure;
   abandoned. Replaced by the constructor-per-shape `LiveFuel` (indexed only by the
   thread/frames/used) with fuel as an index; this checked.
3. **`ToyRes` as indexed data over `Res T w code g n t`**: checker aborted with
   `EXIT=-1073740791` and `memory allocation of 1441792 bytes failed` during elaboration;
   the block was removed (everything before it and after it is checked; current tree has
   no `ToyRes` declaration). Not committed.
4. **`nadd` vs primitive `+` in run fuel**: primitive `+` does not reduce at variables;
   switched to local `nadd` with `nadd_zero`, `nadd_suc_left`, `nadd_ge`, `nadd_plus`.
   `t+0`/`t+suc` index mismatches were resolved without needing `fuel_state` subst along
   state equalities.
5. **First actual step result originally stated `step_kind (stepB_actual_step (r.step u) hm)`**:
   type mismatch between the transported step and the raw step; changed the statement to
   expose `st, world, e` and state kind/head of the transported step.
6. **`starts_fuel` first draft referenced `rp.row` body directly** (OOM-risk of dependent
   equality on `Res` with proof fields); `RootFuel` was simplified to a separate
   `FDeriv` certificate. Recorded as a limitation in (e), not a proof hole.
7. Level-argument/scope corrections on `InToy`, `toy_w`, `codeP0..P3`, `P0..P3`, `ret0`,
   `ret0v`, `loop1..3`: all `Toy` names carry the module's `{𝓁}` and need parentheses in
   argument position; `start_thread_eq T …` has `T` explicit from outside.

## (g) Design note — real `has_res` termination and where the layer belongs

What real termination needs:

1. **A finite derivation measure, not just progress.** `Res`'s `d_call.then_ok :
   (v) → Res …` and `d_choose ω` are the obstructions: `ResProof` alone gives no bound.
   Real `has_res` needs either
   - a finite-height/measure certificate attached to `ResProof` rows and derivations
     (the `FDeriv`/`FCtx` shape here: constructor mirror with uniform continuation bounds
     and sum/height fuel; `d_choose ω` only when a uniform bound exists), or
   - an **ordinal/finite measure** `α : Res … → Measure` (or `ℕ`) defined on the
     derivation grammar with a proof that every operational step decreases it, plus a
     boundedness premise on `then_ok` (the toy has constant `then_ok`, which is why
     `FDeriv` works; real code may need `len`/fuel per continuation or a coinductive
     well-founded relation from `Fold.Measure` / `Rule.Logic` instead of a raw `ℕ`).
2. **Lift to the match layer.** The fuel must be carried in the same object as
   `LiveMatch` (`FueledMatch := LiveMatch × ResFuel × CtxFuel`), with `step_fuel` proving
   strict decrease on actual `StackStep`s and `stepB_fuel` preserving it through stutters;
   `FairB` (or a real `RattleMachine.Fairness.Run`) excludes infinite stutter so the
   induction on fuel+fairness reaches a non-live state.
3. **Start certificate.** `ResProof` should construct the fuel of every row body and the
   root wrapper (`d_call` to `main` with `then_ok = d_ret`), so `Starts_B` gives an
   initial `FueledMatch` without an extra `RootFuel` hypothesis. The honest M1 gap is here:
   `ResProof` has no fuel field (audit R4/C5).
4. **Ending invariant.** Termination only gives `halted o tr` after `NoStackFault`. To get
   `MayEndAs`, the same invariant must say: the active derivation is `ToyRes` (every
   `d_ret` is `ret0v`, reserves are `for_frame`, calls stay in `ToyId`) so a halt at
   `ret v` has `v = ret0v` (`K_toy.ensures zero`), while `table_overflow` is the only
   other reachable halt (its `MayEndAs` is `Unit`). This requires either a checkable
   derivation predicate (not indexed over the whole `Res` at once; e.g. recursive on a
   *mirror* `FDeriv` where indices are concrete) or destructing `Res` at the end with
   `d_ret` value tracked in `MatchState` (`MatchState` at live should carry the return
   value class, not only credit).

Where the layer should live:

- **New `Term.antt`** (as drafted) is the right home: it keeps `ResJudge`/`StackMachine`
  untouched, depends only on their public API plus `Toy.InToy`, and puts fuel, fairness
  termination, start fuel and first-actual-move together. It needs the small `pub`
  exposure of `Toy` names (or the concrete P0–P3 corollaries appended inside `Toy`'s inner
  module).
- Keep `StackMachine.antt` unchanged (it already has `FairB`, `Runs_B`, `Keep_B`,
  `Ends`, `NoStackFault`). Do **not** move fuel into `StackMachine`: `step_fuel` should
  stay a separate lemma over `StackStep`/`StepB` so the shared machine stays generic.
- In `ResJudge.antt` (or a companion `ResFuel.antt`) add the fuel-indexed `Res`/row layer
  so `ResProof` rows carry `FDeriv` (and `eraseF` proves it is the same derivation), then
  `Term.antt`'s `RootFuel` hypothesis disappears and `has_res` can apply
  `run_terminates_toy` directly. If real code needs measures instead of height, the same
  `step_fuel` interface can be re-instantiated with a `Measure`-valued fuel and a
  well-founded decrease lemma.
