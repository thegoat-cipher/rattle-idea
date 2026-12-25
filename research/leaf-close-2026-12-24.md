# Closing the concrete leaf hypotheses — 2026-12-24

Work tree: `D:\rq1-work\work-leafclose` (fresh copy of the green
`D:\rq1-work\rattle-src\rattle`, 1,465 declarations / 23 modules). The shared source
tree, `cipher-portfolio/`, and the rest of
`C:\Users\Avi\Documents\Default Project` were not edited; the only write outside
the work tree is this report. No commit or push. No raw `antt.exe` was run; the
only checker was the safe wrapper (global mutex, 16 GiB Job Object cap, 180 s):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-leafclose
```

Final result: **green at 1,545 declarations, 0 rejected, 0 holes, 24 modules**,
exit code 0. New module `logic/stack/src/LeafClose.antt` has **80 declarations**,
931 LF lines, 39,871 bytes; `logic/stack/src/Lib.antt` only adds
`pub mod LeafClose` (507 bytes). No other file changed. No trusted
`logic/semantics`, `logic/triples`, `logic/guarantees`, or `logic/sep` file was
edited. No `axiom`/`postulate`/`opaque`/`sorry`/`admit` was added.

---

## 1. Task 1 — `NoResidualAbort K_toy leafProgram` (closed)

`L3.NoResidualAbort` is `(inv) → Admits inv → ¬ AbortEnds p inv k` for the four
residual channels `heap_overflow`, `table_overflow`, `type_overflow`, and
`user_abort` when `K.may_panic ≡ false`; `AbortEnds p inv k` is
`(tr) × MayEnd p inv (aborted k) tr`. The proof is a finite reachability
argument over the raw RattleMachine step relation:

```antt
pub data LcReach : State → Type 0 where
  lr0 : LcReach lcS0   -- running [new_thread (main_call zero)] worldEmpty
  lr1 : LcReach lcS1   -- running [frame reserve node] worldEmpty
  lr2 : LcReach lcS2   -- running [ret ret0v, one pure caller] worldEmpty
  lr3 : LcReach lcS3   -- running [ret ret0v, no callers] worldEmpty
  lr4 : LcReach lcS4   -- halted (returned ret0v) []
  lr5 : LcReach lcS5   -- halted (aborted stack_overflow) []  (allowed)
```

- `lcStepReach : {a b} → LcReach a → Step leafProgram a b → LcReach b` covers all
  compatible `Step`/`StepBy`/`ThreadStep` cases and discharges incompatible ones
  with `thread_shape`, `lcThreadBuiltin`/`lcBuiltinTag`, `ending`, `runs_out`,
  caller-length/frame-shape, and empty-memory checks. At `lr1`, the only exhaust is
  `stack_overflow`, landing in `lr5`; no heap/table/type/user abort is produced.
- `lcStepsReach` lifts the invariant through arbitrary `Steps`.
- `lcProgramEta`, `lcInitialMemoryNil`, `lcStartEq` show any `Starts` from
  `main_call zero` starts at `lcS0` (for every placement).
- `lcReachHalted` + `lcOutcomeTag`/`lcAbortKindOf` show a reachable halted state
  has outcome only `returned ret0v` or `aborted stack_overflow`.
- `lcNoAbortKind`, `lcNoAbortAt`, `lcLeafNoResidual` conclude
  `lcLeafNoResidual : NoResidualAbort K_toy leafProgram`. (The `stack_overflow`
  outcome `lr5` is reachable at the frame node but is deliberately not a residual
  channel; `K_toy.may_panic ≡ false` holds, and the proof also excludes
  `user_abort` unconditionally.)

This closes the **only** open hypothesis of `theorem1_leaf_toy_R_core`.

## 2. Task 2 — universal `is_built` and `handshake_code` fields

Both universal fields are false for arbitrary `exec : L3.Exec`; proved
negations and the exact obstruction:

```antt
lcBadExec = record leafExec { preamble = [] }

lcEmptyPreambleNoHandshake :
    (exec : Exec) → exec.preamble ≡ [] → ¬ Handshake_code exec 64
lcNotUniversalHandshake : ¬ ((exec : Exec) → Handshake_code exec 64)
lcNotUniversalBuilt :
    ¬ ((exec : Exec) → IsBuiltFrom_φ leafProgram exec toy_w toy_w 64)

-- strongest checked variant:
lcIsBuiltToHandshake :
    {exec : Exec} → IsBuiltFrom_φ leafProgram exec toy_w toy_w 64
    → Handshake_code exec 64        -- projection `.handshake`
```

The obstruction is the arbitrariness of `exec.preamble` (an empty preamble has
no `p_claim_stack` at `claim_at`, contradicting `claim_ok` through
`no_none_some`); `IsBuiltFrom_φ` itself carries `handshake`, so the same empty
preamble also refutes the universal build field. The singleton concrete fields
for `leafExec` are the existing checked `ConcreteT1.leafHandshakeCode` and
`ConcreteT1.leafBuilt`; the implication `IsBuiltFrom_φ → Handshake_code` is the
strongest unconditional variant over arbitrary `exec`.

## 3. Task 3 — concrete leaf `MIRRun`, `FairMIR`, `IsFair`, `Starts_B`, replay

New concrete pieces at the leaf (`inv0`, `worldEmpty`, `st0`):

```antt
lcAft0 = at_node (root (enter leafProgram (main_call zero))) (pure ∷ [])
lcAft1 = at_node (root ret0) (pure ∷ [])
lcAft2 = at_node (root (pure ret0v)) []
lcD1/lcD2/lcD3 = running [ lcAft0/1/2 ] worldEmpty
lcMirStep0..lcMirStep3 : literal Step.schedules ... (StepBy.moves/halts ...)
lcMirState / lcMirStep   -- 4 concrete steps, then Step.pauses lcS4 forever
lcMirRun : MIRRun leafProgram worldEmpty inv0      -- starts = refl
lcMirFairWitness / lcFairMIR : FairMIR lcMirRun   -- later = now
lcRun = runOfR T lcMirRun                         -- inside the Resources/Table section
lcFairRun : (it : Assumptions) → IsFair (may_block it) lcRun
lcMirNoStackExhaust : (t : ℕ) → NotStackExhaustStep (lcMirStep t)
lcStartsB : Starts_B leafProgram inv0 (live st0 worldEmpty)  -- alias of leafStarts
```

`lcFairRun.to_threads` chooses `later = suc (suc (suc (suc now)))` (halted, so
`is_runnable ... ≡ false` contradicts `≡ true`); `to_writes` chooses
`settled = now` and `lcMirMissedWritesTrue` proves every `missed_writes` list is
`[]` (`all` returns `true`). `lcLeafReplay` instantiates
`replay_has_res_fair_R T` at the leaf using `leafInToyC`, `leafResProofNil T`,
`lcMirRun`, `st0`, `lcStartsB`, `lcMirNoStackExhaust`, `lcFairRun it`, and
`leafRequiresR`:

```antt
lcLeafReplay : (it : Assumptions) →
    (rB : RunBE leafProgram toy_w 64 inv0)
    × Runs_BE leafProgram toy_w 64 inv0 rB
    × NoStackFaultBE rB × NoStackAbortBE rB
    × EndsAsK_E K_toy rB × EndsTotalE K_toy rB
```

Previously open `MIRRun` / `IsFair` / `Starts_B` and the fair replay instantiation
are now closed at the leaf (for every `it`), with all six output fields concrete.

## 4. Task 4 — fully closed leaf theorem

```antt
theorem1_leaf_toy_R_closed :
    ConclL3R T PortNilArgs leafProgram toy_w port_leafBody K_toy 64 toy_w
      usual_assumptions leafExec leafErun
theorem1_leaf_toy_R_closed = theorem1_leaf_toy_R_core T lcLeafNoResidual

theorem1_leaf_toy_R_closed_keep :
    (it : Assumptions) →
    ConclL3R T PortNilArgs leafProgram toy_w port_leafBody K_toy 64 toy_w
      usual_assumptions leafExec leafErun
    × (rB : RunBE leafProgram toy_w 64 inv0)
      × Runs_BE leafProgram toy_w 64 inv0 rB
      × NoStackFaultBE rB × NoStackAbortBE rB
      × EndsAsK_E K_toy rB × EndsTotalE K_toy rB
```

Both are fully closed (no `NoResidualAbort`, no universal `is_built` /
`handshake_code`, no `MIRRun`/fairness/`Starts_B`/replay premise) beyond the
section parameters `R : Resources`, `T : Table ℕ` and the chosen `it`.

**Exact remaining gaps (unchanged / structural):**

- `theorem1_leaf_toy_R` (the route that keeps the universal `is_built` /
  `handshake_code` fields) is not closed and cannot be: both universals are
  refuted above; the closed theorem uses the core/witness route instead.
  Likewise `theorem1_with_mir_keep_R` takes `H : T1HypR_toy` with these universal
  fields, so it has no leaf instance; `theorem1_leaf_toy_R_closed_keep` supplies
  the corresponding closed conclusion + replay package directly.
- `L3ModelL3R`, `HypToyL3R` / legacy `HypToyL3` (legacy `InToy` already
  uninhabited), and general `SequentialSubset` / `L3Model` remain as before; no
  universal executable/MIR correspondence was constructed.
- `Keep_B`/`HasRes` for arbitrary `K` remain open (only `K_toy` at leaf).
- The legacy modules remain intact and byte-identical.

## 5. New declarations (`LeafClose.antt`, 80)

Helpers and tags: `lcBoolTag`, `lcAbortTag`, `lcBuiltinTag`, `lcNodeBuiltin`,
`lcThreadBuiltin`, `lcThreadCallers`, `lcSomeIs`, `lcSomeInj`, `lcSingleGet`,
`lcSetSingleEq`, `lcIsAsleepNil`, `lcRunningSetSingle`.

States/shapes and reductions: `lcStartThread`, `lcThread1`, `lcThread2`,
`lcThread3`, `lcS0`..`lcS5`, `LcReach` (with `lr0`..`lr5`), `lcRootEnter`,
`lcRetRoot`, `lcPureRoot`, `lcNewIs`, `lcEqNewCalls`, `lcReserveIs`,
`lcEqReserve`, `lcReturnsIs`, `lcEqReturns`, `lcRet3Is`, `lcEqRet3`.

Reachability / NoResidual: `lcStepReach`, `lcStepsReach`, `lcProgramEta`,
`lcInitialMemoryNil`, `lcStartEq`, `lcOutcomeTag`, `lcAbortKindOf`,
`lcReturnedNeAborted`, `lcReachHalted`, `lcNoAbortKind`, `lcNoAbortAt`,
`lcLeafNoResidual`.

Task 2: `lcBadExec`, `lcEmptyPreambleNoHandshake`, `lcNotUniversalHandshake`,
`lcNotUniversalBuilt`, `lcIsBuiltToHandshake`.

Task 3/4: `lcAft0`, `lcAft1`, `lcAft2`, `lcD1`, `lcD2`, `lcD3`, `lcSrc01`,
`lcSrc12`, `lcSrc23`, `lcEnding3`, `lcMirStep0`, `lcMirStep1`, `lcMirStep2`,
`lcEndAft2`, `lcMirStep3`, `lcMirState`, `lcMirStep`, `lcMirRun`,
`lcMirFairWitness`, `lcFairMIR`, `lcHaltedRunnableFalse`, `lcMirNoStackExhaust`,
`lcStartsB`; inside the `Resources`/`Table` section: `lcRun`,
`lcMirMissedWritesTrue`, `lcFairRun`, `lcLeafReplay`,
`theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep`.

## 6. Proved vs open

| Item | Status | Declarations |
|---|---|---|
| `NoResidualAbort K_toy leafProgram` | **Proved (closed)** | `lcLeafNoResidual` |
| Finite reachability invariant (`LcReach`, step/step-list preservation, start state) | **Proved** | `lcStepReach`, `lcStepsReach`, `lcStartEq` |
| Universal `is_built` / `handshake_code` at leaf | **Refuted / exact obstruction proved** | `lcNotUniversalBuilt`, `lcNotUniversalHandshake`, `lcEmptyPreambleNoHandshake`, `lcIsBuiltToHandshake` |
| Concrete `MIRRun` / `FairMIR` / `IsFair` / `Starts_B` / `NotStackExhaustStep` at leaf | **Proved** | `lcMirRun`, `lcFairMIR`, `lcFairRun`, `lcStartsB`, `lcMirNoStackExhaust` |
| `replay_has_res_fair_R` instantiated at leaf | **Proved** | `lcLeafReplay` |
| Closed leaf T1 conclusion + replay package | **Proved (no remaining hypotheses beyond `R`, `T`, `it`)** | `theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep` |
| `theorem1_leaf_toy_R` universal-field route / `theorem1_with_mir_keep_R` | **Not closed (universals false)** | — |
| `L3ModelL3R`, `HypToyL3R`, general `SequentialSubset` | **Open (as before)** | — |

## 7. Failed / reverted attempts and corrections

1. Imported `leafHandshakeCode`, `leafBuilt`, `leafWorld` from `ConcreteT1`
   (private) — rejected; removed (used `leafExec` and the public `ConcreteT1`
   fields only where needed; no visibility edit to `ConcreteT1`).
2. `lcSomeInj {x = x} p = subst lcSomeIs p refl` failed with implicit level/type
   mismatch; changed to `subst (lcSomeIs x) p refl`.
3. Equality inversion by matching `refl` was rejected because `≡` is the cubical
   `Path` type (not an inductive equality constructor). Replaced with predicate
   transports: `lcNewIs` / `lcEqNewCalls`, `lcReserveIs` / `lcEqReserve`,
   `lcReturnsIs` / `lcEqReturns`, `lcRet3Is` / `lcEqRet3`.
4. `lcStepReach` `lr1` reserve target `hAfter` had the opposite orientation;
   wrapped the composition in `sym`.
5. `lcStepReach` `lr2` `StepBy.cleans_up` and `lr3` `ThreadStep.returns` both
   had the same `thread_shape` (ret) as their sources; replaced `thread_shape`
   contradiction with caller-list length contradiction (`lcThreadCallers` +
   `length`).
6. `omega` did not read `AbortEnds` directly in `lcLeafNoResidual`; corrected to
   invoke `lcNoAbortKind ... (λ h. omega h)` per `AbortKind`, and proved
   outcome/abort tag separation through `lcOutcomeTag`/`lcAbortKindOf`.
7. Missing scopes `inv0`, `state_live`, `live`; `runOfR` needed `⦃R⦄`/`T`; moved
   `lcRun`, `lcMirMissedWritesTrue`, `lcFairRun` into the
   `mod _ ⦃R : Resources⦄ (T : Table ℕ)` section and called `runOfR T lcMirRun`.
8. Public `theorem1_leaf_toy_R_closed` exposed private `LcReach`; marked
   `pub data LcReach`.
9. `ConclL3R` from `PortR2` takes section `T` explicitly from outside; added `T`
   in both public theorem signatures.
10. `theorem1_leaf_toy_R_closed_keep` initially returned a 2-tuple; `×` is flat,
    so rewrote to `(theorem1_leaf_toy_R_closed, rk.0, rk.1, rk.2, rk.3, rk.4, rk.5)`
    with `rk = lcLeafReplay it`.
11. `lcNewIs` parameter named `inv0` shadowed a definition (warning); renamed to
    `invr`/`nextr`/`csr`.
12. No failed route remains; no green declaration was reverted. Intermediate
    checks were red only while iterating on these local errors; the final tree is
    green with 0 rejected and 0 holes.

## 8. Hygiene

All 24 `.antt` files in `logic/stack/src`: LF-only, zero CR bytes, no BOM, zero
matches for forbidden declaration tokens (`axiom`, `postulate`, `opaque`, `sorry`,
`admit`). Check output: `files 24`, `cr []`, `bom []`, `forb []`.
`LeafClose.antt`: 931 LF lines, 39,871 bytes; `Lib.antt`: 507 bytes. No
`antt.exe` run directly.

## 9. Final check output (exact)

Command (exit code 0):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-leafclose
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
logic\stack\src\Theorem1Closed.antt:9:26: warning: 26 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 23 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt:10:50: warning: 91 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `await_reply` and 88 more: take them off those lines (`antt check logic\stack\src\KeepBE.antt` says where)
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt:24:67: warning: 32 names that this file's `use` lines bring in are used by nothing in it: `usual_assumptions`, `pos`, `Ty` and 29 more: take them off those lines (`antt check logic\stack\src\PortR.antt` says where)
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR2.antt:17:55: warning: 89 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `await_reply`, `find_thread_local` and 86 more: take them off those lines (`antt check logic\stack\src\PortR2.antt` says where)
logic\stack\src\PortR2.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafClose.antt:11:40: warning: 68 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `◌<◌`, `◌-◌` and 65 more: take them off those lines (`antt check logic\stack\src\LeafClose.antt` says where)
logic\stack\src\LeafClose.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt:8:40: warning: 78 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `String`, `Room` and 75 more: take them off those lines (`antt check logic\stack\src\Vacuity.antt` says where)
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 24 module(s), 1545 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3739 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 24 module(s), 1545 declaration(s) admitted, 0 not, in 9.73 s
antt-cap: peak process 16367.5 MB, peak job 16367.5 MB, cap 16.0 GB
```

Per-module admitted: Allow 6, Check 111, ResJudge 4, StackMachine 72, Toy 124,
ToyProgram 35, InToyFix 62, Replay 85, L2Sim 54, L2SimInhabit 47, HasRes 90,
Theorem1 16, L3 50, Theorem1L3 7, ConcreteT1 87, Theorem1Closed 12, KeepBE 89,
PortR 171, Witness 57, PortR2 124, **LeafClose 80**, Lib 0, Term 70, Vacuity 92
(sum 1,545). Warnings are unused-import warnings only.
