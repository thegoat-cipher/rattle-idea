# Closing the Escape Hatch

### Stack-bounded total correctness from contracts to machine code

Research working set for **Phase 3 / RQ1** in [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed verified systems language.

This repository is a design, proof-planning and M1-spike repository, not a full implementation.
Everything here is checked against the Rattle tree at commit `3237c14` (commit dated
2026-12-17; notes checked 2026-12-20); proposed definitions and lemmas are marked
**[proposed]** and unresolved points **[check]**. A partial M1 toy AnTT library now exists
and has been checked under AnTT ([`m1/rattle/logic/stack/`](m1/rattle/logic/stack/)) at
**729 declarations in 13 modules** (round 0: 180; round 1: 220; partial round-2 baseline:
239; round 2: 279; round 3: 457; then L3 507, L2Sim 561, Replay 640, HasRes 729); **M1 is
not green** — `HasRes` for arbitrary `K` (only `K_toy` is closed), a concrete `Program`/
`InToy`, `L2Sim` inhabitation, `FairMIR`↔`IsFair`, discharging the replay hypotheses and
linking `Keep_BE` to `has_res`, and the absence of a concrete semantic `Resources`/`Table`
model instance remain. Round 3 (commit `5d4a10b`) merged `Term.antt` (70), `Witness.antt`
(57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile with `Top`/`allow_split`/
`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy 120 → 124). Four
further modules landed on 2026-12-24: `L3.antt` (50, `7dc9e27`, executable-side records,
handshake arithmetic, spawn-free scanners, residual ledger, `MeetsClaim_φ`), `L2Sim.antt`
(54, `98f051d`, absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`/`L2Sim`/
`ValidNoCallFault`, `valid_sound_to_no_stack_fault` conditional on `L2Sim`, path-level
`probe_sequence_run`), `Replay.antt` (79, `0409a1e`, extended `StackStepE` repertoire and
MIR→decorated `replay_step`/`replay_run` conditional on `NotStackExhaustStep`/`NoSpawnStep`/
`CallFits`/`FairMIR`) and `HasRes.antt` (89, `97877a3`, which proves `has_res : InToy p code
→ ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B` via O2 `ToyRes`/`toy_res_of_toycode`,
O5 `theight`/`run_terminates_toy2` with no `RootFuel` hypothesis, O6 `ending_toy`, O7
`has_res_toy`/`has_res_HasRes`). Kill-gate items **1 and 4 are green** in the admitted
library (`project_step`/`project_run` as a local `ErasedRun`, the match/no-fault layer, the
merged fuel/witness/L2 additions, `L2Sim`'s absolute-page coverage and conditional transfer,
`Replay`'s extended repertoire and replay, `Valid`-level branch-jump rejection and positive
probed-`sub` `Valid` fixture); item 2 is largely green with the `Allow` pile merged and
`d_call.spend` consumed (residual H1 caveat: no concrete `Resources`/`Table` instance;
generic `Rule.Logic`/`Leads`/`Measure` rules not built); item 3 is proved for `K_toy`
(`has_res`) with the remaining gaps above; item 5's restricted Theorem 1 statement is
checked in the library (`Theorem1.antt`) but conditional on `HasRes` (arbitrary `K`) and
named L2/L3 model lemmas, with `L3.antt` defining the executable-side records without
concrete inhabitants; item 6 is a partial manifest plus a manifest-generator prototype (see
[`m1-status.md`](m1-status.md)). No analyzer, real x86 checker or runtime preamble is built;
the runtime handshake edits exist only as unbuilt source-level work in a private copy (with
review fixes needed before merge), the witness candidates were not compiled/run, and the P0
budget prototype passes 27/27 tests.

---

## The problem

Rattle's current guarantee says a verified executable has no undefined behaviour, meets
`main`'s contract, and terminates if `main` is total — but it also admits a stack overflow at
any call, and a non-panic abort satisfies `ensures` vacuously:

```text
MayEndAs _ (aborted _) _ = Unit          -- stack, heap, table, type aborts are all accepted
```

So a `#[total]` program whose compiled frame exceeds the stack can end at its first call and
still count as correct. `total` currently means *every fair run halts*; an abort halts, and
nothing guarantees that a run ever returns. This is the **escape hatch**: the guarantee is
about safety on returns and abort-tolerant halting, not progress.

The formal witness, the exact MIR/executable distinction and the source evidence are in
[`first-actions.md`](first-actions.md) §2 and [`witness-notes.md`](witness-notes.md).

## The proposal in one page

RQ1 closes the stack-overflow channel for the sequential subset with three linked pieces:

1. **Logic proves a path sum.** A resource-extended judgment `⊢_res^w p : K@B` (symbolic in a
   weight table `w`) proves `Keep^B_K`: no `StackFault`, no explicit `aborted stack_overflow`,
   effects within `K`, and the contract's `ensures` on returning/exiting runs. A single-owner
   per-thread ghost cell `Allow(n)` tracks the remaining stack allowance; a call rule spends
   `m → m − w(g)` and restores the caller's `m` **only as its conclusion** (there is no free
   restore entailment). Recursion is closed by the existing termination `Measure`; constant
   per-function numerals cannot type unbounded recursion.
2. **A certificate on the final executable.** An untrusted analyzer proposes per-PC
   stack-offset intervals, function costs `φ(f)`, indirect-target sets and probe obligations
   for the **final ELF**. A small proved checker `V(φ, E, π, ρ)` validates them; the weight
   table is tied to the logic by `TableAgree(φ, w, p)`. The symbolic proof's side conditions
   `Side(w, B, params)` are instantiated at `φ` and checked under `∀ x ⊨ requires`.
3. **A runtime handshake.** Rattle's runtime already reads `getrlimit(RLIMIT_STACK)`, caps it
   by memory/swap, probes/claims stack via `rt_sigprocmask(3, rbx, 0, 8)` in `claim_stack`,
   sets `r15 = claimed_bottom + reserve` (`reserve = 4112`), and checks `rsp` against `r15`.
   RQ1 extends this with an explicit check of the **effective claimed room after
   `claim_stack`** against `B + E_rt + E_sig`, exiting with `exit_group(H_fail)` before
   `main` on failure. A refusal is a pre-main launch-failure outcome outside the claim
   (conditioned on `Handshake_ok`), not a vacuous success and not a reserved numeric status
   (`main` can return any `u8`).

**Theorem 1 (shape).** For a sequential MIR program (no reachable `spawn`), if
`⊢_res^w p : K@B` holds with side conditions checked at the certificate's `φ`,
`IsBuiltFrom_φ(p, E, w, B)` holds with `TableAgree(φ, w, p)` and `Handshake_code(E, B)`, and
the environment/resource ledger holds (effective claimed room, memory, probe obligations,
signal regime, no debugger/foreign code, fair non-killed run, handshake ok), then every fair
non-killed run of `E` matches a run in `Runs_B(p, x)`, never takes a `StackFault` or
`aborted stack_overflow`, and satisfies `ensures` on returns/exits. If `K.total = some A`
**and** `NoResidualAbort(K,p)` holds (no heap/table/type abort, no permitted panic) and a
fair non-killed run exists, every such run ends `exited` with `ensures`: **a completed run
exists**.

The precise ledger, L1/L2/L3 lemma decomposition, proof gaps and formal statements are in
[`proof-obligations.md`](proof-obligations.md) and [`first-actions.md`](first-actions.md) §4.3.

## Scope and residual channels

| Channel | Status for RQ1 |
|---|---|
| `stack_overflow` | Closed for the sequential subset and non-killed runs: `StackFault` and explicit `aborted stack_overflow` are forbidden by `Keep^B`. |
| `heap_overflow` | **OPEN** residual (P3.2): allocator abort still satisfies `ensures`. |
| `table_overflow` | **OPEN** residual: generic entries, `with_witness`, generic `dyn` methods emit `reserve for_tables`. |
| `type_overflow` | **OPEN** residual: layout/type too large or too deep. |
| `user_abort` | Permitted only when `K.may_panic = true`; excluded from progress by `NoResidualAbort`. |
| Externally fatal signals | Handled per `MeetsClaim` only: `always` + `limit` + `has_not_crashed` + an `Explanation`, no `ensures`/stack claim. |
| Threads / `spawn` | Out of scope for RQ1 (P3.4). |
| Foreign code / FFI | Out of scope for RQ1 (P3.3). |

**Non-vacuity scope.** Progress is claimed only with satisfiable `requires`, `K.total = some A`,
`NoResidualAbort(K,p)`, a feasible environment (effective claimed room, memory, signals,
handshake ok), and a fair non-killed run. Specification consistency (`requires { ⊥ }`) is out
of scope. Do not read the result as "all vacuity removed" or as a claim about generic,
allocating, panicking, multithreaded, or FFI code.

## Repository map

| Document | What is inside |
|---|---|
| [first-actions.md](first-actions.md) | Grounded read of the Rattle tree, formal counterexample, instrumented MIR semantics (`Runs_B`, `Keep^B_K`), `IsBuiltFrom_φ`, restated Theorem 1, `total` ≠ progress note (§9). **Start here.** |
| [design-decisions.md](design-decisions.md) | D1–D6: residual-abort treatment, handshake refusal semantics (H1), root-budget config, allowance-indexed contracts, symbolic weight table `w` and checked side conditions, P0 interface. |
| [proof-obligations.md](proof-obligations.md) | L1/L2/L3 proof obligations (`L1.sim`, `L1.credit`, `L1.sound`, `L1.instantiate`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `L3.cert`, `L3.handshake`, …), the E1–E25 precondition ledger, trusted/proved/assumed inventory, falsification risks. |
| [m1-killgate.md](m1-killgate.md) | The M1 kill-gate: toy subset, `StackMachine`, `Allow`/`ResRow`/`ResProof` rules, P0–P3 positives and N1–N2 negatives, toy certificate checker, hard exit criteria and stop triggers. |
| [m1-status.md](m1-status.md) | Current M1 kill-gate status: items 1–6 against §6, what typechecks/proved, what remains, toy deviations and `[check]`s, stop-trigger assessment (a–f), stored N2 evidence, verified check command/result. **M1 is not green.** |
| [STACK-BOUNDED.md](STACK-BOUNDED.md) | M1 partial design-stage `STACK-BOUNDED` manifest (adapts evaluation-plan §11): exact toy checked/defined declarations, residual channels, assumptions/obligations, proposed handshake fields. Not a generated build output. |
| [p0-budget-interface.md](p0-budget-interface.md) | Proposed P0 canonical budget grammar, weight symbols `w(f)`, table/side-condition hashing, `need_f(params)` vs allowance-indexed clause, reconciled with D6 and the AnTT toy (`[check]` against actual P0). |
| [m1/](m1/README.md) | Verified partial M1 AnTT toy library at `m1/rattle/logic/stack/` (LF, byte-identical to the checked copy): drop-in instructions, exact check commands/result, environment note. |
| [evaluation-plan.md](evaluation-plan.md) | E1–E10 procedures/metrics/pass conditions and the `STACK-BOUNDED` manifest schema (P3.5). |
| [paper-outline.md](paper-outline.md) | §1–§9 paper outline, abstract draft, claim wording/hedges, must/must-not claims checklist, closest-prior framing. |
| [related-work-notes.md](related-work-notes.md) | Primary-source capability table (CompCert, Quantitative CompCert, Stack-Aware CompCert, CompCertELF, CakeML space cost, CerCo, Atmosphere, verifier/resource systems, stack analyzers), novelty framing, BibTeX. |
| [runtime-notes.md](runtime-notes.md) | Grounded Rattle runtime startup trace (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake placement, exit statuses, `RuntimeConfig` field/test wiring. |
| [witness-notes.md](witness-notes.md) | Exact surface syntax, 16 MiB local-array and recursion candidate witnesses, `tests/programs` scan and anchors. |
| [research/](research/README.md) | 2026-12-22 expansion (related-work audit, hostile review, evaluation design, Rattle source verification), the 2026-12-23 batch (draft reports, certificate-checker, `NoResidualAbort`, `E_sig`/probing, runtime handshake, P0 prototype, witness reproduction, bibliography) and the 2026-12-24 batch (`merge-round3`, `status-reconciliation`, `l3`, `l2sim`, `replay`, `hasres`, `docs-729`). Index in `research/README.md`. |
| [research/drafts/](research/drafts/) | Historical isolated-check snapshots of the layers merged in round 3 (`Term.antt` 70, `Witness.antt` 57 + `Theorem1.antt` 13, `Allow.antt` pile); the checked library is under `m1/rattle/logic/stack/src/` at 729 declarations in 13 modules. L2 additions were never a separate draft file. |
| [audit/](audit/) | 2026-12-22 audits (consistency, deep M1 library audit, implementation round 1) and 2026-12-23 reports (`doc-corrections`, `paper-eval-revision`, `implementation-round-2`); round-3 merge check in `research/merge-round3-2026-12-24.md` (457 declarations) and the 2026-12-24 module reports in `research/` (729 declarations). |
| [prototype/budget/](prototype/budget/README.md) | P0 canonical budget Python stdlib prototype: parser, normalizer, hashing, evaluator, CLI, 27/27 passing tests; not a P0 implementation. |
| [prototype/manifest/](prototype/manifest/) | Manifest-generator prototype (`gen_manifest.py`, README, sample check log and sample manifest; Python stdlib); sample output only, not the P3.5 generated manifest. |
| [witnesses/](witnesses/README.md) | Candidate witness sources `w_frame_16m.rt`, `w_frame_5m.rt`, `w_rec.rt`, `w_heap.rt`; surface-syntax verified only, never compiled/proved/run (no `rattle` binary). |

**Reading order:** `first-actions.md` → `design-decisions.md` → `proof-obligations.md` →
`m1-killgate.md` → `m1-status.md` / `m1/README.md` → `STACK-BOUNDED.md` /
`p0-budget-interface.md` → `evaluation-plan.md` / `paper-outline.md` →
`related-work-notes.md` → `runtime-notes.md` / `witness-notes.md`.

## Facts that drive the design

- `MayEndAs _ (aborted _) _ = Unit` (`Guarantee.antt:69–71`) accepts every non-panic abort;
  `total` quantifies `Terminates` over fair runs (`:127–128`) and has no existence claim.
- `Machine.runs_out` has four stack-exhaust sites (`for_frame`, `for_scope`,
  `allocate_stack`, `find_thread_local`) plus `for_tables → table_overflow`; `Limit.DoesOnly`
  covers requests/panic/heap only and `Fold.Allows`/`MayAbort` leave stack/table/type
  unrestricted.
- `RuntimeConfig.stack_size` is the thread default (and a fallback/floor in the main claim
  path), not the root budget; the new `main_stack_budget`/`main_runtime_reserve` fields are
  proposed. Runtime `reserve = 4112` already covers the vDSO page and helpers below `r15`, so
  `E_rt` counts it once.
- Optimization levels available at the commit are `Dev`, `-O3`, `--baseline`, and
  `-O3 --whole-program` (not O0–O2 or LTO); symbolic weights make certificates/rechecks
  per-image rather than per-proof rewriting.
- Closest prior work already covers individual pieces (Quantitative CompCert PLDI'14,
  Stack-Aware CompCert POPL'19, CompCertELF OOPSLA'20, CakeML OOPSLA'20, CerCo, Atmosphere
  KISV'23/SOSP'25). The novelty claim is the **conjunction**: a stack-abort-forbidding
  judgment in a total-contract logic, a weight table bound to a decidable certificate over
  the final ELF bytes, and a checked runtime stack-claim handshake — "to our knowledge".
  See [`related-work-notes.md`](related-work-notes.md).

## Status

**2026-12-23 batch, round 3, 2026-12-24 modules and 729 status reconciliation (read first):**
six independent audits/research passes from 2026-12-22 plus the 2026-12-23 and 2026-12-24
batches are indexed in [`research/README.md`](research/README.md). Implementation round 1 is
reported in
[`audit/implementation-round-1-2026-12-22.md`](audit/implementation-round-1-2026-12-22.md),
round 2 in
[`audit/implementation-round-2-2026-12-23.md`](audit/implementation-round-2-2026-12-23.md),
round 3 (the draft merge, 2026-12-24, commit `5d4a10b`) in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md), and the
2026-12-24 modules in [`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md),
[`research/replay-2026-12-24.md`](research/replay-2026-12-24.md) and
[`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md). The audits found that
`has_res` was **false as stated** (one `ResProof.args` could not cover a universal `Keep_B`;
P2 at `B = 96` admitted a failing `x = 1` run). Round 1 fixed that design: `ResProof` is now
a family over an admitted-arguments predicate, `no_P2_at_96` is checked, and the tree was
green at 220 declarations. Round 2 added 40 declarations in `Toy.antt` (`InToy`,
`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven `StackStep`
constructors, `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`,
`no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`), bringing the
library to 279. Round 3 merged all four checked draft layers: `Term.antt` (70),
`Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile with
`Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy
120 → 124), plus the split `d_call.spend` consumed by `ResCtx`/`step_match_enter`; the
library was then 457 declarations in 9 modules. On 2026-12-24 four further modules landed:
`L3.antt` (50, `7dc9e27`), `L2Sim.antt` (54, `98f051d`), `Replay.antt` (79, `0409a1e`) and
`HasRes.antt` (89, `97877a3`), bringing the library to **729 declarations in 13 modules**.
`HasRes.antt` proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w
K_toy B` for `K_toy` (O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2`
with no `RootFuel` hypothesis, O6 `ending_toy`, O7 `has_res_toy`/`has_res_HasRes`). Still
open and outranking the notes below: `HasRes` for arbitrary `K` (only `K_toy` closed;
`Theorem1.antt` still takes `HasRes` as a hypothesis), a concrete `Program`/`InToy`,
`L2Sim` inhabitation, `FairMIR`↔`IsFair`, discharging the replay hypotheses and linking
`Keep_BE` to `has_res`, the `Allow` pile's lack of a concrete semantic `Resources`/`Table`
model instance, and the restricted Theorem 1 (`Theorem1.antt`) being conditional on `HasRes`
and named L2/L3 model lemmas (`L3.antt` defines the executable-side records without concrete
inhabitants). The root notes were reconciled to the 729 state on 2026-12-24; the reports hold
the full corrections and repair order.

- **Complete (design):** grounded source reading, formal counterexample, instrumented
  semantics definitions, theorem statement + precondition ledger, L1/L2/L3 proof-obligation
  split, M1 kill-gate design, evaluation plan, related-work capability audit, runtime/witness
  evidence notes.
- **M1 partial (verified under AnTT, M1 NOT green):** the toy library at
  [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) (`antt-project.json`; `Lib`,
  `StackMachine`, `Allow`, `ResJudge`, `Toy`, `Check`, `Term`, `Theorem1`, `Witness`, `L3`,
  `L2Sim`, `Replay`, `HasRes`) typechecks under Rattle @ `3237c14` with no new
  `axiom`/trusted primitive: `RattleStack`: 13 modules, **729 declarations admitted**, 0
  rejected, 0 holes; 180 dependency modules elaborated (per module: `Allow` 6, `Check` 111,
  `HasRes` 89, `L2Sim` 54, `L3` 50, `Lib` 0, `Replay` 79, `ResJudge` 4, `StackMachine` 72,
  `Term` 70, `Theorem1` 13, `Toy` 124, `Witness` 57; round 3 was 457 = 6/111/0/4/72/124/
  70/13/57; round 2 was 279 = 2/81/0/4/72/120; round 1 was 220 with 2/81/0/4/56/77; round 0
  was 180 with 2/80/0/4/33/61; partial round-2 baseline was 239 with 2/81/0/4/72/80). The
  fresh check uses `--arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1` (the old
  larger memory-limit value caused host commit spikes and is stale). Proved: `project_step`,
  `project_run`/`project_run_of_runs` (local `ErasedRun` `state`/`step` shape; no fairness or
  goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet), the P0–P3 derivations
  (P0/P1/P3 universal over `ToyArgs` at 96 / 112 / 104; P2 per `x` at `64+(x+1)·32` plus
  `P2_universal` at 8256), threshold necessity for P0/P1/P3, `P2_need`, per-`x`
  `P2_threshold_args` and universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`,
  stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`,
  `no_P3_at_103`, `no_P2_x1_at_96`, `rec_need_eq`, root-credit lemmas (`root_step_calls`,
  `entry_le_is_root_guard`, …), the `used_eq` credit invariant (`used_eq_step`, …), strict
  `GapsOK` plus `no_gaps_desc`, toy L2 `valid_sound : Valid code table cert → (r : ToyRun
  code table cert B) →` over `ToyState`/`ToyRun` (live states only: `δ`/depth bound, `used ≤
  B`, indirect-target containment; no `NoCallFault` premise — faulted states are vacuous and
  `toy_stop` is terminal), `N1_rejected`, `target_closure`, `not_in_5_4`, `drop_rejected`,
  `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level), Valid-level branch-jump
  rejection `jump_valid_rejected`/`jump_valid_rejected_all`, and the positive probed-`sub`
  `Valid` fixture `fixtValid : Valid codePosFixt [] fixtCert` (`fixt_probe_witness`,
  `fixtCheck`). Round 2 (40 declarations in `Toy.antt`) added `InToy` (record over
  `Program`/`CodeTable`, including `enter_all`), `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`,
  `step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`,
  `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`
  and `has_res_no_faults : ... → NoStackFault r × NoStackAbort r` (the two no-fault conjuncts
  of `Keep_B`). Round 3 merged: `Term.antt` (70; fuel mirror `FDeriv`/`FCtx`/`LiveFuel`/
  `FuelState`, `step_fuel_enter`/`run_fuel`, `fair_no_infinite_stutter`, `run_terminates`,
  `ends_exists`, `first_actual`/`first_actual_root`, separate `RootFuel`, `rootfuel_P0/P1/P3`
  with no `rootfuel_P2`, ending witnesses `may_end_as_ret0`/`ending_clause_*`); `Witness.antt`
  (57; `witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`,
  `codeW_resproof_iff`, `witness_abort_*`, `no_resproof_abort`, conditional on
  `Starts_B`/`henter`); `Theorem1.antt` (13; `T1Hyp`, `L2Model`/`L3Model`, `T1Guarantee`,
  `Theorem1Statement`, `theorem1_restricted`, `theorem1_no_faults`, `T1Hyp_no_faults`,
  `T1Hyp_no_res_below`); the `Allow` pile `Allow`/`drop_cells`/`allow_spend`/`Top`/
  `allow_split`/`allow_rejoin` (Allow 2 → 6) with split `d_call.spend` consumed by
  `ResCtx`/`step_match_enter`; and the L2 additions (`Check` 81 → 111 with frame-relative
  `pages_covered`/`probe_pages_covered`, `Gaps_boundary_at_8193`, `valid_frame_at`/
  `valid_touch_frame`/`valid_probe_at`/`valid_probe_pages_at`/`valid_sound_strong`, the
  `valid_sound_faulted_run` counterexample; `Toy` +4 bridge lemmas `keep_B_no_stack_fault`/
  `keep_B_no_stack_abort`/`keep_no_faults_with_valid`/`keep_faults_of_res_and_valid`). The
  2026-12-24 modules add: `L3.antt` (50; record-based `Input`, handshake arithmetic
  `r15`/`main_entry_rsp`/`E_rt_A`/`E_rt_B`/`RoomA`/`RoomB`, `PreambleInstr`, `Exec`,
  `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`,
  spawn-free scanners + `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`,
  `NoResidualAbort`, `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`;
  `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`);
  `L2Sim.antt` (54; absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`, `L2Sim`,
  `ValidNoCallFault`, `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault`
  conditional on `L2Sim`, `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`);
  `Replay.antt` (79; `StackStepE` with `performs`/`violates`/`calls_platform`/
  `misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`, `project_stepE`,
  `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FramesMirror`/`MIRRun`/`FairMIR`/
  `ReplayResult`, `replay_step`/`replay_run`, `for_frame_exhaust_rejected`/
  `call_over_budget_rejected`/`p0_replay_of_run`/`small_replay_example`); `HasRes.antt` (89;
  O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`ToyCtx`/`LiveToy`/`ToyState`/
  `step_toy_enter`/`run_terminates_toy2` with no `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/
  `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`/
  `has_res_HasRes`). `Keep_B`/`ErasedRun` are defined. `has_res` is proved for `K_toy`;
  `HasRes` for arbitrary `K` is not proved (`Theorem1.antt` still takes it as a hypothesis).
  Also open: a concrete toy `Program` satisfying `InToy`, `L2Sim` inhabitation, `FairMIR`↔
  `IsFair`, discharging `NotStackExhaustStep`/`CallFits` from `ResProof`/L2 and the `Keep_BE`
  obligations, the `valid_sound` → `Keep_B` link, `Term.antt`'s old `RootFuel` unused,
  `table_exhausts` classified as `aborted table_overflow` not proved impossible, and a
  concrete semantic `Resources`/`Table` model instance for `Allow` (`d_call.spend` is
  consumed; the restore term is blocked). The historical draft counts were `Term` 349
  (279 + 70), `Witness`+`Theorem1` 349 (279 + 57 + 13), `Allow` 221 on the round-1 tree, and
  L2 313 (279 + 30 + 4); all are merged at round 3 (457), and the 2026-12-24 modules bring
  the total to 729. `project_run` is a local `ErasedRun` only. See
  [`m1-status.md`](m1-status.md), [`m1/README.md`](m1/README.md),
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
- **Not built yet:** `HasRes` for arbitrary `K`, a concrete toy `Program`/`InToy`,
  `L2Sim` inhabitation, `FairMIR`↔`IsFair`, discharging the replay hypotheses and linking
  `Keep_BE` to `has_res`, the `valid_sound` → `Keep_B` bridge, full discharge of the
  restricted `Theorem1.antt` hypotheses (`HasRes`, `L2Model`/`L3Model`, `IsBuiltFrom_φ`,
  `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`; `L3.antt`
  defines the records but they lack concrete `Program`/ELF/run inhabitants), a concrete
  semantic `Resources`/`Table` model instance, the real x86 checker/analyzer; runtime
  preamble and `RuntimeConfig` fields `main_stack_budget`/`main_runtime_reserve`
  (source-level edits in the private copy `D:\rq1-work\runtime-handshake` are unbuilt and
  unproved; review fixes needed before merge: `CountsMainReserve`/lower bound in
  `Object.IsRuntime`/`is_for`, bootstrap `0 0` vs `usual_config`, tie constants,
  document/prove startup `X_rt` vs `reserve`, refresh stale runtime theory/proofs; main repo
  unchanged); evaluation harness; the generated `STACK-BOUNDED` manifest (the current
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md) is a design-stage partial manifest; a Python stdlib
  manifest-generator prototype is at [`prototype/manifest/`](prototype/manifest/)); a P0
  implementation of [`p0-budget-interface.md`](p0-budget-interface.md) (the
  `prototype/budget/` Python prototype passes 27/27 tests but is not P0). The four
  `witnesses/` candidate sources are surface-syntax verified only; they were never
  compiled, proved or run (no `rattle` binary). The `Term`/`Witness`/`Theorem1`/`Allow`/L2
  layers are merged in round 3, and `L3`/`L2Sim`/`Replay`/`HasRes` are in the main library.
- **Open `[check]` research obligations:** model-vs-runtime effective-room lemma (design
  algebra in `research/runtime-handshake-impl-2026-12-23.md`,
  `research/esig-probing-memo-2026-12-23.md` and `research/l3-2026-12-24.md`; `L3.antt`
  proves `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b` for the record arithmetic); concrete `T_allow`/`Resources` instance and
  `Leading.Leads`/`Measure` instantiation in AnTT (the `Allow` pile and structural `spend`
  are merged; `d_call.spend` is consumed by `step_match_enter`/`ResCtx`); `L2Sim` inhabitation
  (`PhiAgree`/`L2Sim`/`ValidNoCallFault`/`valid_sound_to_no_stack_fault` are mechanized;
  `Valid`/`PhiAgree` are unused in the B4 proof; the `valid_sound_faulted_run` counterexample
  shows `Valid` alone does not imply `NoCallFault`); `FairMIR`↔`IsFair` and discharging
  `NotStackExhaustStep`/`CallFits` from `ResProof`/L2; `Keep_BE` linked to `has_res`;
  `allocate_stack`/`find_thread_local` per-call charges; toy-to-real refinement (return-slot
  bytes, interval rsp); `Valid.probe`/`ProbeOK` policy split; M2 cumulative dynamic stack
  obligation `H_dynstack`; reconciliation of P0's actual format with the proposed
  [`p0-budget-interface.md`](p0-budget-interface.md). Design memos:
  `research/certificate-checker-design-2026-12-23.md`,
  `research/no-residual-abort-design-2026-12-23.md`,
  `research/esig-probing-memo-2026-12-23.md`.

### M1 kill-gate (status)

**M1 is NOT green.** Green requires all of the following in AnTT with no new
`axiom`/trusted primitive; current state from [`m1-status.md`](m1-status.md):

1. `StackMachine` (`StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, projection)
   typechecks — **GREEN, plus round-2 match layer, round-3 fuel layer and `Replay.antt`
   (79): all listed types including `project_run` typecheck; `project_step` and
   `project_run`/`project_run_of_runs` proved; `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/
   `MatchState`, `step_match` for all seven `StackStep` constructors, `stepB_match`,
   `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`,
   `HasResNoFaults`, `has_res_no_faults` checked; `Term.antt` (70) proves the fuel/
   termination/first-actual-move/ending layer (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`,
   `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3`
   but no `rootfuel_P2`); `Replay.antt` adds `StackStepE`/`StepBE`/`RunBE` (old 7 +
   `performs`/`violates`/`calls_platform`/`misuses_platform`/`cleans_up`/`wakes_up`/
   `exhausts_any`), `project_stepE`, `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/
   `FramesMirror`/`MIRRun`/`FairMIR`/`ReplayResult`, and proves `replay_step`/`replay_run`
   (erasure, move/non-pause, `FramesMirror`, `FairMIR → FairBE`), `for_frame_exhaust_rejected`,
   `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`; no trusted
   edits/axioms. `project_run` yields a local `ErasedRun` (`state`/`step` shape); no fairness
   or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet; `FairMIR` is not
   connected to trusted `IsFair`; `NotStackExhaustStep`/`CallFits` are not discharged from
   `ResProof`/L2; no concrete P0 `Program`/`InToy` run; the root-frame link to
   `ResProof.entry_le` is checked (`root_step_calls`, `entry_le_is_root_guard`).**
2. `Allow` + `⊢_res^w` rules check P0–P3 with thresholds 96 / 112 / `64+(x+1)·32` / 104;
   negatives N2 fail; no free restore entailment — **largely green: `ResProof` is a family
   over `Admitted` arguments; P0/P1/P3 positives are universal over `ToyArgs`; P2 is per-`x`
   plus universal at `B ≥ 8256`, with unconditional `P2_threshold`; stored negatives
   N2a/N2b and below-threshold fixtures are checked; `GapsOK` is strict. Round 3 merged the
   ghost-cell pile `Allow.antt` (6 declarations: `Allow`, `drop_cells`, `allow_spend`, `Top`,
   `allow_split`, `allow_rejoin`), which blocks the old restore term and consumes the guard
   structurally; `d_call.spend` has the split form and is consumed by
   `step_match_enter`/`ResCtx`. Residual: no concrete semantic `Resources`/`Table` model
   instance; generic `Rule.Logic`/`Leads`/`Measure` rules; subtraction guards are separate
   explicit `≤` premises (strict wording caveat).**
3. `Keep^B` defined and `has_res : ResProof → Keep^B` proved for the toy subset —
   **proved for `K_toy` (`HasRes.antt` 89): `has_res : InToy p code → ResProof T w code
   K_toy ToyArgs B → Keep_B p w K_toy B`, `has_res_toy`, `has_res_HasRes : HasRes T p w code
   K_toy B`; O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` (no
   `RootFuel` hypothesis), O6 `ending_toy`, O7 assembly closed for `K_toy`. Open: `HasRes`
   for arbitrary `K` (only `K_toy` closed; `Theorem1.antt` still takes it as a hypothesis);
   `Term.antt`'s old `RootFuel` unused; `table_exhausts` classified as `aborted
   table_overflow` not proved impossible; no concrete toy `Program`; `L2Sim` not inhabited;
   `FairMIR`↔`IsFair` and replay hypotheses/`Keep_BE` link open.**
4. Toy L2 `Valid`/`valid_sound` check, N1 fixtures and probe-predecessor/negative-target
   rejections pass — **GREEN, with round-3 L2 additions and `L2Sim.antt` (54): `Valid`,
   `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected_d`/
   `jump_probe_rejected`, Valid-level branch-jump rejection (`jump_valid_rejected`,
   `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid`),
   `ToyState`/`ToyRun`/`NoCallFault`, `valid_sound` and `no_gaps_desc` proved. Round-3
   additions (`Check` +30 → 111, `Toy` +4 → 124): `pages_covered`/`probe_pages_covered`
   (frame-relative), `Gaps_boundary_at_8193`, `valid_frame_at`/`valid_touch_frame`/
   `valid_probe_at`/`valid_probe_pages_at`/`valid_sound_strong`, the
   `valid_sound_faulted_run` counterexample, and the `keep_B_no_stack_fault`/
   `keep_B_no_stack_abort`/`keep_no_faults_with_valid`/`keep_faults_of_res_and_valid` bridge
   interface lemmas (the `Valid` premise is unused). `L2Sim.antt`: absolute-page
   `PageGapsOK`/`pages_covered_abs` proved; `PhiAgree`, `L2Sim`, `ValidNoCallFault` defined;
   `l2sim_no_call_fault_to_no_stack_fault` and `valid_sound_to_no_stack_fault` proved
   (conditional on `L2Sim`; `Valid`/`PhiAgree` carried but unused in the B4 proof);
   `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run` path-level touch history
   proved. Note: `L2Sim` is not inhabited; `valid_sound`/`valid_sound_strong` still do not
   connect to `Keep_B`.**
5. Restricted Theorem 1 statement with `IsBuiltFrom_φ`, handshake and ledger as named
   parameters typechecks — **checked statement in the main library (round 3):
   `Theorem1.antt` (13) with `Witness.antt` (57), untouched by the 2026-12-24 additions;
   `T1Hyp`, `L2Model`/`L3Model` named parameters, `T1Guarantee`, `Theorem1Statement`,
   `theorem1_restricted`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`;
   `L3.antt` (50) defines concrete record-based versions of the executable-side predicates
   (`Input`, handshake arithmetic, `PreambleInstr`, `Exec`, `Handshake_code`, `Handshake_ok`,
   `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`, spawn-free scanners +
   `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`, `NoResidualAbort`,
   `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`) and proves
   `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
   `handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`;
   `T1Hyp.has_res : HasRes ...` remains a hypothesis for arbitrary `K`; L3 records lack
   concrete `Program`/ELF/run inhabitants; no completed-run elimination beyond `Keep_B`'s
   witness.**
6. `STACK-BOUNDED.md` checked-versus-assumed manifest — **delivered as design-stage partial
   manifest, not generated build output; refreshed 2026-12-24 with the 729-declaration
   check and the 13 modules; a Python stdlib manifest-generator prototype is at
   [`prototype/manifest/`](prototype/manifest/) (sample only).**

If those fail inside the time box, stop and rescope before building the analyzer. Per the
stop rule, do not build the analyzer, real x86 checker, runtime preamble or E1–E10 harness
until the remaining item-3 gaps (arbitrary-`K` `HasRes`, concrete `Program`/`InToy`,
`L2Sim` inhabitation, `FairMIR`↔`IsFair`, replay hypotheses and `Keep_BE` link), the
`allocate_stack`/`find_thread_local` repertoire gap and the remaining item-2 semantic
`Resources`/`Table` model obligation are discharged and criteria 1–4 are green. Details and
the 32-week (~7.5-month) breakdown are in [`m1-killgate.md`](m1-killgate.md) §6.

## Provenance

- Base Rattle tree: [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c14`
  (2026-12-20). Line numbers in the notes refer to that commit unless stated otherwise.
- M1 AnTT library verified on Windows with a locally built `antt` from the `antt/` directory
  at `3237c14`; environment notes and check commands are in [`m1/README.md`](m1/README.md).
- This repository is a standalone research working set; it does not modify the Rattle tree.
- Commit identity for this repository: `cipher` (`user.email = "silver wolf"`). Current
  `main` @ `97877a3` ("HasRes: ToyRes, fuel from ResProof, ending classification, has_res
  proved for K_toy (729 decls)", 2026-12-24) on top of `0409a1e` (Replay, 640), `98f051d`
  (L2Sim, 561), `7dc9e27` (L3, 507), `c7a12d1` (status reconciliation), `5d4a10b` (round 3,
  457) and `2e1044e` (round 2); remotes `origin = rattle-rq1`, `idea = rattle-idea`.
- 2026-12-24 status reconciliation: the four status docs (`m1-status.md`,
  `STACK-BOUNDED.md`, `m1/README.md`, `README.md`) were reconciled to the **729-declaration,
  13-module** state and the 2026-12-24 modules (`L3`, `L2Sim`, `Replay`, `HasRes`); the
  earlier round-3 reconciliation (457) is recorded in
  [`research/status-reconciliation-2026-12-24.md`](research/status-reconciliation-2026-12-24.md)
  and the 729 pass in
  [`research/docs-729-2026-12-24.md`](research/docs-729-2026-12-24.md).
