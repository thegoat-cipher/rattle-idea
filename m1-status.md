# M1 kill-gate status — toy stack-bounded totality (partial)

Status date: 2026-12-22 (round 1). **M1 is not green.** The toy library in
[`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) typechecks under AnTT with no new `axiom`
or trusted primitive at **220 declarations** (round 0: 180). Criteria **1 and 4 are green**:
`project_step`, `project_run` (local `ErasedRun` shape), the Valid-level branch-jump rejection
and the positive probed-`sub` `Valid` fixture are proved. Criterion 2 is now substantially
green: `ResProof` is indexed by an argument predicate `Admitted` and stores a row for every
admitted argument list; P0/P1/P3 positives are universal over `ToyArgs`; P2 has the
per-`x` form and a universal positive at `B ≥ 8256`, with `P2_threshold : ResProof ... ToyArgs
B → 8256 ≤ B`; stored negatives `no_P0_at_64`, `no_P2_at_96`, `no_P0_at_95`,
`no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked; `GapsOK` requires strict
increase (`no_gaps_desc`). Kill-gate item 3 is advanced but open: the root-credit lemmas and
the `used_eq` credit invariant are checked, and `HasRes` exists as a checked *type* with
obligations O1–O7, but `has_res`, `InToy`/`Program`↔`CodeTable`, `ResMatch`/`step_match`/
`run_match`, termination/fuel and the `MayEndAs` analysis are not proved. Item 5 (restricted
Theorem 1) and the generic `Rule.Logic`/`Leads`/`Measure` rules remain. See the kill-gate
table below and [`audit/implementation-round-1-2026-12-22.md`](audit/implementation-round-1-2026-12-22.md).

**Per the kill-gate stop rule (`m1-killgate.md` §6): do not build the analyzer, real x86
checker, runtime preamble or E1–E10 harness until item 3 (`has_res`), the remaining item-2
piece (`Allow`/H1), item 5 and criteria 1–4 are all green.** This session stops at the M1 toy
library and its status artifacts.

---

## Verified check

Fresh no-cache check on the build machine (exit 0):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

Result (independently re-run 2026-12-22 after round 1; exit 0):

```text
library RattleStack: 6 module(s), 220 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated)
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 220 declaration(s) admitted, 0 not, in 12.75 s
```

Per-module admitted declarations: `Allow` 2, `Check` 81, `Lib` 0, `ResJudge` 4,
`StackMachine` 56, `Toy` 77 (sum 220). Round 0 was 180 (2/80/0/4/33/61); the increase is the
`ResProof`/`RequiresToy` redesign, root-credit and `used_eq` lemmas, universal P2, stored
negatives, and `HasRes`. Both `--arena-nodes 16777216` and `33554432` admit 220 now; the
`33554432` command is used for reliability on this machine. The quoted `0 rejected, 0 holes`
is the per-module wording; the library-level line says `0 not`.

All files are new under `logic/stack`; no trusted `logic/semantics`,
`logic/triples`, `logic/guarantees` or `logic/sep` file was edited. The verified bytes (LF,
no CR) are copied unchanged to [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/);
[`m1/README.md`](m1/README.md) has drop-in instructions, the cached check command and the
environment note (Windows-built AnTT from Rattle @ `3237c14`'s `antt/` dir, LF requirement,
`--arena-nodes 33554432`, `--memory-limit 32GiB` for fresh no-cache checks).

---

## Kill-gate items 1–6 (against `m1-killgate.md` §6)

| # | Criterion | State |
|---|---|---|
| 1 | `StackMachine` (`ActiveFrame`, `StackThread`, `StackState`, `StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `erase`, `project_step`, `project_run`) typechecks; `Machine.antt`/`Thread.antt` unchanged; no new `axiom`/trusted primitive | **GREEN: all listed types including `project_run` typecheck; `project_step`, `project_run`/`project_run_of_runs` proved; no trusted edits/axioms. Note: `project_run` yields a local `ErasedRun` (`state`/`step` shape); no fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet** |
| 2 | `Allow` + `⊢_res`: `ResProof`/rules typecheck; P0–P3 derivations at 96 / 112 / `64+(x+1)·32` / 104; below-threshold negatives fail; no free restore; no `m - w` without `w ≤ m` | **Largely green after round 1: `ResProof` is now a family indexed by `Admitted : List Value → Type 0` with `row : (args) → Admitted args → ResRow`, replacing the arbitrary single `args`/`row0`. P0/P1/P3 are universal over `ToyArgs`; P2 is preserved per `x` and has the universal positive `P2_universal` at `B ≥ 8256`; `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B` is unconditional. Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. The old P2 counterexample is excluded by `no_P2_at_96`. No *named* restore entailment and no unguarded `m - w`; the `Allow`/`allow_spend` guard is still a wrapper over the unconditional trusted `change` (`audit H1`), so a restore-like update is derivable, and generic `Rule.Logic`/`Leads`/`Measure` rules are not built** |
| 3 | `Keep_B` defined and `has_res : ResProof w p K_toy B → Keep_B p w K_toy B` proved for `InToy p`; `first-actions §2` witness has no `ResProof` and reaches `stack_fault`; explicit `aborted stack_overflow` excluded by `NoStackAbort` | **Advanced but open: `Keep_B` defined; `RequiresToy` now constrains the whole invocation; root-credit lemmas (`root_step_kind`, `root_step_calls`, `root_step_head`, `entry_le_is_root_guard`) and the `used_eq` credit invariant (`used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step`) are checked; `HasRes` is a checked *type* with obligations O1–O7. `has_res` itself is not proved; `InToy`/`Program`↔`CodeTable`, `ResMatch`/`step_match`/`run_match`, termination/fuel, ending/`MayEndAs`, the `RunB` first-move wrapper and the witness are open** |
| 4 | Toy L2: `Instr`, `Cert`, `δ`, `Valid` (fixed `static_table`, flow-sensitive probe predecessor check), `valid_sound` typecheck; N1 fixtures false; P3 target closure; P3 negative-target cert rejected; branch into probe sequence rejected | **GREEN: `Valid`, `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection (`jump_valid_rejected`, `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid : Valid codePosFixt [] fixtCert`), `ToyState`/`ToyRun`/`NoCallFault`, and `valid_sound` proved. Round 1: `GapsOK` is strict (`prev < k`), `no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]` is checked, and the stored N2/below-threshold negatives now exist under item 2. Note: `valid_sound` still does not connect to `Keep_B`; the full page-coverage theorem and consumption of `frame`/`probe` by `valid_sound` remain open** |
| 5 | Restricted Theorem 1 statement typechecks with `IsBuiltFrom_φ`, handshake and ledger as named parameters; a proof or an explicit list of model lemmas L2/L3 still needed | **Not written** |
| 6 | `STACK-BOUNDED.md` checked-versus-assumed manifest: residual `table_overflow`/`type_overflow`/heap aborts, no kills/signals/RLIMIT/vDSO, no `IsBuiltFrom` theorem | **Delivered as a design-stage partial manifest** ([`STACK-BOUNDED.md`](STACK-BOUNDED.md)), refreshed 2026-12-22 with the 220-declaration round-1 check; not generated build output |

### Item 1 — `StackMachine`

**Green: `project_step` and `project_run` are proved; no trusted edits/axioms.**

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
  or thread-local sites, and `for_tables` is represented only by `table_exhausts`.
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
- **Remaining for item 1 (not part of criterion 1's list):** the decorated start now has a
  checked root-credit reconciliation: `root_step_kind`, `root_step_calls`,
  `root_step_head`, `root_fault_guard` and `entry_le_is_root_guard` show that from the root
  call node the only possible steps are `calls`/`calls_fault`, that `entry_le : w 0 ≤ B`
  excludes the fault and is exactly the `calls` guard, and that the pushed head frame is
  `(0, w 0)`; the `used_eq` invariant is used in `used_eq_step`. The `RunB`-level
  first-actual-move wrapper (using `FairB` to pick the least actual move) is still open.
  `FairB` is a custom toy fairness record (no `to_writes` field), not
  `RattleMachine.Fairness.IsFair`; exact `Run`/`Starts_B`/`Terminates` packaging remains
  `[check]`.

### Item 2 — `Allow` and `⊢_res`

**Round 1 (2026-12-22): `ResProof` is now a family over all admitted arguments; P0–P3 are
universal over `ToyArgs`; P2 has a universal positive and threshold at `B ≥ 8256`; stored
negatives exist; `GapsOK` is strict. The `Allow` guard caveat and the toy-only rules remain.**

- `Allow.antt`: section over `{R : Resources}` and `(T : Table ℕ)`;
  `Allow T n = variable T 0 whole n`; `allow_spend : (T) {m w} → w ≤ m → Allow T m ⊢ upd
  (Allow T (m - w))` built from `RattleSep.Ghost.change`. **Audit correction:** the library
  has no *named* restore entailment, but `Ghost.change` itself is unconditional, so the
  `w ≤ m` premise is a wrapper rather than a constraint enforced by the ghost algebra; a
  client can derive a restore-like update. This is audit H1 and remains open. `Allow`/`Res`
  do not construct a concrete `Resources`/`Table` instance — the table is a section
  parameter (stop trigger (b) not fired); the full system can use
  `RattleSep.Proofs.Model.build_model` for any `Wanted`.
- `ResJudge.antt`: `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕ Call) Value`;
  section `{R} (T : Table ℕ)`. `Res w code g n t` indexed data with:
  - `d_ret`: `Res w code g n (pure v)`;
  - `d_reserve`: accepts any `Room`, allowance unchanged;
  - `d_choose`: all choices at the same allowance `n`;
  - `d_call`: carries `le : w callee.id ≤ n`, an explicit
    `spend : Allow T n ⊢ upd (Allow T (n - w callee.id))` (built with `allow_spend`),
    `callee_ok : Res w code callee.id (n - w callee.id) (code callee.id args)`, and
    `then_ok : (v) → Res w code g n (next v)`.
  `ResRow w code g args` has `need : ℕ` and `body : (n) → need ≤ n → Res w code g n
  (code g args)`. **New** `ResProof w code K (Admitted : List Value → Type 0) B` has
  `entry_le : w 0 ≤ B`, `row : (args) → Admitted args → ResRow w code 0 args`, and
  pointwise `entry_need : (args) → (h : Admitted args) → (row args h).need ≤ B - w 0`.
  The old arbitrary `args`/`row0` fields are gone.
- `Toy.antt`: weight table `toy_w` with 0 main = 64, 1 f = 32, 2 loop = 48, 3 rec = 32,
  4 g1 = 40, 5 g2 = 24, others 0; `K_toy : Claim {0, 0}` (always `Unit {0}`, `ensures =
  status ≡ zero`, `may_panic = false`, `total = some usual_assumptions`, `detaches =
  false`, `limit = none`). Four code tables (`codeP0`–`codeP3`), trees built explicitly
  (`frame` = reserve `for_frame` then `t`; `call_tree`; P1 three-trip loop via three
  `loop_step`/`d_choose (fin 0)` steps; P2 recursion on `int u8 (pos x)`; P3 `choose
  (fin 1)` with `p3_at` branching to calls of 4 and 5). `ToyArgs [] = Unit`,
  `ToyArgs [int u8 (pos x)] = x < 256`, otherwise `⊥`; `RequiresToy` constrains callee id,
  generic args, `inv.arguments`, and the `u8` result.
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
  close with `omega` (ℕ arithmetic including multiplication).
- **Threshold necessity (all unconditional after round 1):**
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
  syntactic side condition embedded in the `-` term, and the `Allow` guard itself is inert
  over `Ghost.change` (H1).

### Item 3 — `Keep_B` and `has_res`

**`Keep_B` is defined; the root-credit and `used_eq` layer is checked; `HasRes` is a checked
type with obligations O1–O7; `has_res` itself is not proved.**

- `StackMachine.Keep_B p w K B` (round 1 shape):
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
  `RequiresToy` now constrains the whole invocation: `callee.id ≡ 0`, `generic_args ≡ []`,
  `ToyArgs arguments` (`[]` or `[int u8 (pos x)]` with `x < 256`), and `result ≡ scalar
  (Ty.int u8)`; `requiresToy_args` projects the argument component.
- **Checked in round 1:** root-step inversion and guard reconciliation
  (`root_step_kind`, `root_step_head`, `root_step_calls`, `root_fault_guard`,
  `root_calls_guard`, `entry_le_is_root_guard`) show that from the root call node only
  `calls`/`calls_fault` are possible, that `entry_le` excludes the fault and supplies the
  exact `calls` guard, and that the pushed head frame is `(0, w 0)`. The `used_eq` credit
  invariant is checked (`used_eq_start`, `used_eq_push`, `used_eq_restore`,
  `used_eq_push_at`, `used_eq_restore_at`, `stack_used_eq`, `used_eq_step`).
- **Not proved:** `has_res` for a defined `InToy`; `InToy : Program → CodeTable → Type` does
  not exist and `HasRes` takes it as a parameter. Also open: `ResMatch`/`ResCtx`/`MatchState`,
  `step_match` for all seven `StackStep` constructors, `run_match`, `no_calls_fault`,
  `no_stack_fault`, `no_stack_abort`, the ending/`MayEndAs` analysis, the total clause
  (`ResFuel`/termination certificate), the `RunB`-level first-actual-move wrapper, the
  `valid_sound` → `Keep_B` link, the inert `K` content, and the `Allow` H1 guard. The
  `first-actions.md §2` witness (MIR `ret 0` with frame `F > B`) is not mechanized. `HasRes`
  names O1–O7 in `Toy.antt`; no proof term is supplied.

### Item 4 — Toy L2

**Green: `Valid`, the rejections/closure helpers (including Valid-level branch-jump
rejection), the positive probed-`sub` `Valid` fixture, the toy L2 machine
(`ToyState`/`ToyRun`/`NoCallFault`), and `valid_sound` are proved. Honest note: `valid_sound`
does not yet connect to `Keep_B` (that link belongs to item 3/`has_res`).**

- Declared in `Check.antt`: `Instr` (`nop`, `push`, `pop`, `sub imm`, `add imm`, `touch k`,
  `call_direct g`, `call_indirect site`, `jmp pc`, `jcc pc`, `ret`); `Cert {φ, δ, probes,
  targets}`; `In` (membership with proof of the matched element) and `not_in_nil`; `TouchSeq`
  (consecutive `touch k` instructions at `cert.δ f start ≡ some d`, same depth `d`);
  `GapsOK imm prev ks` (`k ≤ prev + 4096` for each touch, final `imm ≤ prev + 4096`);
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
  - **Valid-level branch-jump rejection (new):** `jump_valid_rejected : (cert : Cert)
    (d : ℕ) → Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥` (obtains the
    `ProbeWitness` via `v.probe` at `sub 8192` and applies `jump_probe_rejected_d`);
    `jump_valid_rejected_all : (cert : Cert) → Valid codeJump [] cert → ⊥` (gets the offset
    from `v.offsets` and applies `jump_valid_rejected`). So the branch-into-probe rejection
    is now packaged at `Valid` level.
  - **Positive probed-`sub` `Valid` fixture (new):** `fixtDelta` (offsets 0, 0, 8192, 0 for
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
    clauses are vacuous there); `NoCallFault` is defined separately but not yet connected to
    `Valid`/`ToyRun` or `Keep_B`. Connecting `valid_sound` to `Keep_B` (and the stack
    projection) is future work.
- **Remaining notes for item 4 (criteria-level items are done):**
  - `valid_sound` is proved but does not yet connect to `Keep_B`/stack projection (item 3
    `has_res` work).
  - No separate fixtures for the other N1 mutations (wrong per-PC offset, missing return
    offset).
  - `Valid` remains a record of proof obligations over list-indexed `get_elem?`, not a
    decidable boolean `check` function; the `[check]` on a `Goes`-style inductive `Valid`
    remains.
  - `GapsOK` is now strict, but the page-coverage theorem (every page in `[d, d+imm]` is
    touched) is not stated, and `TouchSeq` does not yet force strict increase at the
    instruction level; `valid_sound` still does not consume `Valid.frame`/`Valid.probe`.
- **Probe predecessor coverage:** `Avoids code (pc - length ks) pc` scans the whole `code`
  list, so any `jmp`/`jcc` anywhere in the function whose target falls in `[pc - length ks,
  pc]` is excluded; fall-through into the sequence is from the preceding list entry, and
  `TouchSeq` places the touches at consecutive PCs ending at `pc - 1`. This covers the
  designed flow-sensitive predecessor condition at the toy level; `jump_probe_rejected_d` /
  `jump_probe_rejected` and the Valid-level `jump_valid_rejected`/`jump_valid_rejected_all`
  now package it, and `fixtValid` supplies the positive counterpart (a probed `sub 8192` is
  accepted). The soundness link between `Valid`/`ProbeWitness` and executed paths is
  `valid_sound` (above), though the probe witness itself is not used by `valid_sound`'s
  live-state clauses (it stays a certificate-acceptance obligation).

### Item 5 — Restricted Theorem 1 statement

**Not written.** The library has no AnTT statement combining `⊢_res^w`/`ResProof`,
`IsBuiltFrom_φ(p, E, w, B)`, `TableAgree(φ, w, p)`, `Handshake_code(E, B)`,
`Handshake_ok launch host world B`, `∀ x ⊨ requires. Side(φ, B, params(x))`,
`NoResidualAbort(K, p)`, and the L2/L3 model-lemma parameters. `STACK-BOUNDED.md` records
the obligation list, but that is not the typechecked statement criterion 5 asks for.

### Item 6 — `STACK-BOUNDED.md`

**Delivered as a design-stage partial manifest** at [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
It adapts the [`evaluation-plan.md`](evaluation-plan.md) §11 schema fields with honest
status fields: exact toy declarations checked, residual channels, assumptions/obligations,
and proposed handshake fields. It is not generated build output and claims no real RQ1
theorem, handshake, runtime, or `IsBuiltFrom` link.

---

## Deliberate toy deviations and `[check]`s

| Area | Design (`m1-killgate.md`) | Implemented toy | Status |
|---|---|---|---|
| Program/code source | abstract `p : Program` with `InToy p` | `CodeTable` function table plus explicit code tables `codeP0`–`codeP3` in `Toy.antt` | deliberate; `Program`/denotation/`InToy` link `[check]` |
| Row shape | `ResRow.need : List Value → ℕ`; rows for all reachable `g` in `ResProof` | `ResRow` indexed by `args`, field `need : ℕ`; `ResProof` takes `Admitted : List Value → Type 0` and stores `row : (args) → Admitted args → ResRow ...` plus pointwise `entry_need`; callee derivations inline in `d_call` | deliberate (toy code tables match argument constructors); the round-1 redesign removes the old arbitrary-`args` gap and makes the universal P2 threshold provable at `B ≥ 8256`; `[check]` remains for the real `ResRow.need : List Value → ℕ` shape |
| Call rule | composite `res_call` over `Rule.Logic`/`CanCall` | `d_call` with `le`, explicit `spend` (from `allow_spend`), inline `callee_ok`, `then_ok`; no `Rule.Logic` instance | deliberate; generic rules M2 |
| Loop/recursion | `Leading.Leads` (finite chain or `ResLeads`) + `α : ℕ → Measure` | P1 three syntactic `d_choose (fin 0)` unrollings; P2 structural recursion `rec_body` on `x` with `omega`; no `Leads`/`Measure` | deliberate; not exercised; M2 |
| `Resources`/`Table` | toy `Resources` carrying `T_allow` | `Allow`/`Res` section over `{R : Resources}` and `(T : Table ℕ)`; no concrete instance constructed | `[check]` via `RattleSep.Proofs.Model.build_model`; no trusted edits |
| Runs/fairness | `Fairness.Run` specialized to one thread | `RunB` + custom `FairB` (single-thread, no `to_writes`); `Runs_B = Starts_B × FairB`; `project_run`/`project_run_of_runs` produce a local `ErasedRun {state, step}` via `erased_some`/`erased_same`/`stepB_erased` | toy-level; exact `Run`/`Terminates` packaging and fairness/goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` `[check]` |
| Start/root frame | initial `calls` step pushes `(main, w main)` | `Starts_B` requires `frames ≡ []`, `used ≡ 0`; round 1 proves `root_step_kind`/`root_step_calls`/`root_step_head`/`root_fault_guard`/`entry_le_is_root_guard`: the first actual step is `calls`, pushes `(0, w 0)`, and `entry_le` is exactly its guard | root credit checked; the `RunB` first-actual-move wrapper and full `has_res` assembly remain |
| L2 machine | `ToyState` with return stack, `used : ℕ`, `call_fault`; real L2 uses bytes | `ToyState`/`ToyRun`/`ToyStep` (14 constructors, `toy_live`/`toy_fault`) and `valid_sound` proved; `Cert.δ : Option ℕ`; no return-slot bytes; faults are terminal `toy_stop` and `valid_sound` only constrains live states | `valid_sound` proved; M2 refinement |
| Probe rule | every predecessor edge into probe sequence excluded | `Avoids code q pc` scans the whole code list and excludes `jmp`/`jcc` targets in `[q, pc]`; `ProbeWitness` requires nonempty, `fits`, `TouchSeq`, `GapsOK`, `Avoids`; `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level) and Valid-level `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; positive probed-`sub` fixture `fixtValid : Valid codePosFixt [] fixtCert` with `fixt_probe_witness`; `valid_sound` does not consume the probe witness in its live-state clauses | `Valid`-level branch rejection and positive fixture proved; witness not a `valid_sound` live-state premise (certificate-acceptance obligation) |
| `Keep_B` argument | `Runs_B` quantifies fair runs | `(r : RunB) → Runs_B ... → ...`; `(it : Assumptions) → K.total ≡ some it → ...` | matches shape; `has_res` pending |
| Symbolic `w` | `⊢_res^w` symbolic in `w` | `w` is a function parameter in `StackMachine`/`Res`/`ResRow`/`ResProof`/`Keep_B`, instantiated to `toy_w` with literal thresholds | partial; generic `Side(w,B,params)` not built (`p0-budget-interface.md`) |

Other points remain `[check]`: exact `Run`/`Terminates` packaging and fairness/goal
transfer from `ErasedRun` into `Keep_B`/`RattleMachine.Fairness.Run`; `ResJudge.CodeTable`
correspondence to Rattle `Program`/`Function`/denotation (`InToy`, no concrete toy `Program`);
`valid_sound` formulation via `Goes` and its link to `Keep_B`; the `Allow`/`Ghost.change`
guard (H1) and `d_call.spend` not consumed by any soundness lemma; subtraction guards are
separate `≤` premises (strict wording caveat); L2 refinement (bytes, interval `[lo, hi]`
rsp, return slots); the step-repertoire/projection-direction issue for `Keep_B`; page
coverage; `NoResidualAbort` formalization.

---

## Stop-trigger assessment (`m1-killgate.md` §6, triggers a–f)

| Trigger | Assessment |
|---|---|
| (a) `Allow`/`⊢_res` needs edits to trusted `semantics`/`Machine`/`Thread`/`Fold` or a new `axiom` | **Not fired.** All files are new under `logic/stack`; `Machine.antt`/`Thread.antt`/`Fold.antt` untouched; no new `axiom`/trusted primitive. |
| (b) `Table ℕ` for `Allow` cannot live in a local `Resources` instance and needs trusted `triples`/`Machine` record edits | **Not fired.** `Allow`/`Res` are section-parameterized over `{R : Resources}` `(T : Table ℕ)` and typecheck as-is; no concrete `Resources` instance is constructed (the full system has `RattleSep.Proofs.Model.build_model`). |
| (c) `Leading.Leads` cannot be instantiated and a copied `ResLeads` cannot be finished in budget | **Not fired; not exercised.** The toy avoids `Leads` (P1 finite unrolling, P2 structural recursion); generic loop/least-fold integration is deferred to M2. |
| (d) `α : ℕ → Measure` or P2 arithmetic on `ℕ` with multiplication does not close | **Not fired.** `α` is not used; P2 arithmetic (`rec_need_eq`, `32 ≤ n`, `rec_need k ≤ n - 32`, entry side condition) closes with `omega`; structural recursion on `x` is used instead. `[check]` for the real `Measure` encoding. |
| (e) N1 or N2 is accepted | **Not fired.** `N1_rejected` is proved; `jump_valid_rejected_all` rejects branch-into-probe at `Valid` level; `P0_threshold`/`P1_threshold`/`P3_threshold` and the universal `P2_threshold` prove threshold necessity; stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked; `no_gaps_desc` rejects the descending probe sequence. |
| (f) P0 alone consumes more than a month on universe/level plumbing | **Not fired.** P0–P3 positives, the helper lemmas, threshold necessity (including universal P2 at 8256), stored negatives, root credit and `used_eq` are proved. |

No immediate red trigger fired. The gate itself is nevertheless **not complete**: item 1 and
item 4 are green; item 2 is largely green but the `Allow`/H1 guard caveat remains; item 3
(`has_res`, `InToy`/program link, `ResMatch`/`step_match`/`run_match`, termination/fuel,
witness mechanization) is open; item 5 is not written; item 6 is a design-stage partial
manifest.

---

## Stored N2 rejection evidence (round 1)

The ad hoc `Neg.antt` probe (`bad : 32 ≤ zero; bad = omega`, rejected with `TacticRefused`)
was superseded by checked theorems in `Toy.antt`:

| Fixture | Statement | Role |
|---|---|---|
| `no_P0_at_64` | `B ≡ 64 → ResProof ... codeP0 ToyArgs B → ⊥` | N2a |
| `no_P2_at_96` | `B ≡ 96 → ResProof ... codeP2 ToyArgs B → ⊥` | N2b / the round-0 counterexample |
| `no_P0_at_95` | `B ≡ 95 → ResProof ... codeP0 ToyArgs B → ⊥` | P0 below threshold |
| `no_P1_at_111` | `B ≡ 111 → ResProof ... codeP1 ToyArgs B → ⊥` | P1 below threshold |
| `no_P3_at_103` | `B ≡ 103 → ResProof ... codeP3 ToyArgs B → ⊥` | P3 below threshold |
| `no_P2_x1_at_96` | `B ≡ 96 → ResProof ... (P2Args 1) B → ⊥` | per-`x` P2 below threshold |

`no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]` is the probe negative. These replace the
former ad hoc evidence; item 2's negative clause is now stored and checked. The `Allow`/H1
guard issue is a separate open item.

---

## What remains before M1 can be re-reviewed

(Item 1 `project_run`, item 4's `Valid`-level jump/positive fixtures, item 2's stored
negatives, and round 1's root-credit/`used_eq` layer are done — see the criteria table.)

1. **`has_res` / `InToy`**: define `InToy : Program → CodeTable → Type` (or a concrete toy
   `Program`, and the relation of `CodeTable`/`ResProof` to Rattle
   `Program`/`Function`/denotation); build the `ResMatch`/`ResCtx`/`MatchState` layer and
   prove `step_match`/`run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`;
   add the `RunB` first-actual-move wrapper; prove termination/fuel and the
   `ending`/`MayEndAs`/total clause; prove the inert `K_toy` content; assemble `HasRes` as a
   theorem. Add the `first-actions §2` witness item.
2. **`valid_sound` → `Keep_B`** and the L2 bridge; add strict `TouchSeq`/page coverage and
   decide whether `valid_sound` consumes `Valid.frame`/`Valid.probe`.
3. **`Allow` / H1**: the `allow_spend` guard is a wrapper over the unconditional
   `Ghost.change`; either make the guard load-bearing or record the design limitation and
   stop claiming a guarded spend. `d_call.spend` is not consumed by any soundness lemma.
4. **Step repertoire and projection direction**: `Keep_B`/`StackStep` omit
   `performs`/`calls_platform`/`cleans_up`/`allocate_stack`/`find_thread_local`, and
   `project_step` projects decorated→MIR while L3 needs MIR→decorated. Fix before Theorem 1.
5. **Restricted Theorem 1 statement in AnTT** with `IsBuiltFrom_φ`, `Handshake_code`/
   `Handshake_ok`, `TableAgree(φ,w,p)`, `Side(φ,B,params)`, `NoResidualAbort(K,p)` and the
   L2/L3 model lemmas as named parameters (proof or explicit plan per `first-actions.md`
   §5.3).
6. Refresh [`STACK-BOUNDED.md`](STACK-BOUNDED.md) and this status after the above; only
   then call criteria 2–3 green and lift the stop rule for the analyzer/real checker work.

**M1 not green; still not green because item 3 (`has_res`/`InToy`/`ResMatch`/termination/
witness), item 2's `Allow`/H1 caveat, the step-repertoire/projection-direction gap, and
item 5 Theorem 1 remain. Per the kill-gate stop rule do not build the analyzer, real x86
checker, preamble or E1–E10 harness until item 3, the remaining item-2 pieces and Theorem 1
are discharged and criteria 1–4 are green.**
