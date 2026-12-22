# STACK-BOUNDED — M1 partial manifest (design stage)

This is a **design-stage M1 partial manifest, not a generated build output.** It adapts the
`STACK-BOUNDED` schema of [`evaluation-plan.md`](evaluation-plan.md) §11 to record what the
toy AnTT library in [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) checks and what it
assumes. It does **not** claim that the real RQ1 theorem, handshake, runtime preamble,
certificate checker, `IsBuiltFrom_φ`, or E1–E10 harness exist or are proved; those are listed
as obligations. M1 is not green — see [`m1-status.md`](m1-status.md).

The real `STACK-BOUNDED.json` (P3.5) is generated from a build, the checker verdict and the
symbolic proof manifest, with a `manifest_version: 1` schema and byte-identical rebuilds.
Nothing here is that artifact. Field names are kept close to §11 so the later generator can
reuse them; `null` means "not produced at M1".

---

## Manifest (M1 partial)

```yaml
manifest_version: 0                 # design-stage partial; not the §11 version-1 build output
stage: M1-toy-partial-round1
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
  runtime_config: null              # proposed fields only; see runtime_config_obligations
  antt_check:
    command: "antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\\stack\\src"
    result: "RattleStack: 6 modules, 220 declarations admitted, 0 rejected, 0 holes; 137 dependency modules elaborated (round 1; round 0 was 180)"
    exit_code: 0
    per_module_admitted: {Allow: 2, Check: 81, Lib: 0, ResJudge: 4, StackMachine: 56, Toy: 77}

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
  proved_properties: ["target_closure", "not_in_5_4", "valid_sound", "fixtValid", "root_step_calls", "entry_le_is_root_guard", "used_eq_step"]  # fixtValid is the positive probed-sub Valid fixture; root/used_eq are the round-1 credit layer; HasRes is a type, not a proof
  indirect_sites: null
  probe_sites: null
  tls_sites: null
  dynamic_stack_sites: null
  status: "toy Instr/Cert/Valid, Valid-level branch-jump rejection (jump_valid_rejected_all), positive probed-sub Valid fixture (fixtValid), ToyState/ToyRun/NoCallFault and valid_sound proved; valid_sound does not yet connect to Keep_B; no stored N2/below-threshold fixture"

proof:
  stack_judgment: toy_partial      # not symbolic_proved; no ⊢_res^w p : K@B theorem
  proof_manifest_sha256: null
  axioms: []
  new_trusted_primitives: []
  trusted_base_manifest_sha256: null
  side_condition_hash: null         # no serialized Side record or hash
  side_conditions_ok: null
  side_condition_scope: "toy: explicit ℕ ≤ premises on P0–P3, discharged by omega; threshold necessity proved for P0/P1/P3 and P2 per-call P2_need + conditional P2_threshold_args (unconditional P2 threshold is a ResProof.args design limitation); no ∀ x ⊨ requires. Side(φ,B,params(x)) yet"
  status: "project_step, project_run (local ErasedRun shape, no fairness/goal transfer yet), P0–P3 positives (universal over ToyArgs), P0/P1/P3 threshold necessity, universal P2_threshold (8256), stored N2/below-threshold negatives, no_gaps_desc, root-credit lemmas, used_eq invariant, jump_valid_rejected(_all), fixtValid and valid_sound proved; HasRes is a checked type with O1–O7; has_res, InToy/toy Program, ResMatch/step_match/run_match, termination/fuel, ending/MayEndAs, the RunB first-move wrapper and Theorem 1 remain"

calls:
  syscall_table_sha256: null
  syscalls_needed: null
  runtime_calls: null
  handshake_calls: ["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"]
  new_syscalls: []
  seccomp_notes: null
  status: "not applicable to the toy; handshake proposal fields below are not implemented"

residual_channels:
  - kind: stack_overflow
    status: OPEN_PENDING_HAS_RES
    blocks_progress: pending_has_res
    note: "Keep_B forbids StackFault and halted (aborted stack_overflow) for the toy, but nothing yet derives Keep_B from ResProof; valid_sound proved for toy L2 but does not connect to Keep_B; HasRes is a checked type with O1-O7, has_res not proved; root credit and used_eq checked in round 1; project_run produces a local ErasedRun (no fairness/goal transfer); real system obligation"
  - kind: heap_overflow
    status: OPEN
    blocks_progress: true
    note: "P3.2; toy code tables contain no heap operations; no mechanized InToy excludes it for real programs"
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
  status: proposed_not_implemented_not_proved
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

All files are in [`m1/rattle/logic/stack/src/`](m1/rattle/logic/stack/src/) and all
declarations typecheck in `RattleStack` with no axioms. "Defined" means the type/value is
present without a soundness theorem; "proved" means a total AnTT proof exists.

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
  transfer into `Keep_B` or `RattleMachine.Fairness.Run`/`Terminates` yet.

### `Allow.antt`

- Defined: `Allow` (`Allow T n = variable T 0 whole n`), section over `{R : Resources}` and
  `(T : Table ℕ)`.
- Proved: `allow_spend : (T) {m w} → w ≤ m → Allow T m ⊢ upd (Allow T (m - w))`.
- Caveat (audit H1): `allow_spend` is built from the unconditional `Ghost.change`, so the
  `w ≤ m` premise is a wrapper, not a constraint enforced by the ghost algebra; no *named*
  restore entailment exists, but a client can derive one. Recorded open.
- No concrete `Resources`/`Table` instance is built.

### `ResJudge.antt`

- Defined: `CodeTable`; section `{R} (T : Table ℕ)`; indexed data `Res` with constructors
  `d_ret`, `d_reserve`, `d_choose`, `d_call`; `ResRow` (`need`, `body`); round-1
  `ResProof w code K (Admitted : List Value → Type 0) B` with `entry_le : w 0 ≤ B`,
  `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need`.
- No theorem yet derives `Keep_B` or any soundness statement from `Res`/`ResProof`; the
  arbitrary single `args`/`row0` fields that made the universal P2 statement false are gone.

### `Toy.antt`

- Defined: `u8c`, `ret0v`, `ret0`, `callee_of`, `call_tree`, `frame`, `toy_w`, `K_toy`,
  `loop_step`, `loop1`–`loop3`, `p3_at`, `p3_next`, `codeP0`–`codeP3`; section `{R} (T :
  Table ℕ)` with `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `loop1_res`–`loop3_res`,
  `rowP1`, `rec_need`, `rec_body`, `rec_row`, `rowP2`, `p3_call4`, `p3_call5`,
  `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`,
  `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`,
  `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `p3_c0`,
  `Res_at_choose_zero`; call-observation helpers `call_obs_callee`, `call_obs_args`.
- Proved (round 1): `P0`, `P1`, `P3` universal over `ToyArgs` (thresholds 96 / 112 / 104);
  `P2` per `x` at `64+(x+1)*32` and `P2_universal : 8256 ≤ B`; `rec_need_eq : rec_need x ≡
  32 * x`. Threshold necessity: `P0_need` (`32 ≤ n`), `P0_threshold : ResProof ... ToyArgs B
  → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104),
  `P2_need : ... → 32 * x ≤ n`, universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`,
  and `P2_threshold_args` per `x`.
- Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b and the round-0 counterexample),
  `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. `HasRes` is a checked
  *type* with remaining obligations O1–O7; no `has_res` proof term exists.

### `Check.antt`

- Defined: `Instr`, `Cert`, `In`, `not_in_nil`, `TouchSeq`, `GapsOK` (round 1: strict
  `prev < k`), `AvoidsOne`, `Avoids`,
  `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; fixtures `codeN1`, `certN1`,
  `N1_at`, `codeInd`, `in5`, `not_5_4`, `certDrop`, `codeIndAt`, `codeJump`; positive probed-`sub`
  fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096, sub 8192,
  add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`; helpers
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

### Not checked / not present in the toy

- Soundness: `has_res` itself (the `HasRes` type and O1–O7 are checked), the
  `InToy`/concrete toy `Program` and `CodeTable`↔Rattle `Program`/`Function`/denotation link,
  `ResMatch`/`step_match`/`run_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`,
  termination/`ResFuel`, ending/`MayEndAs`, the `RunB` first-actual-move wrapper, the
  `first-actions.md §2` witness item, the `valid_sound` → `Keep_B` link, fairness/goal
  transfer from `project_run`'s local `ErasedRun` into
  `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates`, generic `Res` rules over
  `Rule.Logic`/`Leading`/`Measure`.
- Other open items: the `Allow`/H1 guard; page-coverage theorem and strict `TouchSeq` at the
  instruction level; `valid_sound` consumption of `Valid.frame`/`Valid.probe`; the
  step-repertoire/projection-direction issue for `Keep_B`; other N1 mutations (wrong per-PC
  offset, missing return offset). Valid-level branch-jump rejection, the positive
  probed-`sub` `Valid` fixture, stored negatives, universal P2 threshold, root credit and
  `used_eq` are now proved — see `Check.antt`/`Toy.antt` above.
- Statement/artifacts: restricted Theorem 1 statement, `IsBuiltFrom_φ`, `TableAgree`,
  `Side`, `Handshake_code`, `Handshake_ok`, `NoResidualAbort`, real checker/analyzer, runtime
  code, `RuntimeConfig` fields, manifest generator, evaluation harness.

---

## Residual channels

The toy formulates the stack channel and checks its specification layer, but it does not yet
prove closure: `Keep_B` forbids the stack outcomes, and nothing derives `Keep_B` from
`ResProof`. Every other channel remains as in [`evaluation-plan.md`](evaluation-plan.md) §11.
`blocks_progress: true` / `depends_on_claim` means the channel can still satisfy `ensures`
and blocks a total non-vacuity claim for a program that can reach it.

| Channel | Manifest status | blocks_progress | Where it stands at M1 |
|---|---|---|---|
| `stack_overflow` | `OPEN_PENDING_HAS_RES` | `pending_has_res` | `Keep_B` forbids `StackFault` and `halted (aborted stack_overflow)`; `project_run` gives a local `ErasedRun` (no fairness/goal transfer yet); root-credit and `used_eq` layer checked; `HasRes` type with O1–O7 checked; `has_res` not proved; real system closure is an obligation (L1.sound, L2/L3). |
| `heap_overflow` | `OPEN` | `true` | P3.2. Toy code tables have no heap operations; no mechanized `InToy` excludes it for real programs. |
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
| `has_res` | OBLIGATION (`HasRes` type PROVED) | `ResProof w code K_toy B → Keep_B p w K_toy B` for a defined `InToy p` | L1.sound's toy form; M1 item 3. `HasRes` is a checked *type* naming O1–O7; root credit (`root_step_calls`, `entry_le_is_root_guard`) and `used_eq` are checked. Still needs `InToy`/toy `Program`/denotation, `ResMatch`/`step_match`/`run_match`, termination/fuel, ending/`MayEndAs`, and the `RunB` first-move wrapper |
| `project_run` | PROVED (toy) | fair `RunB`/`Runs_B` + `NoStackFault` projects to an `ErasedRun p {state, step}` via `erased_some`/`erased_same`/`stepB_erased` | proved in `StackMachine.antt` (`project_run`, `project_run_of_runs`); local state/step shape only — no fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates` yet |
| `valid_sound` | PROVED (toy) | `Valid code table cert → (r : ToyRun code table cert B) →` live-state `δ`/`d ≤ φ`, `used ≤ B`, and target containment | proved in `Check.antt`; no separate `NoCallFault` premise (live states only; `toy_stop` terminal); no connection to `Keep_B` yet |
| `valid_sound → Keep_B` | OBLIGATION | link the toy L2 run semantics/`valid_sound` to `Keep_B` and stack projection | M1 item 3; not started |
| `positive-probed-Valid` | PROVED (toy) | a `Valid` fixture for a probed `sub 8192` (with `TouchSeq`/`ProbeWitness`) | proved in `Check.antt`: `fixtValid : Valid codePosFixt [] fixtCert` (`fixt_probe_witness`, `fixtCheck`/`fixtCheck1`–`4`); certificate-acceptance obligation only (not consumed by `valid_sound`'s live-state clauses) |
| `jump_probe_valid_level` | PROVED (toy) | package the branch-into-probe rejection at `Valid` level | proved in `Check.antt`: `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥` (uses `jump_probe_rejected_d`) |
| `P2_threshold_necessity` | PROVED (toy) | `ResProof T toy_w codeP2 K_toy ToyArgs B → 8256 ≤ B` unconditionally | round 1: `P2_need`, per-`x` `P2_threshold_args`, and universal `P2_threshold` proved; the old arbitrary-`ResProof.args` obstruction is gone |
| `negative-fixtures` | PROVED (toy) | stored N2a/N2b and named below-threshold reject fixtures for P0–P3 | `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`, plus `no_gaps_desc`; replaces the ad hoc `Neg.antt` evidence |
| `Theorem-1-statement` | OBLIGATION | restricted Theorem 1 statement in AnTT with `IsBuiltFrom_φ`, handshake, ledger, L2/L3 lemmas as parameters | M1 item 5; not written |
| `L1.credit` | PARTIAL (toy) | along a decorated run, `used = Σ_{(f,w)∈frames} w` (with `used_eq`) and `used ≤ B` | round 1: `used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step` checked; the `used ≤ B` run invariant and its use in `has_res` remain open |
| `L1.sound` | OBLIGATION | `⊢_res^w p : K@B → Keep^B_K(p)` over the sequential subset | toy instance is `has_res` |
| `L1.toLogic` | ASSUMED | old component `⊢ p : K` yields `IsCorrect` fields via `Guarantees.Proofs` | existing soundness unchanged; no new link in AnTT |
| `L1.instantiate` | OBLIGATION | `TableAgree(φ,w,p)` + `∀ x ⊨ requires. Side(φ,B,params(x))` ⇒ concrete `⊢_res^φ p : K@B` | symbolic-to-concrete; `[check]` encoding |
| `L1.fair-exists` | OBLIGATION / `[check]` | from a reachable sequential start there exists a fair run | `FairB` defined as toy token; existence not proved |
| `L2.decode` | OBLIGATION | checker-decoded instructions agree with `model/decoding` and loaded bytes | M2 real x86 checker; not started |
| `L2.rsp` | OBLIGATION | per-PC interval `[lo,hi]` invariant, joins = interval hull, exact rsp at calls/returns | M2; toy uses single `Option ℕ` displacement |
| `L2.abi` | OBLIGATION | entry/exit convention, return-address slot, `φ(f)` includes slot; call/ret restore rsp | M2; toy `used : ℕ` has no return slot |
| `L2.dyn` | OBLIGATION | every runtime indirect target lies in `ρ`; table bytes agree with MIR | M2; toy has fixed `table` parameter only |
| `L2.probe` | OBLIGATION | page-spaced touches before large `rsp` decreases, flow-sensitive predecessor coverage | M2; toy `ProbeOK`/`ProbeWitness`/`Avoids` implement the flow-sensitive shape over the toy `code` list; `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level) and `jump_valid_rejected`/`jump_valid_rejected_all` (Valid level) reject the branch fixture; `fixtValid` is the positive probed-`sub` fixture; `valid_sound` does not take the probe witness as a live-state premise |
| `L2.vdso` | OBLIGATION / `[check]` | vDSO `clock_gettime` caller stack ≤ 4088 (compiler assumption) covered by `reserve = 4112` | model `Settings.usual.vdsoStack` is 256; statement is a model assumption, code unproved |
| `L2.sig` | OBLIGATION | delivered subscribed signal writes ≤ `E_sig`; no `SA_ONSTACK`; handler stack | new `E_sig`, model handler stack not strictly checked (`CLAIM.md` L12) |
| `L2.agree` | OBLIGATION | `TableAgree(φ,w,p) ∧ IsBuiltFrom(...) ⇒ ∀ reachable f, φ(f) = w(f)` | plus entry-address mapping; `[check]` |
| `L3.cert` | OBLIGATION | `IsBuiltFrom_φ ∧ ⊢_res^w ∧ ∀x ⊨ requires. Side(φ,B,params(x))` ⇒ `MeetsClaim_φ` / `Runs_B` replay | main L3 gap: `Explanation` snapshots vs instruction stream; not started |
| `L3.handshake` | OBLIGATION | supplies `Handshake_ok launch host world B` and the effective-room guard for L3.cert | proposal only |
| `L3.strip` | OBLIGATION | killed-run clause | not started |
| `IsBuiltFrom_φ` | PROPOSED | `∃ crates main bytes φ π ρ. IsBuiltFrom ... ∧ program_of ... = p ∧ TableAgree ∧ V ∧ Handshake_code ∧ Cover(ρ,crates)` | new relation, must not edit `Program.antt` |
| `TableAgree(φ,w,p)` | PROPOSED | single relation binding certificate weight table `φ` to logic table `w` over reachable ids of `p` | only instantiated as `w := toy_w`; no `φ`/table relation object |
| `Cover(ρ,crates)` | PROPOSED | all indirect target map entries are functions/instances of `p` | not built |
| `MeetsClaim_φ` | PROPOSED | top-level guarantee conditioned on `Handshake_ok`; refusal branch outside claim | not built |
| `Handshake_code(E,B)` | PROPOSED | code relation: preamble checks effective claimed room after `claim_stack` | not implemented |
| `Handshake_ok launch host world B` | ASSUMED (abstract parameter in M1) | run/world premise: effective claimed room after `claim_stack` ≥ `B + E_rt + E_sig` | not a launch-only predicate; `[check]` model-vs-runtime lemma |
| `NoResidualAbort(K,p)` | PROPOSED / OBLIGATION | no reachable `heap_overflow`, `table_overflow`, `type_overflow`; `K.may_panic = false`/no reachable `user_abort` | needed for total non-vacuity; not formalized |
| `Side(w,B,params)` / `Side(φ,B,params)` | OBLIGATION | closed ℕ side conditions; symbolic in `w`, instantiated at `φ` under `requires` | toy has only literal `≤` premises; interface in [`p0-budget-interface.md`](p0-budget-interface.md) |
| `E_rt` / `E_sig` | PROPOSED | runtime reserve and signal envelope in `B_root + E_rt + E_sig` | `E_rt` fields proposed; `E_sig` new `[check]` |
| `RuntimeConfig.main_stack_budget` | PROPOSED | root budget `B_root` for verified `main` | not in `Budget.antt`/`config.rt`; `RuntimeConfig.stack_size` is thread default and claim-path fallback/floor, not root budget |
| `RuntimeConfig.main_runtime_reserve` | PROPOSED | `E_rt` on main's stack | not in config; keep `RuntimeConfig::new(reserve)` arity; `[check]` policy defaults/CLI flag `--main-stack-budget` (default 8 MiB, `0` = no check) |
| `RuntimeConfig` wiring | OBLIGATION | update `Budget.antt:26–31`, `runtime/src/config.rt`, `Model`, builders/getters, `codegen/src/program.rt:47–51`, `cli/src/arguments.rt:534–538`, `proofs.rt:645–655`, tests | full literal/test list in [`runtime-notes.md`](runtime-notes.md) §4.3 |
| model/runtime effective-room lemma | OBLIGATION / `[check]` | from `Launch-valid`/`stack_size_at` to `room_after_claim launch host world`; effective room after `claim_stack` (not raw `RLIMIT_STACK`) | `pick_most`/`pick_sizes` memory caps and `claim_stack` halving can shrink room; `[check]` `B`-relative combination with `entry_rsp`/`r15` |
| `T_allow`/`Resources` instance | OBLIGATION / `[check]` | concrete `Resources`/`Table ℕ` instance for the full system | toy `Allow`/`Res` are section-parameterized; full system has `RattleSep.Proofs.Model.build_model`; stop trigger (b) not fired |
| `Allow`/H1 guard | OPEN | `allow_spend`'s `w ≤ m` premise is load-bearing, not a wrapper over unconditional `Ghost.change` | audit H1: `change` is unconditional, so a restore-like update is derivable; `d_call.spend` is not consumed by any soundness lemma |
| `Leading.Leads` / `ResLeads` / `Measure` | OBLIGATION / `[check]` | generic loop/least-fold integration and `α : ℕ → Measure` for symbolic recursion | toy uses finite P1 unrolling and P2 structural recursion instead |
| `H_dynstack` | OBLIGATION (M2) | `for_scope`/`allocate_stack`/TLS cumulative room in an active frame ≤ that frame's weight | toy excludes these operators; remains an explicit L1/L3 hypothesis |
| return-slot/interval refinement | OBLIGATION (M2) | toy `used : ℕ`/`Valid` refines to real bytes-plus-return-slot and interval `[lo,hi]` | M1 proves shape only; `[check]` |
| P0 canonical budget syntax | OBLIGATION / `[check]` | canonical closed budget grammar, `w(f)` symbols, `phi_hash`/`side_condition_hash` | P0 is an external dependency; proposed interface in [`p0-budget-interface.md`](p0-budget-interface.md); P0 does not exist as specified here |

---

## Handshake proposal fields

Proposed only; no runtime, preamble or code relation is implemented or proved. Fields follow
the `handshake` block in [`evaluation-plan.md`](evaluation-plan.md) §11.

| Field | Value | Status |
|---|---|---|
| `mechanism` | `claimed_room_check_after_claim_stack_before_main` | proposed |
| `status` | `proposed_not_implemented_not_proved` | — |
| `min_claimed_room_expr` | `B_root + E_rt + E_sig` | proposed |
| `B_root` | `RuntimeConfig.main_stack_budget` | proposed field; not in `Budget.antt` |
| `E_rt` | `RuntimeConfig.main_runtime_reserve` | proposed field; constants `reserve = 4112` (`Reserve.antt:21–22`), `ENTRY_BYTES = 16`, `BYTES_ABOVE_PATH = 9216` exist; `[check]` exact `B`-relative algebra |
| `E_sig` | signal-handler envelope; `0` when no handlers subscribed | new `[check]`; handler stack not strictly checked (`CLAIM.md` L12) |
| `reserve_bytes` | `4112` | existing; already covers vDSO page (`DETAILS.md:46` assumes 4088); do **not** add 4088 again |
| `entry_bytes` | `16` | existing `ENTRY_BYTES` (`thread.rt:33–34`) |
| `bytes_above_path` | `9216` | existing `BYTES_ABOVE_PATH` (`launch.rt:40`); above verified `main` entry `rsp` |
| `outcome_on_failure` | `H_fail_exit_excluded_from_claim` | H1 in [`design-decisions.md`](design-decisions.md) D2; no reserved numeric status exists (`main` may return any `u8`) |
| `handshake_refusal_excluded_from_claim` | `true` | H1; refusal is a pre-main launch-failure outcome, no correctness claimed |
| `Handshake_code(E,B)` | code relation: preamble checks effective room after `claim_stack` before `run_main`/`call main` | obligation; not implemented |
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
  `--main-stack-budget` (default 8 MiB, `0` = no check) is a policy proposal `[check]`.
- `Handshake_code(E, B)` (code relation) and `Handshake_ok launch host world B` (run/world
  premise) are distinct and must not be conflated. `IsBuiltFrom_φ` carries
  `Handshake_code`, not `Handshake_ok`.

---

## What this manifest does not claim

- No real RQ1 theorem (`Theorem 1` / restricted form) is stated or proved; no
  `⊢_res^w p : K@B` over real MIR `Program`.
- No `IsBuiltFrom_φ`, `TableAgree(φ,w,p)`, `V(φ,E,π,ρ)`, `Cover(ρ,crates)`,
  `MeetsClaim_φ`, `Handshake_code`, `Handshake_ok`, `NoResidualAbort`, or `Side` record is
  defined/proved beyond the toy items listed above.
- No ELF binary, x86 checker, analyzer, runtime preamble, `RuntimeConfig` change, or
  evaluation harness exists.
- No residual channel is closed. `stack_overflow` is *formulated* for the toy subset
  (`Keep_B` forbids `StackFault`/`aborted stack_overflow`) but closure is not established:
  `has_res`, `InToy`, `ResMatch`/`step_match`/`run_match`, termination/fuel, ending/
  `MayEndAs`, the `valid_sound` → `Keep_B` link and the `RunB` first-move wrapper remain
  open, and `project_run` gives only a local `ErasedRun` (no fairness/goal transfer yet).
  Stored negative fixtures, the universal P2 threshold, root credit and `used_eq` are now
  proved at the toy level. Valid-level branch-jump rejection (`jump_valid_rejected_all`) and
  the positive probed-`sub` `Valid` fixture (`fixtValid`) are proved. The restricted
  Theorem 1 statement remains open.
- This document is hand-authored design-stage text, not the P3.5 generated manifest. The
  `phi_hash`, `side_condition_hash`, `certificate_hash`, `proof_manifest_sha256` and other
  `null` fields will be populated only by the real build/checker/proof pipeline.
