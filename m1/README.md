# M1 toy library — `RattleStack` (AnTT)

Status: **partial M1 kill-gate artifact; M1 is not green.** This directory holds the AnTT
toy library that typechecks under the Rattle tree at commit `3237c14` (commit dated
2026-12-17). Round 3 (2026-12-24, commit `5d4a10b`) admits **457 declarations in 9 modules**
(round 0: 180; round 1: 220; partial round-2 baseline: 239; round 2: 279). Round 2 added 40
declarations in `Toy.antt` (`InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`,
`step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`,
`no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`,
`has_res_no_faults`). Round 3 merged all four previously checked draft layers:
`Term.antt` (70), `Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile
with `Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111,
Toy 120 → 124); `ResJudge.d_call.spend` now has the split form consumed by
`ResCtx`/`step_match_enter`. It is a new library only: nothing under `logic/semantics`,
`logic/triples`, `logic/guarantees` or `logic/sep` is edited, and no `axiom` or trusted
primitive is added. Definitions are toy/proposed; see [`../m1-status.md`](../m1-status.md)
for item-by-item kill-gate status,
[`../research/merge-round3-2026-12-24.md`](../research/merge-round3-2026-12-24.md) for the
round-3 merge, [`../audit/implementation-round-2-2026-12-23.md`](../audit/implementation-round-2-2026-12-23.md)
for round 2 (and [`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md)
for round 1), and [`../STACK-BOUNDED.md`](../STACK-BOUNDED.md) for the checked-versus-assumed
manifest. The 2026-12-23 batch is indexed in [`../research/README.md`](../research/README.md).

## Contents

The layout mirrors Rattle's `rattle/logic/stack/`:

| Path | Content (toy/proposed M1 vocabulary) |
|---|---|
| `rattle/logic/stack/antt-project.json` | `RattleStack` project file; mounts `../assertions`, `../semantics/...`, `../triples`, `../../antt/...` |
| `rattle/logic/stack/src/Lib.antt` | re-exports `Allow`, `Check`, `ResJudge`, `StackMachine`, `Term`, `Theorem1`, `Toy`, `Witness` |
| `rattle/logic/stack/src/StackMachine.antt` | `ActiveFrame`, `frame_sum`, `StackThread` (`thread`, `frames`, `used`), `used_eq`, `stack_new`, `StackState` (`live`, `halted`, `stack_fault`), `StackStep` (`chooses`, `reserves`, `calls`, `calls_fault`, `returns`, `halts`, `table_exhausts`; each with an `awake : is_asleep world 0 ≡ false` premise), `erase`, option-injectivity helpers (`some_is`, `none_is`, `some_inj`, `no_none_some`), `transport`, and the proved `project_step`; also `StepB` (`actual`/`stutter`), `IsMove`, `RunB`, `Live`, `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `Ends`, `RequiresToy`, `Keep_B`; round 1: `ToyArgs`, invocation-constrained `RequiresToy` (callee id, generic args, arguments, result), `requiresToy_args`, root-credit lemmas (`root_step_kind`, `root_step_calls`, `root_step_head`, `root_fault_guard`, `root_calls_guard`, `entry_le_is_root_guard`), and the `used_eq` credit invariant (`used_eq_start`, `used_eq_push`, `used_eq_restore`, `_at` variants, `stack_used_eq`, `used_eq_step`); projection layer `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased` (actual clause via `project_step`, stutter clause via `Step.pauses` transported across `erased_same`), `ErasedRun {state, step}`, and the proved `project_run` / `project_run_of_runs : ... → NoStackFault r → ErasedRun p` (local `Step`-run shape only; no fairness/goal transfer into `Keep_B` or `RattleMachine.Fairness.Run`) |
| `rattle/logic/stack/src/Allow.antt` | **round 3 (6 declarations):** ghost-cell pile `Allow T n = each_below n (λ i. variable T i whole zero)`, section-parameterized over `{R : Resources}` and `(T : Table ℕ)`; private `drop_cells` (consumes `w ≤ m` structurally); `allow_spend : w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` (weakening only, no `Ghost.change`); `Top T k w`; `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T (m - w) ∗ Top T (m - w) w)`; `allow_rejoin : Allow T k ∗ Top T k w ⊢ Allow T (k + w)`; no strengthening/restore law; no concrete semantic `Resources`/`Table` instance |
| `rattle/logic/stack/src/ResJudge.antt` | `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕ Call) Value`; `Res w code g n t` with `d_ret`, `d_reserve`, `d_choose`, `d_call` (`le : w callee.id ≤ n`, split `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`, inline `callee_ok`, `then_ok`); `ResRow` (`need : ℕ`, `body : (n) → need ≤ n → Res ...`); **round 1** `ResProof w code K (Admitted : List Value → Type 0) B` with `entry_le`, `row : (args) → Admitted args → ResRow ...`, and pointwise `entry_need` — the old single `args`/`row0` fields are gone |
| `rattle/logic/stack/src/Toy.antt` | 124 declarations. Weight table `toy_w` (0 main 64, 1 f 32, 2 loop 48, 3 rec 32, 4 g1 40, 5 g2 24, others 0), `K_toy`, code tables `codeP0`–`codeP3`, explicit trees and derivations; proved thresholds universal over `ToyArgs` (`P0 : 96 ≤ B`, `P1 : 112 ≤ B`, `P3 : 104 ≤ B`), `P2` per `x` (`x < 256 → 64 + (x + 1) * 32 ≤ B`) plus `P2_universal : 8256 ≤ B`; `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`, `rec_row`, `rowP2`, `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`, `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`, `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `Res_at_choose_zero`; threshold-necessity theorems `P0_need : ... → 32 ≤ n`, `P0_threshold : ResProof ... B → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104); P2 necessities `P2_need : ... → 32 * x ≤ n`, per-`x` `P2_threshold_args`, and the universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`; stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`; **round 2**: `ToyId`, `ToyCode`, `InToy` (`main_fn`, `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`), `ResMatch` (`rm_ret`/`rm_reserve`/`rm_choose`/`rm_call`), `resmatch_of_res`, `ResCtx` (`rc_nil`/`rc_cons`, with `split`/`rejoin` in round 3), `LiveMatch` (`lm`), `MatchState` (live → `LiveMatch`; halted → `Unit`; `stack_fault` → `Lift ⊥`), `step_match_enter`, `root_lm`, `first_thread`, `state_tag`, `some_is`, `some_inj`, `start_thread_eq`, `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`, `outcome_tag`, `ending_ret_cases`, `ending_reserve_none`, `ending_choose_none`, `ending_call_none`, `halts_ne_stack`, `state_tag2`, `halt_outcome`, `abort_of_outcome`, `abort_tag`, `stepB_abort_imp`, `no_stack_abort_enter`, `no_calls_fault_enter`, `no_stack_fault_enter`, `toy_enter`, `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults : ... → NoStackFault r × NoStackAbort r`; **round 3 (+4 bridge):** `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`; `HasRes` is a checked *type* with remaining obligations O1–O7, not a proof |
| `rattle/logic/stack/src/Check.antt` | 111 declarations. `Instr` (`nop`, `push`, `pop`, `sub`, `add`, `touch`, `call_direct`, `call_indirect`, `jmp`, `jcc`, `ret`), `Cert` (`φ`, `δ`, `probes`, `targets`), `In`, `TouchSeq`, `GapsOK` (round 1: strict `prev < k`; `no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]`), `Avoids`/`AvoidsOne`, `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; proved `N1_rejected`, `target_closure`, `not_in_5_4`, `drop_rejected`, `jump_probe_rejected_d`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥`; positive probed-`sub` fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096, sub 8192, add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`, `fixtCheck4`/`3`/`2`/`1`, `fixtCheck`, `fixtValid : Valid codePosFixt [] fixtCert`; toy L2 machine `ToyCaller`, `ToyState` (`toy_live`/`toy_fault`), `ToyLive`/`ToyFaulted`, `toy_fn`/`toy_pc`/`toy_depth`/`toy_used`, `caller_of`, `ToyStep` (14 constructors), `ToyMove` (`toy_move`/`toy_stop`), `ToyRun`, `toy_start`, `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`; proof chain `good_init`, `step_good`, `good_step`, `good_at`, `step_at`, `offset_le`, `live_not_fault`, `state_delta`, `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets`, `move_targets`, `valid_targets`, **`valid_sound`** (live-state `δ`/depth bound, `used ≤ B`, indirect-target containment for every `ToyRun`); **round 3 L2 additions (+30):** `OffsetCovered`, `gaps_cover_from`, `pages_covered`, `probe_pages_covered` (frame-relative coverage for the current `GapsOK`), `Gaps_boundary_at_8193` (absolute-page insufficiency witness), `move_live_step`, `step_of_live`, `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, `valid_sound_strong` (state-level frame/probe consumption), `codeFault`/`certFault`/`validFault`/`faultRun`/`valid_sound_faulted_run` (a faulting `Valid` run, so `Valid` does not imply `NoCallFault`) |
| `rattle/logic/stack/src/Term.antt` | **round 3 (70 declarations, merged from draft):** `FDeriv`/`FCtx`/`LiveFuel`/`FuelState` (fuel-indexed mirror of `Res`/context/live match), `lf_of_fderiv`, `step_fuel_enter`/`stepB_fuel`/`run_fuel`/`run_fuel_from`/`live_fuel_pos`, `IsStutter`/`move_not_stutter`/`fair_move_later`/`fair_no_infinite_stutter`/`terminates_from_fuel`/`run_terminates`/`stackstate_halts`/`ends_exists`; `RootFuel` (separate certificate), `starts_fuel_case`/`starts_fuel`, `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3` (no `rootfuel_P2`), `p3_call4_fd`/`p3_call5_fd`/`p3_branch_fd`, `run_terminates_P0/P1/P3`; `RunB` first-actual-move wrapper `scan_offset`/`scan_first`/`first_move_to_dead`/`first_actual`/`starts_data`/`stepB_actual_step`/`root_first_step`/`first_actual_root`; ending witnesses `abort_tag`/`outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`/`halts_live_returned`/`ending_clause_ret0`/`ending_clause_table`. Limits: `RootFuel` not tied to `ResProof`; `ToyRes` not mechanized; no full ending classification or `Keep_B` assembly |
| `rattle/logic/stack/src/Witness.antt` | **round 3 (57 declarations, merged from draft):** `first-actions §2` witness (`main` is `reserve for_frame; ret 0`, `F = 64`): `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`, `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (`ResProof` iff `64 ≤ B` for `codeW`), and abort analogue `witness_abort_run`, `witness_abort_runs`, `witness_abort_reaches`, `witness_abort_fails_no_stack_abort`, `witness_abort_fails_keep_B`, `no_resproof_abort`, `res_root_not_abort`, `res_root_not_abort_imp`; conditional on `Starts_B` / `henter` (no concrete `Program`) |
| `rattle/logic/stack/src/Theorem1.antt` | **round 3 (13 declarations, merged from draft):** `ExecRun`, `Explains`, `L3Witness`, `L2Model`/`L3Model` named parameters, `T1Hyp`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`, `theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`; `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` are named parameters; `T1Hyp.has_res : HasRes ...` is a hypothesis (O2/O5/O6/O7 open); no completed-run elimination beyond `Keep_B`'s witness |

Still open / not in this directory: `has_res` itself (only the checked `HasRes` *type* with
obligations O1–O7; open O2 `K_toy` content/return value via `ToyCode`/`ToyRes`, O5 finite
fuel tied to `ResProof` — `RootFuel` is a separate certificate and there is no
`rootfuel_P2`, O6 ending classification/`MayEndAs`, O7 assembly), a concrete toy `Program`
satisfying `InToy`, the `valid_sound` → `Keep_B` link (the bridge lemmas carry an unused
`Valid` premise), absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`/`L2Sim`/
`ValidNoCallFault`/`valid_sound_to_no_stack_fault`/`ProbeSequenceRun`, the `Keep_B`
step-repertoire/projection-direction fix (`StepBy.performs`/`violates`/`calls_platform`/
`misuses_platform`/`cleans_up`/`wakes_up`, `allocate_stack`/`find_thread_local`,
MIR→decorated replay), a concrete semantic `Resources`/`Table` model instance for `Allow`,
and generic `Rule.Logic`/`Leads`/`Measure` rules. `valid_sound` and `valid_sound_strong`
still do not connect to `Keep_B`. `Keep_B` is defined and `has_res_no_faults` proves its two
no-fault conjuncts for `InToy` programs, but nothing yet derives the full `Keep_B` from
`ResProof`; `project_run` produces a local `ErasedRun` (state/step shape) with no fairness or
goal transfer into `Keep_B`/`RattleMachine.Fairness.Run`.

### Round-3 merge history (previously drafts; now in the library)

Round 3 (commit `5d4a10b`) merged every previously checked draft; no checked draft remains
unmerged. The files under `../research/drafts/` are historical isolated-check snapshots only.
Counts:

- `Term.antt` — 70 declarations; isolated check at 349 (279 + 70; 7 modules); now 70 in the
  library (with visibility-only `pub` additions in `Toy.antt`).
- `Witness.antt` + `Theorem1.antt` — 57 + 13 declarations; isolated check at 349
  (279 + 57 + 13; 8 modules); now 70 in the library.
- `Allow.antt` — ghost-cell pile checked in isolation at 221 declarations on the round-1
  tree (historical); merged as the pile plus `Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6,
  `ResJudge` split `spend`, `ResCtx` split/rejoin, `step_match_enter` consumption).
- L2 additions — isolated check at 313 (Check +30, Toy +4); now merged (Check 81 → 111, Toy
  120 → 124); final total 457 (Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy
  124, Term 70, Theorem1 13, Witness 57), 180 dependency modules.

Reports: `../research/merge-round3-2026-12-24.md`,
`../research/termination-endings-draft-2026-12-23.md`,
`../research/theorem1-witness-draft-2026-12-23.md`,
`../research/allow-h1-design-2026-12-23.md`,
`../research/l2-probe-valid-sound-2026-12-23.md`, all indexed in
`../research/README.md`. Related non-library artifacts: `../prototype/budget/` (Python stdlib
prototype, 27/27 tests pass, not a P0 implementation); `../witnesses/` (candidate witness
sources, surface-syntax checked only, not compiled/proved/run);
`../research/runtime-handshake-impl-2026-12-23.md` (source-level runtime edits in
`D:\rq1-work\runtime-handshake`, unbuilt/unproved).

## Dropping into a Rattle tree

Copy the `rattle/` subtree of this directory into a Rattle checkout at commit `3237c14`:

```text
copy m1\rattle\logic\stack  ->  <rattle>\logic\stack
```

so the sibling mount paths in `antt-project.json` (`../assertions`, `../semantics/denotation`,
`../semantics/machine`, `../../antt/port/collections`, ...) resolve. Do not merge anything
into `logic/semantics` or `logic/triples`. Keep every `.antt` file LF: CRLF is rejected by
AnTT. The copied files are byte-identical to the verified library (LF, no CR bytes).

## Check

Fresh no-cache check on the build machine (exit 0; recorded 2026-12-24 in
`../research/merge-round3-2026-12-24.md`, not re-run during the status reconciliation):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Expected output summary (round 3, 457 declarations):

```text
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt: 13 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 9 module(s), 457 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated)
logic\stack\antt-project.json: 1 library checked together: 9 module(s), 457 declaration(s) admitted, 0 not, in 10.67 s
```

Per-module admitted declarations: `Allow` 6, `Check` 111, `Lib` 0, `ResJudge` 4,
`StackMachine` 72, `Toy` 124, `Term` 70, `Theorem1` 13, `Witness` 57 (sum 457). History:
round 2 was 279 (Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 120); partial
round-2 baseline was 239 (2/81/0/4/72/80); round 1 was 220 (2/81/0/4/56/77); round 0 was 180
(2/80/0/4/33/61). The per-module lines use `0 rejected, 0 with holes`; the library line uses
`0 not`. Warnings are unused-import warnings only (`ResJudge`, `StackMachine`, `Toy`, `Term`,
`Theorem1`, `Witness`).

Cached run on the same machine (after the cache exists):

```powershell
$env:ANTT_CACHE_DIR = "D:\rq1-work\antt-cache2"
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 -j 1 logic\stack\src
```

Substitute the AnTT binary path for your checkout. `--arena-nodes 33554432` and
`--memory-limit 8GiB` are machine workarounds, not properties of the library. Use
`--memory-limit 8GiB` for fresh no-cache checks: the earlier larger memory-limit value caused
host commit spikes and is not used. `--arena-nodes 16777216` worked on an earlier check but
intermittently failed to open a session on this machine during the fresh check, so use
`33554432`.

## Environment note

- AnTT source was extracted from the `antt/` directory of Rattle @ `3237c14`'s git store.
  The `antt` binary was built with stable Rust 1.100.1 on Windows GNU with local source
  patches for Windows (e.g. `mmap` → `VirtualAlloc`). The build tree, patches and binary are
  environment-only and are not part of this repository.
- AnTT requires LF line endings; CRLF `.antt` files are rejected. The files under
  `m1/rattle/logic/stack/` preserve the verified bytes and LF.
- The default AnTT arena size failed on this machine, so checks pass
  `--arena-nodes 33554432` (earlier checks used `--arena-nodes 16777216`, which intermittently
  failed to open a session on this machine); a fresh no-cache full check also needs
  `--memory-limit 8GiB` (do not raise it: the old larger value caused host commit spikes).
  Cached checks use `--arena-nodes 33554432 -j 1` with `ANTT_CACHE_DIR`.
- Round 3's `Allow.antt` imports `RattleSep.Places.Runs` (`each_cut`, `each_append`), so the
  dependency count rose from 137 to 180 modules.
- Everything under `logic/stack/src` is toy/proposed M1 vocabulary for the kill-gate, not
  the final RQ1 stack logic, checker, or runtime. Remaining obligations and `[check]` items
  are listed in [`../m1-status.md`](../m1-status.md).
