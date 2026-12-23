# Implementation round 2 — M1 AnTT toy library (2026-12-23)

Scope: `m1/rattle/logic/stack/src/{Allow,Check,Lib,ResJudge,StackMachine,Toy}.antt`.
Checker tree: `D:\rq1-work\rattle-src\rattle`; binary: `D:\rq1-work\target\debug\antt.exe`.
Starting point for this round: the partial round-2 tree at 239 declarations
(Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 80), 0 rejected, 0 holes.
This round only edited `Toy.antt` on top of that partial state (and mirrored it); `Allow`,
`Check`, `Lib`, `ResJudge`, `StackMachine` are unchanged from the partial round-2 state.

## (a) Verdict

**Green at 279 declarations, 0 rejected, 0 holes.** The `ResMatch`/`ResCtx`/`MatchState`
layer, `step_match` for all seven `StackStep` constructors, `run_match`, and the three
no-fault/no-abort results (`no_calls_fault`, `no_stack_fault`, `no_stack_abort`) are
checked. The two no-fault conjuncts of `Keep_B` are assembled as
`has_res_no_faults : HasResNoFaults p w code K B`.

**`HasRes` / `has_res` is still not proved.** The remaining gaps are the `K_toy` content
(a `ToyCode`-shaped `Res` derivation must return `ret0v`, so `MayEndAs K_toy (returned v)`
has a witness), a finite fuel/termination bound (`ResFuel`/`ToyRes`), the ending /
`MayEndAs` clauses, and the total clause of `Keep_B`. The exact remaining statements are
in the O-list below and in the comment above `HasRes` in `Toy.antt`.

## (b) Newly checked declarations in this round (40, all in `Toy.antt`)

`InToy` gained one field `enter_all` (a record field, not counted as a declaration);
the partial round's `ToyId`, `ToyCode`, `InToy` remain (Toy was 80 before this round,
120 after).

| # | Name | Type (as checked) |
|---:|---|---|
| 1 | `ResMatch` | `(w : FunctionId → ℕ) (code : CodeTable) : {g} {n} {t} → (node : Node (Op ⊕ Call) Value (Tree (Op ⊕ Call) Value)) → Res T w code g n t → Type (𝓁 + 2)`; constructors `rm_ret`, `rm_reserve`, `rm_choose`, `rm_call` |
| 2 | `resmatch_of_res` | `(w) (code) {g} {n} {t} (r : Res T w code g n t) → ResMatch w code (root t) r` |
| 3 | `ResCtx` | `(w) (code) : (n : ℕ) → (callers : List Caller) → (frames : List ActiveFrame) → Type (𝓁 + 2)`; constructors `rc_nil` and `rc_cons` with `then_ok : (v) → Res T w code g n (next v)`, `hn : n' + w callee.id ≡ n`, `rest` |
| 4 | `LiveMatch` | `(w) (code) (B) : (th : Thread) → (frames : List ActiveFrame) → (used : ℕ) → Type (𝓁 + 2)`; constructor `lm (r : Res ...) (rm : ResMatch w code node r) (ctx : ResCtx w code n callers frames) (credit : used + n ≡ B) → LiveMatch w code B (at_node node callers) frames used` |
| 5 | `MatchState` | `(w) (code) (B) → StackState → Type (𝓁 + 2)`; `live st world ↦ LiveMatch w code B st.thread st.frames st.used`; `halted o trace ↦ Unit {𝓁 + 2}`; `stack_fault st ↦ Lift {0, 𝓁 + 2} ⊥` |
| 6 | `step_match_enter` | `{p w code B} → (henter : (callee args result) → enter p (call callee args result) ≡ code callee.id args) → {s s'} → StackStep p w B s s' → MatchState w code B s → MatchState w code B s'` |
| 7 | `root_lm` | `{w code K B st} → (rp : ResProof T w code K ToyArgs B) → (it : Invocation) → RequiresToy it → st.thread ≡ new_thread it → st.frames ≡ [] → st.used ≡ zero → LiveMatch w code B st.thread st.frames st.used` |
| 8 | `first_thread` | `State → Option Thread` |
| 9 | `state_tag` | `State → ℕ` (`running ↦ 0`, `halted ↦ 1`) |
| 10 | `some_is` | `{A : Type 0} → A → Option A → Type 0` |
| 11 | `some_inj` | `{A : Type 0} {x y : A} → some x ≡ some y → x ≡ y` |
| 12 | `start_thread_eq` | `(inv : Invocation) (r : Result Memory) {th} {world} → start inv r ≡ some (running (th ∷ []) world) → th ≡ new_thread inv` |
| 13 | `init_match` | `{p w code K B st world} → (rp : ResProof T w code K ToyArgs B) → (it : Invocation) → RequiresToy it → Starts_B p it (live st world) → MatchState w code B (live st world)` |
| 14 | `starts_match` | `{p w code K B} → (rp : ResProof T w code K ToyArgs B) → (it : Invocation) → RequiresToy it → (s : StackState) → Starts_B p it s → MatchState w code B s` |
| 15 | `stepB_match_enter` | `{p w code B} → (henter : ...) → {s s'} → StepB p w B s s' → MatchState w code B s → MatchState w code B s'` |
| 16 | `run_match_enter` | `{p w code K B inv} → (henter : ...) → (rp : ResProof T w code K ToyArgs B) → (hinv : RequiresToy inv) → (r : RunB p w B inv) → Starts_B p inv (r.state zero) → (t : ℕ) → MatchState w code B (r.state t)` |
| 17 | `outcome_tag` | `Outcome → ℕ` |
| 18 | `ending_ret_cases` | `(v : Value) (callers : List Caller) (outcome : Outcome) → ending zero (at_node (ret v) callers) ≡ some outcome → ¬ (outcome ≡ aborted stack_overflow)` |
| 19 | `ending_reserve_none` | `(room) (next) (callers) (outcome) → ending zero (at_node (op (inl (reserve room)) next) callers) ≡ some outcome → ⊥` |
| 20 | `ending_choose_none` | `(arity) (next) (callers) (outcome) → ending zero (at_node (choose arity next) callers) ≡ some outcome → ⊥` |
| 21 | `ending_call_none` | `(callee args result next callers outcome) → ending zero (at_node (op (inr (call callee args result)) next) callers) ≡ some outcome → ⊥` |
| 22 | `halts_ne_stack` | `{w code B st outcome} → LiveMatch w code B st.thread st.frames st.used → ending zero st.thread ≡ some outcome → ¬ (outcome ≡ aborted stack_overflow)` |
| 23 | `state_tag2` | `StackState → ℕ` (`live ↦ 0`, `halted ↦ 1`, `stack_fault ↦ 2`) |
| 24 | `halt_outcome` | `StackState → Outcome` |
| 25 | `abort_of_outcome` | `Outcome → AbortKind` |
| 26 | `abort_tag` | `AbortKind → ℕ` |
| 27 | `stepB_abort_imp` | `{p w code B} → (henter : ...) → {s s'} (sb : StepB p w B s s') (ms : MatchState w code B s) {trace} (ih : ¬ (s ≡ halted (aborted stack_overflow) trace)) (hs' : s' ≡ halted (aborted stack_overflow) trace) → ⊥` |
| 28 | `no_stack_abort_enter` | `{p w code K B inv} → (henter : ...) → (rp : ResProof T w code K ToyArgs B) → (hinv : RequiresToy inv) → (r : RunB p w B inv) → Starts_B p inv (r.state zero) → (t : ℕ) (trace : List Event) → ¬ (r.state t ≡ halted (aborted stack_overflow) trace)` |
| 29 | `no_calls_fault_enter` | `{p w code K B inv} → (henter : ...) → (rp : ResProof ...) → (hinv : RequiresToy inv) → (r : RunB ...) → Starts_B ... → (t : ℕ) (st : StackThread) → ¬ (r.state t ≡ stack_fault st)` |
| 30 | `no_stack_fault_enter` | same premises as #29, conclusion `NoStackFault r` |
| 31 | `toy_enter` | `{p code} → (hin : InToy p code) → (callee : Callee) (args : List Value) (result : Concrete) → enter p (call callee args result) ≡ code callee.id args` |
| 32 | `step_match` | `{p w code B} → (hin : InToy p code) → {s s'} → StackStep p w B s s' → MatchState w code B s → MatchState w code B s'` |
| 33 | `stepB_match` | `{p w code B} → (hin : InToy p code) → {s s'} → StepB p w B s s' → MatchState w code B s → MatchState w code B s'` |
| 34 | `run_match` | `{p w code K B inv} → (hin : InToy p code) → (rp : ResProof T w code K ToyArgs B) → (hinv : RequiresToy inv) → (r : RunB p w B inv) → Starts_B p inv (r.state zero) → (t : ℕ) → MatchState w code B (r.state t)` |
| 35 | `no_calls_fault` | `{p w code K B inv} → (hin : InToy p code) → (rp : ResProof ...) → (hinv : RequiresToy inv) → (r : RunB ...) → Starts_B ... → (t : ℕ) (st : StackThread) → ¬ (r.state t ≡ stack_fault st)` |
| 36 | `no_stack_fault` | same premises as #35, conclusion `NoStackFault r` |
| 37 | `no_stack_abort` | same premises as #35, conclusion `(t : ℕ) (trace : List Event) → ¬ (r.state t ≡ halted (aborted stack_overflow) trace)` |
| 38 | `keep_no_faults` | `{p w code K B} → (hin : InToy p code) → (rp : ResProof T w code K ToyArgs B) → (inv : Invocation) → RequiresToy inv → (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r × NoStackAbort r` |
| 39 | `HasResNoFaults` | `(p : Program) (w) (code) (K : Claim {0, 0}) (B : ℕ) → Type (𝓁 + 2)`; `InToy p code → ResProof T w code K ToyArgs B → (inv) → RequiresToy inv → (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r × NoStackAbort r` |
| 40 | `has_res_no_faults` | `{p w code K B} → (hin : InToy p code) → (rp : ResProof T w code K ToyArgs B) → (inv : Invocation) → RequiresToy inv → (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r × NoStackAbort r` |

`MatchState` is a type-level function on `StackState`; a live state is `LiveMatch`;
a halted state is inhabited (`Unit`); a `stack_fault` state is `Lift ⊥`. Consequently
`no_calls_fault`/`no_stack_fault` are direct projections of `run_match` transported along
the fault equality, and `calls_fault` in `step_match` is the credit contradiction
(`used + n ≡ B`, `w callee.id ≤ n`, `over : B < used + w callee.id`).

## (c) `InToy` and `ResMatch` definitions

### `InToy` (in `Toy.antt`, top level)

`ToyId g` is the six-way disjunction `g ≡ 0 ⊎ g ≡ 1 ⊎ ... ⊎ g ≡ 5`.
`ToyCode` is the tree grammar `tc_ret : ToyCode ret0`, `tc_frame`, `tc_choose0`,
`tc_choose1`, `tc_call` (with `ToyId g`). `InToy p code` is the record with fields:

```text
pub record InToy (p : Program) (code : CodeTable) : Type 0 where
  pub main_fn : (f : Function) × (p.functions zero ≡ some f)
  pub functions : (g : FunctionId) → ToyId g → (f : Function) × (p.functions g ≡ some f)
  pub enter_agree :
      (g : FunctionId) (args : List Value) → ToyId g
      → enter p (call (callee_of g) args u8c) ≡ code g args
  pub enter_all :
      (callee : Callee) (args : List Value) (result : Concrete)
      → enter p (call callee args result) ≡ code callee.id args
  pub code_toy : (g : FunctionId) (args : List Value) → ToyId g → ToyCode (code g args)
  pub no_foreign : (g : FunctionId) → ¬ ToyId g → p.functions g ≡ none
  pub no_system_calls : (name : String) → p.system_calls name ≡ none
  pub no_statics : p.statics ≡ []
```

`enter_all` is the extra field this round needed for calls whose callee id is not
statically known to be a `ToyId` inside the `Res` derivation; it strengthens the
audit's `ToyId`-only `enter_agree` to every callee/args/result. No concrete `Program`
satisfying `InToy` is constructed.

### `ResMatch`, `ResCtx`, `LiveMatch`, `MatchState`

```text
data ResMatch (w) (code) : {g n t} → (node : Node ... (Tree ...))
    → Res T w code g n t → Type (𝓁 + 2) where
  rm_ret : ResMatch w code (ret v) (d_ret {g = g} n v)
  rm_reserve : ResMatch w code (op (inl (reserve room)) next)
      (d_reserve {g = g} n room next ok)
  rm_choose : ResMatch w code (choose arity next)
      (d_choose {g = g} n arity next branches)
  rm_call : ResMatch w code (op (inr (call callee args result)) next)
      (d_call {g = g} n callee args result next le spend callee_ok then_ok)

data ResCtx (w) (code) : (n : ℕ) → (callers : List Caller)
    → (frames : List ActiveFrame) → Type (𝓁 + 2) where
  rc_nil : ResCtx w code n [] []
  rc_cons : (then_ok : (v : Value) → Res T w code g n (next v))
      → (hn : n' + w callee.id ≡ n)
      → (rest : ResCtx w code n callers frames)
      → ResCtx w code n' (next ∷ callers) ((callee.id, w callee.id) ∷ frames)

data LiveMatch (w) (code) (B) :
    (th : Thread) → (frames : List ActiveFrame) → (used : ℕ) → Type (𝓁 + 2) where
  lm : (r : Res T w code g n t) (rm : ResMatch w code node r)
       (ctx : ResCtx w code n callers frames) (credit : used + n ≡ B)
       → LiveMatch w code B (at_node node callers) frames used

abbrev MatchState (w) (code) (B) : StackState → Type (𝓁 + 2)
MatchState w code B (live st world) = LiveMatch w code B st.thread st.frames st.used
MatchState w code B (halted o trace) = Unit {𝓁 + 2}
MatchState w code B (stack_fault st) = Lift {0, 𝓁 + 2} ⊥
```

`ResCtx` is indexed by the active allowance `n`, the actual `callers` list and the
actual `frames` list. `rc_cons` stores the caller's `then_ok`, the arithmetic link
`n' + w callee.id ≡ n`, and the rest of the context; `rc_nil` carries allowance `n`
with empty caller and frame lists. `step_match_enter` consumes this indexing by
dependent elimination: `chooses` uses `rm_choose`/`branches choice`; `reserves` uses
`rm_reserve`/`ok`; `calls` uses `rm_call`, `enter_all`, `rc_cons` with
`hn = omega (le1)`, and `credit' = omega (credit, le1)`; `calls_fault` returns
`record { lower = omega (credit, le1, over) }`; `returns` pops `rc_cons` and builds the
caller's `then_ok value`; `halts` and `table_exhausts` return `tt` for the halted target.

`root_lm` builds the pre-call root `LiveMatch` from a `ResProof` row: it constructs
`d_call` for the root invocation with `le` from `entry_le` (transported along
`callee.id ≡ 0`), `spend = allow_spend`, `callee_ok = row.body (B - w callee.id) ...`,
`then_ok = λ v. d_ret {g = 0} B v`, context `rc_nil {n = B}`, and credit `0 + B ≡ B`,
then transports along `st.thread ≡ new_thread it`, `st.frames ≡ []`, `st.used ≡ 0`.
`start_thread_eq` extracts `st.thread ≡ new_thread it` from `Starts_B` by cases on
`initial_memory` (`done` uses `first_thread`, `undefined` uses `state_tag`, `impossible`
uses `no_none_some`).

## (d) Final check

Exact command (lighter command required for this run):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Exit code: 0. Exact output:

```text
logic\stack\src\Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 81 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 120 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s), 279 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1300 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 279 declaration(s) admitted, 0 not, in 8.83 s
```

Per-module admitted declarations: Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72,
Toy 120 (sum 279). Round-2 partial baseline was 239; this round adds 40 declarations,
all in `Toy.antt`. Warnings are unused imports only (Toy's warning changed from 6 to 4
names as side effect of the added imports; `ResJudge`/`StackMachine` warnings unchanged).

Files: all six `.antt` files in the repo and `D:\rq1-work\rattle-src\rattle\logic\stack\src`
are byte-identical (SHA-256), LF-only, zero CR bytes, no BOM. No `axiom`, `postulate`,
`opaque`, `sorry`, or `admit` declaration was added. No trusted `.antt` file was edited.
Only `m1/rattle/logic/stack/src/Toy.antt` changed in the repo relative to the partial
round-2 state (which itself had `StackMachine.antt` +120 lines and `Toy.antt` changes).
No root docs or other agents' audit files were touched.

## (e) Attempted / reverted / corrections

1. **Scratch module `Probe.antt` (created and removed).** Used in
   `D:\rq1-work\rattle-src\rattle\logic\stack\src` to iterate on `ResMatch`/`step_match`/
   `run_match`/abort proofs with a temporary `pub mod Probe` in the checker-tree
   `Lib.antt` only. Once the proofs were ported into `Toy.antt`, `Probe.antt` was
   removed and `Lib.antt` restored from the repo copy; the final check above is on the
   clean six-module tree. Never present in the repo copy.
2. **`ToyCode` indexed by `Tree` does not unify with `Res` indices (abandoned route,
   not a repo edit).** Tried to use the partial round's `ToyCode` directly in a lemma
   `{v} → ToyCode (pure v) → Value`; rejected with `IndexEquationNotSolved` because
   `pure`/`node` are unfoldable abbreviations around `Tree`'s `M.M` raw field. The
   match layer instead constrains the `Res` derivation by `ResMatch` and uses
   `InToy.enter_all` at calls; `ToyCode`/`code_toy` remain defined in `InToy` but are
   not consumed by the current `step_match`/`run_match`. This is recorded as a
   deviation/open integration item, not a proof hole.
3. **Single-file check under 8GiB (abandoned invocation).** Running `antt check` on a
   single file (`Probe.antt`) with `--memory-limit 8GiB` hit `ResourceLimit` in the
   dependency `RattleLanguage.Types`. Switched back to the required full-directory
   command, which succeeded in ~8-12 s throughout; all final building used the full
   directory command.
4. **`halts_ne_stack` world parameter (corrected).** `MatchState` at `live st world`
   reduces to `LiveMatch ... st.thread ...` and does not mention `world`, so the implicit
   `{world}` of `halts_ne_stack` was undetermined; `halts_ne_stack` was restated over
   `LiveMatch w code B st.thread st.frames st.used` and `ending zero st.thread`. The
   `stepB_abort_imp` `halts` clause passes the live match directly.
5. **`HasResNoFaults` clause arity (corrected).** Defining `has_res_no_faults` with
   result `HasResNoFaults p w code K B` and extra clause patterns hit a type mismatch
   at the second argument; it is now written with the full arrow signature (and
   `HasResNoFaults` remains as the checked abbreviation). No declaration removed.
6. **`some_inj` direction in `ending_ret_cases` (corrected).** `some_inj h` gives
   `returned v ≡ outcome`; the proof needs `outcome ≡ returned v` (`sym`). Local fix.
7. **Import/name corrections while porting.** Needed explicit imports for
   `Caller`, `Computation`, `Thread`, `at_node`, `new_thread`, `State`, `start`,
   `running`, `halted`, `faulted`, `ending`, `Outcome`, `returned`, `stopped`,
   `aborted`, `initial_memory`, `Result`, `done`, `undefined`, `impossible`, `Event`,
   `Lift`, `Option`, and the `StackStep` constructors; `p` and other implicit signature
   names had to be bound on clause left-hand sides. `some_inj`/`some_is` are local
   copies because `StackMachine.some_inj` is not public (only `no_none_some` is public).
   `some_inj`'s `unfolding some_is` line was removed because `some_is` is an `abbrev`
   and already unfolds.

No proof declaration was attempted and functionally abandoned in the final tree. The
only functional design change from the partial round is the added `InToy.enter_all`
field and the new definitions listed in (b).

## (f) Remaining O-list (exact statements)

Written against the current `Toy.antt` section parameters `{R : Resources} (T : Table ℕ)`:

- **O2 — `K` content / return value.** Open.
  Exact required lemma (proposed name `toy_res_returns`): a predicate `ToyRes` on
  `Res T w code g n t` (mirroring `ToyCode`: `d_ret` only at `v ≡ ret0v`, `d_reserve`
  only `room ≡ for_frame`, `d_call` only toy callees with `generic_args ≡ []` and
  `result ≡ u8c`, closed under subderivations and `then_ok`) such that
  `InToy p code → (r : Res T w code g n (code g args)) → ToyRes r` (or the
  `ToyCode (code g args)`-rooted variant), and from `ToyRes (d_ret n v) : v ≡ ret0v`.
  Then the `returned` case of `MayEndAs K_toy` is provable with the witness
  `status = zero`:
  `∥ MayEndAs K_toy (returned ret0v) tr ∥₁` because `K_toy.ensures zero _ ≡ (zero ≡ zero)`.
  (Currently `has_res_no_faults` does not use `ToyCode`/`ToyRes`; `Res` allows
  `d_ret n v` for any `v`, and `InToy.code_toy` is not connected to `Res` derivations.)
- **O5 — termination / fuel.** Open.
  Missing: a finite measure on the final `Res` derivations and their saved `ResCtx`
  continuations. Proposed exact statements:
  `res_fuel` / `fuel_pos` for `Res` derivations with `fin` arities and a constant or
  uniformly bounded `then_ok` (concrete P0-P3 have constant `then_ok`), and
  `run_terminates : InToy p code → ResProof T w code K_toy ToyArgs B → Runs_B p w B
  inv r → (t : ℕ) × ¬ Live (r.state t)` (using `FairB` to exclude infinite stuttering
  and `step_match` to show each actual move decreases fuel);
  then `ends_exists : ... → (o : Outcome) × (tr : List Event) × Ends r o tr`
  (using `NoStackFault` and the state constructors). Not proved; `FairB` remains weak
  progress in `StackMachine.antt`.
- **O6 — ending / `MayEndAs`.** Open.
  Exact required statement (the remaining `Keep_B` clause):
  `(o : Outcome) (tr : List Event) → Ends r o tr → ¬ (o ≡ aborted stack_overflow) ×
  ∥ MayEndAs K_toy o tr ∥₁`. The first conjunct is `no_stack_abort`; the second needs
  O2 for `returned`, `MayEndAs` is `Unit` for `aborted table_overflow`/`type_overflow`/
  `heap_overflow` and needs `may_panic = true` for `aborted user_abort` (false in
  `K_toy`), is empty for `faulted`; `halts_ne_stack` and the step analysis show that a
  matched live state can halt only at `ret` (`returned`) or a `reserve`-node exhaust,
  not `faulted`/`aborted stack_overflow`.
- **O7 — assembly of `Keep_B`.** Partially closed.
  Proved: `has_res_no_faults` gives the first two conjuncts
  `NoStackFault r × NoStackAbort r` for every `inv`, `RequiresToy inv`, `r : RunB`,
  `Runs_B`. Remaining: assemble O2/O5/O6 into the all-ending `MayEndAs` conjunct and
  the total-ending existence conjunct of `Keep_B`; `HasRes` itself remains a checked
  type only, not a proof term. `has_res` is not claimed.

Additional non-O notes:
- `MatchState` at `halted` is `Unit {𝓁 + 2}`; it does not yet track the ending outcome
  or trace. The step-level `halts_ne_stack` analysis is separate and works on live
  matches.
- `step_match` does not consume `ToyCode`/`code_toy`; it relies on `InToy.enter_all` and
  on the `Res` derivation's own `le`/`credit` fields. `d_call.spend` is still not
  consumed by the matching proofs (audit H1 unchanged).
- The outer `HasRes` type is unchanged:
  `HasRes p w code K B = InToy p code → ResProof T w code K ToyArgs B → Keep_B p w K B`.
