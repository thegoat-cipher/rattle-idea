# STACK-BOUNDED — M1 partial manifest (design stage)

This is a **design-stage M1 partial manifest, not a generated build output.** It adapts the
`STACK-BOUNDED` schema of [`evaluation-plan.md`](evaluation-plan.md) §11 to record what the
toy AnTT library in [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) checks and what it
assumes. It does **not** claim that the real RQ1 theorem, handshake, runtime preamble,
certificate checker, `IsBuiltFrom_φ`, or E1–E10 harness exist or are proved; those are listed
as obligations. M1 is not green — see [`m1-status.md`](m1-status.md). Refreshed 2026-12-24
for the 753-declaration, 15-module check: round 3 (`5d4a10b`, 457) merged `Term`, `Witness` +
`Theorem1`, the `Allow` pile with split/rejoin and the L2 additions; the post-round-3 modules
are `L3.antt` (50, `7dc9e27`), `L2Sim.antt` (54, `98f051d`), `Replay.antt` (79, `0409a1e`) and
`HasRes.antt` (89, `97877a3`, `has_res` for `K_toy`); the late batch (`ba8b7c2`) adds
`Theorem1Closed.antt` (14) and `Theorem1L3.antt` (7) and grows `Theorem1.antt` 13 → 16
(`T1Hyp_toy`, `T1Hyp_close`, `theorem1_restricted_closed`). The `research/drafts/` files remain
as historical isolated-check snapshots only.

The real `STACK-BOUNDED.json` (P3.5) is generated from a build, the checker verdict and the
symbolic proof manifest, with a `manifest_version: 1` schema and byte-identical rebuilds.
Nothing here is that artifact. Field names are kept close to §11 so the later generator can
reuse them; `null` means "not produced at M1".

---

## Manifest (M1 partial)

```yaml
manifest_version: 0                 # design-stage partial; not the §11 version-1 build output
stage: M1-toy-partial-753
reconciled: "2026-12-24"
generated: false
rattle_commit: "3237c14"
antt_library: m1/rattle/logic/stack  # copied unchanged from rattle/logic/stack at 3237c14

build:
  target: "toy-MIR (no ELF, no x86_64-linux image)"
  antt_commit: null                 # no RQ1 AnTT build/commit artifact at M1
  opt_level: null                   # no codegen/optimization run
  features: null
  whole_program: null
  config_hash: null
  runtime_config: null              # proposed fields only; source-level unbuilt edits noted below
  antt_check:
    command: "antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\\stack\\src"
    result: "RattleStack: 15 modules, 753 declarations admitted, 0 rejected, 0 holes; 180 dependency modules elaborated; exit 0, ~8 s (history: round 0 180, round 1 220, partial round-2 239, round 2 279, round 3 457, L3 507, L2Sim 561, Replay 640, HasRes 729, Theorem1 16 + Theorem1Closed 14 + Theorem1L3 7 -> 753)"
    exit_code: 0
    per_module_admitted: {Allow: 6, Check: 111, HasRes: 89, L2Sim: 54, L3: 50, Lib: 0, Replay: 79, ResJudge: 4, StackMachine: 72, Term: 70, Theorem1: 16, Theorem1Closed: 14, Theorem1L3: 7, Toy: 124, Witness: 57}
    merged_round3: "commit 5d4a10b: Term.antt (70), Witness.antt (57) + Theorem1.antt (13), Allow pile + Top/allow_split/allow_rejoin (2 -> 6), L2 additions (Check +30 -> 111, Toy +4 -> 124), split d_call.spend consumed by ResCtx/step_match_enter; dependency modules 137 -> 180"
    post_round3_2026_12_24: "L3.antt 50 (7dc9e27 -> 507), L2Sim.antt 54 (98f051d -> 561), Replay.antt 79 (0409a1e -> 640), HasRes.antt 89 (97877a3 -> 729); late batch (ba8b7c2): Theorem1.antt 13 -> 16, Theorem1Closed.antt 14, Theorem1L3.antt 7 -> 753; Lib.antt re-exports all 14 modules"
  pre_merge_isolated_checks:
    Term.antt: "70 declarations; isolated copy at 349 declarations (279 + 70; 7 modules)"
    Witness_plus_Theorem1: "57 + 13 declarations; isolated copy at 349 declarations (279 + 57 + 13; 8 modules)"
    Allow_pile: "221 declarations on the round-1 tree (Allow.antt 3; historical isolated check)"
    L2_additions: "Check +30 (111), Toy +4 (124) -> 313 declarations in an isolated copy (merged at 457)"
    L3: "50 declarations; isolated work tree at 507 (457 + 50)"
    L2Sim: "54 declarations; isolated work tree at 511 (457 + 54)"
    Replay: "79 declarations; isolated work tree at 536 (457 + 79)"
    HasRes: "89 declarations; isolated work tree at 546 (457 + 89)"

binary: null                        # no executable, no ELF, no hashes

claim:
  name: K_toy
  always: "Unit {0}"
  ensures: "status ≡ 0"
  may_panic: false
  total: "some usual_assumptions"
  detaches: false
  limit_present: false
  canonical_claim_hash: null
  status: "toy Claim {0,0} definition only; no MeetsClaim/IsBuiltFrom link"

budget:
  B_root: null                      # proposed RuntimeConfig.main_stack_budget
  E_rt: null                        # proposed RuntimeConfig.main_runtime_reserve
  E_sig: null                       # new signal envelope; 0 when no handlers
  toy_B:
    P0: "B ≥ 96"
    P1: "B ≥ 112"
    P2: "x < 256 → B ≥ 64 + (x + 1) * 32 (per x); universal over ToyArgs: B ≥ 8256"
    P3: "B ≥ 104"
  toy_B_threshold_necessity:
    P0: "P0_need : Res ... n (codeP0 0 args) → 32 ≤ n; P0_threshold : ResProof ... ToyArgs B → 96 ≤ B"
    P1: "P1_need : ... → 48 ≤ n; P1_threshold : ResProof ... ToyArgs B → 112 ≤ B"
    P2: "P2_need : Res codeP2 3 n (codeP2 3 [ int u8 (pos x) ]) → 32 * x ≤ n; P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B (universal; round 1); P2_threshold_args remains the per-x form; no_P2_at_96 and no_P2_x1_at_96 are stored negatives"
    P3: "P3_need : ... → 40 ≤ n; P3_threshold : ResProof ... ToyArgs B → 104 ≤ B"

table:
  phi_hash: null                    # no φ decoded from bytes, no canonical serializer yet
  function_count: 6
  phi_values_sorted: [[0, 64], [1, 32], [2, 48], [3, 32], [4, 40], [5, 24]]
  symbolic_w: "toy_w : FunctionId → ℕ; 0→64, 1→32, 2→48, 3→32, 4→40, 5→24, other→0"
  table_agree: null                 # TableAgree(φ, w, p) is an obligation; only w := toy_w is instantiated
  status: "toy weight table only; no φ, no TableAgree theorem"

certificate:
  format_version: "M1 Check.antt toy relation (not the real V(φ,E,π,ρ))"
  sha256: null
  analyzer_sha256: null
  checker_sha256: null
  checker_verdict: null             # Valid is a proof-obligation record, not a decidable checker
  certificate_hash: null
  per_function_entries: null        # no real certificate entries at M1
  proved_rejections: ["N1_rejected", "drop_rejected", "jump_probe_rejected_d", "jump_probe_rejected", "jump_valid_rejected", "jump_valid_rejected_all", "no_gaps_desc", "no_P0_at_64", "no_P2_at_96", "no_P0_at_95", "no_P1_at_111", "no_P3_at_103", "no_P2_x1_at_96"]  # jump_probe_rejected(_d) at ProbeWitness level; jump_valid_rejected(_all) at Valid level; no_gaps_desc is the descending-probe negative; no_* are stored N2/below-threshold negatives
  proved_properties: ["target_closure", "not_in_5_4", "valid_sound", "fixtValid", "root_step_calls", "entry_le_is_root_guard", "used_eq_step", "step_match", "run_match", "no_calls_fault", "no_stack_fault", "no_stack_abort", "keep_no_faults", "has_res_no_faults", "pages_covered", "probe_pages_covered", "valid_sound_strong", "keep_no_faults_with_valid", "pages_covered_abs", "l2sim_no_call_fault_to_no_stack_fault", "valid_sound_to_no_stack_fault", "probe_prev_touch", "probe_history_from_seq", "probe_sequence_run", "project_stepE", "replay_step", "replay_run", "for_frame_exhaust_rejected", "call_over_budget_rejected", "p0_replay_of_run", "small_replay_example", "toy_res_of_toycode", "step_toy_enter", "run_terminates_toy2", "ending_toy", "has_res", "has_res_toy", "has_res_HasRes", "room_A_to_B", "room_B_to_A", "room_equiv", "main_entry_plus_8", "main_entry_slack", "handshake_form_b", "side_requires", "side_budget", "no_residual_heap", "no_residual_table", "no_residual_type", "no_residual_user", "manifest_no_residual_ok", "T1Hyp_close", "theorem1_restricted_closed", "replay_keep_BE", "old_to_stepB", "old_is_move", "old_runB", "old_runs_B", "old_keep_BE", "has_res_old_keep_BE", "replay_has_res_old", "l2model_l3", "theorem1_l3", "theorem1_l3_toy"]  # fixtValid is the positive probed-sub Valid fixture; root/used_eq are the round-1 credit layer; round-2 match layer, round-3 L2 additions, the 2026-12-24 L3/L2Sim/Replay/HasRes modules and the late-batch Theorem1/Theorem1Closed/Theorem1L3 wiring are in the main library; valid_sound_faulted_run is a counterexample theorem; has_res is proved for K_toy only; L2Sim is not inhabited; replay is conditional on NotStackExhaustStep/NoSpawnStep/CallFits/FairMIR; replay_keep_BE/has_res_old_keep_BE/replay_has_res_old need the old-only premise (OldStepBE at every step); theorem1_l3_toy is conditional on L3ModelL3/HypToyL3/run premises
  indirect_sites: null
  probe_sites: null
  tls_sites: null
  dynamic_stack_sites: null
  status: "toy Instr/Cert/Valid, Valid-level branch-jump rejection (jump_valid_rejected_all), positive probed-sub Valid fixture (fixtValid), ToyState/ToyRun/NoCallFault, valid_sound, round-3 L2 additions (frame-relative pages_covered/probe_pages_covered, Gaps_boundary_at_8193, valid_sound_strong, valid_sound_faulted_run counterexample, bridge interface lemmas) and L2Sim (absolute-page PageGapsOK/pages_covered_abs, PhiAgree/L2Sim/ValidNoCallFault, valid_sound_to_no_stack_fault conditional on L2Sim, path-level probe_sequence_run) proved; stored N2/below-threshold negatives proved; valid_sound/valid_sound_strong still do not connect to Keep_B; L2Sim is not inhabited; the bridge lemmas carry an unused Valid premise; Valid+PhiAgree are unused in the B4 proof"

proof:
  stack_judgment: toy_partial      # not symbolic_proved; no ⊢_res^w p : K@B theorem
  proof_manifest_sha256: null
  axioms: []
  new_trusted_primitives: []
  trusted_base_manifest_sha256: null
  side_condition_hash: null         # no serialized Side record or hash
  side_conditions_ok: null
  side_condition_scope: "toy: explicit ℕ ≤ premises on P0–P3, discharged by omega; threshold necessity proved for P0/P1/P3 and P2 per-call P2_need + per-x P2_threshold_args + universal P2_threshold at 8256 (round 1); no ∀ x ⊨ requires. Side(φ,B,params(x)) yet"
  status: "project_step, project_run (local ErasedRun shape, no fairness/goal transfer yet), P0–P3 positives (universal over ToyArgs), P0/P1/P3 threshold necessity, universal P2_threshold (8256), stored N2/below-threshold negatives, no_gaps_desc, root-credit lemmas, used_eq invariant, jump_valid_rejected(_all), fixtValid and valid_sound proved; round 2: InToy, ResMatch/ResCtx/LiveMatch/MatchState, step_match for all seven StackStep constructors, stepB_match, run_match, no_calls_fault, no_stack_fault, no_stack_abort, keep_no_faults, HasResNoFaults, has_res_no_faults; round 3: Term.antt (fuel/first-actual-move/ending layer), Witness.antt (first-actions §2 witness), Theorem1.antt (restricted Theorem 1 statement with named L2/L3 model lemmas and HasRes hypothesis), Allow pile + Top/allow_split/allow_rejoin, split d_call.spend consumed by ResCtx/step_match_enter, L2 additions; 2026-12-24: L3.antt (executable-side records, handshake arithmetic, spawn-free scanners, residual ledger, MeetsClaim_φ), L2Sim.antt (absolute-page coverage, L2Sim bridge, valid_sound_to_no_stack_fault conditional on L2Sim, path-level probe history), Replay.antt (extended StackStepE repertoire, project_stepE, replay_step/replay_run MIR→decorated conditional on NotStackExhaustStep/NoSpawnStep/CallFits/FairMIR), HasRes.antt (has_res for K_toy: ToyRes, theight/run_terminates_toy2 without RootFuel, ending_toy, has_res/has_res_toy/has_res_HasRes); late batch: Theorem1.antt 16 (T1Hyp_toy, T1Hyp_close, theorem1_restricted_closed deriving has_res from has_res_HasRes for K_toy), Theorem1Closed.antt 14 (replay_keep_BE, old-only bridge OldStepE/OldStepBE/old_to_stepB/old_is_move/old_runB/old_runs_B/old_keep_BE, has_res_old_keep_BE, replay_has_res_old), Theorem1L3.antt 7 (l2model_l3, theorem1_l3, theorem1_l3_toy conditional on L3ModelL3/HypToyL3/run premises); remaining: HasRes for arbitrary K, Keep_BE/HasRes over the extended StepBE repertoire (old-only premise still required), concrete Program/InToy, L2Sim inhabitation, FairMIR↔IsFair, discharging replay hypotheses, full RQ1 Theorem 1, no concrete Resources/Table instance"

calls:
  syscall_table_sha256: null
  syscalls_needed: null
  runtime_calls: null
  handshake_calls: ["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"]
  new_syscalls: []
  seccomp_notes: null
  status: "not applicable to the toy; handshake proposal fields below are not proved; source-level unbuilt edits exist in D:\\rq1-work\\runtime-handshake and the fixed copy D:\\rq1-work\\work-runtime (report research/runtime-fixes-2026-12-24.md: MainReserveAtLeast/counts_main_reserve, is_for/with_main_runtime_reserve checks, bootstrap 0 (reserve + 16), tied constants, startup X_rt lemma stub, mechanical arity propagation across 22 files; still unbuilt, needs re-proof/regeneration before merge)"

residual_channels:
  - kind: stack_overflow
    status: OPEN_PENDING_HAS_RES
    blocks_progress: pending_has_res
    note: "Keep_B forbids StackFault and halted (aborted stack_overflow) for the toy; round 2's InToy + ResMatch/step_match/run_match gives has_res_no_faults; round 3 merges Term.antt and Witness.antt; 2026-12-24 HasRes.antt (89) proves has_res : InToy p code -> ResProof T w code K_toy ToyArgs B -> Keep_B p w K_toy B (O2 ToyRes/toy_res_of_toycode, O5 theight/run_terminates_toy2 with no RootFuel, O6 ending_toy, O7 has_res_toy/has_res_HasRes) for K_toy only; late batch Theorem1Closed.antt (14) proves replay_keep_BE and the old-only bridge (has_res_old_keep_BE/replay_has_res_old), and Theorem1.antt (16)/Theorem1L3.antt (7) add T1Hyp_close/theorem1_restricted_closed and l2model_l3/theorem1_l3/theorem1_l3_toy. Open: HasRes for arbitrary K (Theorem1 still takes it as a hypothesis), Keep_BE/HasRes over the extended StepBE repertoire (old-only premise still required), Term's old RootFuel unused, table_exhausts classified as aborted table_overflow not proved impossible, no concrete Program/InToy, L2Sim not inhabited, FairMIR not connected to IsFair, NotStackExhaustStep/CallFits not discharged from ResProof/L2, valid_sound/valid_sound_strong do not connect to Keep_B, project_run produces a local ErasedRun (no fairness/goal transfer), no concrete Resources/Table instance, no concrete inhabitants for Exec/Handshake_code/IsBuiltFrom_φ/SequentialSubset/RunOf/NoResidualAbort; real system obligation"
  - kind: heap_overflow
    status: OPEN
    blocks_progress: true
    note: "P3.2; toy code tables contain no heap operations; InToy.no_system_calls and ToyCode exclude toy-level heap operators but no real-program relation is mechanized"
  - kind: table_overflow
    status: OPEN
    blocks_progress: true
    note: "StackStep.table_exhausts retained; toy trees have no for_tables; generic/with_witness/dyn still emit reserve for_tables"
  - kind: type_overflow
    status: OPEN
    blocks_progress: true
    note: "halts via ending can carry aborted type_overflow; toy trees exclude it; layout/type depth remains"
  - kind: user_abort
    status: OPEN_WHEN_MAY_PANIC
    blocks_progress: depends_on_claim
    note: "K_toy.may_panic = false; no abort in toy trees"
  - kind: external_fatal_signal
    status: MEETSCLAIM_ONLY
    blocks_progress: false
    note: "outside toy; no kills/signals in the toy model; real side is MeetsClaim-only"
  - kind: thread_spawn
    status: OUT_OF_SCOPE
    blocks_progress: "if reachable"
    note: "StackStep has no spawn constructor; no spawn in toy"

handshake:
  mechanism: claimed_room_check_after_claim_stack_before_main
  status: proposed_not_proved
  implementation_note: "source-level edits in D:\\rq1-work\\runtime-handshake (added RuntimeConfig.main_stack_budget/main_runtime_reserve, check_room after claim_stack, H_FAIL=125, CLI flag --main-stack-budget default 8 MiB); unbuilt and unproved; runtime proof scripts stale; L3.antt (50) defines the record-based handshake arithmetic (RoomA/RoomB, E_rt_A = 16 + X_rt, E_rt_B = reserve + E_rt_A) and proves room_A_to_B/room_B_to_A/room_equiv/handshake_form_b; review in research/l3-2026-12-24.md finds source arithmetic/placement sound under form-B reading; the fixed copy D:\\rq1-work\\work-runtime (research/runtime-fixes-2026-12-24.md) applies MainReserveAtLeast/counts_main_reserve, is_for/with_main_runtime_reserve checks, bootstrap 0 (reserve + 16), tied constants, startup X_rt lemma stub and mechanical arity propagation across 22 files, but is still unbuilt and needs re-proof/regeneration of stale runtime theory/answer proofs before merge"
  min_claimed_room_expr: "B_root + E_rt + E_sig"
  B_root: "RuntimeConfig.main_stack_budget"
  E_rt: "RuntimeConfig.main_runtime_reserve"
  E_sig: "signal-handler envelope; 0 when no handlers"
  reserve_bytes: 4112               # existing reserve; already covers the vDSO page; do not add 4088 again
  entry_bytes: 16
  bytes_above_path: 9216
  outcome_on_failure: H_fail_exit_excluded_from_claim
  handshake_refusal_excluded_from_claim: true
  handshake_code: "Handshake_code(E,B) — code relation; obligation"
  handshake_ok: "Handshake_ok launch host world B — run/world premise; abstract parameter in M1"
  new_syscalls: []

reproduce: null                     # no build/reproduction artifact at M1
```

---

## Checked in the toy (exact declarations)

All fifteen `.antt` files are in [`m1/rattle/logic/stack/src/`](m1/rattle/logic/stack/src/)
and all declarations typecheck in `RattleStack` with no axioms at **753 declarations**
(`Allow` 6, `Check` 111, `HasRes` 89, `L2Sim` 54, `L3` 50, `Lib` 0, `Replay` 79, `ResJudge` 4,
`StackMachine` 72, `Term` 70, `Theorem1` 16, `Theorem1Closed` 14, `Theorem1L3` 7, `Toy` 124,
`Witness` 57; 180 dependency modules).
"Defined" means the type/value is present without a soundness theorem; "proved" means a total
AnTT proof exists. The 2026-12-23 isolated-check drafts (`Term` 349 = 279 + 70;
`Witness`+`Theorem1` 349 = 279 + 57 + 13; `Allow` 221 on the round-1 tree; L2 313 = 279 + 30
+ 4) are merged at round 3 (457); the 2026-12-24 modules `L3` (50), `L2Sim` (54), `Replay`
(79) and `HasRes` (89) bring the library to 729; the late batch (`Theorem1` 16,
`Theorem1Closed` 14, `Theorem1L3` 7) brings it to 753; see the merge tables below.

### `StackMachine.antt`

- Defined: `ActiveFrame`, `frame_sum`, `StackThread`, `used_eq`, `stack_new`, `StackState`
  (`live`, `halted`, `stack_fault`), `StackStep` (`chooses`, `reserves`, `calls`,
  `calls_fault`, `returns`, `halts`, `table_exhausts`), `erase`, `StepB` (`actual`,
  `stutter`), `IsMove`, `RunB`, `Live`, `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`,
  `NoStackAbort`, `Ends`, `RequiresToy`, `Keep_B`, plus helpers `some_is`, `none_is`;
  projection layer `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased` (actual clause
  via `project_step`, stutter clause uses `Step.pauses` transported across `erased_same`),
  `ErasedRun {state : ℕ → State; step : (t) → Step p (state t) (state (suc t))}`.
- Round 1 additions: `ToyArgs`, `invocation_arguments`, invocation-constrained
  `RequiresToy` (`callee.id ≡ 0`, `generic_args ≡ []`, `ToyArgs arguments`, `result ≡
  scalar (Ty.int u8)`), `requiresToy_args`; root-credit lemmas `node_shape`, `thread_shape`,
  `step_kind`, `step_head`, `head_frame`, `root_step_kind`, `root_step_calls`,
  `root_step_head`, `root_fault_guard`, `root_calls_guard`, `entry_le_is_root_guard`; and the
  `used_eq` credit invariant `used_eq_start`, `used_eq_push`, `used_eq_restore`,
  `used_eq_push_at`, `used_eq_restore_at`, `stack_used_eq`, `used_eq_step`.
- Proved: `some_inj`, `no_none_some`, `transport`, **`project_step`**, **`project_run`**,
  **`project_run_of_runs`** (from `RunB`/`Runs_B` + `NoStackFault` to `ErasedRun p`), and the
  round-1 root/credit lemmas. Honest limit: local state/step shape only — no fairness or goal
  transfer into `Keep_B` or `RattleMachine.Fairness.Run`/`Terminates` yet. The `StepBy`
  cases missing from `StackStep` (`performs`, `violates`, `calls_platform`,
  `misuses_platform`, `cleans_up`, `wakes_up`, stack sites) remain the step-repertoire/
  projection-direction gap.

### `Allow.antt` (6 declarations)

- Defined: `Allow T n = each_below n (λ i. variable T i whole zero)` (a pile of `n` whole
  cells); section over `{R : Resources}` and `(T : Table ℕ)`; private `drop_cells`; `Top T k
  w = each_below w (λ j. variable T (k + j) whole zero)`.
- Proved: `allow_spend : (T) {m w} → w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` (weakening
  the pile, no `Ghost.change`; `drop_cells` consumes `w ≤ m` structurally);
  `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T (m - w) ∗ Top T (m - w) w)` (via
  `each_cut`); `allow_rejoin : Allow T k ∗ Top T k w ⊢ Allow T (k + w)` (via `each_append`,
  importing `RattleSep.Places.Runs`; dependency modules 137 → 180).
- No strengthening/restore law: the old `change`-based restore term is not derivable; the
  guard is structural. H1 residual: no concrete semantic `Resources`/`Table` instance is
  constructed; `Allow`/`Res` are section-parameterized and the full system can use
  `RattleSep.Proofs.Model.build_model` for any `Wanted`. `research/drafts/Allow.antt` is the
  historical 221-declaration isolated-check pile; the merged module adds `Top`/`allow_split`/
  `allow_rejoin` (at 6 declarations).

### `ResJudge.antt`

- Defined: `CodeTable`; section `{R} (T : Table ℕ)`; indexed data `Res` with constructors
  `d_ret`, `d_reserve`, `d_choose`, `d_call`; `ResRow` (`need`, `body`); round-1
  `ResProof w code K (Admitted : List Value → Type 0) B` with `entry_le : w 0 ≤ B`,
  `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need`.
- Round 3: `d_call.spend` has the split form `Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top
  T (n - w callee.id) (w callee.id))` (built with `allow_split`/`allow_spend`); `ResCtx`
  carries `split`/`rejoin`; `step_match_enter` consumes `spend` and `allow_rejoin`; `root_lm`
  uses `allow_split`.
- No theorem yet derives the full `Keep_B` or any soundness statement from `Res`/`ResProof`;
  the arbitrary single `args`/`row0` fields that made the universal P2 statement false are
  gone.

### `Toy.antt` (124 declarations)

- Defined: `u8c`, `ret0v`, `ret0`, `callee_of`, `call_tree`, `frame`, `toy_w`, `K_toy`,
  `loop_step`, `loop1`–`loop3`, `p3_at`, `p3_next`, `codeP0`–`codeP3`; section `{R} (T :
  Table ℕ)` with `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `loop1_res`–`loop3_res`,
  `rowP1`, `rec_need`, `rec_body`, `rec_row`, `rowP2`, `p3_call4`, `p3_call5`,
  `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`,
  `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`,
  `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `p3_c0`,
  `Res_at_choose_zero`; call-observation helpers `call_obs_callee`, `call_obs_args`.
- Round 2 defined: `ToyId`, `ToyCode`, `InToy` (`main_fn`, `functions`, `enter_agree`,
  `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`), `ResMatch`
  (`rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`), `ResCtx` (`rc_nil`/`rc_cons`; round 3
  adds `split`/`rejoin`), `LiveMatch`, `MatchState` (live → `LiveMatch`; halted → `Unit`;
  `stack_fault` → `Lift ⊥`). No concrete `Program` satisfying `InToy` is constructed.
- Proved (round 1): `P0`, `P1`, `P3` universal over `ToyArgs` (thresholds 96 / 112 / 104);
  `P2` per `x` at `64+(x+1)*32` and `P2_universal : 8256 ≤ B`; `rec_need_eq : rec_need x ≡
  32 * x`. Threshold necessity: `P0_need` (`32 ≤ n`), `P0_threshold : ResProof ... ToyArgs B
  → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104),
  `P2_need : ... → 32 * x ≤ n`, universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`,
  and `P2_threshold_args` per `x`.
- Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b and the round-0 counterexample),
  `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. `HasRes` is a checked
  *type* with remaining obligations O1–O7; no `has_res` proof term exists.
- Proved (round 2): `resmatch_of_res`, `step_match_enter`, `root_lm`, `first_thread`,
  `state_tag`, `some_is`, `some_inj`, `start_thread_eq`, `init_match`, `starts_match`,
  `stepB_match_enter`, `run_match_enter`, `outcome_tag`, `ending_ret_cases`,
  `ending_reserve_none`, `ending_choose_none`, `ending_call_none`, `halts_ne_stack`,
  `state_tag2`, `halt_outcome`, `abort_of_outcome`, `abort_tag`, `stepB_abort_imp`,
  `no_stack_abort_enter`, `no_calls_fault_enter`, `no_stack_fault_enter`, `toy_enter`,
  `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`,
  `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`
  (abbreviation), `has_res_no_faults : InToy p code → ResProof ... → RequiresToy inv →
  RunB → Runs_B → NoStackFault r × NoStackAbort r`. Round 3 adds the four bridge interface
  lemmas: `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`,
  `keep_faults_of_res_and_valid` (the `Valid` premise is carried and unused; faults already
  follow from `keep_no_faults`). `HasRes` is a checked type; `has_res` itself is proved for
  `K_toy` in `HasRes.antt` (below), not for arbitrary `K`. `step_match` does not consume
  `ToyCode`/`code_toy`; `MatchState` at `halted` is `Unit` (no outcome/trace); `d_call.spend`
  is consumed in `step_match_enter`/`ResCtx`.

### `Check.antt` (111 declarations)

- Defined: `Instr`, `Cert`, `In`, `not_in_nil`, `TouchSeq`, `GapsOK` (round 1: strict
  `prev < k`), `AvoidsOne`, `Avoids`,
  `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; fixtures `codeN1`, `certN1`,
  `N1_at`, `codeInd`, `in5`, `not_5_4`, `certDrop`, `codeIndAt`, `codeJump`; positive
  probed-`sub` fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096,
  sub 8192, add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`; helpers
  `some_is`, `none_is`, `some_inj`, `no_none_some`; toy L2 machine `ToyCaller`, `ToyState`
  (`toy_live`/`toy_fault`), `ToyLive`/`ToyFaulted`, `toy_fn`/`toy_pc`/`toy_depth`/`toy_used`,
  `caller_of`, `ToyStep` (14 constructors: `t_nop`, `t_push`, `t_pop`, `t_sub`, `t_add`,
  `t_touch`, `t_call_direct_ok/fault`, `t_call_indirect_ok/fault`, `t_jmp`, `t_jcc_fall/take`,
  `t_ret`; calls push `caller_of` and enter `g` at `pc 0`, `depth 0`, `used + φ g`; overspend
  goes to `toy_fault`; indirect steps carry `In g table` and `resolved = some g`), `ToyMove`
  (`toy_move`/`toy_stop`), `ToyRun {state, resolved, step, starts}`, `toy_start`,
  `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`.
- Proved: **`N1_rejected`**, **`target_closure`**, **`not_in_5_4`**, **`drop_rejected`**,
  **`jump_probe_rejected_d`**/**`jump_probe_rejected`** (ProbeWitness level), Valid-level
  branch-jump rejection **`jump_valid_rejected`** (`Valid codeJump [] cert → cert.δ 6 2 ≡ some
  d → ⊥`) and **`jump_valid_rejected_all`** (`Valid codeJump [] cert → ⊥`), the positive
  probed-`sub` `Valid` fixture **`fixtValid : Valid codePosFixt [] fixtCert`** (built from
  `fixt_probe_witness`, `fixtCheck`, `fixtCheck1`–`fixtCheck4`), the descending-probe negative
  **`no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]`**, and the soundness chain
  `good_init`, `step_good`, `good_step`, `good_at`, `step_at`, `offset_le`, `live_not_fault`,
  `state_delta`, `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets`,
  `move_targets`, `valid_targets`, **`valid_sound`**. `valid_sound` proves for every `ToyRun`
  from `toy_start`: at every live state `δ fn pc ≡ some depth ∧ depth ≤ φ fn`; at every live
  state `used ≤ B`; and every indirect resolution `g ∈ table` at time `t` lies in
  `cert.targets fn pc`. It takes no separate `NoCallFault` premise: the used bound is needed
  only at `ToyLive` states and `toy_stop` is terminal at faulted states, so faulted runs
  satisfy it vacuously. `valid_sound` does not yet connect to `Keep_B`.
- Round-3 merged L2 additions (Check +30, from 81 to 111):
  - **Page coverage (frame-relative).** `OffsetCovered`, `gaps_cover_from`, `pages_covered`,
    `probe_pages_covered`: every offset in `[4096, imm)` lies in a 4096-byte frame-relative
    block `[k, k + 4096)` of some touch `k` in `ks` for any `GapsOK imm zero ks`.
    `Gaps_boundary_at_8193` (a `GapsOK` witness) shows the current rule is not an
    absolute-page rule; absolute-page `PageGapsOK`/`pages_covered_abs` are now proved in
    `L2Sim.antt` (below).
  - **`valid_sound` consumption (state-level).** `move_live_step`, `step_of_live`,
    `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, and
    `valid_sound_strong` bundle the original `valid_sound` conjuncts with frame and
    probe/coverage clauses for every live time. State-level in `Check.antt`; the path-history
    predecessor theorem for the touch sequence is proved in `L2Sim.antt`.
  - **Fault counterexample.** `codeFault`, `certFault`, `validFault`, `faultRun`,
    `valid_sound_faulted_run : Valid codeFault [] certFault × (r : ToyRun codeFault []
    certFault 32) × ¬ NoCallFault r`: a faulting run satisfies `valid_sound`, so `Valid`
    alone does not imply `NoCallFault`/`NoStackFault`.
  - **Open:** `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`,
    `ProbeSequenceRun` were stated in the round-3 L2 report and are now mechanized in
    `L2Sim.antt` (below); `valid_sound` still does not connect to `Keep_B`; the
    `Valid.probe`/`ProbeOK` policy split is recommended only.

### `Term.antt` (70 declarations, round 3 merged)

- Fuel-indexed mirror of `Res`: `FDeriv` (`fd_ret`, `fd_reserve`, `fd_choose`, `fd_call`),
  `FCtx` (`fc_nil`/`fc_cons`), `LiveFuel` (`lf_ret`/`lf_reserve`/`lf_choose`/`lf_call`),
  `FuelState`/`fuel_state`, `lf_of_fderiv`, `step_fuel_enter`, `stepB_fuel`, `run_fuel`,
  `run_fuel_from`, `live_fuel_pos`; fairness/termination: `IsStutter`, `move_not_stutter`,
  `fair_move_later`, `fair_no_infinite_stutter`, `terminates_from_fuel`, `run_terminates`,
  `stackstate_halts`, `ends_exists`; root fuel: `RootFuel`, `starts_fuel_case`/`starts_fuel`,
  `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3`, `p3_call4_fd`/`p3_call5_fd`/
  `p3_branch_fd`, `run_terminates_P0/P1/P3`; first-actual-move wrapper: `scan_offset`,
  `scan_first`, `first_move_to_dead`, `first_actual`, `starts_data`, `stepB_actual_step`,
  `root_first_step`, `first_actual_root`; ending witnesses: `abort_tag`/
  `outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`,
  `halts_live_returned`, `ending_clause_ret0`/`ending_clause_table`.
- Limits recorded in `Term.antt`: `RootFuel` is a separate certificate not tied to
  `ResProof` (and is unused by `HasRes.antt`); `ToyRes` was not mechanized in `Term.antt`
  (it is in `HasRes.antt`); no `rootfuel_P2`; full ending classification and `Keep_B`/
  `HasRes` assembly are supplied for `K_toy` by `HasRes.antt` (below).

### `Witness.antt` (57 declarations, round 3 merged)

- The `first-actions §2` witness (`main` is `reserve for_frame; ret 0`, `F = 64`):
  `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`,
  `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (for `codeW`,
  `ResProof` iff `64 ≤ B`), and the explicit abort analogue (`witness_abort_run`,
  `witness_abort_runs`, `witness_abort_reaches`, `witness_abort_fails_no_stack_abort`,
  `witness_abort_fails_keep_B`, `no_resproof_abort`, `res_root_not_abort`,
  `res_root_not_abort_imp`). Conditional on `Starts_B` / `enter p mainInv ≡ code ...`
  (`henter`) because no concrete `Program` satisfying `InToy` is constructed.

### `Theorem1.antt` (16 declarations, round 3 merged + late batch)

- Restricted Theorem 1 statement: `ExecRun`, `Explains`, `L3Witness`, `L2Model`, `L3Model`,
  `T1Hyp`, `T1Hyp_toy`, `T1Hyp_close`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`,
  `theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`,
  `theorem1_restricted_closed : (L2 : L2Model) (L3 : L3Model) → (H : T1Hyp_toy) → K ≡ K_toy →
  ... → T1Conclusion exec erun`; `theorem1_no_faults`, `T1Hyp_no_faults` (via
  `has_res_no_faults`), `T1Hyp_no_res_below` (via `entry_le`). `T1Hyp_close` derives
  `has_res : HasRes T p w code K B` from `HasRes.has_res_HasRes` for `K_toy` by transporting
  along `K ≡ K_toy`; `theorem1_restricted` is unchanged (type/body intact, visibility-only
  `pub` additions).
- `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`,
  `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` are named
  parameters; `T1Hyp.has_res : HasRes ...` remains a hypothesis for arbitrary `K` (`has_res`
  is proved for `K_toy` only); `T1Hyp` also assumes `in_toy`, `resproof`, `is_built`,
  `table_agree`, `handshake_code`, `sequential`, `total`, `no_residual`, `side_w`. The
  theorem composes `Keep_B` from `H.has_res` and derives the matching decorated run's
  guarantee and `Keep_B` ending witness; it does not eliminate `HasRes` or `L2Model`/`L3Model`;
  `Effects`/`Allowed(K)` are absent from `Keep_B`; no completed-run elimination beyond the
  `Keep_B` witness.

### `L3.antt` (50 declarations, 2026-12-24, commit `7dc9e27`)

- Concrete record-based executable-side definitions: `Input` (`values`, `handshake_rsp` `S0`,
  `claimed_bottom` `C`, `reserve`, `x_rt` `X_rt`, `signal_envelope` `E_sig`, `fair`/`killed`);
  handshake arithmetic `r15 x = C + reserve`, `main_entry_rsp x = S0 − 8`, `entry_bytes = 16`,
  `E_rt_A x = 16 + X_rt`, `E_rt_B x = reserve + E_rt_A x`, `RoomA`/`RoomB`; `PreambleInstr`
  (`p_claim_stack`, `p_check_room`, `p_exit_group`, `p_record_settings`, `p_run_main`); `Exec`;
  `Handshake_code`; `Handshake_ok`; `TableAgree`; `IsBuiltFrom_φ`; `Requires`; `Side`;
  spawn-free scanners (`SpawnFreeRvalue`/`Vector`/`Body`/`Stmt`/`Arms`) + `SequentialSubset`;
  `RunOf`; `EnvLedger`; `FairNonKilled`; `AbortEnds`/`Admits`/`NoResidualAbort`;
  `ResidualStatus`/`ResidualLedger`/`ChannelClosed`/`ResidualLedgerOK`/`ManifestNoResidual`;
  `MeetsClaim_φ`.
- Proved: `room_A_to_B`, `room_B_to_A`, `room_equiv`, `main_entry_plus_8`,
  `main_entry_slack`, `handshake_form_b`, `side_requires`, `side_budget`,
  `no_residual_{heap,table,type,user}`, `manifest_no_residual_ok`.
- Limits: `Theorem1.antt` untouched; records lack concrete `Program`/ELF/run inhabitants;
  `Handshake_code` has no inhabitant; `Handshake_ok` is an input premise; `FairNonKilled`
  reads flags from `Input`; `RunOf.main_run` is a `MayEnd` field; `SequentialSubset` is a
  syntactic scanner. Manifest generator prototype at [`prototype/manifest/`](prototype/manifest/)
  (`gen_manifest.py`, README, sample log/manifest; Python stdlib; not the P3.5 output).
  Runtime-handshake review (read-only): source arithmetic/placement sound under form-B
  reading; fixes needed before merge (`CountsMainReserve`/lower bound in `Object.IsRuntime`/
  `is_for`, bootstrap `0 0` vs `usual_config`, tie constants, document/prove startup `X_rt`
  vs `reserve`, refresh stale runtime theory/proofs); runtime copy not built/re-proved. The
  fixed copy `D:\rq1-work\work-runtime` (report
  [`../research/runtime-fixes-2026-12-24.md`](../research/runtime-fixes-2026-12-24.md)) applies
  those fixes at source level (`MainReserveAtLeast`/`counts_main_reserve`, `is_for`/
  `with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup
  `X_rt` lemma stub, mechanical arity propagation across 22 files); still unbuilt, needs
  re-proof/regeneration before merge.

### `L2Sim.antt` (54 declarations, 2026-12-24, commit `98f051d`)

- Absolute-page coverage: `PageOf x = x / 4096`; `PageStepsOK`/`PageGapsOK`; `pages_covered_abs`
  proved (with `page_mono_lt`/`page_mono_le`/`last`/`last_from`/`page_hit_from`).
- Bridge definitions: `PhiAgree w cert = (g) → cert.φ g ≡ w g`; `L2Sim` record (`R`, `start`,
  `at`, `live`, `fault`, `fault_back`, `abort`, `depth`; `Type 1`); `ValidNoCallFault`; local
  restatements of private `Check` names (`ToyLive`, `ToyFaulted`, `toy_depth`, `toy_fn`,
  `NoCallFault`, `AvoidsL`, `TouchSeqL`, Option lemmas).
- Proved: `l2sim_no_call_fault_to_no_stack_fault : L2Sim ... → NoCallFault rT → NoStackFault
  rB`; `valid_sound_to_no_stack_fault` (B4 pair `(NoCallFault rT → NoStackFault rB) ×
  (NoStackFault rB × NoStackAbort rB)`, second via `keep_no_faults`), conditional on `L2Sim`;
  `Valid`, `PhiAgree` and `Runs_B` are carried premises and `Valid`/`PhiAgree` are unused in
  the current proof; `probe_prev_touch`, `probe_history_from_seq`, `ProbeSequenceRun`,
  `probe_sequence_run` (proved unconditionally for every `ToyRun`).
- Limits: `L2Sim` is not inhabited (no concrete flat/tree simulation or `Program`);
  `Valid + ToyRun → NoCallFault` remains false (`valid_sound_faulted_run`); `L2Sim.abort`/
  `fault_back`/`depth`/`start` are not consumed by the transfer; `valid_sound` still does not
  connect to `Keep_B`; `Valid.probe`/`ProbeOK` policy split open.

### `Replay.antt` (79 declarations, 2026-12-24, commit `0409a1e`)

- Extended decorated repertoire: `StackStepE` embeds the seven old `StackStep` constructors as
  `old` and adds `performs`, `violates`, `calls_platform` (one `cond` target covering exit and
  await-reply), `misuses_platform`, `cleans_up`, `wakes_up`, `exhausts_any`; `StepBE`/`RunBE`/
  `FairBE`/`Runs_BE`/`EndsE`/`Keep_BE`; `project_stepE` for all extended constructors.
- Predicates: `NotStackExhaustStep` (`⊥` exactly at `StepBy.exhausts {kind = stack_overflow}`),
  `NoSpawnStep` (excludes `spawns`/`spawn_fails`), `CallFits`/`CallFitsState` (`st.used +
  w callee.id ≤ B` at call moves), `IsPauseStep`, `FramesMirror` (`used ≡ frame_sum frames` ×
  `FrameWeights` × `length frames ≡ length (thread_callers thread)`), `MIRRun`, `FairMIR`,
  `ReplayResult`.
- Proved: `replay_step` (erasure, move/non-pause correspondence, frame mirror), `replay_run`
  (returns `RunBE` + `Runs_BE` + pointwise erasure + non-pause moves + `FairMIR → FairBE`),
  `for_frame_exhaust_rejected`, `call_over_budget_rejected`, `p0_replay_of_run`,
  `small_replay_example`. Toy `StackStep` untouched.
- Limits: no concrete P0 `Program`/`InToy` run; `FairMIR` is not connected to trusted
  `RattleMachine.Fairness.IsFair`; `NotStackExhaustStep`/`CallFits` are not discharged from
  `ResProof`/L2; `Keep_BE` obligations remain open.

### `HasRes.antt` (89 declarations, 2026-12-24, commit `97877a3`)

- O2: `ToyRes` recursive predicate on `Res` derivations (`ToyRes (d_ret n v) = (v ≡ ret0v)`;
  reserves `for_frame`; choices `fin 0`/`fin 1`; calls toy callees with `generic_args ≡ []`
  and `result ≡ u8c`, closed under `callee_ok` and `then_ok ret0v`); `toy_res_of_toycode :
  InToy p code → ToyCode t → Res T w code g n t → ToyRes r`; supporting `toycode_root`/
  `toycode_root_eq`/`toycode_root_{ret,reserve,choose,call}`.
- O5: `theight` finite height on `Res` derivations; `ToyCtx`/`LiveToy`/`ToyState` carry
  `ToyRes` and the height; `step_toy_enter` strict decrease on every actual `StackStep`;
  `stepB_toy`/`run_toy`; `terminates_from_toy`/`run_terminates_toy2` prove termination for
  every `Runs_B` from `InToy` + `ResProof` with **no extra `RootFuel` hypothesis**;
  `root_lt`/`starts_toy`/`stackstate_halts`/`ends_exists_toy2`.
- O6: `ending_toy` proves for every ending `(o, tr)`: `¬ (o ≡ aborted stack_overflow) ×
  ∥ MayEndAs K_toy o tr ∥₁`; `halts` at a matched live state is only `ret v` with empty
  callers and `ToyRes` gives `v ≡ ret0v`; `table_exhausts` is handled as `aborted
  table_overflow`; `faulted`/`stopped`/`user_abort` cannot occur at a matched live state;
  supporting `ending_step`/`ending_stepB`/`ending_toy_at`, `ending_ret_toy`, `halts_toy`,
  `may_end_as_ret0`/`may_end_as_table`.
- O7: `has_res_toy` assembles the four conjuncts of `Keep_B p w K_toy B`; `has_res : InToy p
  code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`; `has_res_HasRes : HasRes T
  p w code K_toy B`.
- Limits: `HasRes` for arbitrary `K` is not proved (only `K_toy` closed; `Theorem1.antt` still
  takes `HasRes` as a hypothesis); `Term.antt`'s old `RootFuel` is unused; `table_exhausts`
  is classified as `aborted table_overflow`, not proved impossible; `has_res_toy`'s total
  clause ignores `it`/`K_toy.total ≡ some it`; no concrete `Program` satisfying `InToy`.

### `Theorem1Closed.antt` (14 declarations, 2026-12-24 late batch, commit `ba8b7c2`)

- Types: `NoStackFaultBE`, `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`.
- Proved: `replay_keep_BE : MIRRun → Starts_B → NotStackExhaustStep → NoSpawnStep →
  CallFitsRun → FairMIR → RequiresToy → Keep_BE → (rB : RunBE) × Runs_BE rB ×
  NoStackFaultBE rB × NoStackAbortBE rB × EndsAsK_E K rB × EndsTotalE K rB`; old-only bridge
  `OldStepE` (`Unit {0}` for `old _`, `⊥` for the seven extended constructors), `OldStepBE`
  (`stutterE ↦ Unit`, `actualE e ↦ OldStepE e`), `old_to_stepB`, `old_is_move`, `old_runB`,
  `old_runs_B`, `old_keep_BE`; inside the `Resources`/`Table` section, `has_res_old_keep_BE`
  (uses `has_res_HasRes` then `Keep_B` then `old_keep_BE`) and `replay_has_res_old` (composes
  `replay_run` with `has_res_old_keep_BE`).
- Limits: the `old` premise (every replayed step is `OldStepBE`) is not derivable from the
  current `replay_run`; `Keep_BE`/`HasRes` over the extended `StepBE` repertoire is open
  (needs either `has_res` re-proved over `StepBE`/`RunBE` or a syntactic restriction on the
  MIR run with a proof that `replay_step` emits only `old` steps); `Keep_BE` for `K_toy` is
  not proved; no concrete P0 `Program`/`InToy` run.

### `Theorem1L3.antt` (7 declarations, 2026-12-24 late batch, commit `ba8b7c2`)

- Instantiates the `Theorem1` section predicates at `L3.Input`/`Exec`/`IsBuiltFrom_φ`/
  `TableAgree`/`Handshake_code`/`Handshake_ok`/`Side`/`NoResidualAbort`/`SequentialSubset`/
  `Requires`/`EnvLedger`/`FairNonKilled`/`RunOf` (level 0).
- Proved: `l2model_l3` (L2 model lemma from `SequentialSubset`/`TableAgree`, using
  `hseq.main_defined` and `TableAgree` to transport `w zero ≤ B` to `φ zero ≤ B`),
  `theorem1_l3` (calls `theorem1_restricted` with `L2 := l2model_l3 hseq`), `theorem1_l3_toy`
  (calls `theorem1_restricted_closed` with `K := K_toy`); aliases `HypL3`, `HypToyL3`,
  `L3ModelL3`, `ConclL3`.
- Limits: conditional on `L3ModelL3`/`HypToyL3` and the run premises (`Requires`, `RunOf`,
  `FairNonKilled`, `Handshake_ok`, `EnvLedger`); no concrete inhabitants for `Exec`,
  `Handshake_code`, `IsBuiltFrom_φ`, `SequentialSubset`, `RunOf`, `NoResidualAbort`, `InToy`
  or `ResProof`; `L3ModelL3` needs `L3Witness`/`Explains` for every fair executable run.

### Still not checked / open in the toy

- Soundness: `HasRes` for arbitrary `K` (only `K_toy` closed), `Keep_BE`/`HasRes` over the
  extended `StepBE` repertoire (the old-only premise is still required by
  `Theorem1Closed.antt`), a concrete toy `Program` satisfying `InToy`, `L2Sim` inhabitation,
  `FairMIR`↔`IsFair`, discharging `NotStackExhaustStep`/`CallFits` from `ResProof`/L2, the
  `valid_sound` → `Keep_B` link, fairness/goal transfer from `project_run`'s local `ErasedRun`
  into `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates`, generic `Res` rules over
  `Rule.Logic`/`Leading`/`Measure`, and the full restricted Theorem 1 proof beyond its named
  hypotheses (`theorem1_l3_toy` is conditional on `L3ModelL3`/`HypToyL3` and the run premises;
  no concrete inhabitants for `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/
  `RunOf`/`NoResidualAbort`/`InToy`/`ResProof`).
- Other open items: a concrete semantic `Resources`/`Table` model instance for `Allow`
  (the pile/split/rejoin and consumed `spend` are merged); `L2Sim` inhabitation (`Valid`/
  `PhiAgree` unused in the B4 proof); `Valid.probe`/`ProbeOK` policy split; `allocate_stack`/
  `find_thread_local` per-call charges; other N1 mutations (wrong per-PC offset, missing
  return offset); separate `≤` subtraction guards (strict wording caveat); `To`/`Goes`-style
  `Valid` formulation.
- Statement/artifacts: `IsBuiltFrom_φ`, `TableAgree`, `Side`, `Handshake_code`,
  `Handshake_ok`, `NoResidualAbort` are records in `L3.antt` without concrete inhabitants;
  real proved checker/analyzer (only a Python 3 stdlib `rq1-stack-cert/1` prototype at
  `prototype/cert-checker/`, 79/79 tests, decoder subset/P2 window/analyzer gaps, not the
  proved checker); runtime code (source-level private edits only in
  `D:\rq1-work\runtime-handshake` and the fixed copy `D:\rq1-work\work-runtime`, unbuilt;
  needs re-proof/regeneration before merge); `RuntimeConfig` fields in the main tree; the
  P3.5 manifest generator (only a Python prototype at `prototype/manifest/`); evaluation
  harness.

---

## Round-3 merge history (2026-12-24, commit `5d4a10b`)

All previously checked drafts are now in the main library; `research/drafts/` keeps only the
historical isolated-check snapshots for provenance. Reports:
[`../research/merge-round3-2026-12-24.md`](../research/merge-round3-2026-12-24.md),
[`termination-endings-draft-2026-12-23.md`](termination-endings-draft-2026-12-23.md),
[`theorem1-witness-draft-2026-12-23.md`](theorem1-witness-draft-2026-12-23.md),
[`allow-h1-design-2026-12-23.md`](allow-h1-design-2026-12-23.md),
[`l2-probe-valid-sound-2026-12-23.md`](l2-probe-valid-sound-2026-12-23.md).

| Layer | Pre-merge isolated check | Merged module(s) | Declarations now |
|---|---|---|---:|
| `Term.antt` | 70; isolated 349 (279 + 70; 7 modules) | `Term.antt` (70) + visibility-only `pub` additions in `Toy.antt` | 70 |
| `Witness.antt` + `Theorem1.antt` | 57 + 13; isolated 349 (279 + 57 + 13; 8 modules) | `Witness.antt` (57), `Theorem1.antt` (13) + remaining `pub` additions in `Toy.antt` | 70 |
| `Allow.antt` (pile) + split/rejoin | 221 on round-1 tree (Allow.antt 3; historical) | `Allow.antt` 2 → 6 (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`); `ResJudge.antt` `d_call.spend` split form; `Toy.antt` `ResCtx` split/rejoin and `step_match_enter` consumption | +4 in Allow; ResJudge stays 4; Toy changes within 124 |
| L2 additions | 313 isolated (Check +30, Toy +4) | `Check.antt` 81 → 111 (+30); `Toy.antt` +4 bridge declarations | +34 |
| **Round-3 library** | — | 9 modules, 180 dependency modules | **457** |

Per-module at round 3: Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124,
Term 70, Theorem1 13, Witness 57 (sum 457). Related non-library artifacts: `prototype/budget/`
(Python stdlib prototype, 27/27 tests pass; not a P0 implementation), `witnesses/` (four
candidate witness sources + README, surface-syntax only; never compiled/proved/run; no
`rattle` binary), `research/runtime-handshake-impl-2026-12-23.md` (source-level edits in
`D:\rq1-work\runtime-handshake`, unbuilt/unproved; runtime proof scripts stale) and
`research/runtime-fixes-2026-12-24.md` (fixed copy `D:\rq1-work\work-runtime`, unbuilt; needs
re-proof/regeneration),
`research/references-2026-12-23.bib` (81 entries), and the design memos
`research/certificate-checker-design-2026-12-23.md`,
`research/no-residual-abort-design-2026-12-23.md`,
`research/esig-probing-memo-2026-12-23.md`.

## Post-round-3 additions (2026-12-24)

| Module | Commit | Declarations | Total | Report |
|---|---|---:|---:|---|
| `L3.antt` | `7dc9e27` | 50 | 507 | [`../research/l3-2026-12-24.md`](../research/l3-2026-12-24.md) |
| `L2Sim.antt` | `98f051d` | 54 | 561 | [`../research/l2sim-2026-12-24.md`](../research/l2sim-2026-12-24.md) |
| `Replay.antt` | `0409a1e` | 79 | 640 | [`../research/replay-2026-12-24.md`](../research/replay-2026-12-24.md) |
| `HasRes.antt` | `97877a3` | 89 | 729 | [`../research/hasres-2026-12-24.md`](../research/hasres-2026-12-24.md) |
| `Theorem1.antt` | `ba8b7c2` | 16 (was 13) | 732 | [`../research/thm1-wire-2026-12-24.md`](../research/thm1-wire-2026-12-24.md) |
| `Theorem1Closed.antt` | `ba8b7c2` | 14 | 746 | [`../research/thm1-wire-2026-12-24.md`](../research/thm1-wire-2026-12-24.md) |
| `Theorem1L3.antt` | `ba8b7c2` | 7 | 753 | [`../research/thm1-wire-2026-12-24.md`](../research/thm1-wire-2026-12-24.md) |
| **Final library** | — | — | **753** | 15 modules, 180 dependency modules |

Per-module final: Allow 6, Check 111, HasRes 89, L2Sim 54, L3 50, Lib 0, Replay 79,
ResJudge 4, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 14, Theorem1L3 7, Toy 124,
Witness 57 (sum 753). The manifest-generator prototype is at
[`prototype/manifest/`](../prototype/manifest/) (`gen_manifest.py`, README, sample
log/manifest; Python stdlib; not the P3.5 output). The `rq1-stack-cert/1` checker prototype is
at [`prototype/cert-checker/`](../prototype/cert-checker/) (Python 3 stdlib; canonical JSON,
ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget arithmetic
`reserve == 4112`/`E_rt >= 16`/`threshold = B_root + E_rt + E_sig`, interval post-fixpoint,
probe policies, 50 frozen codes, reference analyzer for small fixtures; 79/79 tests pass;
gaps: decoder subset limits, P2 window in both policies, analyzer no widening/dynamic/register
jump tables, A14 tested at 65,537 targets; reference model only). The runtime-fix report is
[`../research/runtime-fixes-2026-12-24.md`](../research/runtime-fixes-2026-12-24.md)
(`D:\rq1-work\work-runtime`, unbuilt, needs re-proof/regeneration before merge).

---

## Residual channels

The toy formulates the stack channel and proves `has_res` for `K_toy` (`HasRes.antt`):
`Keep_B` forbids the stack outcomes, `has_res : InToy p code → ResProof T w code K_toy ToyArgs
B → Keep_B p w K_toy B` assembles the no-fault, all-ending `MayEndAs` and total-ending
existence conjuncts, and `run_terminates_toy2` derives termination from `ResProof` with no
`RootFuel` hypothesis. Closure is still not established for the real system: `HasRes` for
arbitrary `K` is unproved, no concrete `Program`/`InToy` is constructed, `L2Sim` is not
inhabited, `FairMIR` is not connected to `IsFair`, and the replay hypotheses are not
discharged. Every other channel remains as in [`evaluation-plan.md`](evaluation-plan.md) §11.
`blocks_progress: true` / `depends_on_claim` means the channel can still satisfy `ensures`
and blocks a total non-vacuity claim for a program that can reach it.

| Channel | Manifest status | blocks_progress | Where it stands at M1 |
|---|---|---|---|
| `stack_overflow` | `OPEN_PENDING_HAS_RES` | `pending_has_res` | `Keep_B` forbids `StackFault` and `halted (aborted stack_overflow)`; `HasRes.antt` (89) proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B` for `K_toy` (O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` with no `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/`has_res_HasRes`); `L2Sim.antt` proves `valid_sound_to_no_stack_fault` conditional on `L2Sim`; `Replay.antt` proves `replay_step`/`replay_run` conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`; `Theorem1Closed.antt` (14) proves `replay_keep_BE` and the old-only bridge (`OldStepE`/`OldStepBE`/`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`, `replay_has_res_old`); `Theorem1.antt` (16) adds `T1Hyp_close`/`theorem1_restricted_closed`; `Theorem1L3.antt` (7) adds `l2model_l3`/`theorem1_l3`/`theorem1_l3_toy`. Open: `HasRes` for arbitrary `K`, `Keep_BE`/`HasRes` over the extended `StepBE` repertoire (old-only premise still required), concrete `Program`/`InToy`, `L2Sim` inhabitation, `FairMIR`↔`IsFair`, discharging replay hypotheses, `Term.antt`'s old `RootFuel` unused, `table_exhausts` classified not proved impossible, `project_run` gives a local `ErasedRun` (no fairness/goal transfer), no concrete `Resources`/`Table` instance, no concrete inhabitants for `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`NoResidualAbort`; real system closure is an obligation (L1.sound, L2/L3). |
| `heap_overflow` | `OPEN` | `true` | P3.2. Toy code tables have no heap operations; `InToy.no_system_calls`/`ToyCode` exclude toy-level heap operators, but no mechanized real-program relation excludes it. |
| `table_overflow` | `OPEN` | `true` | `StackStep.table_exhausts` is retained; toy trees have no `for_tables`; generic entries, `with_witness`, generic `dyn` still emit `reserve for_tables`. |
| `type_overflow` | `OPEN` | `true` | `halts` from `ending` can carry `aborted type_overflow`; excluded only by toy code tables; real layout/type-depth obligation. |
| `user_abort` | `OPEN_WHEN_MAY_PANIC` | `depends_on_claim` | `K_toy.may_panic = false` and toy trees contain no abort; real side permitted when `may_panic = true`, excluded from progress by `NoResidualAbort`. |
| `external_fatal_signal` | `MEETSCLAIM_ONLY` | `false` | Handled per `MeetsClaim` only: `always` + `limit` + `has_not_crashed` + an `Explanation`, no `ensures`/stack claim. Not modeled in the toy. |
| `thread_spawn` | `OUT_OF_SCOPE` | `if reachable` | `StackStep` has no spawn constructor; no spawn in toy. Out of scope for RQ1 (P3.4). |

Foreign code / FFI is out of scope for RQ1 (P3.3) and absent from the toy. The toy machine
still allows `table_overflow`/`type_overflow` outcomes through `halts`/`table_exhausts`;
`Keep_B` does not exclude them, matching D1. Because `MayEndAs _ (aborted _) _ = Unit`, on
`aborted table_overflow`/`aborted type_overflow` endings `Keep_B`'s `MayEndAs` conjunct is
trivial; only the explicit `¬ (o ≡ aborted stack_overflow)` guard closes the stack channel.

---

## Assumptions and obligations

Items marked `PROVED (toy)` are checked in the toy library but do not discharge the real RQ1
obligation; otherwise `status` is `OBLIGATION` (work to prove/mechanize), `ASSUMED` (named
parameter or trusted/existing fact taken as premise), or `PROPOSED` (definition/interface
not built).

| ID | status | Statement / role | Notes |
|---|---|---|---|
| `has_res` | PROVED (toy, `K_toy` only) + OBLIGATION (arbitrary `K`) | `ResProof w code K_toy B → Keep_B p w K_toy B` for a defined `InToy p` | L1.sound's toy form; M1 item 3. `HasRes.antt` (89) proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`, `has_res_toy`, `has_res_HasRes : HasRes T p w code K_toy B`; O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` (no `RootFuel`), O6 `ending_toy`, O7 assembly closed for `K_toy`. `Theorem1.antt` (16) `T1Hyp_close`/`theorem1_restricted_closed` derive `has_res` from `has_res_HasRes` for `K_toy`; `Theorem1Closed.antt` (14) proves `has_res_old_keep_BE`/`replay_has_res_old` under the old-only premise. Open: `HasRes` for arbitrary `K` (not provable as stated; `Theorem1.antt` still takes it as a hypothesis), `Keep_BE`/`HasRes` over the extended `StepBE` repertoire, concrete `Program`/`InToy` inhabitant, `L2Sim` inhabitation, `FairMIR`↔`IsFair`, replay hypotheses; `Term.antt`'s old `RootFuel` unused; `table_exhausts` classified not proved impossible |
| `project_run` | PROVED (toy) | fair `RunB`/`Runs_B` + `NoStackFault` projects to an `ErasedRun p {state, step}` via `erased_some`/`erased_same`/`stepB_erased` | proved in `StackMachine.antt` (`project_run`, `project_run_of_runs`); local state/step shape only — no fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates` yet |
| `InToy`/`step_match`/`run_match` | PROVED (toy) | `InToy p code`; `step_match : InToy → StackStep → MatchState s → MatchState s'`; `run_match` along `RunB`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`; `keep_no_faults`; `has_res_no_faults` | proved in `Toy.antt` round 2 (40 declarations); round 3 adds `ResCtx` split/rejoin, split `d_call.spend`, and bridge interface lemmas; no concrete `Program`; `step_match` does not consume `ToyCode`/`code_toy`; `MatchState` at halted is `Unit` |
| `Term.antt` fuel/termination | PROVED (toy) | `FDeriv`/`FCtx`/`LiveFuel`/`FuelState`, `step_fuel_enter`/`run_fuel`, `fair_no_infinite_stutter`, `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3`, ending lemmas | merged in round 3 (70 declarations); `RootFuel` is a separate certificate not tied to `ResProof` and is unused by `HasRes.antt`; `run_terminates_toy2` derives termination from `ResProof` via `theight`; no `rootfuel_P2`; `table_exhausts` classified as `aborted table_overflow` |
| `Witness` | PROVED (toy) | `witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`, `codeW_resproof_iff`, `witness_abort_*`, `no_resproof_abort`, `res_root_not_abort` | merged in round 3 (57 declarations); conditional on `Starts_B`/`henter`; no concrete `Program` |
| `Theorem-1-statement` | PROVED (toy statement, conditional) | restricted Theorem 1 statement in AnTT with `IsBuiltFrom_φ`, handshake, ledger, L2/L3 lemmas as named parameters | round 3 (`Theorem1.antt` 13) + late batch (`Theorem1.antt` 16, `Theorem1Closed.antt` 14, `Theorem1L3.antt` 7): `theorem1_restricted`, `theorem1_restricted_closed`, `T1Hyp_toy`, `T1Hyp_close` (`has_res` from `has_res_HasRes` for `K_toy`), `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`; `replay_keep_BE` and old-only bridge (`has_res_old_keep_BE`, `replay_has_res_old`); `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy` (conditional on `L3ModelL3`/`HypToyL3`/run premises); `T1Hyp.has_res` remains a hypothesis for arbitrary `K`; `Keep_BE`/`HasRes` over the extended repertoire open; no completed-run elimination beyond `Keep_B`'s witness; `NoResidualAbort`/`Side`/model lemmas are named parameters |
| `valid_sound` | PROVED (toy) | `Valid code table cert → (r : ToyRun code table cert B) →` live-state `δ`/`d ≤ φ`, `used ≤ B`, and target containment | proved in `Check.antt`; no separate `NoCallFault` premise (live states only; `toy_stop` terminal); no connection to `Keep_B` yet |
| `valid_sound_strong` / `pages_covered` / `valid_sound_faulted_run` | PROVED (toy) | frame/probe consumption companions (`valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, `valid_sound_strong`), frame-relative `pages_covered`/`probe_pages_covered`, absolute-page boundary witness `Gaps_boundary_at_8193`, faulted-run counterexample `valid_sound_faulted_run` | merged in round 3 (`Check.antt` +30 → 111, `Toy.antt` +4 → 124); absolute-page `PageGapsOK`/`pages_covered_abs` now proved in `L2Sim.antt`; state-level in `Check.antt`, path-level history in `L2Sim.antt`; `Valid` alone does not imply `NoCallFault` |
| `L2Sim` bridge | PROVED (toy, conditional) + OBLIGATION (inhabitation) | `PageGapsOK`/`pages_covered_abs`, `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault`, `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run` | `L2Sim.antt` (54); transfer conditional on `L2Sim`; `L2Sim` not inhabited (no concrete flat/tree simulation or `Program`); `Valid`/`PhiAgree` carried but unused in the B4 proof; `L2Sim.abort`/`fault_back`/`depth`/`start` not consumed |
| `valid_sound → Keep_B` | OBLIGATION | link the toy L2 run semantics/`valid_sound` to `Keep_B` and stack projection | M1 item 3; `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid` are interface lemmas (`Valid` premise unused); `L2Sim.antt` proves `valid_sound_to_no_stack_fault` conditional on `L2Sim`; inhabiting `L2Sim` and connecting `valid_sound` to `Keep_B` remain open |
| `Replay` | PROVED (toy, conditional) + OBLIGATION | `StackStepE`/`StepBE`/`RunBE` extended repertoire, `project_stepE`, `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FramesMirror`/`MIRRun`/`FairMIR`/`ReplayResult`, `replay_step`/`replay_run`, `for_frame_exhaust_rejected`/`call_over_budget_rejected`/`p0_replay_of_run`/`small_replay_example`; `Theorem1Closed.antt` (14): `replay_keep_BE`, `OldStepE`/`OldStepBE`/`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`, `replay_has_res_old` | `Replay.antt` (79); MIR→decorated replay conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`; `Theorem1Closed.antt` bridges `Keep_B` to `RunBE` only under the old-only premise (`OldStepBE` at every step); `Keep_BE`/`HasRes` over the extended `StepBE` repertoire open; no concrete P0 `Program`/`InToy` run; `FairMIR` not connected to trusted `IsFair`; `NotStackExhaustStep`/`CallFits` not discharged from `ResProof`/L2 |
| `positive-probed-Valid` | PROVED (toy) | a `Valid` fixture for a probed `sub 8192` (with `TouchSeq`/`ProbeWitness`) | proved in `Check.antt`: `fixtValid : Valid codePosFixt [] fixtCert` (`fixt_probe_witness`, `fixtCheck`/`fixtCheck1`–`4`); certificate-acceptance obligation only (not consumed by `valid_sound`'s live-state clauses) |
| `jump_probe_valid_level` | PROVED (toy) | package the branch-into-probe rejection at `Valid` level | proved in `Check.antt`: `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥` (uses `jump_probe_rejected_d`) |
| `P2_threshold_necessity` | PROVED (toy) | `ResProof T toy_w codeP2 K_toy ToyArgs B → 8256 ≤ B` unconditionally | round 1: `P2_need`, per-`x` `P2_threshold_args`, and universal `P2_threshold` proved; the old arbitrary-`ResProof.args` obstruction is gone |
| `negative-fixtures` | PROVED (toy) | stored N2a/N2b and named below-threshold reject fixtures for P0–P3 | `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`, plus `no_gaps_desc`; replaces the ad hoc `Neg.antt` evidence |
| `L1.credit` | PARTIAL (toy) | along a decorated run, `used = Σ_{(f,w)∈frames} w` (with `used_eq`) and `used ≤ B` | round 1: `used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step` checked; round 2 `LiveMatch`/`MatchState` carry `credit : used + n ≡ B` in matched live states; the `used ≤ B` run invariant and its use in `has_res` remain open |
| `L1.sound` | OBLIGATION | `⊢_res^w p : K@B → Keep^B_K(p)` over the sequential subset | toy instance is `has_res` for `K_toy` (proved in `HasRes.antt`); arbitrary-`K` `HasRes`, concrete `Program`/`InToy`, `L2Sim` inhabitation and replay hypotheses remain open |
| `L1.toLogic` | ASSUMED | old component `⊢ p : K` yields `IsCorrect` fields via `Guarantees.Proofs` | existing soundness unchanged; no new link in AnTT |
| `L1.instantiate` | OBLIGATION | `TableAgree(φ,w,p)` + `∀ x ⊨ requires. Side(φ,B,params(x))` ⇒ concrete `⊢_res^φ p : K@B` | symbolic-to-concrete; `[check]` encoding |
| `L1.fair-exists` | OBLIGATION / `[check]` | from a reachable sequential start there exists a fair run | `FairB` defined as toy token; existence not proved |
| `L2.decode` | OBLIGATION | checker-decoded instructions agree with `model/decoding` and loaded bytes | M2 real x86 checker; not started |
| `L2.rsp` | OBLIGATION | per-PC interval `[lo,hi]` invariant, joins = interval hull, exact rsp at calls/returns | M2; toy uses single `Option ℕ` displacement |
| `L2.abi` | OBLIGATION | entry/exit convention, return-address slot, `φ(f)` includes slot; call/ret restore rsp | M2; toy `used : ℕ` has no return slot |
| `L2.dyn` | OBLIGATION | every runtime indirect target lies in `ρ`; table bytes agree with MIR | M2; toy has fixed `table` parameter only |
| `L2.probe` | OBLIGATION | page-spaced touches before large `rsp` decreases, flow-sensitive predecessor coverage (corrected model: per-PC in-span access bound, move-first window under P1 + handshake `E_sig`; explicit page-probe policy optional P3) | M2; toy `ProbeOK`/`ProbeWitness`/`Avoids` implement the flow-sensitive shape over the toy `code` list; `jump_probe_rejected_d`/`jump_probe_rejected` and `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; `fixtValid` is the positive probed-`sub` fixture; `pages_covered`/`probe_pages_covered` are frame-relative and `valid_sound_strong` consumes frame/probe at state level; `L2Sim.antt` proves absolute-page `pages_covered_abs` and path-level `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`; `valid_sound` does not take the probe witness as a live-state premise |
| `L2.vdso` | OBLIGATION / `[check]` | vDSO `clock_gettime` caller stack ≤ 4088 (compiler assumption) covered by `reserve = 4112` | model `Settings.usual.vdsoStack` is 256; statement is a model assumption, code unproved |
| `L2.sig` | OBLIGATION | delivered subscribed signal writes ≤ `E_sig`; no `SA_ONSTACK`; handler stack | new `E_sig`, model handler stack not strictly checked (`CLAIM.md` L12); `research/esig-probing-memo-2026-12-23.md` proposes the accounting (no-user-handlers default `E_sig = 0`, xstate-dependent frame sizes) |
| `L2.agree` | OBLIGATION | `TableAgree(φ,w,p) ∧ IsBuiltFrom(...) ⇒ ∀ reachable f, φ(f) = w(f)` | plus entry-address mapping; `[check]` |
| `L3.cert` | OBLIGATION | `IsBuiltFrom_φ ∧ ⊢_res^w ∧ ∀x ⊨ requires. Side(φ,B,params(x))` ⇒ `MeetsClaim_φ` / `Runs_B` replay | main L3 gap: `Explanation` snapshots vs instruction stream; `L3.antt` (50) defines record-based `IsBuiltFrom_φ`/`MeetsClaim_φ`/`RunOf`/`EnvLedger`/`FairNonKilled`/`NoResidualAbort`/`ResidualLedger` and proves small lemmas (`room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/`handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`), but the records lack concrete `Program`/ELF/run inhabitants; `Theorem1.antt` (16) is a conditional statement with named model lemmas; `Theorem1L3.antt` (7) instantiates it at L3 definitions (`l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`) but remains conditional on `L3ModelL3`/`HypToyL3`/run premises |
| `L3.handshake` | OBLIGATION | supplies `Handshake_ok launch host world B` and the effective-room guard for L3.cert | `L3.antt` defines `Handshake_code`/`Handshake_ok`/`PreambleInstr`/`Exec` and the handshake arithmetic; no inhabitant; source-level unbuilt edits in `D:\rq1-work\runtime-handshake` and the fixed copy `D:\rq1-work\work-runtime` (report `research/runtime-fixes-2026-12-24.md`: `MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup `X_rt` lemma stub, mechanical arity propagation across 22 files; still unbuilt, needs re-proof/regeneration before merge) |
| `L3.strip` | OBLIGATION | killed-run clause | not started |
| `IsBuiltFrom_φ` | PROPOSED (record in `L3.antt`) | `∃ crates main bytes φ π ρ. IsBuiltFrom ... ∧ program_of ... = p ∧ TableAgree ∧ V ∧ Handshake_code ∧ Cover(ρ,crates)` | new relation, must not edit `Program.antt`; named parameter in `Theorem1.antt`; `L3.antt` defines a toy record (`exec.program ≡ p`, `Check.Valid`, `cert.φ ≡ φ`, `TableAgree`, `Handshake_code`, cover field) with no concrete `Program`/image inhabitant |
| `TableAgree(φ,w,p)` | PROPOSED (record in `L3.antt`) | single relation binding certificate weight table `φ` to logic table `w` over reachable ids of `p` | `L3.antt` defines `TableAgree φ w p = (g) (f) → p.functions g ≡ some f → φ g ≡ w g` (whole-program agreement); only instantiated as `w := toy_w`; no real `φ`/table relation object |
| `Cover(ρ,crates)` | PROPOSED | all indirect target map entries are functions/instances of `p` | not built (a cover field appears inside `L3.IsBuiltFrom_φ`) |
| `MeetsClaim_φ` | PROPOSED (record in `L3.antt`) | top-level guarantee conditioned on `Handshake_ok`; refusal branch outside claim | `L3.antt` defines a toy record (`Handshake_code`, `NoResidualAbort`, `always_ok`, `ends_well`); launch/host quantifier remains in the L3 composition theorem; no inhabitant |
| `Handshake_code(E,B)` | PROPOSED (record in `L3.antt`) | code relation: preamble checks effective claimed room after `claim_stack` | `L3.antt` defines `Handshake_code exec B` (threshold `B + (entry_bytes + x_rt) + signal_envelope`, `entry_bytes ≡ 16`, `budget ≡ exec.budget`, `fail_status ≡ 125`, preamble positions `claim_at < check_at < settings_at < main_at`); no inhabitant; source-level draft in `D:\rq1-work\runtime-handshake` adds `check_room` and redirects failure to `exit_group(H_FAIL=125)`, unbuilt |
| `Handshake_ok launch host world B` | ASSUMED (abstract parameter in M1; record in `L3.antt`) | run/world premise: effective claimed room after `claim_stack` ≥ `B + E_rt + E_sig` | `L3.antt` defines `Handshake_ok erun B` (`8 ≤ handshake_rsp` and `RoomA erun.input B`) as a launch premise record; no concrete run; `[check]` model-vs-runtime lemma |
| `NoResidualAbort(K,p)` | PROPOSED (record in `L3.antt`) / OBLIGATION | no reachable `heap_overflow`, `table_overflow`, `type_overflow`; `K.may_panic = false`/no reachable `user_abort` | needed for total non-vacuity; design memo `research/no-residual-abort-design-2026-12-23.md`; `L3.antt` defines `AbortEnds`/`Admits`/`NoResidualAbort` and proves `no_residual_{heap,table,type,user}`; `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual` and `manifest_no_residual_ok`; no inhabitant |
| `Side(w,B,params)` / `Side(φ,B,params)` | OBLIGATION (record in `L3.antt`) | closed ℕ side conditions; symbolic in `w`, instantiated at `φ` under `requires` | toy has only literal `≤` premises; `L3.antt` defines `Requires x` (`values ≡ []`) and `Side w B x` (`admitted : Requires x`, `main_fits : w zero ≤ B`) with `side_requires`/`side_budget`; interface in [`p0-budget-interface.md`](p0-budget-interface.md) |
| `E_rt` / `E_sig` | PROPOSED | runtime reserve and signal envelope in `B_root + E_rt + E_sig` | `E_rt` fields proposed; `E_sig` new `[check]`; memo gives no-handler default 0 and xstate-dependent frame sizes (unverified numerics) |
| `RuntimeConfig.main_stack_budget` | PROPOSED | root budget `B_root` for verified `main` | not in main `Budget.antt`/`config.rt`; source-level edit in private copy only (unbuilt); main tree `RuntimeConfig.stack_size` is thread default/claim-path fallback/floor, not root budget |
| `RuntimeConfig.main_runtime_reserve` | PROPOSED | `E_rt` on main's stack | source-level edit in private copy only (unbuilt); `RuntimeConfig::new(reserve)` arity preserved there; policy default CLI flag `--main-stack-budget` (8 MiB, `0` = no check) is a proposal `[check]` |
| `RuntimeConfig` wiring | OBLIGATION | update `Budget.antt`, `runtime/src/config.rt`, `Model`, builders/getters, `codegen/src/program.rt`, `cli/src/arguments.rt`, `proofs.rt`, tests | not done in the main tree; the private copy `D:\rq1-work\runtime-handshake` has source-level edits (config, thread check, CLI flag, specs) and the fixed copy `D:\rq1-work\work-runtime` applies the review fixes at source level (`MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup `X_rt` lemma stub, mechanical arity propagation across 22 files), but both are unbuilt and unproved; runtime theory lemmas/answer proofs are stale and need regeneration/re-proof before merge |
| model/runtime effective-room lemma | OBLIGATION / `[check]` | from `Launch-valid`/`stack_size_at` to `room_after_claim launch host world`; effective room after `claim_stack` (not raw `RLIMIT_STACK`) | `pick_most`/`pick_sizes` memory caps and `claim_stack` halving can shrink room; `[check]` `B`-relative combination with `entry_rsp`/`r15`; `L3.antt` proves `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/`handshake_form_b` for the record arithmetic; runtime-handshake report gives the exact inequality in the private copy; `research/runtime-fixes-2026-12-24.md` adds the startup `X_rt` lemma stub (`startup_table_bytes = 3904`, `StartupFitsReserve`, `startup_fits_default`) and constant ties, unbuilt |
| `T_allow`/`Resources` instance | OBLIGATION / `[check]` | concrete `Resources`/`Table ℕ` instance for the full system | toy `Allow`/`Res` are section-parameterized; full system has `RattleSep.Proofs.Model.build_model`; stop trigger (b) not fired |
| `Allow`/H1 guard | PROVED (toy) + model OBLIGATION | `allow_spend`'s `w ≤ m` premise is load-bearing, not a wrapper over unconditional `Ghost.change`; `d_call.spend` consumed | round 3 merged the ghost-cell pile (`Allow` 6: `Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`): pile blocks the restore term, `d_call.spend` has the split form and is consumed by `step_match_enter`/`ResCtx`; residual H1 caveat is that no concrete semantic `Resources`/`Table` model instance is constructed |
| `Leading.Leads` / `ResLeads` / `Measure` | OBLIGATION / `[check]` | generic loop/least-fold integration and `α : ℕ → Measure` for symbolic recursion | toy uses finite P1 unrolling and P2 structural recursion instead; `Term.antt` has a finite fuel mirror (`FDeriv`) for P0/P1/P3, not a generic `Measure` |
| `H_dynstack` | OBLIGATION (M2) | `for_scope`/`allocate_stack`/TLS cumulative room in an active frame ≤ that frame's weight | toy excludes these operators; remains an explicit L1/L3 hypothesis; step repertoire must handle them |
| return-slot/interval refinement | OBLIGATION (M2) | toy `used : ℕ`/`Valid` refines to real bytes-plus-return-slot and interval `[lo,hi]` | M1 proves shape only; `[check]` |
| P0 canonical budget syntax | OBLIGATION / `[check]` | canonical closed budget grammar, `w(f)` symbols, `phi_hash`/`side_condition_hash` | P0 is an external dependency; proposed interface in [`p0-budget-interface.md`](p0-budget-interface.md); prototype at [`prototype/budget/`](prototype/budget/README.md) (27/27 tests, Python stdlib, not P0) |

---

## Handshake proposal fields

Proposed in the main tree; `L3.antt` defines record-based `Handshake_code`/`Handshake_ok` and
the handshake arithmetic (`RoomA`/`RoomB`, `E_rt_A = 16 + X_rt`, `E_rt_B = reserve + E_rt_A`)
with `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
`handshake_form_b`, but there is no inhabitant and no proof for the real runtime. The
source-level edits in the private copies `D:\rq1-work\runtime-handshake` and
`D:\rq1-work\work-runtime` (reports
[`research/runtime-handshake-impl-2026-12-23.md`](research/runtime-handshake-impl-2026-12-23.md),
[`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md)) are **unbuilt
and unproved** and are not part of this repository; the main tree is unchanged. Fields follow
the `handshake` block in [`evaluation-plan.md`](evaluation-plan.md) §11.

| Field | Value | Status |
|---|---|---|
| `mechanism` | `claimed_room_check_after_claim_stack_before_main` | proposed |
| `status` | `proposed_not_proved` | source-level edits only in `D:\rq1-work\runtime-handshake` and the fixed copy `D:\rq1-work\work-runtime` (unbuilt; needs re-proof/regeneration); no proof |
| `min_claimed_room_expr` | `B_root + E_rt + E_sig` | proposed |
| `B_root` | `RuntimeConfig.main_stack_budget` | proposed field; not in main `Budget.antt`; private-copy source adds it, default `0` |
| `E_rt` | `RuntimeConfig.main_runtime_reserve` | proposed field; constants `reserve = 4112` (`Reserve.antt:21–22`), `ENTRY_BYTES = 16`, `BYTES_ABOVE_PATH = 9216` exist; `[check]` exact `B`-relative algebra |
| `E_sig` | signal-handler envelope; `0` when no handlers subscribed | new `[check]`; handler stack not strictly checked (`CLAIM.md` L12); memo default no-user-handlers `E_sig = 0` |
| `reserve_bytes` | `4112` | existing; already covers vDSO page (`DETAILS.md:46` assumes 4088); do **not** add 4088 again |
| `entry_bytes` | `16` | existing `ENTRY_BYTES` (`thread.rt:33–34`) |
| `bytes_above_path` | `9216` | existing `BYTES_ABOVE_PATH` (`launch.rt:40`); above verified `main` entry `rsp` |
| `outcome_on_failure` | `H_fail_exit_excluded_from_claim` | H1 in [`design-decisions.md`](design-decisions.md) D2; no reserved numeric status exists (`main` may return any `u8`) |
| `handshake_refusal_excluded_from_claim` | `true` | H1; refusal is a pre-main launch-failure outcome, no correctness claimed |
| `Handshake_code(E,B)` | code relation: preamble checks effective room after `claim_stack` before `run_main`/`call main` | obligation; not proved; private-copy source emits `check_room` and `exit_group(H_FAIL=125)` (unbuilt); `work-runtime` fixes the review items at source level (unbuilt) |
| `Handshake_ok launch host world B` | run/world premise: effective claimed room ≥ `B + E_rt + E_sig` | abstract parameter in M1; not proved |
| `handshake_calls` | `["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"]` | existing startup calls per runtime notes; check adds no new syscall |
| `new_syscalls` | `[]` | proposed; check uses already-emitted calls |

Handshake notes:

- Check the **effective claimed room after `claim_stack`** (distance from entry `rsp` to
  `r15`, or claimed span minus top slack, as the runtime-spec lemma proves), not raw
  `RLIMIT_STACK`: `pick_most`/`pick_sizes` cap by memory/swap and `claim_stack` halves `r12`
  on refusal. Compare against `B_root + E_rt + E_sig` in checked unsigned arithmetic; on
  failure `exit_group(H_fail)` before `main`. Redirect `claim_stack`'s failed path
  (`Runtime::Overflow` breakpoint today) to the same exit. Do not use an `mmap` stack switch
  for `main`.
- `E_rt` components known today: thunk 8 bytes, `reserve = 4112` (already covers vDSO page
  and two words + return address), `ENTRY_BYTES = 16`, initial slack `BYTES_ABOVE_PATH =
  9216` above `main` entry; runtime helpers below `r15` ≤ 16 bytes or a clock page. Which
  combine below `entry_rsp` with `r15` is the `[check]` algebra in
  [`runtime-notes.md`](runtime-notes.md) §4.4; `B_root` is defined against the `rsp` at
  verified `main` entry.
- `RuntimeConfig.stack_size` remains the thread default and claim-path fallback/floor, not
  the root budget. `main_stack_budget`/`main_runtime_reserve` are new fields; keep
  `RuntimeConfig::new(reserve)` arity so callers compile; proposed CLI flag
  `--main-stack-budget` (default 8 MiB, `0` = no check) is a policy proposal `[check]`. The
  private-copy source edits implement the fields/check/flag but are unbuilt; runtime theory
  lemmas and proof scripts there are stale.
- `Handshake_code(E, B)` (code relation) and `Handshake_ok launch host world B` (run/world
  premise) are distinct and must not be conflated. `IsBuiltFrom_φ` carries
  `Handshake_code`, not `Handshake_ok`.

---

## What this manifest does not claim

- No real RQ1 theorem (`Theorem 1` / restricted form) is proved; no `⊢_res^w p : K@B` over
  real MIR `Program`. The restricted statement `Theorem1.antt` (16) is in the main library at
  753 declarations, with `Theorem1Closed.antt` (14) and `Theorem1L3.antt` (7); it is
  conditional on `T1Hyp.has_res` (arbitrary `K`; `has_res` is proved for `K_toy` only and
  `T1Hyp_close`/`theorem1_restricted_closed` derive it for `K_toy`), `IsBuiltFrom_φ`,
  `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, and the named
  `L2Model`/`L3Model` lemmas; `theorem1_l3_toy` is conditional on `L3ModelL3`/`HypToyL3` and
  the run premises; `replay_keep_BE`/`has_res_old_keep_BE`/`replay_has_res_old` need the
  old-only premise (`OldStepBE` at every step); it does not derive a completed run beyond
  `Keep_B`'s ending witness.
- `L3.antt` defines toy records for `IsBuiltFrom_φ`, `TableAgree`, `MeetsClaim_φ`,
  `Handshake_code`, `Handshake_ok`, `NoResidualAbort`, `Side`, `Requires`, `RunOf`,
  `EnvLedger`, `FairNonKilled`, `SequentialSubset`, `ResidualLedger` and proves small lemmas
  (`room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`),
  but none has a concrete `Program`/ELF/run inhabitant; no real `V(φ,E,π,ρ)` or
  `Cover(ρ,crates)` exists.
- No ELF binary, proved x86 checker, analyzer, runtime preamble, `RuntimeConfig` change in
  this repository, or evaluation harness exists. The private copies
  `D:\rq1-work\runtime-handshake` and `D:\rq1-work\work-runtime` have source-level edits only
  (unbuilt, unproved; `work-runtime` applies the review fixes at source level and still needs
  re-proof/regeneration); `witnesses/` has surface-syntax-checked candidates only (not
  compiled/proved/run). The Python 3 stdlib `rq1-stack-cert/1` checker prototype at
  `prototype/cert-checker/` (79/79 tests; canonical JSON, ELF64 reader, x86-64 decoder subset,
  `V(E,C)` with corrected budget arithmetic, interval post-fixpoint, probe policies, 50 frozen
  codes, reference analyzer for small fixtures) is a behavioral reference model only, with
  known gaps (decoder subset limits, P2 window in both policies, analyzer no
  widening/dynamic/register jump tables, A14 tested at 65,537 targets); it is not the proved
  checker and does not discharge `L2.decode`/`V_sound`.
- No residual channel is closed for the real system. `stack_overflow` is *formulated* for the
  toy subset (`Keep_B` forbids `StackFault`/`aborted stack_overflow`), and `HasRes.antt` (89)
  proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`
  for `K_toy` (O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` with no
  `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/`has_res_HasRes`); `L2Sim.antt` proves
  `valid_sound_to_no_stack_fault` conditional on `L2Sim`; `Replay.antt` proves `replay_step`/
  `replay_run` conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`;
  `Theorem1Closed.antt` proves `replay_keep_BE` and the old-only bridge (`has_res_old_keep_BE`,
  `replay_has_res_old`); `Theorem1.antt` (16) adds `T1Hyp_close`/`theorem1_restricted_closed`;
  `Theorem1L3.antt` (7) adds `l2model_l3`/`theorem1_l3`/`theorem1_l3_toy`.
  Closure is not established: `HasRes` for arbitrary `K` is unproved, `Keep_BE`/`HasRes` over
  the extended `StepBE` repertoire is unproved (the old-only premise is still required), no
  concrete `Program`/`InToy` is constructed, `L2Sim` is not inhabited, `FairMIR` is not
  connected to trusted `IsFair`, the replay hypotheses are not discharged, the `valid_sound`
  → `Keep_B` link is open, no concrete inhabitants exist for `Exec`/`Handshake_code`/
  `IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`NoResidualAbort`/`InToy`/`ResProof`, and
  `project_run` gives only a local `ErasedRun` (no fairness/goal transfer yet). Stored negative
  fixtures, the universal P2 threshold, root credit and `used_eq` are proved at the toy level.
  Valid-level branch-jump rejection, the positive probed-`sub` `Valid` fixture, absolute-page
  `pages_covered_abs` and path-level `probe_sequence_run` are proved.
- No concrete semantic `Resources`/`Table` model instance is constructed; the `Allow`/H1
  guard is structural in the ghost algebra (`Allow` 6 declarations, split/rejoin and
  consumed `spend`), but the model obligation remains. `Term.antt`, `Witness.antt`,
  `Theorem1.antt`, `Theorem1Closed.antt`, `Theorem1L3.antt`, `L3.antt`, `L2Sim.antt`,
  `Replay.antt` and `HasRes.antt` are in the main library and included in the 753 count;
  `research/drafts/` holds only historical isolated-check snapshots.
- This document is hand-authored design-stage text, not the P3.5 generated manifest. The
  `phi_hash`, `side_condition_hash`, `certificate_hash`, `proof_manifest_sha256` and other
  `null` fields will be populated only by the real build/checker/proof pipeline.
