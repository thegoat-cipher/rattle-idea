# Vacuity audit of the 989-declaration RQ1 stack library — 2026-12-24

Work tree: `D:\rq1-work\work-vacuity` (fresh copy of the green
`D:\rq1-work\rattle-src\rattle`, 989 declarations / 19 modules).
Only `logic/stack/src/Vacuity.antt` (new, 92 declarations, 24,913 bytes,
672 LF lines) and `logic/stack/src/Lib.antt` (added `pub mod Vacuity`) were
changed in the work tree. No trusted `logic/semantics`, `logic/triples`,
`logic/guarantees`, or `logic/sep` file was edited. `D:\rq1-work\rattle-src\rattle`,
`cipher-portfolio/`, and the rest of `C:\Users\Avi\Documents\Default Project`
were not edited; the only file written outside the work tree is this report.
No commit/push. The only checker invocation was the safe wrapper
`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-vacuity`
(global mutex, 16 GiB Job Object cap, 180 s). Final result: **1,081 declarations
admitted, 0 rejected, 0 holes, 20 modules**, exit code 0
(989 baseline + 92 `Vacuity`).

Hygiene: all 20 `.antt` files in the work tree are LF-only, zero CR bytes, no
BOM, and zero matches for `\b(axiom|postulate|opaque|sorry|admit)\b`.
Note: after the snapshot was copied, live `rattle-src` gained visibility-only
`pub` changes in `L3.antt` (`SpawnFreeBody`) and `Theorem1L3.antt`
(`HypToyL3`, `L3ModelL3`, `ConclL3`, `theorem1_l3_toy`); those live edits were
not made here and were not merged into this work tree.

## 1. New findings

1. **`T1Hyp` and `T1Hyp_toy` are empty.** Both records contain
   `in_toy : InToy p code`; `ToyProgram.intoy_uninhabited` gives
   `t1hyp_empty : T1Hyp → ⊥` and `t1hyp_toy_empty : T1Hyp_toy → ⊥` for every
   section parameter set (`Vacuity.antt`). Consequently `HypL3` and
   `HypToyL3` (definitionally `T1Hyp` / `T1Hyp_toy` at L3 parameters) are also
   uninhabited. `Theorem1Statement` / the restricted theorem are *inhabited
   vacuously* (`theorem1Statement_witness` uses `absurd (t1hyp_empty H)`); no
   executable/MIR hypotheses are needed. The closed corollary
   `theorem1_restricted_closed` and `theorem1_l3{_toy}` are conditional on
   these empty records.
2. **`Keep_BE` is empty for the concrete leaf program, all `K`, all `B`**
   (`keepBE_leaf_false : (K) (B) → Keep_BE leafProgram toy_w K B → ⊥`). The
   already-present `KeepBE.keep_BE_false` still takes `hin : InToy p code`
   (itself empty), so it did not by itself establish non-vacuity; the new
   proof removes `InToy`, constructs concrete `Starts_B`, `RunBE` and
   `FairBE` runs, and splits on `B < 64` vs `64 ≤ B` (root `calls_fault` or
   `calls` followed by `exhausts_any` at the leaf's `for_frame` node).
3. **`Keep_B` is empty at `B = 0` for the leaf program**
   (`keepB_leaf_zero_false : (K) → Keep_B leafProgram toy_w K 0 → ⊥`), while
   `RunB`, `FairB`, `Runs_B`, `Starts_B` are inhabited at concrete states
   (`badRunLeaf`, `badFairLeaf`, `badRunsLeaf`, `startsB_leaf`). `Keep_B` at
   `B ≥ 64` remains open (not inhabited by any checked witness).
4. **The `Witness` abort hypothesis `henter : enter p mainInv ≡ abortTree` is
   empty for `leafProgram`** (`enter_leaf_never_abortTree`, using
   `leaf_enter_nil` and root tags). The abort-run lemmas in `Witness` therefore
   have no leaf instance. For arbitrary `p` the general claim that every
   `enter p inv` has a `reserve for_frame` root is not formalized here (only
   `tree_for none` is; the `some f` denotation-prologue unfolding was left
   unproved), so the general `henter` status is recorded as unknown/unproved.
5. **`HasRes` and `HasResNoFaults` are inhabited vacuously** from empty
   `InToy` (`hasRes_witness`, `hasResNoFaults_witness`): the implication types
   are true, but no `InToy` instance exists. This does not refute the
   implications; it means their `InToy` hypothesis can never be supplied.
6. `l2model_of_main` could not be stated for arbitrary abstract `Side`
   parameter (that section parameter is not a record); at the L3 instantiation
   the existing checked `Theorem1L3.l2model_l3` proves it given
   `SequentialSubset p`.

## 2. Per-target audit

Statuses: **Inhabited** = concrete checked term exists (name given);
**Empty** = checked proof of `Type → ⊥` (for the stated parameters);
**Unknown** = not proved either way, reason given; **Private** = target is
private to its module and cannot be named from `Vacuity.antt`.

### 2.1 Toy / stack-machine / resolver hypotheses

| Target | Status | Witness / emptiness theorem |
|---|---|---|
| `Toy.InToy` | **Empty** (all `p`, `code`) | `ToyProgram.intoy_uninhabited`; alias `Vacuity.intoy_empty` |
| `InToyFix.InToyR` | **Inhabited** | `InToyFix.leafInToy`, `InToyFix.leafInToyTables` |
| `RequiresToy` | **Inhabited** | `requiresToy_witness : RequiresToy mainInv` |
| `ToyArgs` | **Inhabited** | `toyArgs_nil : ToyArgs []`, `toyArgs_single`; `ToyArgs _ = ⊥` for other shapes |
| `ResProof` | **Inhabited**; empty below 64 for `toy_w` | `leafCodeResProof B hB : ResProof T toy_w leafCode K_toy ToyArgs B` for `64 ≤ B`; existing `Toy.P0/P1/P2/P3` (and `P2_universal`), `InToyFix.leafResProof` (`zero_w`, any `B`), `Toy.necessity` / `Witness.witness_no_resproof` (`B < 64` impossible) |
| `Res` | **Inhabited** | `res_witness : Res T toy_w leafCode zero zero ret0` (`d_ret`); `resRow_witness` gives the `frame ret0` body |
| `ResRow` | **Inhabited** | `resRow_witness : ResRow T toy_w leafCode zero []`; existing `rowP0`, `rowP1`, `rowP2`, `rowP3` |
| `ResMatch` | **Inhabited** | `resMatch_witness : ResMatch T toy_w leafCode (ret ret0v) (d_ret ...)` (`rm_ret`) |
| `ResCtx` | **Inhabited** | `resCtx_witness : ResCtx T toy_w leafCode zero [] []` (`rc_nil`) |
| `LiveMatch` | **Inhabited** | `liveMatch_witness` at `at_node (ret ret0v) []`, `frames=[]`, `used=0` |
| `MatchState` | **Inhabited** (live branch) | `matchState_witness`; `halted` branch is `Unit`; `stack_fault` branch is `Lift ⊥` (not separately checked) |
| `Keep_B` | **Empty at `B=0`**, unknown for `B ≥ 64` | `keepB_leaf_zero_false`; `B<64` follows from `Witness.witness_fails_keep_B` + `startsB_leaf` (Witness lemma is private); no high-budget witness |
| `HasRes` | **Inhabited vacuously** (all params) | `hasRes_witness` via `intoy_uninhabited` |
| `HasResNoFaults` | **Inhabited vacuously** (all params) | `hasResNoFaults_witness` via `intoy_uninhabited` |
| `Keep_BE` | **Empty** for `leafProgram`, `toy_w`, all `K`, all `B` | `keepBE_leaf_false` (new unconditional counterexample; old `KeepBE.keep_BE_false` assumes empty `InToy`) |
| `RunB` | **Inhabited** | `L2SimInhabit.stutterRun` (stuttering), `badRunLeaf` (faulting concrete run), `haltedRunLeaf` |
| `Runs_B` | **Inhabited** | `badRunsLeaf : Runs_B leafProgram toy_w 0 mainInv badRunLeaf` |
| `FairB` | **Inhabited** | `badFairLeaf : FairB badRunLeaf` (and `FairBE` witnesses for extended runs) |
| `Starts_B` | **Inhabited** | `startsB_leaf : Starts_B leafProgram mainInv (live leafStack leafWorld)` |
| `Ends` | **Inhabited** | `ends_witness : Ends haltedRunLeaf (aborted stack_overflow) []` |
| `NoStackFault` | **Inhabited** | existing `L2SimInhabit.l2simCallNoStackFault : NoStackFault stutterRun` |
| `NoStackAbort` | **Inhabited** | `noStackAbort_stutter : NoStackAbort (stutterRun {𝓁})` |

### 2.2 Check / L2Sim hypotheses

| Target | Status | Witness / emptiness theorem |
|---|---|---|
| `Check.Valid` | **Inhabited** | `L2SimInhabit.validCall : Valid callCode [] flatCert`; `emptyValid : Valid emptyCode [] certAny`; `Check.fixtValid` exists but is private |
| `ToyRun` | **Inhabited** | `L2SimInhabit.callRun : ToyRun callCode [] flatCert 64` |
| `NoCallFault` | **Inhabited** | `L2SimInhabit.validNoCallFaultCall` (equals `NoCallFault callRun`); `Check.faultRun` disproves it privately |
| `ProbeWitness` | **Inhabited** | `probeWitness_witness : ProbeWitness probeCert zero 1 4096 zero probeCode` |
| `ProbeOK` | **Private**; inhabited for `sub`/`nop` in `probeWitness_witness` | `ProbeOK` is private in `Check`; a concrete `ProbeWitness` for `sub 4096` is checked via `probeWitness_witness`; no externally nameable `ProbeOK` term |
| `GapsOK` | **Private**; inhabited inside `probeWitness_witness.gaps` | `GapsOK` is private in `Check`; `probeWitness_witness` checks its concrete gaps field; private `Check.Gaps_boundary_at_8193` also exists |
| `PageGapsOK` (hypothesis of `pages_covered_abs`) | **Private**; not added | `PageGapsOK` and `pages_covered_abs` are private in `L2Sim`; definition has `PageGapsOK d imm [] = ⊥`; nonempty instances (e.g. `d=0, imm=0, ks=[0]`) were not added because the name is not importable; not proved either way externally |
| `L2Sim` | **Inhabited** | `L2SimInhabit.l2simCall` |
| `PhiAgree` | **Inhabited** | `L2SimInhabit.phiAgreeCall` |
| `ValidNoCallFault` | **Inhabited** | `L2SimInhabit.validNoCallFaultCall` |

### 2.3 L3 records

| Target | Status | Witness / reason |
|---|---|---|
| `Exec` | **Inhabited** | `leafExec` |
| `Handshake_code` | **Inhabited** | `handshakeCode_witness : Handshake_code leafExec zero` |
| `Handshake_ok` | **Inhabited** | `handshakeOk_witness : Handshake_ok leafExecRun zero` |
| `TableAgree` | **Inhabited** | `tableAgree_witness : TableAgree toy_w toy_w leafProgram` (`φ = w`, proof `refl`) |
| `IsBuiltFrom_φ` | **Inhabited** | `isBuilt_witness : IsBuiltFrom_φ leafProgram leafExec toy_w toy_w zero` (uses `emptyValid`, `handshakeCode_witness`, empty table cover) |
| `Requires` | **Inhabited** | `requires_witness : Requires leafInput` |
| `Side` | **Inhabited** | `side_witness : Side toy_w 64 leafInput` |
| `SequentialSubset` | **Unknown / not proved** | need `SpawnFreeProgram leafProgram`; private `SpawnFreeBody` in this snapshot blocks closed construction (live `rattle-src` later made it `pub`, not merged here). Semantically expected true for `leafProgram` |
| `RunOf` | **Unknown / not attempted** | requires a concrete `MayEnd ...`; no trusted-machine run ending was built |
| `EnvLedger` | **Inhabited** | `envLedger_witness : EnvLedger leafExecRun leafExec zero` |
| `FairNonKilled` | **Inhabited** | `fairNonKilled_witness : FairNonKilled leafExecRun` |
| `NoResidualAbort` | **Unknown / not attempted** | needs all admitted `main_call zero` runs to avoid residual aborts; no concrete run/Machine inversion built |
| `ResidualLedger` | **Inhabited** | `residualLedger_witness` (all statuses `rs_not_reachable`, `may_panic = false`) |
| `ManifestNoResidual` | **Inhabited** | `manifestNoResidual_witness : ManifestNoResidual residualLedger_witness` (`tt` four times) |
| `MeetsClaim_φ` | **Unknown / not attempted** | depends on `NoResidualAbort` and concrete `MayEnd`; no witness or emptiness proof |

### 2.4 Theorem 1 records and hypotheses

| Target | Status | Witness / emptiness theorem |
|---|---|---|
| `Theorem1.T1Hyp` | **Empty** (all params) | `t1hyp_empty` (via `H.in_toy` + `intoy_uninhabited`) |
| `Theorem1.T1Hyp_toy` | **Empty** (all params) | `t1hyp_toy_empty` |
| `L2Model` | **Not inhabited generically**; L3 instance conditional | the section parameter `Side` is abstract, so no generic term was added; existing checked `l2model_l3` proves the L3-instance L2Model from `hseq : SequentialSubset p` (which itself has no added witness) |
| `L3Model` | **Unknown / not proved** | needs `L3Witness` for every fair run (`Explains` / executable-MIR correspondence open) |
| `L2ModelL3` | name not present; likely `l2model_l3` | `Theorem1L3.l2model_l3` has a checked proof term (inhabited theorem requiring `hseq : SequentialSubset p`); `L3ModelL3` is the L3 alias of `L3Model`, unknown |
| `HypToyL3` | **Empty** | definitionally `T1Hyp_toy` at L3 parameters; `t1hyp_toy_empty` applies. `HypL3` likewise empty |
| `Theorem1Statement` | **Inhabited vacuously** | `theorem1Statement_witness` (takes `H : T1Hyp` and returns `absurd (t1hyp_empty H)`); `theorem1_restricted` also inhabits it only with `L2Model` and `L3Model` |
| `Theorem1Closed` / `Theorem1L3` hypotheses | mixed | `replay_has_res_old`, `has_res_old_keep_BE` take `InToy` (empty) so their implication types are vacuous; `theorem1_l3` / `theorem1_l3_toy` take empty `HypL3` / `HypToyL3`; `replay_keep_BE` has no `InToy` but depends on `MIRRun`, `FairMIR`, `Keep_BE` (empty for leafProgram/toy_w, unknown generally), `Starts_B` (inhabited), etc. No full inhabiting witness for `replay_keep_BE` hypotheses |

### 2.5 Witness / Term targets

| Target | Status | Witness / emptiness theorem |
|---|---|---|
| `Witness` hypothesis `Starts_B` | **Inhabited** | `startsB_leaf` |
| `Witness` hypothesis `henter` (`enter p mainInv ≡ abortTree`) | **Empty for `leafProgram`**; general unknown | `enter_leaf_never_abortTree`; general `enter` root-tag proof not completed (private unfolding of `denotation` prologue body) |
| `Term.RootFuel` | **Inhabited** | `rootfuel_leaf B hB : RootFuel T toy_w leafCode K_toy B ToyArgs (leafCodeResProof B hB)` for `64 ≤ B` |
| `Term.FDeriv` | **Inhabited** | `fderiv_witness : FDeriv T toy_w leafCode (suc zero) zero zero (pure ret0v)` |
| `Term.FuelState` | **Inhabited** | `fuelState_witness` at a live `ret ret0v` state |
| `Term.LiveFuel` | **Inhabited** | `liveFuel_witness` (credit `0 + 0 ≡ 0`) |

## 3. Failed / reverted attempts and corrections

1. `root_enter_some`/`tree_for_some_node` initially tried `refl` with the
   continuation set to `denotation` itself, missing the inner `for_tables`
   reserve layer; rejected, and the general-`p` `enter` root-tag lemma was
   scoped down to the checked leaf-specific `enter_leaf_never_abortTree`
   (using `InToyFix.leaf_enter_nil`). `tree_for_none_node` was admitted and
   kept. The `unfolding tree_for reserving` line was reported as doing
   nothing and was removed.
2. `sequentialLeaf` attempted a `SequentialSubset leafProgram` witness; its
   `spawn_free` clause was rejected because `SpawnFreeBody` is private in this
   tree snapshot and `refl`/transport cannot name its motive. Declaration
   removed; `SequentialSubset` recorded unknown/blocked.
3. `badStepLeaf` / `badStepLeafE` first used a single `(suc t)` stutter clause;
   rejected (`badStateLeaf (suc t)` does not reduce for variable `t`). Split
   into `zero`, `suc zero`, `suc (suc n)` clauses; admitted.
4. Several signatures initially used `abbrev f (B : ℕ) : ...` binder-before-
   colon form (parse error); rewritten as `abbrev f : (B : ℕ) → ...`.
5. `envLedger_witness` initially had `leafInput.reserve = 0` against
   `leafExec.reserve = 4112`; corrected `leafInput.reserve = 4112`.
   `handshakeOk_witness` initially had `handshake_rsp = 1000 < reserve + 16`
   so `omega` failed; raised to `1,000,000`.
6. `rootfuel_leaf` initially set `fd_ret` under `fd_reserve {f = zero}` but
   `fd_ret` has fuel `suc zero`; fixed to `{f = suc zero}` and returned
   `suc (suc zero)` as fuel.
7. `noStackAbort_stutter` first lacked level argument on `stutterRun` and used
   a variable named `tr` shadowing `tr`; fixed to `(stutterRun {𝓁})` and
   `trace`. Missing `Ends` import fixed.
8. A tentative generic `l2model_of_main` inside the arbitrary-`Side` section
   was rejected (`Side` is an abstract predicate parameter, not a record);
   removed, leaving `l2model_l3` as the checked L3-instance result.
9. `T1HypHere`/`T1HypToyHere` initially failed with unsolved implicit levels
   in `ExecRun`; supplied `ExecRun {𝓁} Inputs` in the section signatures.

No rejected declaration remains in the final tree; no green route was
reverted.

## 4. Final check (exact output)

Command:

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-vacuity
```

Exit code 0:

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
logic\stack\src\HasRes.antt:13:52: warning: 56 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 53 more: take them off those lines (`antt check logic\stack\src\HasRes.antt` says where)
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt:7:50: warning: 25 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `lt_of_not-le` and 22 more: take them off those lines (`antt check logic\stack\src\ToyProgram.antt` says where)
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt:19:52: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 14 more: take them off those lines (`antt check logic\stack\src\InToyFix.antt` says where)
logic\stack\src\InToyFix.antt: 60 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt:26:88: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `returned`, `Ends`, `FairB` and 14 more: take them off those lines (`antt check logic\stack\src\Replay.antt` says where)
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt:9:26: warning: 26 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 23 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt:10:50: warning: 91 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `await_reply` and 88 more: take them off those lines (`antt check logic\stack\src\KeepBE.antt` says where)
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt:8:50: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `Call`, `Op` and 7 more: take them off those lines (`antt check logic\stack\src\L2SimInhabit.antt` says where)
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt:12:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `Assumptions`, `Intrinsic` and 7 more: take them off those lines (`antt check logic\stack\src\L3.antt` says where)
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt:9:26: warning: 27 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌<◌` and 24 more: take them off those lines (`antt check logic\stack\src\Theorem1L3.antt` says where)
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt:8:40: warning: 78 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `String`, `Room` and 75 more: take them off those lines (`antt check logic\stack\src\Vacuity.antt` says where)
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 20 module(s), 1081 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3316 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 20 module(s), 1081 declaration(s) admitted, 0 not, in 8.47 s
antt-cap: peak process 16359.0 MB, peak job 16359.0 MB, cap 16.0 GB
```

Per-module admitted: Allow 6, Check 111, ResJudge 4, StackMachine 72, Toy 124,
HasRes 90, ToyProgram 35, InToyFix 60, Replay 85, Theorem1 16, Theorem1Closed
12, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, Lib 0, Term 70, Theorem1L3 7,
**Vacuity 92**, Witness 57 (sum 1,081). Warnings are unused-import warnings only.

Hygiene check output: `files 20`, `cr []`, `bom []`, `forb []`.
`Vacuity.antt`: 672 LF lines, 24,913 bytes; `Lib.antt`: 441 bytes.
