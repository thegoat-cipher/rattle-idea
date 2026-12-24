# M1 kill-gate status — toy stack-bounded totality (partial)

Status date: 2026-12-24 (round 3). **M1 is not green.** The toy library in
[`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) typechecks under AnTT with no new `axiom`
or trusted primitive at **457 declarations in 9 modules** (round 0: 180; round 1: 220; round 2:
279). Round 3 (commit `5d4a10b`, 2026-12-24) merged all four previously-draft layers into the
main library: `Term.antt` (70), `Witness.antt` (57) + `Theorem1.antt` (13), the `Allow`
ghost-cell pile with split/rejoin (`Allow.antt` 6), and the L2 additions (`Check.antt` 81 → 111,
`Toy.antt` +4 bridge declarations → 124). The report is
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md).

Criteria **1 and 4 are green** in the admitted library: `project_step`, `project_run` (local
`ErasedRun` shape), the Valid-level branch-jump rejection and positive probed-`sub` `Valid`
fixture are proved; the `InToy` / `ResMatch` / `step_match` / `run_match` / no-fault layer and
the L2 additions (frame-relative page coverage, `valid_sound_strong`, faulted-run
counterexample, bridge interface lemmas) are checked. Round 3 also adds the fuel/termination/
first-actual-move layer (`Term.antt`) and the `first-actions §2` witness (`Witness.antt`).
Criterion 2 is largely green: `ResProof` is indexed by an argument predicate `Admitted` and
stores a row for every admitted argument list; P0/P1/P3 positives are universal over
`ToyArgs`; P2 has the per-`x` form and a universal positive at `B ≥ 8256`, with
`P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`; stored negatives `no_P0_at_64`,
`no_P2_at_96`, `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked;
`GapsOK` requires strict increase (`no_gaps_desc`). The `Allow`/H1 guard is now the merged
ghost-cell pile: `allow_spend` weakens a pile of whole cells without `Ghost.change`, and
`d_call.spend` (split form) is consumed by `step_match_enter`/`ResCtx`; the H1 caveat is now
only that no semantic `Resources`/`Table` model instance is constructed (the table is a
section parameter). Kill-gate item 3 is advanced but open: `InToy`, the
`ResMatch`/`step_match`/`run_match` layer, `no_calls_fault`, `no_stack_fault`,
`no_stack_abort`, `keep_no_faults`, `HasResNoFaults` and `has_res_no_faults` are checked;
`Term.antt` proves `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root` and
`run_terminates_P0/P1/P3` from a separate `RootFuel` certificate; `Witness.antt` proves the
`first-actions §2` witness side. `HasRes` exists as a checked *type* with obligations O1–O7,
but `has_res` itself is not proved. Open: O2 (`K_toy` content / return value via
`ToyCode`/`ToyRes`), O5 (finite fuel tied to `ResProof`; `RootFuel` is a separate certificate
and there is no `rootfuel_P2`), O6 (ending classification/`MayEndAs`), O7 (assembly). The
`Keep_B` step repertoire and the MIR→decorated replay direction remain open. Item 5
(restricted Theorem 1) is now checked in the main library (`Theorem1.antt` with `Witness.antt`)
with `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`,
`NoResidualAbort`, `L2Model`/`L3Model` as named parameters and `HasRes` as a hypothesis. See
the kill-gate table below and [`research/README.md`](research/README.md).

**Per the kill-gate stop rule (`m1-killgate.md` §6): do not build the analyzer, real x86
checker, runtime preamble or E1–E10 harness until item 3 (`has_res`) and criteria 1–4 are all
green.** This session stops at the M1 toy library and its status artifacts.

---

## Verified check

Fresh no-cache check on the build machine (exit 0; recorded in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md), not re-run during
this status reconciliation):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Result (2026-12-24 round 3, exit 0, 10.67 s):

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
`StackMachine` 72, `Toy` 124, `Term` 70, `Theorem1` 13, `Witness` 57 (sum 457). Round 0 was
180 (2/80/0/4/33/61); round 1 was 220 (2/81/0/4/56/77); round 2 was 279
(2/81/0/4/72/120). Round 3 adds 178 declarations across the merged layers. Warnings are
unused-import warnings only (`ResJudge`, `StackMachine`, `Toy`, `Term`, `Theorem1`, `Witness`).
The per-module wording is `0 rejected, 0 with holes`; the library-level line says `0 not`.

All nine `.antt` files are LF-only with zero CR bytes, no BOM, and repo and checker-tree copies
are byte-identical. No `axiom`/`postulate`/`opaque`/`sorry`/`admit` declaration exists in the
library. No trusted `logic/semantics`, `logic/triples`, `logic/guarantees` or `logic/sep` file
was edited. The verified bytes are in [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/);
[`m1/README.md`](m1/README.md) has drop-in instructions, the exact 8GiB check command and the
environment note (Windows-built AnTT from Rattle @ `3237c14`'s `antt/` dir, LF requirement,
`--arena-nodes 33554432`, `--memory-limit 8GiB` for fresh no-cache checks; the old larger
memory-limit value caused host commit spikes and is not used).

---

## Kill-gate items 1–6 (against `m1-killgate.md` §6)

| # | Criterion | State |
|---|---|---|
| 1 | `StackMachine` (`ActiveFrame`, `StackThread`, `StackState`, `StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `erase`, `project_step`, `project_run`) typechecks; `Machine.antt`/`Thread.antt` unchanged; no new `axiom`/trusted primitive | **GREEN, plus round-2 match layer and round-3 fuel layer: `project_step`, `project_run`/`project_run_of_runs` proved; `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults` checked; merged `Term.antt` (70) proves `FDeriv`/`FCtx`/`LiveFuel`/`FuelState`, `step_fuel_enter`, `run_fuel`, `fair_no_infinite_stutter`, `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root` (the `RunB` first-actual-move wrapper) and ending lemmas (`halts_live_returned`, `may_end_as_ret0`, `may_end_as_table`, `ending_clause_ret0`, `ending_clause_table`); no trusted edits/axioms. Note: `project_run` yields a local `ErasedRun` (`state`/`step` shape); no fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet** |
| 2 | `Allow` + `⊢_res`: `ResProof`/rules typecheck; P0–P3 derivations at 96 / 112 / `64+(x+1)·32` / 104; below-threshold negatives fail; no free restore; no `m - w` without `w ≤ m` | **Largely green: `ResProof` is a family indexed by `Admitted : List Value → Type 0` with `row : (args) → Admitted args → ResRow`, replacing the arbitrary single `args`/`row0`. P0/P1/P3 are universal over `ToyArgs`; P2 is preserved per `x` and has the universal positive `P2_universal` at `B ≥ 8256`; `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B` is unconditional. Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. Round 3 merged the ghost-cell pile `Allow.antt` (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin` = 6): `allow_spend` no longer uses `Ghost.change` and weakens the pile structurally; `d_call.spend` has the split form `Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`, `ResCtx` carries `split`/`rejoin`, and `step_match_enter` consumes `spend` and `allow_rejoin`. No free restore in the main library; subtraction guards remain separate explicit `≤` premises. H1 caveat: no concrete semantic `Resources`/`Table` instance is constructed. Generic `Rule.Logic`/`Leads`/`Measure` rules are not built** |
| 3 | `Keep_B` defined and `has_res : ResProof w p K_toy B → Keep_B p w K_toy B` proved for `InToy p`; `first-actions §2` witness has no `ResProof` and reaches `stack_fault`; explicit `aborted stack_overflow` excluded by `NoStackAbort` | **Open: `Keep_B` defined; `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults` (the two no-fault conjuncts `NoStackFault r × NoStackAbort r`) are checked. Round 3 merged `Term.antt` (fuel/first-actual-move/ending layer; `RootFuel` is a separate certificate, `run_terminates_toy`/`ends_exists_toy`, `rootfuel_P0/P1/P3` but no `rootfuel_P2`) and `Witness.antt` (`witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`, `codeW_resproof_iff`, abort witness `witness_abort_*`, `no_resproof_abort`). `HasRes` is a checked *type* with obligations O1–O7; O1/O3/O4 done. `has_res` itself is not proved: open O2 (`K_toy` content / return value via `ToyCode`/`ToyRes`), O5 (fuel tied to `ResProof`; `RootFuel` separate, no `rootfuel_P2`), O6 (ending classification/`MayEndAs`), O7 (assembly)** |
| 4 | Toy L2: `Instr`, `Cert`, `δ`, `Valid` (fixed `static_table`, flow-sensitive probe predecessor check), `valid_sound` typecheck; N1 fixtures false; P3 target closure; P3 negative-target cert rejected; branch into probe sequence rejected | **GREEN, with round-3 L2 additions merged: `Valid`, `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection (`jump_valid_rejected`, `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid`), `ToyState`/`ToyRun`/`NoCallFault`, `valid_sound`, strict `GapsOK` and `no_gaps_desc` proved. Merged additions (`Check.antt` +30 → 111, `Toy.antt` +4 → 124): `OffsetCovered`/`gaps_cover_from`/`pages_covered`/`probe_pages_covered` (frame-relative blocks), `Gaps_boundary_at_8193` (absolute-page insufficiency witness), `valid_frame_at`/`valid_touch_frame`/`valid_probe_at`/`valid_probe_pages_at`/`valid_sound_strong` (`valid_sound` consumes `Valid.frame`/`Valid.probe` at state level), `valid_sound_faulted_run` (valid_sound does not imply `NoCallFault`), and bridge interface lemmas `keep_B_no_stack_fault`/`keep_B_no_stack_abort`/`keep_no_faults_with_valid`/`keep_faults_of_res_and_valid`. Absolute-page `PageGapsOK`/`pages_covered_abs` open; `valid_sound`/`valid_sound_strong` still do not connect to `Keep_B`; the bridge lemmas carry an unused `Valid` premise** |
| 5 | Restricted Theorem 1 statement typechecks with `IsBuiltFrom_φ`, handshake and ledger as named parameters; a proof or an explicit list of model lemmas L2/L3 still needed | **Checked statement in the main library (round 3): `Theorem1.antt` (13) with `Witness.antt` (57). Defines `ExecRun`, `Explains`, `L3Witness`, `L2Model`/`L3Model` named parameters, `T1Hyp`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`, `theorem1_restricted`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`. Executable-side predicates (`IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf`) are named parameters; `T1Hyp.has_res : HasRes ...` remains a hypothesis (O2/O5/O6/O7 open; no completed-run elimination from `NoResidualAbort`+`MayEndAs` beyond `Keep_B`)** |
| 6 | `STACK-BOUNDED.md` checked-versus-assumed manifest: residual `table_overflow`/`type_overflow`/heap aborts, no kills/signals/RLIMIT/vDSO, no `IsBuiltFrom` theorem | **Delivered as a design-stage partial manifest** ([`STACK-BOUNDED.md`](STACK-BOUNDED.md)), refreshed 2026-12-24 with the 457-declaration round-3 check and the merged layers; not generated build output |

### Item 1 — `StackMachine`

**Green: `project_step` and `project_run` are proved; round 2 adds the match/no-fault layer and
round 3 merges the fuel/termination/first-move layer; no trusted edits/axioms.**

- Declared: `ActiveFrame = (id : FunctionId) × ℕ`; `frame_sum`; `StackThread {thread, frames,
  used}`; `used_eq st = st.used ≡ frame_sum st.frames`; `stack_new inv`.
- `StackState` constructors: `live`, `halted`, `stack_fault` (terminal, not a MIR outcome).
- `StackStep p w B` constructors, one for each reachable `StepBy` case, all carrying an
  `awake : is_asleep world 0 ≡ false` premise:
  - `chooses`: any arity/choice, frames/used unchanged;
  - `reserves`: any `Room`, frames/used unchanged, no capacity/fault alternative;
  - `calls`: `st.used + w callee.id ≤ B`, pushes `(callee.id, w callee.id)` and increases
    `used` by `w callee.id`;
  - `calls_fault`: `B < st.used + w callee.id`, terminal `stack_fault` with the callee
    frame already pushed (the only `StackFault` constructor);
  - `returns`: explicit guard `le : fr.1 ≤ st.used`, pops `fr ∷ rest`, subtracts `fr.1`;
  - `halts`: from `ending 0 st.thread ≡ some outcome` to `halted outcome world.trace`;
  - `table_exhausts`: from `runs_out st.thread ≡ some table_overflow` to
    `halted (aborted table_overflow) world.trace`.
  There is no `spawn`/`spawn_fails`, no stack-exhaust option at `for_scope`, `allocate_stack`
  or thread-local sites, and `for_tables` is represented only by `table_exhausts` in the
  constructor list (the audit notes `reserves` also accepts `for_tables`; M1 modeling note).
- `erase : StackState → Option State` is total (`stack_fault` → `none`), with helper lemmas
  `some_inj`, `no_none_some` (also `some_is`, `none_is`) and `transport`.
- **Proved:** `project_step : StackStep p w B s s' → erase s ≡ some a → erase s' ≡ some b →
  Step p a b`, by cases over all seven constructors (`Step.schedules` + `StepBy.moves`/
  `StepBy.halts`/`StepBy.exhausts`; `calls_fault` is vacuous via `no_none_some`).
  Proved helper lemmas: `some_inj`, `no_none_some`.
- Run layer defined: `StepB` (`actual`/`stutter`), `IsMove`, `RunB {state, step}`, `Live`,
  `FairB` (single-thread: for every `now` a `later ≥ now` whose state, when live, is an
  actual move), `Starts_B`, `Runs_B = Starts_B × FairB`, `NoStackFault`, `NoStackAbort`,
  `Ends`, `RequiresToy`, `Keep_B`.
- **Proved run-level projection:** `erased_some : (s : StackState) → ((st) → s ≡ stack_fault
  st → ⊥) → (a : State) × (erase s ≡ some a)` (total: `stack_fault` is vacuous via the
  fault-free premise); `erased_same` (two fault-free proofs give the same erased state);
  `ErasedAt r nf t = (erased_some (r.state t) (nf t)).0`; `stepB_erased : StepB p w B s s' →
  (nf_s) → (nf_s') → Step p (erased s).0 (erased s').0` (actual clause via `project_step`;
  stutter clause uses `Step.pauses` transported across `erased_same`); `ErasedRun p` record
  `{state : ℕ → State; step : (t : ℕ) → Step p (state t) (state (suc t))}`; `project_run :
  (r : RunB p w B inv) → NoStackFault r → ErasedRun p`; `project_run_of_runs : (r) → Runs_B p
  w B inv r → NoStackFault r → ErasedRun p`. **Honest limit:** this is a local `ErasedRun`
  with the matching state/step shape only — no fairness transfer and no goal/outcome transfer
  into `Keep_B` or `RattleMachine.Fairness.Run`/`Terminates` yet.
- **Round-2 match layer (all in `Toy.antt`):** `ToyId`, `ToyCode`, `InToy` (`main_fn`,
  `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`,
  `no_statics`); `ResMatch` (`rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`), `resmatch_of_res`,
  `ResCtx` (`rc_nil`/`rc_cons`), `LiveMatch` (`lm`), `MatchState` (live → `LiveMatch`;
  halted → `Unit`; `stack_fault` → `Lift ⊥`); `step_match_enter`, `root_lm`, `start_thread_eq`,
  `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`; `toy_enter`,
  `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`; `no_calls_fault`,
  `no_stack_fault`, `no_stack_abort`, `no_stack_abort_enter`, `no_calls_fault_enter`,
  `no_stack_fault_enter`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`.
  The root-credit lemmas (`root_step_kind`, `root_step_calls`, `root_step_head`,
  `root_fault_guard`, `entry_le_is_root_guard`) and the `used_eq` invariant
  (`used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step`) from round 1 remain.
- **Round-3 fuel/termination layer (`Term.antt`, merged):** `FDeriv` (`fd_ret`, `fd_reserve`,
  `fd_choose`, `fd_call`), `FCtx` (`fc_nil`/`fc_cons`), `LiveFuel` (`lf_ret`/`lf_reserve`/
  `lf_choose`/`lf_call`), `FuelState`/`fuel_state`, `lf_of_fderiv`, `step_fuel_enter`,
  `stepB_fuel`, `run_fuel`, `run_fuel_from`, `live_fuel_pos`, `IsStutter`,
  `move_not_stutter`, `fair_move_later`, `fair_no_infinite_stutter`, `terminates_from_fuel`,
  `run_terminates`, `stackstate_halts`, `ends_exists`; root-fuel layer `RootFuel`,
  `starts_fuel_case`/`starts_fuel`, `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3`,
  `p3_call4_fd`/`p3_call5_fd`/`p3_branch_fd`, `run_terminates_P0/P1/P3`; first-actual-move
  wrappers `scan_offset`, `scan_first`, `first_move_to_dead`, `first_actual`, `starts_data`,
  `stepB_actual_step`, `root_first_step`, `first_actual_root`; ending witnesses
  `abort_tag`/`outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`,
  `halts_live_returned`, `ending_clause_ret0`/`ending_clause_table`. **Limits recorded in
  `Term.antt`:** `RootFuel` is a separate certificate not tied to `ResProof`; `ToyRes` was not
  mechanized; no `rootfuel_P2`; a full ending classification and `Keep_B`/`HasRes` assembly
  remain open.
- **Remaining for item 3:** no concrete `Program` satisfying `InToy` is constructed;
  `step_match` does not consume `ToyCode`/`code_toy` (it uses `InToy.enter_all` and the `Res`
  derivation's `le`/credit fields); `MatchState` at `halted` is `Unit` and does not track the
  ending outcome/trace; O2/O5/O6/O7 open (see item 3). `FairB` is a custom toy fairness record
  (no `to_writes` field), not `RattleMachine.Fairness.IsFair`; exact `Run`/`Starts_B`/
  `Terminates` packaging remains `[check]`.

### Item 2 — `Allow` and `⊢_res`

**`ResProof` is a family over all admitted arguments; P0–P3 are universal over `ToyArgs`;
P2 has a universal positive and threshold at `B ≥ 8256`; stored negatives exist; `GapsOK` is
strict. The `Allow` ghost-cell pile, split and load-bearing `spend` are merged in the main
library; the H1 caveat is reduced to the absence of a concrete `Resources`/`Table` model
instance.**

- `Allow.antt` (round 3, 6 declarations): section over `{R : Resources}` and `(T : Table ℕ)`;
  `Allow T n = each_below n (λ i. variable T i whole zero)` (a pile of `n` whole cells);
  private `drop_cells` consumes `w ≤ m` structurally; `allow_spend : w ≤ m → Allow T m ⊢ upd
  (Allow T (m - w))` weakens the pile by dropping the top `w` cells and uses only `along`,
  `second`, `unchanged` (no `Ghost.change`); `Top T k w = each_below w (λ j. variable T (k + j)
  whole zero)` is the caller's saved slice; `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T
  (m - w) ∗ Top T (m - w) w)` (via `each_cut`); `allow_rejoin : Allow T k ∗ Top T k w ⊢
  Allow T (k + w)` (via `each_append`). There is no strengthening law: a restore term cannot
  be derived. `Allow` is still section-parameterized over a `Table ℕ`; no concrete semantic
  `Resources`/`Table` instance is constructed (stop trigger (b) not fired; the full system can
  use `RattleSep.Proofs.Model.build_model`). The separate `research/drafts/Allow.antt` file is
  the historical 221-declaration isolated-check draft; the merged module is its pile plus
  `Top`/`allow_split`/`allow_rejoin`.
- `ResJudge.antt` (4 declarations): `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕
  Call) Value`; section `{R} (T : Table ℕ)`. `Res w code g n t` indexed data with:
  - `d_ret`: `Res w code g n (pure v)`;
  - `d_reserve`: accepts any `Room`, allowance unchanged;
  - `d_choose`: all choices at the same allowance `n`;
  - `d_call`: carries `le : w callee.id ≤ n`, an explicit
    `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`
    (built with `allow_split`/`allow_spend`), `callee_ok : Res w code callee.id (n - w
    callee.id) (code callee.id args)`, and `then_ok : (v) → Res w code g n (next v)`.
  `ResRow w code g args` has `need : ℕ` and `body : (n) → need ≤ n → Res w code g n
  (code g args)`. `ResProof w code K (Admitted : List Value → Type 0) B` has `entry_le : w 0 ≤ B`,
  `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need : (args) →
  (h : Admitted args) → (row args h).need ≤ B - w 0`. The old arbitrary `args`/`row0` fields
  are gone.
- `Toy.antt` (124 declarations): weight table `toy_w` with 0 main = 64, 1 f = 32, 2 loop = 48,
  3 rec = 32, 4 g1 = 40, 5 g2 = 24, others 0; `K_toy : Claim {0, 0}` (always `Unit {0}`,
  `ensures = status ≡ zero`, `may_panic = false`, `total = some usual_assumptions`,
  `detaches = false`, `limit = none`). Four code tables (`codeP0`–`codeP3`), trees built
  explicitly (`frame` = reserve `for_frame` then `t`; `call_tree`; P1 three-trip loop via three
  `loop_step`/`d_choose (fin 0)` steps; P2 recursion on `int u8 (pos x)`; P3 `choose (fin 1)`
  with `p3_at` branching to calls of 4 and 5). `ToyArgs [] = Unit`, `ToyArgs [int u8 (pos x)] =
  x < 256`, otherwise `⊥`; `RequiresToy` constrains callee id, generic args, `inv.arguments`,
  and the `u8` result.
- Proved thresholds (all total, no holes; `Admitted := ToyArgs`):

  | Case | Theorem type | Threshold |
  |---|---|---|
  | P0 | `(B : ℕ) → 96 ≤ B → ResProof T toy_w codeP0 K_toy ToyArgs B` | `96 = 64 + 32` |
  | P1 | `(B : ℕ) → 112 ≤ B → ResProof T toy_w codeP1 K_toy ToyArgs B` | `112 = 64 + 48` |
  | P2 | `P2 : (x : ℕ) → x < 256 → (B : ℕ) → 64 + (x + 1) * 32 ≤ B → ResProof T toy_w codeP2 K_toy (P2Args x) B`; `P2_universal : 8256 ≤ B → ResProof ... ToyArgs B` | per-`x` `64 + (x+1)·32`; universal `8256` |
  | P3 | `(B : ℕ) → 104 ≤ B → ResProof T toy_w codeP3 K_toy ToyArgs B` | `104 = 64 + 40` |

  Supporting declarations: `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `rowP1`,
  `loop1_res`–`loop3_res`, `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`,
  `rec_row`, `rowP2`, `rowP2_nil`/`rowP2_single`/`rowP2_any`/`rowP2_any_need`, `P2_root_need`,
  `p3_call4`, `p3_call5`, `p3_branch_res`, `rowP3`. P2's `entry_need` uses
  `subst (λ k. 32 + k ≤ B - 64) (sym (rec_need_eq x)) omega`; all other side conditions
  close with `omega` (ℕ arithmetic including multiplication). Call derivations in `Toy.antt`
  are written with the split `spend` form (`allow_split` + `allow_rejoin` are consumed in the
  match layer).
- **Threshold necessity (all unconditional):**
  - `P0_need : ... → 32 ≤ n`; `P0_threshold : (B : ℕ) → ResProof T toy_w codeP0 K_toy ToyArgs
    B → 96 ≤ B`.
  - `P1_need : ... → 48 ≤ n`; `P1_threshold : ... → 112 ≤ B`.
  - `P3_need : ... → 40 ≤ n`; `P3_threshold : ... → 104 ≤ B`.
  - `P2_need : (x : ℕ) (n : ℕ) → Res T toy_w codeP2 3 n (codeP2 3 [ Value.int u8 (pos x) ])
    → 32 * x ≤ n`; `P2_threshold : (B : ℕ) → ResProof T toy_w codeP2 K_toy ToyArgs B →
    8256 ≤ B`; `P2_threshold_args` remains as the per-`x` form.
  - `P*_threshold` extracts the root row via `(p.row args h).body (B - 64)
    (p.entry_need args h)`; `omega` closes the arithmetic.
- **Negatives (stored and checked in `Toy.antt`):** `no_P0_at_64` (N2a), `no_P2_at_96`
  (N2b and the old counterexample), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`,
  `no_P2_x1_at_96`. The ad hoc `Neg.antt` arithmetic probe is superseded by these.
- **Deviations from the design rules:** no generic `res_ret`/`res_reserve`/`res_choose`/
  `res_call`/`res_step` rules over arbitrary `Program`; no `Rule.Logic` instance; no
  `Leading.Leads`/`ResLeads`; no `Measure` or `α : ℕ → Measure`; `Res` is parameterized by
  an explicit `CodeTable`, not tied to Rattle `Program`/`Function`/denotation; `ResProof`
  carries root rows only (callee derivations are embedded inline through `d_call`); P1 is a
  finite unrolling and P2 is structural recursion on `x` (`rec_body`), not a
  least-fold/measure derivation. Every subtraction (`n - w callee.id`, `m - w`, `B - w 0`,
  `st.used - fr.1`) is paired with an explicit `≤` premise (`le : w callee.id ≤ n`, `w ≤ m`
  in `allow_spend`, `entry_le : w 0 ≤ B`, `le : fr.1 ≤ st.used`), so no rule produces
  `m - w` without a guard. `[check]`: the guard is a separate premise rather than a
  syntactic side condition embedded in the `-` term; the H1 residual is the missing concrete
  `Resources`/`Table` model instance.

### Item 3 — `Keep_B` and `has_res`

**`Keep_B` is defined; `InToy`, the `ResMatch`/`step_match`/`run_match`/no-fault layer, the
`Term.antt` fuel/termination/first-actual-move layer and the `Witness.antt` counterexample
witness are checked; `HasRes` is a checked type with obligations O1–O7; `has_res` itself is not
proved.**

- `StackMachine.Keep_B p w K B` (shape):
  ```text
  (inv : Invocation) → RequiresToy inv
    → (r : RunB p w B inv) → Runs_B p w B inv r
    → NoStackFault r
    × NoStackAbort r
    × ((o : Outcome) (tr : List Event) → Ends r o tr
        → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K o tr ∥₁)
    × ((it : Assumptions) → K.total ≡ some it
        → (o : Outcome) × (tr : List Event) × Ends r o tr
          × ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K o tr ∥₁)
  ```
- `NoStackFault r = (time : ℕ) (st : StackThread) → ¬ (r.state time ≡ stack_fault st)`;
  `NoStackAbort r = (time : ℕ) (trace : List Event) → ¬ (r.state time ≡ halted (aborted
  stack_overflow) trace)`. `table_overflow`/`type_overflow` outcomes are not excluded (they
  are residual channels); because `MayEndAs _ (aborted _) _ = Unit`, on
  `aborted table_overflow`/`aborted type_overflow` endings `Keep_B`'s `MayEndAs` conjunct is
  trivial; only the explicit `¬ (o ≡ aborted stack_overflow)` guard closes the stack channel.
  `RequiresToy` constrains the whole invocation: `callee.id ≡ 0`, `generic_args ≡ []`,
  `ToyArgs arguments` (`[]` or `[int u8 (pos x)]` with `x < 256`), and `result ≡ scalar
  (Ty.int u8)`; `requiresToy_args` projects the argument component.
- **Checked in round 1:** root-step inversion and guard reconciliation (`root_step_kind`,
  `root_step_head`, `root_step_calls`, `root_fault_guard`, `root_calls_guard`,
  `entry_le_is_root_guard`) and the `used_eq` credit invariant (`used_eq_start`,
  `used_eq_push`, `used_eq_restore`, `used_eq_push_at`, `used_eq_restore_at`,
  `stack_used_eq`, `used_eq_step`).
- **Checked in round 2 (`Toy.antt`, 40 declarations):**
  - `InToy p code` record: `main_fn`, `functions : (g) → ToyId g → (f) × (p.functions g ≡
    some f)`, `enter_agree`, `enter_all : (callee) (args) (result) → enter p (call callee
    args result) ≡ code callee.id args`, `code_toy : (g) (args) → ToyId g → ToyCode (code g
    args)`, `no_foreign`, `no_system_calls`, `no_statics`. No concrete `Program` satisfying
    `InToy` is constructed.
  - `ResMatch w code node r` with `rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`;
    `resmatch_of_res : (r : Res T w code g n t) → ResMatch w code (root t) r`.
  - `ResCtx w code n callers frames` (`rc_nil`, `rc_cons` with `then_ok`, `hn : n' + w
    callee.id ≡ n`, `split`/`rejoin` (round 3), `rest`); `LiveMatch w code B thread frames
    used` (`lm` with derivation, match, context, `credit : used + n ≡ B`); `MatchState` is
    the type-level function: `live st world ↦ LiveMatch ...`; `halted o trace ↦ Unit`;
    `stack_fault st ↦ Lift ⊥`.
  - `step_match_enter`, `root_lm`, `first_thread`, `state_tag`, `some_is`, `some_inj`,
    `start_thread_eq`, `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`,
    `outcome_tag`, `ending_ret_cases`, `ending_reserve_none`, `ending_choose_none`,
    `ending_call_none`, `halts_ne_stack`, `state_tag2`, `halt_outcome`, `abort_of_outcome`,
    `abort_tag`, `stepB_abort_imp`, `no_stack_abort_enter`, `no_calls_fault_enter`,
    `no_stack_fault_enter`, `toy_enter`.
  - `step_match : InToy p code → StackStep p w B s s' → MatchState w code B s → MatchState w
    code B s'` (one clause per constructor: `chooses` via `rm_choose`/`branches`, `reserves`
    via `rm_reserve`/`ok`, `calls` via `rm_call`/`enter_all`/`rc_cons` with `split`/`rejoin`
    and consumed `spend`/`allow_rejoin`, `calls_fault` via the credit contradiction,
    `returns` pops `rc_cons` and applies `then_ok value` after rejoin, `halts`/
    `table_exhausts` return `tt`); `stepB_match`; `run_match : InToy p code → ResProof ... →
    RequiresToy inv → RunB → Starts_B → (t) → MatchState w code B (r.state t)`.
  - `no_calls_fault` (no `stack_fault` state at any time), `no_stack_fault`
    (`NoStackFault r`), `no_stack_abort : (t) (trace) → ¬ (r.state t ≡ halted (aborted
    stack_overflow) trace)`; `keep_no_faults : ... → Runs_B ... → NoStackFault r ×
    NoStackAbort r`; `HasResNoFaults` abbreviation and `has_res_no_faults : {p w code K B} →
    (hin : InToy p code) → (rp : ResProof T w code K ToyArgs B) → (inv) → RequiresToy inv →
    (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r × NoStackAbort r`.
- **Round-3 merged layers (`Term.antt`, `Witness.antt`):**
  - `Term.antt` (70) proves a fuel-indexed mirror (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`) of
    `Res`/`ResCtx`/`LiveMatch`, `step_fuel_enter`/`stepB_fuel`/`run_fuel` (each actual move
    strictly decreases live fuel; stutter does not increase), `fair_move_later`,
    `fair_no_infinite_stutter`, `terminates_from_fuel`, `run_terminates` (from a
    `henter` + `FairB` + root `FuelState`), `stackstate_halts`, `ends_exists`; root fuel
    certificates `rootfuel_P0/P1/P3` (not P2), `starts_fuel`, `run_terminates_toy`,
    `ends_exists_toy`, `run_terminates_P0/P1/P3`; the `RunB` first-actual-move wrapper
    `first_actual` and `first_actual_root`; ending lemmas `halts_live_returned`,
    `may_end_as_ret0`, `may_end_as_table`, `ending_clause_ret0`, `ending_clause_table`,
    `ne_table_stack`. Limits recorded in `Term.antt`: `RootFuel` is a separate certificate
    not tied to `ResProof`; `ToyRes` was not mechanized; no `rootfuel_P2`; full ending
    classification and `Keep_B`/`HasRes` assembly remain open.
  - `Witness.antt` (57): the `first-actions §2` witness (`main` is `reserve for_frame; ret 0`,
    F = 64) — `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`,
    `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (threshold exactness
    for `codeW`: `ResProof` iff `64 ≤ B`), and the explicit abort analogue
    (`witness_abort_run`, `witness_abort_runs`, `witness_abort_reaches`,
    `witness_abort_fails_no_stack_abort`, `witness_abort_fails_keep_B`, `no_resproof_abort`);
    conditional on `Starts_B`/`enter p mainInv ≡ code ...` (`henter`).
- **Still open (`HasRes` obligations O1–O7; exact statements in `Toy.antt` and the round-2/3
  reports):**
  - **O1 — DONE:** `InToy`/`ToyId`/`ToyCode` defined (`main_fn`, `functions`, `enter_agree`,
    `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`). No concrete toy
    `Program` is constructed.
  - **O2 — `K` content / return value.** Open. Requires a `ToyRes` predicate on `Res`
    derivations (mirroring `ToyCode`: `d_ret` only at `v ≡ ret0v`, `d_reserve` only
    `room ≡ for_frame`, `d_call` only toy callees with `generic_args ≡ []` and `result ≡
    u8c`, closed under subderivations and `then_ok`) with `ToyRes (d_ret n v) → v ≡ ret0v`;
    `step_match` currently uses `InToy.enter_all` and does not consume `ToyCode`/`code_toy`,
    and `Res` permits `d_ret n v` for any `v`. Then the `returned` case of `MayEndAs K_toy`
    gets the witness `status = zero` (`K_toy.ensures zero _ ≡ (zero ≡ zero)`); `Term.antt` has
    `may_end_as_ret0`/`ending_clause_ret0` for the hypothesis `o ≡ returned ret0v`.
  - **O3 — DONE (round 2):** `ResMatch`, `ResCtx`, `LiveMatch`, `MatchState`,
    `resmatch_of_res`, `root_lm`, `init_match`, `starts_match` checked.
  - **O4 — DONE (round 2):** `step_match` for all seven constructors, `stepB_match`,
    `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`,
    `has_res_no_faults`. Only `live`/`stack_fault` credit is tracked; `MatchState` at `halted`
    is `Unit`.
  - **O5 — termination / fuel.** Open. `Term.antt` proves termination given a root
    `FuelState`; remaining is to tie fuel to `ResProof` (`res_fuel`/`fuel_pos` for `Res`
    derivations and saved `ResCtx` continuations, P2 fuel / `rootfuel_P2`), not as an extra
    `RootFuel` certificate. `RootFuel` is separate; `P0/P1/P3` have explicit root fuel, P2
    does not.
  - **O6 — ending / `MayEndAs`.** Open. `Keep_B` clause: every `Ends r o tr` has `¬ (o ≡
    aborted stack_overflow) × ∥ MayEndAs K_toy o tr ∥₁`; first conjunct is `no_stack_abort`;
    second needs O2 for `returned` (`may_end_as_ret0`/`ending_clause_ret0` handle the
    `returned ret0v` case), `MayEndAs` is `Unit` for `aborted table_overflow`/`type_overflow`/
    `heap_overflow` (`may_end_as_table`), needs `may_panic = true` for `user_abort` (false in
    `K_toy`), and is empty for `faulted`. No full ending classification is proved;
    `halts_live_returned`/`halts_ne_stack` classify a matched live halt at `ret` only.
  - **O7 — assembly of `Keep_B`.** Partially closed. `has_res_no_faults` supplies the first
    two conjuncts (`NoStackFault r × NoStackAbort r`) for every `inv`, `RequiresToy inv`,
    `r : RunB`, `Runs_B`. Remaining: assemble O2/O5/O6 into the all-ending `MayEndAs`
    conjunct and the total-ending existence conjunct; `HasRes` itself remains a checked type,
    not a proof term. `has_res` is not claimed.
  - **Step repertoire / projection direction:** still open (`Keep_B` omits MIR `performs`/
    `violates`/`calls_platform`/`misuses_platform`/`cleans_up`/`wakes_up`; MIR→decorated
    replay needed, current `project_step` is decorated→MIR).

### Item 4 — Toy L2

**Green in the main library: `Valid`, the rejections/closure helpers (including Valid-level
branch-jump rejection), the positive probed-`sub` `Valid` fixture, the toy L2 machine
(`ToyState`/`ToyRun`/`NoCallFault`), and `valid_sound` are proved. Round 3 merged the L2
additions (`Check.antt` +30 → 111, `Toy.antt` +4 bridge lemmas → 124). Honest note:
`valid_sound`/`valid_sound_strong` still do not connect to `Keep_B` (that link belongs to
item 3/`has_res`); the merged bridge lemmas carry an unused `Valid` premise.**

- Declared in `Check.antt`: `Instr` (`nop`, `push`, `pop`, `sub imm`, `add imm`, `touch k`,
  `call_direct g`, `call_indirect site`, `jmp pc`, `jcc pc`, `ret`); `Cert {φ, δ, probes,
  targets}`; `In` (membership with proof of the matched element) and `not_in_nil`; `TouchSeq`
  (consecutive `touch k` instructions at `cert.δ f start ≡ some d`, same depth `d`);
  `GapsOK imm prev ks` (round 1: strict `prev < k`, gap `≤ 4096`, final `imm ≤ prev + 4096`);
  `AvoidsOne`/`Avoids` (`Avoids code q pc` scans the whole `code` list and requires that
  no `jmp`/`jcc` in it has a target in `[q, pc]`); `ProbeWitness` (`ks`, `cert.probes f pc
  ≡ some ks`, nonempty,
  `fits : length ks ≤ pc`, `touches : TouchSeq cert f d code (pc - length ks) ks`, `gaps :
  GapsOK imm zero ks`, `avoids : Avoids code (pc - length ks) pc`); `ProbeOK` (if the
  instruction is `sub imm` and `4096 ≤ imm`, require a `ProbeWitness`); `StepOK` (local
  consistency per instruction, including `pop`/`add` lower-bound guards and `ret` depth
  `zero`); `FrameOK` (`touch k` ⇒ `d + k + 8 ≤ φ f`); `Valid` record with fields `first`
  (`δ f 0 ≡ some 0` for every `f`), `offsets` (every listed PC has `δ` with `d ≤ φ f`),
  `local`, `frame`, `probe`, `targets` (`In g table → In g (cert.targets f pc)` at every
  `call_indirect`).
- **Toy L2 machine (all declared in `Check.antt`):**
  - `ToyCaller` record `{fn, pc, depth, used}`; `caller_of f p d u`.
  - `ToyState` with constructors `toy_live fn pc depth used callers` and `toy_fault fn pc
    depth used callers`; `ToyLive`/`ToyFaulted` predicates; projections `toy_fn`, `toy_pc`,
    `toy_depth`, `toy_used`.
  - `ToyStep code table cert B : Option FunctionId → ToyState → ToyState → Type 0` with 14
    constructors:
    `t_nop`, `t_push`, `t_pop` (`8 ≤ d`), `t_sub`, `t_add` (`imm ≤ d`), `t_touch`,
    `t_call_direct_ok` (`used + φ g ≤ B`), `t_call_direct_fault` (`B < used + φ g`),
    `t_call_indirect_ok` and `t_call_indirect_fault` (both carry `ig : In g table`; the
    resolution argument is `some g` and is passed through `toy_move`),
    `t_jmp`, `t_jcc_fall`, `t_jcc_take`, `t_ret` (requires a nonempty caller list; restores
    `caller.fn/pc/depth/used`). **Toy deviation note:** unlike `StepOK` at `ret` (`d ≡ zero`),
    the operational `t_ret` carries no `d ≡ zero` premise, so it can return at nonzero depth;
    this does not break `valid_sound` (its live-state invariant tracks the caller's saved
    `δ`/depth through `CallerGood`) but is a toy deviation/refinement obligation. Calls push
    `caller_of f (suc pc) d used` onto `callers`,
    enter `g` at `pc = 0`, `depth = 0` with `used + φ g`; overspend transitions to `toy_fault`
    (with the caller still pushed and `used + φ g`), not to a live state.
  - `ToyMove` (`toy_move` from a `ToyStep`, terminal `toy_stop` from `ToyFaulted s` with
    `s' = s`); `ToyRun {state, resolved, step, starts : state 0 ≡ toy_start}`;
    `toy_start = toy_live zero zero zero zero []`; `resolves_at r t g = (r.resolved t ≡
    some g)`; `NoCallFault r = (t : ℕ) → ToyFaulted (r.state t) → ⊥`.
  - Hidden invariant: `CallerGood cert B c = (cert.δ c.fn c.pc ≡ some c.depth) × (c.used ≤
    B)`; `CallersGood` over lists; `StateGood cert B` on live states is
    `(δ f pc ≡ some d) × (u ≤ B) × CallersGood cert B cs`, and on `toy_fault` states is
    `Unit {0}`.
- **Proved:**
  - `N1_rejected : ¬ Valid codeN1 [] certN1` — function 6 is `[sub 8192, add 8192, ret]`,
    `certN1.probes = none`; applying `v.probe` to `sub 8192` yields a `ProbeWitness` whose
    `same : none ≡ some ks`, contradicted by `no_none_some`.
  - `target_closure`: projection of `Valid.targets` for function 0.
  - `not_in_5_4 : ¬ In 5 [4]`; `drop_rejected : ¬ Valid codeInd [4, 5] certDrop`, where
    `codeInd 0 = [call_indirect 0, ret]` and `certDrop.targets 0 0 = [4]`; the fixed table
    `[4, 5]` requires target 5 too.
  - `jump_probe_rejected : (cert) → ProbeWitness cert 6 2 8192 zero (codeJump 6) → ⊥` where
    `codeJump 6 = [jmp 1, touch 4096, sub 8192]`; `w.avoids.0` applied at the bounds gives
    `⊥`; generalised by `jump_probe_rejected_d : (d : ℕ) (cert : Cert) → ProbeWitness cert 6 2
    8192 d (codeJump 6) → ⊥`.
  - **Valid-level branch-jump rejection:** `jump_valid_rejected : (cert : Cert)
    (d : ℕ) → Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥` (obtains the
    `ProbeWitness` via `v.probe` at `sub 8192` and applies `jump_probe_rejected_d`);
    `jump_valid_rejected_all : (cert : Cert) → Valid codeJump [] cert → ⊥` (gets the offset
    from `v.offsets` and applies `jump_valid_rejected`). So the branch-into-probe rejection
    is packaged at `Valid` level.
  - **Positive probed-`sub` `Valid` fixture:** `fixtDelta` (offsets 0, 0, 8192, 0 for
    PCs 0–3), `fixtProbes _ _ = some [ 4096 ]`, `fixtCert` (`φ = 8192`, `targets = []`),
    `codePosFixt _ = [ touch 4096, sub 8192, add 8192, ret ]`, `FixtCheck` (δ/offset bound ×
    `StepOK` × `FrameOK` × `ProbeOK`), `fixt_probe_witness : ProbeWitness fixtCert f 1 8192
    zero (codePosFixt f)`, `fixtCheck4`/`3`/`2`/`1` (per-PC case analysis over the instruction
    list), `fixtCheck`, and **`fixtValid : Valid codePosFixt [] fixtCert`** — a positive
    `Valid` certificate whose `sub 8192` carries a full `TouchSeq` + `ProbeWitness`.
  - Soundness chain: `good_init` (uses `v.first zero` and `0 ≤ B`), `step_good` (case over
    all 14 `ToyStep` constructors; call steps establish `CallerGood` for the pushed caller
    and `v.first g` for the new callee; `t_ret` pops and returns the saved `CallerGood`;
    fault transitions satisfy the trivial faulted-state `StateGood`), `good_step` (adds
    `toy_stop` cases via `live_not_fault`/`absurd`), `good_at` (induction over time with
    `r.starts`), `step_at` (exhibits the instruction at the source `pc` of every `ToyStep`),
    `offset_le` (from `v.offsets` and `some_inj`), `live_not_fault`, `state_delta`,
    `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets` (only indirect
    call constructors resolve; uses `v.targets`), `move_targets` (via `subst` on the
    `resolved` argument; `toy_stop` ruled out by `no_none_some`), `valid_targets`.
  - **`valid_sound`** (all total, no holes):
    `{code table cert B} → Valid code table cert → (r : ToyRun code table cert B) →
    ((t) → ToyLive (r.state t) → (cert.δ fn pc ≡ some depth) × (depth ≤ cert.φ fn))
    × ((t) → ToyLive (r.state t) → toy_used (r.state t) ≤ B)
    × ((t) (g) → resolves_at r t g → In g table → In g (cert.targets fn pc))`
    where `fn = toy_fn (r.state t)`, `pc = toy_pc (r.state t)`, `depth = toy_depth (r.state t)`.
  - **Honest note on `NoCallFault`:** `valid_sound` does **not** take a separate
    `NoCallFault` premise, nor does it prove fault-freedom. It only constrains *live* states
    (the used bound and δ/depth properties are required only under `ToyLive`), while
    `StateGood` at `toy_fault` states is `Unit {0}` and `toy_stop` is terminal. So a run that
    faults still satisfies `valid_sound` (all post-fault states are faulted, so the live-state
    clauses are vacuous there); the merged `valid_sound_faulted_run` is the checked
    counterexample. `NoCallFault` is defined separately; connecting `Valid`/`valid_sound` to
    `Keep_B` remains open.
- **Round-3 merged L2 additions (`Check.antt` +30 → 111, `Toy.antt` +4 → 124):**
  - **Page coverage (frame-relative).** `OffsetCovered`, `gaps_cover_from`, `pages_covered`,
    `probe_pages_covered`: every offset in `[4096, imm)` lies in a 4096-byte frame-relative
    block `[k, k + 4096)` of some touch `k` in `ks` for any `GapsOK imm zero ks`.
    `Gaps_boundary_at_8193` shows the current `GapsOK` is not an absolute-page rule: absolute
    page `PageGapsOK`/`pages_covered_abs` remain open; `d = 100, imm = 8192, ks = [4096]` is
    admitted while absolute page 2 is untouched.
  - **`valid_sound` consumption (state-level).** `move_live_step`, `step_of_live`,
    `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, and
    `valid_sound_strong` bundle the original `valid_sound` conjuncts with frame and
    probe/coverage clauses for every live time. State/path-level obligations only; a
    path-history predecessor theorem for the touch sequence is not proved.
  - **Fault counterexample.** `codeFault`, `certFault`, `validFault`, `faultRun`,
    `valid_sound_faulted_run : Valid codeFault [] certFault × (r : ToyRun codeFault []
    certFault 32) × ¬ NoCallFault r`: a faulting run satisfies `valid_sound`, so `Valid`
    alone does not imply `NoCallFault`/`NoStackFault`.
  - **Bridge interface lemmas (`Toy.antt` +4):** `keep_B_no_stack_fault`,
    `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`
    (the `Valid` premise is carried and unused; faults already follow from `keep_no_faults`).
  - **Open:** `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`,
    `ProbeSequenceRun` are stated in the report, not mechanized; `valid_sound` still does
    not connect to `Keep_B`; `Valid.probe`/`ProbeOK` policy split is recommended only; full
    `Keep_B` remains O2/O5/O6/O7.
- **Probe predecessor coverage:** `Avoids code (pc - length ks) pc` scans the whole `code`
  list, so any `jmp`/`jcc` anywhere in the function whose target falls in `[pc - length ks,
  pc]` is excluded; fall-through into the sequence is from the preceding list entry, and
  `TouchSeq` places the touches at consecutive PCs ending at `pc - 1`. This covers the
  designed flow-sensitive predecessor condition at the toy level; `jump_probe_rejected_d` /
  `jump_probe_rejected` and the Valid-level `jump_valid_rejected`/`jump_valid_rejected_all`
  package it, and `fixtValid` supplies the positive counterpart (a probed `sub 8192` is
  accepted). The base `valid_sound` still does not use the probe witness; the merged
  `valid_sound_strong` exposes the state-level consumption.

### Item 5 — Restricted Theorem 1 statement

**Checked statement in the main library (round 3): `Theorem1.antt` (13 declarations) with
`Witness.antt` (57 declarations).** Reported in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md); the original
draft report is [`research/theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md).
It defines `ExecRun`, `Explains`, `L3Witness`, `L2Model`, `L3Model`, `T1Hyp`, `T1Guarantee`,
`T1Conclusion`, `Theorem1Statement`, and proves `theorem1_restricted : (L2 : L2Model) (L3 :
L3Model) → Theorem1Statement`, `theorem1_no_faults`, `T1Hyp_no_faults` (via
`has_res_no_faults`) and `T1Hyp_no_res_below : T1Hyp → B < w zero → ⊥` (via `entry_le`).
`IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`,
`SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` are named parameters;
`T1Hyp.has_res : HasRes ...` is a hypothesis whose O2/O5/O6/O7 content is open; `T1Hyp.in_toy`
is assumed (no concrete `Program`). The witness module proves `witness_fails_keep_B`,
`witness_reaches_fault`, `witness_no_resproof`, `codeW_resproof_iff`, `witness_abort_*`,
`no_resproof_abort`, conditional on `Starts_B`/`enter p mainInv ≡ code ...`. The theorem
composes `Keep_B` from `H.has_res` and derives the matching decorated run's guarantee and the
`Keep_B` ending witness from `H.total`; it does not eliminate `HasRes` or `L2Model`/`L3Model`,
and `Effects`/`Allowed(K)` are absent from `Keep_B`.

### Item 6 — `STACK-BOUNDED.md`

**Delivered as a design-stage partial manifest** at [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
It adapts the [`evaluation-plan.md`](evaluation-plan.md) §11 schema fields with honest
status fields: exact toy declarations checked (refreshed to the 457-declaration round-3
check), merged layers, residual channels, assumptions/obligations, and proposed handshake
fields. It is not generated build output and claims no real RQ1 theorem, handshake, runtime,
or `IsBuiltFrom` link.

---

## Deliberate toy deviations and `[check]`s

| Area | Design (`m1-killgate.md`) | Implemented toy | Status |
|---|---|---|---|
| Program/code source | abstract `p : Program` with `InToy p` | `CodeTable` function table plus explicit code tables `codeP0`–`codeP3` in `Toy.antt`; round 2 adds the checked `InToy p code` record (`main_fn`, `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`) and `ToyId`/`ToyCode`; no concrete `Program` satisfying `InToy` is constructed | deliberate; no concrete `Program`/denotation link `[check]` |
| Row shape | `ResRow.need : List Value → ℕ`; rows for all reachable `g` in `ResProof` | `ResRow` indexed by `args`, field `need : ℕ`; `ResProof` takes `Admitted : List Value → Type 0` and stores `row : (args) → Admitted args → ResRow ...` plus pointwise `entry_need`; callee derivations inline in `d_call` | deliberate (toy code tables match argument constructors); round-1 redesign removes the old arbitrary-`args` gap and makes the universal P2 threshold provable at `B ≥ 8256`; `[check]` remains for the real `ResRow.need : List Value → ℕ` shape |
| Call rule | composite `res_call` over `Rule.Logic`/`CanCall` | round 3 merged `Allow` pile + split: `d_call` carries `le` and split `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`; `ResCtx.rc_cons` carries `split`/`rejoin`; `step_match_enter`'s `calls` clause consumes `spend` from `rm_call` and builds `allow_rejoin`; no `Rule.Logic` instance | deliberate; generic rules M2; H1 residual is no concrete `Resources`/`Table` model instance |
| Loop/recursion | `Leading.Leads` (finite chain or `ResLeads`) + `α : ℕ → Measure` | P1 three syntactic `d_choose (fin 0)` unrollings; P2 structural recursion `rec_body` on `x` with `omega`; no `Leads`/`Measure`; merged `Term.antt` has the finite fuel mirror `FDeriv`/`FCtx`/`LiveFuel`/`FuelState` and `run_terminates` | deliberate; not exercised; M2 |
| `Resources`/`Table` | toy `Resources` carrying `T_allow` | `Allow`/`Res` section over `{R : Resources}` and `(T : Table ℕ)`; no concrete instance constructed | `[check]` via `RattleSep.Proofs.Model.build_model`; no trusted edits |
| Runs/fairness | `Fairness.Run` specialized to one thread | `RunB` + custom `FairB` (single-thread, no `to_writes`); `Runs_B = Starts_B × FairB`; `project_run`/`project_run_of_runs` produce a local `ErasedRun {state, step}`; `run_match` matches along `RunB`; merged `Term.antt` proves `run_terminates`, `ends_exists`, `fair_no_infinite_stutter`, `first_actual`/`first_actual_root` from a separate `RootFuel` | toy-level; exact `Run`/`Terminates` packaging and fairness/goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` `[check]` |
| Start/root frame | initial `calls` step pushes `(main, w main)` | `Starts_B` requires `frames ≡ []`, `used ≡ 0`; round 1 proves `root_step_kind`/`root_step_calls`/`root_step_head`/`root_fault_guard`/`entry_le_is_root_guard`; round 2 `root_lm`/`init_match`/`starts_match` build the root `LiveMatch` from a `ResProof` row; merged `Term.antt` `first_actual_root` + `rootfuel_P0/P1/P3` build root fuel and root first-move facts | root credit and first-actual wrapper checked; full `has_res` assembly remains (O2/O5/O6/O7); no `rootfuel_P2` |
| L2 machine | `ToyState` with return stack, `used : ℕ`, `call_fault`; real L2 uses bytes | `ToyState`/`ToyRun`/`ToyStep` (14 constructors, `toy_live`/`toy_fault`) and `valid_sound` proved; `Cert.δ : Option ℕ`; no return-slot bytes; faults are terminal `toy_stop` and `valid_sound` only constrains live states; merged L2 additions `valid_sound_strong`, `valid_sound_faulted_run`, `pages_covered` (`Check` +30, `Toy` +4) | `valid_sound`/`valid_sound_strong` proved; M2 refinement; absolute-page coverage open |
| Probe rule | every predecessor edge into probe sequence excluded | `Avoids code q pc` scans the whole code list and excludes `jmp`/`jcc` targets in `[q, pc]`; `ProbeWitness` requires nonempty, `fits`, `TouchSeq`, `GapsOK`, `Avoids`; `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level) and Valid-level `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; positive probed-`sub` fixture `fixtValid : Valid codePosFixt [] fixtCert`; base `valid_sound` does not consume the probe witness, merged `valid_sound_strong` adds state-level consumption; merged `pages_covered` (frame-relative) and `Gaps_boundary_at_8193` | `Valid`-level branch rejection and positive fixture proved; base `valid_sound` does not take the witness; absolute-page coverage open |
| `Keep_B` argument | `Runs_B` quantifies fair runs | `(r : RunB) → Runs_B ... → ...`; `(it : Assumptions) → K.total ≡ some it → ...` | matches shape; `has_res_no_faults` proves the two no-fault conjuncts; `has_res` pending O2/O5/O6/O7 |
| Symbolic `w` | `⊢_res^w` symbolic in `w` | `w` is a function parameter in `StackMachine`/`Res`/`ResRow`/`ResProof`/`Keep_B`, instantiated to `toy_w` with literal thresholds | partial; generic `Side(w,B,params)` not built (`p0-budget-interface.md`) |
| Step repertoire | MIR `StepBy` cases | `StackStep` has 7 constructors; `StepBy.performs`/`violates`/`calls_platform`/`misuses_platform`/`cleans_up` and `Step.wakes_up` have no decorated step; `allocate_stack`/`find_thread_local` are not per-call charges; projection is decorated → MIR (`project_step`) while L3 needs MIR → decorated | open; design in `research/theorem1-witness-draft-2026-12-23.md` §(d) only |

Other points remain `[check]`: exact `Run`/`Terminates` packaging and fairness/goal
transfer from `ErasedRun` into `Keep_B`/`RattleMachine.Fairness.Run`; `ResJudge.CodeTable`
correspondence to Rattle `Program`/`Function`/denotation (no concrete `Program` satisfying
`InToy`); `valid_sound` formulation via `Goes` and its link to `Keep_B`; `d_call.spend`
consumed by `step_match_enter`/`ResCtx` but no concrete semantic `Resources`/`Table` model
instance; subtraction guards are separate `≤` premises; L2 refinement (bytes, interval
`[lo, hi]` rsp, return slots); the step-repertoire/projection-direction issue for `Keep_B`;
absolute-page coverage and `valid_sound` consumption of `Valid.probe` history;
`NoResidualAbort` formalization.

---

## Stop-trigger assessment (`m1-killgate.md` §6, triggers a–f)

| Trigger | Assessment |
|---|---|
| (a) `Allow`/`⊢_res` needs edits to trusted `semantics`/`Machine`/`Thread`/`Fold` or a new `axiom` | **Not fired.** All files are new under `logic/stack`; `Machine.antt`/`Thread.antt`/`Fold.antt` untouched; no new `axiom`/trusted primitive in the main library. |
| (b) `Table ℕ` for `Allow` cannot live in a local `Resources` instance and needs trusted `triples`/`Machine` record edits | **Not fired.** `Allow`/`Res` are section-parameterized over `{R : Resources}` `(T : Table ℕ)` and typecheck as-is; no concrete `Resources` instance is constructed (the full system has `RattleSep.Proofs.Model.build_model`). |
| (c) `Leading.Leads` cannot be instantiated and a copied `ResLeads` cannot be finished in budget | **Not fired; not exercised.** The toy avoids `Leads` (P1 finite unrolling, P2 structural recursion); generic loop/least-fold integration is deferred to M2. |
| (d) `α : ℕ → Measure` or P2 arithmetic on `ℕ` with multiplication does not close | **Not fired.** `α` is not used; P2 arithmetic (`rec_need_eq`, `32 ≤ n`, `rec_need k ≤ n - 32`, entry side condition) closes with `omega`; structural recursion on `x` is used instead; `Term.antt` closes the fuel arithmetic for P0/P1/P3. `[check]` for the real `Measure` encoding and P2 root fuel. |
| (e) N1 or N2 is accepted | **Not fired.** `N1_rejected` is proved; `jump_valid_rejected_all` rejects branch-into-probe at `Valid` level; `P0_threshold`/`P1_threshold`/`P3_threshold` and the universal `P2_threshold` prove threshold necessity; stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked; `no_gaps_desc` rejects the descending probe sequence. |
| (f) P0 alone consumes more than a month on universe/level plumbing | **Not fired.** P0–P3 positives, the helper lemmas, threshold necessity (including universal P2 at 8256), stored negatives, root credit and `used_eq` are proved; rounds 2–3 add the `InToy`/`ResMatch`/`step_match`/`run_match`/no-fault layer, `Term` fuel/first-move layer, `Witness` and Theorem 1 statement, `Allow` pile plus split/rejoin, and the L2 additions. |

No immediate red trigger fired. The gate itself is nevertheless **not complete**: item 1 and
item 4 are green in the admitted library; item 2 is largely green with the H1 residual (no
concrete `Resources`/`Table` model instance); item 3 (`has_res` O2/O5/O6/O7, step
repertoire/projection direction) is open; item 5's Theorem 1 is a checked statement with
`HasRes` and model lemmas as hypotheses; item 6 is a design-stage partial manifest.

---

## Stored N2 rejection evidence

The ad hoc `Neg.antt` probe (`bad : 32 ≤ zero; bad = omega`, rejected with `TacticRefused`)
was superseded by checked theorems in `Toy.antt` (present at 457 declarations):

| Fixture | Statement | Role |
|---|---|---|
| `no_P0_at_64` | `B ≡ 64 → ResProof ... codeP0 ToyArgs B → ⊥` | N2a |
| `no_P2_at_96` | `B ≡ 96 → ResProof ... codeP2 ToyArgs B → ⊥` | N2b / the round-0 counterexample |
| `no_P0_at_95` | `B ≡ 95 → ResProof ... codeP0 ToyArgs B → ⊥` | P0 below threshold |
| `no_P1_at_111` | `B ≡ 111 → ResProof ... codeP1 ToyArgs B → ⊥` | P1 below threshold |
| `no_P3_at_103` | `B ≡ 103 → ResProof ... codeP3 ToyArgs B → ⊥` | P3 below threshold |
| `no_P2_x1_at_96` | `B ≡ 96 → ResProof ... (P2Args 1) B → ⊥` | per-`x` P2 below threshold |

`no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]` is the probe negative. These replace the
former ad hoc evidence; item 2's negative clause is stored and checked.

---

## Round-3 merges (previously drafts; now in the main library)

Round 3 (commit `5d4a10b`) merged every previously-draft layer; no checked draft remains
unmerged. The source files under `research/drafts/` are the historical isolated-check
snapshots (not the checked library) and are kept for provenance only. Counts:

| Layer | Former draft check | Merged module(s) | Declarations in main library |
|---|---|---|---|
| `Term.antt` | 70; isolated 349 (279 + 70; 7 modules) | `Term.antt` (70) + visibility-only `pub` additions in `Toy.antt` | 70 |
| `Witness.antt` + `Theorem1.antt` | 57 + 13; isolated 349 (279 + 57 + 13; 8 modules) | `Witness.antt` (57), `Theorem1.antt` (13) + remaining `pub` additions in `Toy.antt` | 70 |
| `Allow.antt` (pile) + split/rejoin | 221 on round-1 tree (isolated) | `Allow.antt` 2 → 6 (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`); `ResJudge.antt` `d_call.spend` split form; `Toy.antt` `ResCtx` split/rejoin and `step_match_enter` consumption | +4 in Allow; 0 in ResJudge (4 unchanged); `Toy` changes within 124 |
| L2 additions | 313 isolated (Check +30, Toy +4) | `Check.antt` 81 → 111 (+30); `Toy.antt` +4 bridge declarations (`keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`) | 34 |

Reports: [`research/termination-endings-draft-2026-12-23.md`](research/termination-endings-draft-2026-12-23.md),
[`research/theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md),
[`research/allow-h1-design-2026-12-23.md`](research/allow-h1-design-2026-12-23.md),
[`research/l2-probe-valid-sound-2026-12-23.md`](research/l2-probe-valid-sound-2026-12-23.md),
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md).

Related non-library artifacts: `prototype/budget/` (Python stdlib prototype, 27/27 `unittest`
tests pass; not an AnTT/P0 implementation), `witnesses/` (four candidate witness sources +
README, surface-syntax verified only, never compiled/proved/run; no `rattle` binary),
`research/runtime-handshake-impl-2026-12-23.md` (source-level edits in
`D:\rq1-work\runtime-handshake`, unbuilt and unproved; runtime proof scripts stale; main entry
`rsp = S0 − 8`, `E_rt` no reserve double-count, `E_rt^A = 16 + X_rt`), and
`research/references-2026-12-23.bib` (81 entries).

---

## What remains before M1 can be re-reviewed

(Items 1 and 4 are green; round 1's `ResProof`/`GapsOK`/root-credit/`used_eq` layer, round 2's
`InToy`/`ResMatch`/`step_match`/`run_match`/no-faults layer, and round 3's Term/Witness/
Theorem1/Allow-pile/L2 merges are in the main library. `has_res` itself is still unproved.)

1. **`has_res` assembly (item 3; first in dependency order).** Close O2 (`ToyRes`/`ToyCode`
   return `ret0v`), O5 (finite fuel tied to `ResProof` so `RootFuel` is not a separate
   certificate; `rootfuel_P2`), O6 (ending classification / `MayEndAs`), and O7 (assemble
   `Keep_B`). Keep the `RunB` first-actual wrapper (`first_actual_root`, merged in `Term.antt`)
   and the `K_toy` content in the same assembly; construct a concrete `Program`/`InToy`
   inhabitant.
2. **`Keep_B` step repertoire and projection direction.** Add inert/charged constructors
   for `performs`, `violates`, `calls_platform`, `misuses_platform`, `cleans_up`, `wakes_up`
   and handle `allocate_stack`/`find_thread_local` (or restrict the fragment syntactically);
   prove MIR→decorated `replay_step`/`replay_run` with `FramesMirror` (the current
   `project_step` runs decorated→MIR). Design note in
   [`research/theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md)
   §(d).
3. **`Allow` / H1.** The pile + split/rejoin is merged and `d_call.spend` is consumed by
   `step_match_enter`/`ResCtx`; remaining is a concrete semantic `Resources`/`Table` model
   instance (the full system's `RattleSep.Proofs.Model.build_model`) and keeping no free
   restore.
4. **L2 bridge and page coverage.** L2 additions are merged (`pages_covered` frame-relative,
   `valid_sound_strong`, fault counterexample, bridge interface lemmas); add absolute-page
   `PageGapsOK`/`pages_covered_abs`; build `PhiAgree`/`L2Sim`/`ValidNoCallFault`/
   `valid_sound_to_no_stack_fault`; decide the `Valid.probe`/`ProbeOK` policy split; keep
   `valid_sound → Keep_B` explicit.
5. **Restricted Theorem 1.** `Theorem1.antt` is merged with `Witness.antt` and takes
   `HasRes` + `L2Model`/`L3Model` as hypotheses/named parameters; discharge `HasRes` when
   item 1 is ready and keep `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`,
   `Side`, `NoResidualAbort`, and the L2/L3 model lemmas as named parameters until proved;
   keep the witness limitation explicit.
6. **Artifacts and status.** Run the exact 8GiB check after any merge; refresh
   [`STACK-BOUNDED.md`](STACK-BOUNDED.md) and this status. The runtime handshake edits
   (`D:\rq1-work\runtime-handshake`, source-level, unbuilt, proof scripts stale), the
   witnesses candidates (not compiled/run), and the `prototype/budget/` prototype (27/27
   tests, not a P0 implementation) are not M1 proof steps.

**M1 not green; still not green because item 3 (`has_res` O2/O5/O6/O7, step repertoire and
MIR→decorated projection), item 2's H1 residual (no concrete `Resources`/`Table` model
instance), and the open L2 bridge (`valid_sound → Keep_B`, absolute-page coverage) remain.
Per the kill-gate stop rule do not build the analyzer, real x86 checker, preamble or E1–E10
harness until item 3 is discharged and criteria 1–4 are green.**
