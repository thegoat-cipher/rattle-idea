# M1 kill-gate status — toy stack-bounded totality (partial)

Status date: 2026-12-21. **M1 is not green.** The toy library in
[`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) typechecks under AnTT with no new `axiom`
or trusted primitive. Criteria **1 and 4 are now green**: `project_step`, `project_run`
(local `ErasedRun` shape) and the Valid-level branch-jump rejection plus positive probed-`sub`
`Valid` fixture are proved. Criterion 2 is partly green: P0–P3 positives, P0/P1/P3
threshold-necessity, and P2 `P2_need` plus conditional `P2_threshold_args` are proved, but an
unconditional P2 threshold over arbitrary `ResProof.args` is a design limitation of the
current `ResProof` and no stored negative fixtures exist. Kill-gate item 3 (`has_res`,
`InToy`/concrete toy `Program`, witness mechanization) and item 5 (restricted Theorem 1)
remain; parts of item 2/N2 fixtures remain. See the kill-gate table below for per-item state.

**Per the kill-gate stop rule (`m1-killgate.md` §6): do not build the analyzer, real x86
checker, runtime preamble or E1–E10 harness until item 3 (`has_res`), the remaining
item-2/negative-fixture pieces, item 5 and criteria 1–4 are all green.** This session stops at
the M1 toy library and its status artifacts.

---

## Verified check

Fresh no-cache check on the build machine (exit 0):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

Result:

```text
RattleStack: 6 modules, 180 declarations admitted, 0 rejected, 0 holes; 137 dependency modules elaborated
```

Per-module admitted declarations: `Allow` 2, `Check` 80, `Lib` 0, `ResJudge` 4,
`StackMachine` 33, `Toy` 61. (An earlier check at `--arena-nodes 16777216` admitted 102
declarations; `16777216` intermittently failed to open a session on this machine during the
fresh check, so `--arena-nodes 33554432` is the reliable command.)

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
| 2 | `Allow` + `⊢_res`: `ResProof`/rules typecheck; P0–P3 derivations at 96 / 112 / `64+(x+1)·32` / 104; below-threshold negatives fail; no free restore; no `m - w` without `w ≤ m` | **Partly green: Allow/ResJudge + P0–P3 positives proved; P0/P1/P3 threshold-necessity (96 / 112 / 104) proved; P2 `P2_need` (`32*x ≤ n`) and conditional `P2_threshold_args` (`p.args ≡ [ int u8 (pos x) ] → 64+(x+1)*32 ≤ B`) proved. Unconditional `P2_threshold` over arbitrary `ResProof.args` is NOT provable from the current `ResProof`/Row design (`ResProof.args` arbitrary; `codeP2 0 args` always starts with `call_tree 3 args`) — `[check]`/design limitation. No stored below-threshold/N2 negative fixtures yet (P0/P1/P3 necessity implies non-inhabitance; P2 only conditionally). No restore entailment; `≤` guards are separate explicit premises (`le`/`entry_le`/`fr.1 ≤ st.used`) — strict subtraction-guard wording caveat remains; generic rules not built** |
| 3 | `Keep_B` defined and `has_res : ResProof w p K_toy B → Keep_B p w K_toy B` proved for `InToy p`; `first-actions §2` witness has no `ResProof` and reaches `stack_fault`; explicit `aborted stack_overflow` excluded by `NoStackAbort` | **`Keep_B` defined; `has_res` not proved; no `InToy`/concrete toy `Program`; witness not mechanized; `NoStackAbort` defined** |
| 4 | Toy L2: `Instr`, `Cert`, `δ`, `Valid` (fixed `static_table`, flow-sensitive probe predecessor check), `valid_sound` typecheck; N1 fixtures false; P3 target closure; P3 negative-target cert rejected; branch into probe sequence rejected | **GREEN: `Valid`, `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection (`jump_valid_rejected`, `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid : Valid codePosFixt [] fixtCert`), `ToyState`/`ToyRun`/`NoCallFault`, and `valid_sound` proved. Note: `valid_sound` does not yet connect to `Keep_B`; N2/below-threshold fixtures remain under item 2** |
| 5 | Restricted Theorem 1 statement typechecks with `IsBuiltFrom_φ`, handshake and ledger as named parameters; a proof or an explicit list of model lemmas L2/L3 still needed | **Not written** |
| 6 | `STACK-BOUNDED.md` checked-versus-assumed manifest: residual `table_overflow`/`type_overflow`/heap aborts, no kills/signals/RLIMIT/vDSO, no `IsBuiltFrom` theorem | **Delivered as a design-stage partial manifest** ([`STACK-BOUNDED.md`](STACK-BOUNDED.md)), refreshed 2026-12-21 with the 180-declaration check and new checked items; not generated build output |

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
- **Remaining for item 1 (not part of criterion 1's list):** the link between the decorated
  start and `ResProof.entry_le`. `Starts_B` requires `st.frames ≡ []`, `st.used ≡ zero` and
  `start inv ... ≡ some (running [st.thread] world)`; it does **not** push the root frame
  `(0, w 0)`, whereas `ResProof` charges `entry_le : w 0 ≤ B` and gives main's body `B - w 0`.
  Reconciling root-frame charging with `StackThread.used` is part of `has_res`. `used_eq` is
  defined but not yet used in a theorem. `FairB` is a custom toy fairness record (no
  `to_writes` field), not `RattleMachine.Fairness.IsFair`; exact `Run`/`Starts_B`/`Terminates`
  packaging remains `[check]`.

### Item 2 — `Allow` and `⊢_res`

**`Allow`, `ResJudge` and the four positive derivations P0–P3 typecheck and are proved;
threshold necessity is proved for P0/P1/P3, and P2 has `P2_need` plus conditional
`P2_threshold_args`; an unconditional P2 threshold is a design limitation of `ResProof`; no
stored negatives yet; the rules are a toy subset.**

- `Allow.antt`: section over `{R : Resources}` and `(T : Table ℕ)`;
  `Allow T n = variable T 0 whole n`; `allow_spend : (T) {m w} → w ≤ m → Allow T m ⊢ upd
  (Allow T (m - w))` built only from `RattleSep.Ghost.change`. No restore entailment exists
  anywhere in the library. `Allow`/`Res` do not construct a concrete `Resources`/`Table`
  instance — the table is a section parameter (stop trigger (b) not fired); the full system
  can use `RattleSep.Proofs.Model.build_model` for any `Wanted`.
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
  (code g args)`. `ResProof w code K B` has `args`, `row0`, `entry_le : w 0 ≤ B`, and
  `entry_need : row0.need ≤ B - w 0`.
- `Toy.antt`: weight table `toy_w` with 0 main = 64, 1 f = 32, 2 loop = 48, 3 rec = 32,
  4 g1 = 40, 5 g2 = 24, others 0; `K_toy : Claim {0, 0}` (always `Unit {0}`, `ensures =
  status ≡ zero`, `may_panic = false`, `total = some usual_assumptions`, `detaches =
  false`, `limit = none`). Four code tables (`codeP0`–`codeP3`), trees built explicitly
  (`frame` = reserve `for_frame` then `t`; `call_tree`; P1 three-trip loop via three
  `loop_step`/`d_choose (fin 0)` steps; P2 recursion on `int u8 (pos x)`; P3 `choose
  (fin 1)` with `p3_at` branching to calls of 4 and 5).
- Proved thresholds (all total, no holes):

  | Case | Theorem type | Threshold |
  |---|---|---|
  | P0 | `(B : ℕ) → 96 ≤ B → ResProof T toy_w codeP0 K_toy B` | `96 = 64 + 32` |
  | P1 | `(B : ℕ) → 112 ≤ B → ResProof T toy_w codeP1 K_toy B` | `112 = 64 + 48` |
  | P2 | `(x : ℕ) → x < 256 → (B : ℕ) → 64 + (x + 1) * 32 ≤ B → ResProof T toy_w codeP2 K_toy B` | `64 + (x+1)·32` |
  | P3 | `(B : ℕ) → 104 ≤ B → ResProof T toy_w codeP3 K_toy B` | `104 = 64 + 40` |

  Supporting declarations: `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `rowP1`,
  `loop1_res`–`loop3_res`, `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`,
  `rec_row`, `rowP2`, `p3_call4`, `p3_call5`, `p3_branch_res`, `rowP3`. P2's `entry_need`
  uses `subst (λ k. 32 + k ≤ B - 64) (sym (rec_need_eq x)) omega`; all other side conditions
  close with `omega` (ℕ arithmetic including multiplication).
- **Threshold necessity (P0, P1, P3 proved; P2 per-call and conditional):**
  - `P0_need : (args : List Value) (n : ℕ) → Res T toy_w codeP0 0 n (codeP0 0 args)
    → 32 ≤ n`; `P0_threshold : (B : ℕ) → ResProof T toy_w codeP0 K_toy B → 96 ≤ B`.
  - `P1_need : ... → 48 ≤ n`; `P1_threshold : (B : ℕ) → ResProof T toy_w codeP1 K_toy B
    → 112 ≤ B`.
  - `P3_need : ... → 40 ≤ n`; `P3_threshold : (B : ℕ) → ResProof T toy_w codeP3 K_toy B
    → 104 ≤ B`.
  - `P2_need : (x : ℕ) (n : ℕ) → Res T toy_w codeP2 3 n (codeP2 3 [ Value.int u8 (pos x) ])
    → 32 * x ≤ n` (induction on `x`, using `call_obs_callee`, `call_obs_args`,
    `Res_at_call_full`); `P2_threshold_args : (B : ℕ) (x : ℕ) (p : ResProof T toy_w codeP2
    K_toy B) → (p.args ≡ [ Value.int u8 (pos x) ]) → 64 + (x + 1) * 32 ≤ B`.

  `P0_need`/`P1_need`/`P3_need` use tree-root observation helpers `res_root`, `res_root_eq`,
  `node_tag`, `reserve_child`, `call_obs_id`, and inversion lemmas `Res_at_reserve`,
  `Res_at_call`, `arity_tag`, `choose_zero_child`, `Res_at_choose_zero`. P2 additionally uses
  `call_obs_callee`, `call_obs_args`, `Res_at_call_full : res_root r ≡ op (inr (call callee
  args result)) next → (w callee.id ≤ n) × Res T w code callee.id (n - w callee.id) (code
  callee.id args)`. `P*_threshold` extract the root row's body at `B - 64` via
  `p.row0.body (B - 64) p.entry_need`; `omega` closes the arithmetic.
- **Honest limitation — unconditional P2 threshold:** an unconditional `P2_threshold :
  (B : ℕ) → ResProof T toy_w codeP2 K_toy B → 64 + (x + 1) * 32 ≤ B` over arbitrary
  `ResProof.args` is **not provable from the current `ResProof`/Row design** because
  `ResProof.args` is arbitrary (`codeP2 0 args` always starts with `call_tree 3 args`; the
  actual `args` is whatever the proof stored, not constrained to `[ int u8 (pos x) ]`).
  This is recorded as a `[check]`/design limitation; `P2_threshold_args` is the conditional
  form available today. A design that constrains `ResProof.args` (or indexes `ResProof` by
  the invocation arguments) would be needed for an unconditional statement.
- **Negatives:** threshold-necessity theorems imply below-threshold non-inhabitance for P0,
  P1, P3 (`ResProof ... B → 96 ≤ B` contradicts `B < 96`), and conditionally for P2 (given
  `p.args ≡ [ int u8 (pos x) ]`), but **no separately named `¬ ResProof ... B` fixtures or
  concrete `B = 95`/`111`/`103` corollary theorems are stored**. The only stored N1/N2-style
  negative evidence for the logic remains the ad hoc `Neg.antt` arithmetic probe (see below);
  N1 fixtures are in `Check.antt` and item 4.
- **Deviations from the design rules:** no generic `res_ret`/`res_reserve`/`res_choose`/
  `res_call`/`res_step` rules over arbitrary `Program`; no `Rule.Logic` instance; no
  `Leading.Leads`/`ResLeads`; no `Measure` or `α : ℕ → Measure`; `Res` is parameterized by
  an explicit `CodeTable`, not tied to Rattle `Program`/`Function`/denotation; `ResProof`
  carries only the root row (callee derivations are embedded inline through `d_call`);
  P1 is a finite unrolling and P2 is structural recursion on `x` (`rec_body`), not a
  least-fold/measure derivation. Every subtraction (`n - w callee.id`, `m - w`, `B - w 0`,
  `st.used - fr.1`) is paired with an explicit `≤` premise (`le : w callee.id ≤ n`, `w ≤ m`
  in `allow_spend`, `entry_le : w 0 ≤ B`, `le : fr.1 ≤ st.used`), so no rule produces
  `m - w` without a guard. `[check]`: the guard is a separate premise rather than a
  syntactic side condition embedded in the `-` term, so whether this meets the strict
  "no unguarded truncated subtraction in any statement" wording is for review.

### Item 3 — `Keep_B` and `has_res`

**`Keep_B` is defined; `has_res` is not proved.**

- `StackMachine.Keep_B p w K B`:
  ```text
  (inv : Invocation) (args : List Value) → RequiresToy inv args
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
  `RequiresToy` accepts only `callee.id ≡ 0`, `generic_args ≡ []`,
  and `args` either `[]` or `[int u8 (pos x)]` with `x < 256`.
- **Not proved:** `has_res : ResProof w code K_toy B → Keep_B p w K_toy B` for a defined
  `InToy` predicate; there is no `InToy` predicate, no concrete toy `Program`, and no
  relation of `CodeTable`/`ResProof` to Rattle `Program`/`Function`/denotation in the library.
  Also not proved: `valid_sound` → `Keep_B` link (item 4 note), `used_eq` credit theorem,
  `NoStackFault`/`NoStackAbort`/`MayEndAs`/`Ends`/`K.total = some it` derived from
  `ResProof`. The `first-actions.md §2` witness (MIR `ret 0` with frame `F > B`) is not
  mechanized: no theorem shows it lacks a `ResProof` at `B < F` or reaches `stack_fault` when
  run at such `B`. `Keep_B`'s exclusion of an explicit `aborted stack_overflow` is by
  definition (`NoStackAbort`), pending `has_res`.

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
    remains. An unconditional P2 threshold over arbitrary `ResProof.args` is not proved
    (item 2 limitation, recorded above).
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
| Row shape | `ResRow.need : List Value → ℕ`; rows for all reachable `g` in `ResProof` | `ResRow` indexed by `args`, field `need : ℕ`; `ResProof` has only root `row0` and arbitrary `args`; callee derivations inline in `d_call` | deliberate (toy code tables match argument constructors); `[check]`; arbitrary `ResProof.args` is why an unconditional `P2_threshold` is not provable (only `P2_need` + conditional `P2_threshold_args`) |
| Call rule | composite `res_call` over `Rule.Logic`/`CanCall` | `d_call` with `le`, explicit `spend` (from `allow_spend`), inline `callee_ok`, `then_ok`; no `Rule.Logic` instance | deliberate; generic rules M2 |
| Loop/recursion | `Leading.Leads` (finite chain or `ResLeads`) + `α : ℕ → Measure` | P1 three syntactic `d_choose (fin 0)` unrollings; P2 structural recursion `rec_body` on `x` with `omega`; no `Leads`/`Measure` | deliberate; not exercised; M2 |
| `Resources`/`Table` | toy `Resources` carrying `T_allow` | `Allow`/`Res` section over `{R : Resources}` and `(T : Table ℕ)`; no concrete instance constructed | `[check]` via `RattleSep.Proofs.Model.build_model`; no trusted edits |
| Runs/fairness | `Fairness.Run` specialized to one thread | `RunB` + custom `FairB` (single-thread, no `to_writes`); `Runs_B = Starts_B × FairB`; `project_run`/`project_run_of_runs` produce a local `ErasedRun {state, step}` via `erased_some`/`erased_same`/`stepB_erased` | toy-level; exact `Run`/`Terminates` packaging and fairness/goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` `[check]` |
| Start/root frame | initial `calls` step pushes `(main, w main)` | `Starts_B` requires `frames ≡ []`, `used ≡ 0`; `ResProof.entry_le` charges `w 0 ≤ B` separately | gap for `has_res`; `[check]` |
| L2 machine | `ToyState` with return stack, `used : ℕ`, `call_fault`; real L2 uses bytes | `ToyState`/`ToyRun`/`ToyStep` (14 constructors, `toy_live`/`toy_fault`) and `valid_sound` proved; `Cert.δ : Option ℕ`; no return-slot bytes; faults are terminal `toy_stop` and `valid_sound` only constrains live states | `valid_sound` proved; M2 refinement |
| Probe rule | every predecessor edge into probe sequence excluded | `Avoids code q pc` scans the whole code list and excludes `jmp`/`jcc` targets in `[q, pc]`; `ProbeWitness` requires nonempty, `fits`, `TouchSeq`, `GapsOK`, `Avoids`; `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level) and Valid-level `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; positive probed-`sub` fixture `fixtValid : Valid codePosFixt [] fixtCert` with `fixt_probe_witness`; `valid_sound` does not consume the probe witness in its live-state clauses | `Valid`-level branch rejection and positive fixture proved; witness not a `valid_sound` live-state premise (certificate-acceptance obligation) |
| `Keep_B` argument | `Runs_B` quantifies fair runs | `(r : RunB) → Runs_B ... → ...`; `(it : Assumptions) → K.total ≡ some it → ...` | matches shape; `has_res` pending |
| Symbolic `w` | `⊢_res^w` symbolic in `w` | `w` is a function parameter in `StackMachine`/`Res`/`ResRow`/`ResProof`/`Keep_B`, instantiated to `toy_w` with literal thresholds | partial; generic `Side(w,B,params)` not built (`p0-budget-interface.md`) |

Other points remain `[check]`: exact `Run`/`Terminates` packaging and fairness/goal
transfer from `ErasedRun` into `Keep_B`/`RattleMachine.Fairness.Run`; `ResJudge.CodeTable`
correspondence to Rattle `Program`/`Function`/denotation (`InToy`, no concrete toy `Program`);
`valid_sound` formulation via `Goes` and its link to `Keep_B`; unconditional `P2_threshold`
blocked by arbitrary `ResProof.args` (`P2_need`/`P2_threshold_args` only); d_call `spend` is
an explicit premise/field rather than an entailment hidden inside a rule; subtraction guards
are separate `≤` premises (strict wording caveat); L2 refinement (bytes, interval `[lo, hi]`
rsp, return slots); `NoResidualAbort` formalization.

---

## Stop-trigger assessment (`m1-killgate.md` §6, triggers a–f)

| Trigger | Assessment |
|---|---|
| (a) `Allow`/`⊢_res` needs edits to trusted `semantics`/`Machine`/`Thread`/`Fold` or a new `axiom` | **Not fired.** All files are new under `logic/stack`; `Machine.antt`/`Thread.antt`/`Fold.antt` untouched; no new `axiom`/trusted primitive. |
| (b) `Table ℕ` for `Allow` cannot live in a local `Resources` instance and needs trusted `triples`/`Machine` record edits | **Not fired.** `Allow`/`Res` are section-parameterized over `{R : Resources}` `(T : Table ℕ)` and typecheck as-is; no concrete `Resources` instance is constructed (the full system has `RattleSep.Proofs.Model.build_model`). |
| (c) `Leading.Leads` cannot be instantiated and a copied `ResLeads` cannot be finished in budget | **Not fired; not exercised.** The toy avoids `Leads` (P1 finite unrolling, P2 structural recursion); generic loop/least-fold integration is deferred to M2. |
| (d) `α : ℕ → Measure` or P2 arithmetic on `ℕ` with multiplication does not close | **Not fired.** `α` is not used; P2 arithmetic (`rec_need_eq`, `32 ≤ n`, `rec_need k ≤ n - 32`, entry side condition) closes with `omega`; structural recursion on `x` is used instead. `[check]` for the real `Measure` encoding. |
| (e) N1 or N2 is accepted | **Not fired.** `N1_rejected` is proved; `jump_valid_rejected_all` rejects branch-into-probe at `Valid` level; `P0_threshold`/`P1_threshold`/`P3_threshold` prove threshold necessity for P0/P1/P3; P2 has `P2_need` + conditional `P2_threshold_args` (unconditional P2 threshold is a `ResProof.args` design limitation, not an accepted negative); the ad hoc N2 arithmetic probe (`bad : 32 ≤ zero; bad = omega`) was rejected (`TacticRefused`, exit 1). No stored named N2/below-threshold fixture yet. |
| (f) P0 alone consumes more than a month on universe/level plumbing | **Not fired.** P0–P3 positives, the helper lemmas, P0/P1/P3 threshold-necessity, and P2 `P2_need`/conditional `P2_threshold_args` are proved. |

No immediate red trigger fired. The gate itself is nevertheless **not complete**: item 1 and
item 4 are green; item 2 still lacks stored negatives and has an unconditional-P2 design
limitation; item 3 (`has_res`, `InToy`/program link, witness mechanization) is not proved;
item 5 is not written; item 6 is a design-stage partial manifest.

---

## Ad hoc N2 rejection evidence

A temporary `Neg.antt` file (not in the repository) contained the arithmetic core of N2a:

```text
bad : 32 ≤ zero
bad = omega
```

The AnTT check of that file was **rejected with `TacticRefused`, exit 1**. The file was
deleted and is **not** in `m1/rattle/logic/stack/`.

Interpretation: the arithmetic side condition `32 ≤ 0` (N2a at P0 with `B = 64`: main's
body allowance `m = 0`, callee `f` cost `w(1) = 32`) does not close, matching the expected
rejection. Limitations: this probes only the arithmetic guard. It does not construct a bogus
`Res`/`ResProof` derivation, does not state `¬ (32 ≤ 0)` as a stored theorem, and does not
cover N2b (`need_rec 1 ≤ 0` at `B = 96`). The `P0_threshold`/`P1_threshold`/`P3_threshold`
theorems now imply below-threshold non-inhabitance for P0/P1/P3, and `P2_threshold_args`
does conditionally for P2 under `p.args ≡ [ int u8 (pos x) ]`, but no named below-threshold
negative corollaries are stored, an unconditional P2 threshold is blocked by the arbitrary
`ResProof.args` design, and no formal N2 fixture exists. A stored negative fixture set remains
required before item 2/4's negative clause can be called fully green.

---

## What remains before M1 can be re-reviewed

(Item 1 `project_run` and item 4's `Valid`-level jump/positive fixtures are done — see
criteria table above.)

1. **`has_res` / `InToy`**: define `InToy`/toy program link (or a concrete toy `Program`, and
   the relation of `CodeTable`/`ResProof` to Rattle `Program`/`Function`/denotation) and
   prove `has_res : ResProof w code K_toy B → Keep_B p w K_toy B`; reconcile `Starts_B` (empty
   frames, `used = 0`) with root `entry_le`; prove `NoStackFault`, `NoStackAbort`, the
   ending/`MayEndAs` clause and the total/`K.total = some it` ending existence clause;
   connect `valid_sound` to `Keep_B`; add the `first-actions §2` witness item if mechanizable.
2. **P2 threshold limitation / stored negatives/fixtures**: address the `ResProof.args`
   design limitation (record the unconditional P2 threshold gap as `[check]`/design, or
   redesign `ResProof` so `args` is constrained/indexed); store N2a, N2b, and named
   below-threshold reject corollaries for P0–P3 in whatever form AnTT can check, replacing
   the ad hoc `Neg.antt` evidence.
3. **Restricted Theorem 1 statement in AnTT** with `IsBuiltFrom_φ`, `Handshake_code`/
   `Handshake_ok`, `TableAgree(φ,w,p)`, `Side(φ,B,params)`, `NoResidualAbort(K,p)` and the
   L2/L3 model lemmas as named parameters (proof or explicit plan per `first-actions.md`
   §5.3).
4. Refresh [`STACK-BOUNDED.md`](STACK-BOUNDED.md) and this status after the above; only
   then call criteria 2–3 green and lift the stop rule for the analyzer/real checker work.

**M1 not green; still not green because item 3 `has_res`/`InToy`/witness mechanization,
item 2's stored negative fixtures and unconditional P2 `ResProof.args` design gap, and
item 5 Theorem 1 remain. Per kill-gate stop rule do not build the analyzer, real x86 checker,
preamble or E1–E10 harness until item 3, the remaining item-2 pieces and Theorem 1 are
discharged and criteria 1–4 are green.**
