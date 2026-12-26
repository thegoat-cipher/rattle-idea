# Proof closures for the AnTT toy stack logic — 2026-12-26

Work tree: `D:\rq1-work\work-closures` (fresh copy of the green
1,735-declaration / 28-module baseline from `D:\rq1-work\rattle-src\rattle`).
Only `powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-closures`
was used for checking (global mutex `antt-check-rq1`, 18 GiB Job Object cap).
No commit or push. No trusted file under `logic/sep`, `logic/semantics`,
`logic/triples`, or `logic/guarantees` was edited. No
`axiom`/`postulate`/`opaque`/`sorry`/`admit` was added.

## Verdict

**Green at 1,760 declarations, 30 modules, 0 rejected, 0 holes** (exit code 0).
Baseline was 1,735 declarations / 28 modules. Added 25 declarations in two new
modules:

- `logic/stack/src/H1StepMatch.antt` (8 declarations, 12,658 bytes, 229 lines)
- `logic/stack/src/L2SimHalting.antt` (17 declarations, 8,365 bytes, 183 lines)
- `logic/stack/src/Lib.antt` (623 bytes, 34 lines): added `pub mod H1StepMatch`
  and `pub mod L2SimHalting` (was 32 lines at the starting copy)
- visibility-only `pub` marks in:
  - `logic/stack/src/Check.antt` (43,652 bytes, 1,009 content lines / 1,008 LF,
    was 43,636 bytes): `ToyLive`, `ToyFaulted`, `toy_fn`, `toy_depth`
  - `logic/stack/src/ConcreteT1.antt` (30,029 bytes, 743 lines, was 30,021):
    `leafNoStackFault`, `leafNoStackAbort`
  - `logic/stack/src/L2SimInhabit.antt` (13,575 bytes, 337 lines, was 13,567):
    `flatCert`, `callCode`

All 30 `.antt` files in `logic/stack/src` are LF-only with zero CR bytes, no
BOM, and zero matches for `\b(axiom|postulate|opaque|sorry|admit)\b`.
Relative to the starting copy, only the six files above changed in the work
tree.

Note: while this session ran, another session added `ResK.antt` and its
`pub mod ResK` line to `D:\rq1-work\rattle-src\rattle` (and the main `m1` copy).
That concurrent addition is not ours and is not in `work-closures`, which was
copied from the instructed 1,735-declaration / 28-module baseline before it.

## (e) All-constructor `step_match_enter` wrapper (`H1StepMatch.antt`)

`StepMatchPossible` is the requested every-constructor wrapper: for every
`StackStep` constructor, preservation of `MatchPossible` by
`step_match_enter` is proved. It is factored into seven constructor lemmas plus
one dispatcher so the kernel never checks one large dependent term.

| # | Declaration | Type / role |
|---:|---|---|
| 1 | `stepMatch_halts` | For `halts h awake`, lifts `MatchPossible` on a live state to `MatchPossible T w code B (StackState.halted outcome world.trace) (...)`, returning `record { lower = tt }`. |
| 2 | `stepMatch_table_exhausts` | Same for `table_exhausts h awake` landing in `StackState.halted (aborted table_overflow) world.trace`. |
| 3 | `stepMatch_chooses` | For `chooses ...`, matches `ms = lm r (rm_choose branches) ctx credit` and returns the unchanged `CtxPossible ctx` proof. |
| 4 | `stepMatch_reserves` | For `reserves ...`, matches `lm r (rm_reserve ok) ctx credit` and returns the unchanged `CtxPossible ctx` proof. |
| 5 | `stepMatch_calls` | For `calls ...`, matches `lm {n} r (rm_call le1 spend callee_ok then_ok) ctx credit`, rebuilds `rejoin = allow_rejoin T ... ⨾ along (λ m. Allow T m) (omega le1)`, and returns `CtxPossible_call T then_ok (omega le1) spend rejoin ctx hp`. |
| 6 | `stepMatch_calls_fault` | For `calls_fault ...`, matches the `rm_call` context and returns `record { lower = tt }` in `MatchPossible ... (StackState.stack_fault ...)`. |
| 7 | `stepMatch_returns` | For `returns ...`, matches `lm r rm_ret (rc_cons ... then_ok hn split0 rejoin0 restctx) credit` and returns `CtxPossible_return T then_ok hn split0 rejoin0 restctx hp`. |
| 8 | `StepMatchPossible` | Dispatcher of type `{p} {w} {code} {B} → henter → {s s'} → (step : StackStep p w B s s') → (ms : MatchState T w code B s) → MatchPossible T w code B s ms → MatchPossible T w code B s' (step_match_enter T {p = p} henter step ms)`; seven clauses call the lemmas above. |

Exact type of the wrapper (all arguments explicit per the surrounding section):

```antt
abbrev pub StepMatchPossible :
    {p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ}
    → (henter : (callee : Callee) (args : List Value) (result : Concrete)
        → enter p (call callee args result) ≡ code callee.id args)
    → {s s' : StackState}
    → (step : StackStep p w B s s')
    → (ms : MatchState T w code B s)
    → MatchPossible T w code B s ms
    → MatchPossible T w code B s' (step_match_enter T {p = p} henter step ms)
```

Route: a single dependent definition over `step`/`ms` was attempted first and
hit the 18 GiB cap (see failed routes). Splitting the constructor cases into
small lemmas and making the dispatcher only call them admitted at peak
18,430.3–18,430.5 MB. No `each_below` resource failure occurred in the split
route.

What remains for this item: `StepBMatchPossible` (including `stutter`) is not
added; `AllowSound` (concrete-state credit) is still not threaded through
`step_match_enter`; only the possibility-level `MatchPossible` wrapper is
proved.

## (a) Non-degenerate halting `L2Sim` and `Valid`/`PhiAgree` bridge (`L2SimHalting.antt`)

The concrete MIR side is `ConcreteT1.leafRun : RunB leafProgram toy_w 64 inv0`
(real `calls`, `reserves`, `returns`, `halts` steps, then `stutter` at the
halted state; `ConcreteT1.leafRuns : Runs_B`). The flat toy side is
`L2SimInhabit.callRun` (a real `call_direct` then a `jmp 0` loop). The new
relation `simEqR` ties the two runs at every time by state equality; unlike
the earlier constant `l2simCall` relation it changes across the halting
phases and all eight `L2Sim` fields are proved.

| # | Declaration | Type / role |
|---:|---|---|
| 1 | `hlCallLive` | `(t : ℕ) → ToyLive (callRun.state t)`; every flat toy state is live. |
| 2 | `hlCallDepth` | `(t : ℕ) → toy_depth (callRun.state t) ≤ flatCert.φ (toy_fn (callRun.state t))`; depth bound at every flat state. |
| 3 | `hlLeafAft0` | `Thread = at_node (root (enter leafProgram inv0)) (pure ∷ [])`; thread after the root call. |
| 4 | `leafRootCallStep` | `Step leafProgram (running [ new_thread inv0 ] worldEmpty) (running [ hlLeafAft0 ] worldEmpty)`; the erased MIR root call step `Step.schedules ... (StepBy.moves (ThreadStep.calls inv0 pure []))`. |
| 5 | `simEqR` | `{p w B inv codeL table cert} → (rB : RunB p w B inv) → (rT : ToyRun codeL table cert B) → (t : ℕ) → StackState → ToyState → Type 0`, definition `(s ≡ rB.state t) × (st ≡ rT.state t)`. |
| 6 | `simEq_not_both` | `{s : ToyState} → ToyLive s → ToyFaulted s → ⊥`; live/fault exclusivity. |
| 7 | `simEq_live` | Equality-relation liveness field: `simEqR rB rT t s st → Live s → ToyLive st`, given `((t) → ToyLive (rT.state t))`. |
| 8 | `simEq_fault` | Equality-relation stack-fault field: `NoStackFault rB → simEqR ... → s ≡ StackState.stack_fault th → ToyFaulted st`. |
| 9 | `simEq_fault_back` | Converse field: given `((t) → ToyLive (rT.state t))`, `simEqR ... → ToyFaulted st → (th : StackThread) × (s ≡ StackState.stack_fault th)`. |
| 10 | `simEq_abort` | Abort field: `NoStackAbort rB → simEqR ... (StackState.halted (aborted stack_overflow) trace) st → ⊥`. |
| 11 | `simEq_depth` | Depth field: `((t) → toy_depth (rT.state t) ≤ cert.φ (toy_fn (rT.state t))) → simEqR ... → Live s → ToyLive st → toy_depth st ≤ cert.φ (toy_fn st)`. |
| 12 | `l2simSimEq` | Generic builder: from `rB`, `rT`, `NoStackFault rB`, `NoStackAbort rB`, live-at-all-times and depth-at-all-times for `rT`, returns `L2Sim p w B inv codeL table cert rB rT` with `R = simEqR rB rT`. |
| 13 | `haltingR` | Concrete relation `simEqR leafRun callRun`. |
| 14 | `l2simHalting` | `L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert leafRun callRun`; the non-degenerate halting instance (all 8 fields). |
| 15 | `l2simHaltingNoStackFault` | `NoStackFault leafRun`; applies `l2sim_no_call_fault_to_no_stack_fault` to `l2simHalting` and `validNoCallFaultCall`. |
| 16 | `valid_phi_leaf_call_fits` | `Valid callCode [] flatCert → PhiAgree toy_w flatCert → CallFitsState toy_w 64 (live st0 worldEmpty) leafRootCallStep × NotStackExhaustStep leafRootCallStep`. Uses `phiCallBudget` to convert the flat `cert.φ` call budget to `w`, then reduces `CallFitsState` to `zero + toy_w zero ≤ 64`; the second component is `tt` (`StepBy.moves`). |
| 17 | `haltingClosure` | 8-tuple: `L2Sim ... leafRun callRun × Valid callCode [] flatCert × PhiAgree toy_w flatCert × Runs_B leafProgram toy_w 64 inv0 leafRun × NoStackFault leafRun × NoStackAbort leafRun × CallFitsState ... leafRootCallStep × NotStackExhaustStep leafRootCallStep`. |

Concrete facts used and checked: `leafRun` has real steps
`calls`/`reserves`/`returns`/`halts` and then `stutter`; `callRun` has
`t_call_direct_ok` then `t_jmp`; `leafRuns` supplies `Starts_B` and `FairB`
(`Runs_B`); `leafNoStackFault`/`leafNoStackAbort` supply the fault/abort
premises for `l2simSimEq`; `validCall`/`phiAgreeCall`/`validNoCallFaultCall`
are the concrete flat certificate facts. `valid_sound_to_no_stack_fault`
itself still cannot be instantiated at the leaf because its legacy `InToy`
premise is uninhabited (`ToyProgram.intoy_uninhabited`); the new transfer
`l2simHaltingNoStackFault` goes directly through
`l2sim_no_call_fault_to_no_stack_fault` and does not need legacy `InToy`.

What remains open on (a):

- `valid_phi_leaf_call_fits` is a concrete root-call step result; it does not
  provide a generic all-step `CallFitsState` bridge from `Valid + PhiAgree`
  for arbitrary `RunB`s or a compiled flat/tree simulation. The existing
  generic step-level `flatCallFitsMir` in `L2SimInhabit` is unchanged and
  still needs a flat call-budget guard.
- The flat half of `l2simHalting` still loops by `jmp` after its call (the toy
  machine has no halt state); the MIR half is the genuine halting fragment.
  `fault`, `fault_back` and `abort` are discharged because `leafRun` never
  reaches a stack fault/abort; `live`, `depth`, `at` and the phase-changing
  `R` are non-vacuous.
- There is still no instruction-level compiled correspondence between a flat
  toy run and a MIR run, and no `InToyR` version of the full B4
  `valid_sound_to_no_stack_fault` statement.

## (b) Cell-level iff / semantic countermodel for the old restore

**Status: blocked by the trusted API; no trusted edit was made.** The trusted
`RattleSep.Proofs.Model` module exports only `pub build_model`. Its carrier
types (`Contents`, `Key`, `Index`, `Cells`, `Both`, `Held`, `Sums`,
`Becomes`), `holds`, `from_scale`, `in_units`, `table_at`, `table_cells`, and
`resources` are private. Consequently the client side can only use
`model.0 : Resources`, `model.1.0 : Table ⦃R = modelR⦄ ℕ`, `Available`, and
the already proved `AllowHolds_*`/`AllowPossible` carrier facts in `H1Link`;
it cannot name a cell state, state "cells `0..n-1` hold zero/present", or build
a concrete counterexample state for `Allow modelT (m - w) ⊢ upd (Allow modelT m)`.

Exact minimal trusted API request (one of these routes; all avoid editing any
trusted declaration for the client):

1. **Cell-level public API + characterization (preferred).** Make public the
   carrier type `Both` (and its cell/slot accessors), `Key`, `Index`, `Cells`,
   `holds`, `from_scale`, `in_units`, `Held`, plus a public state builder and a
   checked characterization:
   - `pub holds_table_cells : (t : ℕ) (into : X → U.Any) (injective : ...)
     (r : Pieces X) (g : Both) → ((holds (in_table t into r)).at_view
     no_accesses).holds g ↔ <cell condition on g at every Key>`, in particular
     the instance for `a_table ℕ zero` / `whole` / `zero`;
   - `pub zero_cells_state : (n : ℕ) → Both` (or a `Key → Held` state) whose
     table cells at names `0..n-1` are `some (whole, zero)` and all other
     names are `none`, together with a checked proof that it resides in the
     carrier and satisfies the cell characterization. This would let
     `H1Link` prove `AllowHolds m g` for that state but not
     `AllowHolds (m - w)`-only restoration and finish
     `not_restore : ¬ (Allow modelT (m - w) ⊢ upd (Allow modelT m))`.
2. **Single trusted semantic non-entailment.** `RattleSep.Proofs.Model` cannot
   import `RattleStack.Allow`, so this must be stated in generic table/cell
   terms, for example a public lemma
   `pub model_no_restore : (T : Table ℕ) ...` or a public cell-level
   `table_at_holds_iff` sufficient for the client to instantiate the
   countermodel; alternatively a public `holds_table_cells` plus carrier
   constructor as in (1) is enough.

No cell-level `iff`, no concrete countermodel, and no `¬ restore` theorem is
claimed here. The H1 semantic link remains at the possibility/carrier level
proved by `H1Link` and the new halting instance above.

## (c) Theorem 1 non-vacuity audit (lower priority)

No new ports were added because the existing checked layers already cover
this without duplication:

- Legacy `InToy` is uninhabited for every `p`, `code`
  (`ToyProgram.intoy_uninhabited`); `Vacuity` explicitly marks the legacy
  records and hypotheses empty: `intoy_empty`, `hasRes_witness`,
  `hasResNoFaults_witness`, `t1hyp_empty`, `t1hyp_toy_empty`,
  `theorem1Statement_witness`.
- The repaired `InToyR` route is covered by `PortR`/`PortR2`
  (`T1HypR`, `T1HypR_toy`, `T1CoreR`, `theorem1_leaf_toy_R_core`,
  `theorem1_with_mir_keep_R`), `LeafClose` (`theorem1_leaf_toy_R_closed`,
  `theorem1_leaf_toy_R_closed_keep`) and `L3Closure` (leaf emptiness/pointed
  variants and restricted `L3ModelL3R`/`L3ModelL3` instances).
- Remaining legacy statements in `Witness`, `Theorem1`, `Theorem1Closed`,
  `Theorem1L3`, `Replay`, `KeepBE` still take legacy `InToy` and are therefore
  vacuous as stated rather than ported; unrestricted legacy `L3ModelL3` at the
  leaf and arbitrary-`K` `Keep_B`/`HasRes` remain open (as recorded in the
  prior reports). No duplicate wrappers were added.

## Failed / reverted routes (exact evidence)

1. **Single-term `StepMatchPossible` in `H1StepMatch.antt`.** The first
   combined dependent definition was attempted after scope/import fixes and
   rejected at the kernel/memory limit:
   - `logic\stack\src\H1StepMatch.antt: 0 declaration(s) admitted, 1 rejected, 0 with holes`
   - `verdict out-of-memory`
   - `logic\stack\src\H1StepMatch.antt:31:14: ResourceLimit: in StepMatchPossible: in the check of RattleStack.H1StepMatch.StepMatchPossible: the process could not allocate more memory (one of the checker's tables had grown to 3 MiB when its growth was refused): the process's address-space or memory limit is reached`
   - `antt-cap: peak process 18431.4 MB, peak job 18431.4 MB, cap 18.0 GB`
   The historical pre-session attempt also recorded `ResourceLimit` while the
   kernel unfolded `RattleAssertions.Ghost.each_below` at 18 and 20 GiB.
   **Fix:** split into seven per-constructor lemmas plus a dispatcher
   (`StepMatchPossible`); all 8 admitted.

2. **Single-record `L2Sim` construction in `L2SimHalting.antt`.** Several
   formulations were reverted:
   - Full first draft with `haltingR`/`l2simHalting`/`l2simSimEq` as one
     module: process aborted with `memory allocation of 512 bytes failed`;
     `antt-cap: peak process 18432.0 MB, peak job 18432.0 MB, cap 18.0 GB`.
   - Adding `haltingR` + `l2simHalting` (record literal) to the green root-call
     bridge: `memory allocation of 45056 bytes failed`;
     `antt-cap: peak process 18431.6 MB, peak job 18431.6 MB, cap 18.0 GB`.
   - Generic single-record `l2simSimEq` (no concrete instantiation): after
     fixing scope, `memory allocation of 22528 bytes failed`; after moving to
     public `Check` projections it still failed with
     `memory allocation of 45056 bytes failed`;
     `antt-cap: peak process 18431.7 MB, peak job 18431.7 MB, cap 18.0 GB`.
   - While an intermediate `L2SimHalting` edit was rejected at the cap, a
     cascade appeared in another module:
     `logic\stack\src\Term.antt:190:10: ResourceLimit: in step_fuel_enter: in its elaboration ... could not allocate more memory (one of the checker's tables had grown to 5 MiB when its growth was refused): the process's address-space or memory limit is reached`
     (`peak 18431.9 MB, cap 18.0 GB`).
   **Fix:** split the record fields into `simEq_live`, `simEq_fault`,
   `simEq_fault_back`, `simEq_abort`, `simEq_depth`, made the record literal a
   list of small applications, and added `simEq_not_both` for the live/fault
   contradiction. The tree returned to green at 1,756 declarations
   (`peak 18430.3 MB`) before the concrete aliases/instantiations were added.

3. **Small rejected drafts (fixed in place, no green route reverted):**
   - `H1StepMatch.antt`: missing imports for `◌≡◌`, `◌-◌`, `StackStep`
     constructors, `Lift`/`tt` fields, `live`, `op`, etc.; missing
     `{st = st}`/`{world = world}`/`{arity = arity}` on constructor terms and
     `{p = p}` on `step_match_enter` caused unsolved implicits; all fixed.
   - `L2SimHalting.antt`: `from RattleStack.ConcreteT1 {𝓁}` rejected because
     `ConcreteT1` has no level parameters; removed `{𝓁}`. Missing `pure`,
     `◌+◌`, `Invocation`, `Event`, `Live`, and `cert` clause binding; fixed.
     `simEq_fault_back` initially tried to derive `⊥` from `ToyFaulted`
     without the all-live premise; added the live premise and `simEq_not_both`.
   - `Check.antt`: initially marked `toy_pc` and `toy_used` `pub` too; reverted
     those two marks (only `ToyLive`, `ToyFaulted`, `toy_fn`, `toy_depth` kept
     `pub`).

## Exact final check command and output

Command (exit code 0):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-closures
```

```text
True
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt:7:50: warning: 25 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `lt_of_not-le` and 22 more: take them off those lines (`antt check logic\stack\src\ToyProgram.antt` says where)
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt:19:52: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 14 more: take them off those lines (`antt check logic\stack\src\InToyFix.antt` says where)
logic\stack\src\InToyFix.antt: 62 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt:26:88: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `returned`, `Ends`, `FairB` and 14 more: take them off those lines (`antt check logic\stack\src\Replay.antt` says where)
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt:8:50: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `Call`, `Op` and 7 more: take them off those lines (`antt check logic\stack\src\L2SimInhabit.antt` says where)
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\HasRes.antt:13:52: warning: 56 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 53 more: take them off those lines (`antt check logic\stack\src\HasRes.antt` says where)
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt:12:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `Assumptions`, `Intrinsic` and 7 more: take them off those lines (`antt check logic\stack\src\L3.antt` says where)
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt:9:26: warning: 27 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌<◌` and 24 more: take them off those lines (`antt check logic\stack\src\Theorem1L3.antt` says where)
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ConcreteT1.antt:8:50: warning: 34 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `nonzero_addresses`, `Builtin` and 31 more: take them off those lines (`antt check logic\stack\src\ConcreteT1.antt` says where)
logic\stack\src\ConcreteT1.antt: 87 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt:24:67: warning: 32 names that this file's `use` lines bring in are used by nothing in it: `usual_assumptions`, `pos`, `Ty` and 29 more: take them off those lines (`antt check logic\stack\src\PortR.antt` says where)
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResourcesInst.antt: 25 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1Link.antt: 33 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1StepMatch.antt:9:52: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `upd`, `Call`, `Invocation` and 11 more: take them off those lines (`antt check logic\stack\src\H1StepMatch.antt` says where)
logic\stack\src\H1StepMatch.antt: 8 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt:9:26: warning: 26 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 23 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt:10:50: warning: 91 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `await_reply` and 88 more: take them off those lines (`antt check logic\stack\src\KeepBE.antt` says where)
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimHalting.antt: 17 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR2.antt:17:55: warning: 89 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `await_reply`, `find_thread_local` and 86 more: take them off those lines (`antt check logic\stack\src\PortR2.antt` says where)
logic\stack\src\PortR2.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafClose.antt:11:40: warning: 68 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `◌<◌`, `◌-◌` and 65 more: take them off those lines (`antt check logic\stack\src\LeafClose.antt` says where)
logic\stack\src\LeafClose.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3Closure.antt:13:26: warning: 60 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌≤◌` and 57 more: take them off those lines (`antt check logic\stack\src\L3Closure.antt` says where)
logic\stack\src\L3Closure.antt: 49 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\P03Concrete.antt:9:40: warning: 6 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `prologue`, `Generics` and 3 more: take them off those lines (`antt check logic\stack\src\P03Concrete.antt` says where)
logic\stack\src\P03Concrete.antt: 83 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt:8:40: warning: 78 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `String`, `Room` and 75 more: take them off those lines (`antt check logic\stack\src\Vacuity.antt` says where)
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 30 module(s), 1760 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3993 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 30 module(s), 1760 declaration(s) admitted, 0 not, in 19.92 s
antt-cap: peak process 18430.4 MB, peak job 18430.4 MB, cap 18.0 GB
```

Per-module admitted (sum = 1,760; 30 modules):
Allow 6, Check 111, ResJudge 4, StackMachine 72, Toy 124, ToyProgram 35,
InToyFix 62, Replay 85, L2Sim 54, L2SimInhabit 47, HasRes 90, Theorem1 16,
L3 50, Theorem1L3 7, ConcreteT1 87, PortR 171, ResourcesInst 25, H1Link 33,
**H1StepMatch 8**, Theorem1Closed 12, KeepBE 89, **L2SimHalting 17**,
Witness 57, PortR2 124, LeafClose 80, L3Closure 49, Lib 0, P03Concrete 83,
Term 70, Vacuity 92. Warnings are unused-import warnings only.

## Hygiene summary

- Trusted directories hash-compared to baseline: `logic/sep` 192 files, 0
  differences; `logic/semantics` 172 files, 0 differences; `logic/triples` 26
  files, 0 differences; `logic/guarantees` 57 files, 0 differences.
- `logic/stack/src`: 30 `.antt` files, zero CR, no BOM, zero forbidden
  declaration-token matches.
- No edits to `D:\rq1-work\rattle-src\rattle`, the main repository
  (`C:\Users\Avi\Documents\Default Project` outside this report), or
  `cipher-portfolio/`. No commit or push. The only files written outside the
  work tree are this report and a temporary check-output capture under the
  session temp directory.
- The final work tree `D:\rq1-work\work-closures` is green at 1,760
  declarations / 30 modules / 0 rejected / 0 holes.
