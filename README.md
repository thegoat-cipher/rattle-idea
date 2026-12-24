# Closing the Escape Hatch

### Stack-bounded total correctness from contracts to machine code

Research working set for **Phase 3 / RQ1** in [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed verified systems language.

This repository is a design, proof-planning and M1-spike repository, not a full implementation.
Everything here is checked against the Rattle tree at commit `3237c14` (commit dated
2026-12-17; notes checked 2026-12-20); proposed definitions and lemmas are marked
**[proposed]** and unresolved points **[check]**. A partial M1 toy AnTT library now exists
and has been checked under AnTT ([`m1/rattle/logic/stack/`](m1/rattle/logic/stack/)) at
**457 declarations in 9 modules** after round 3 (2026-12-24, commit `5d4a10b`; round 2 was
279, round 1 220, round 0 180); **M1 is not green** — `has_res` itself (O2 `K_toy`
content/return value, O5 fuel tied to `ResProof`, O6 ending/`MayEndAs` classification, O7
assembly), the `Keep_B` step repertoire/projection direction, and the absence of a concrete
semantic `Resources`/`Table` model instance remain. Round 3 merged all four previously
checked draft layers: `Term.antt` (70), `Witness.antt` (57) + `Theorem1.antt` (13), the
`Allow` ghost-cell pile with `Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2
additions (Check 81 → 111, Toy 120 → 124); `ResJudge.d_call.spend` now has the split form
consumed by `ResCtx`/`step_match_enter`. Round 2 (40 new declarations in `Toy.antt`) had
added `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven
`StackStep` constructors, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`,
`keep_no_faults`, `HasResNoFaults` and `has_res_no_faults` (the two no-fault conjuncts of
`Keep_B`). Round 1 fixed the false `has_res` shape (`ResProof` now covers all admitted
arguments), stored the N2/below-threshold negatives, and proved the universal `P2` threshold
at 8256. Kill-gate items **1 and 4 are green** in the admitted library
(`project_step`/`project_run` as a local `ErasedRun`, the match/no-fault layer, the merged
fuel/witness/L2 additions, `Valid`-level branch-jump rejection and positive probed-`sub`
`Valid` fixture); item 2 is largely green with the `Allow` pile merged and `d_call.spend`
consumed (residual H1 caveat: no concrete `Resources`/`Table` instance; generic
`Rule.Logic`/`Leads`/`Measure` rules not built); item 3 is open on O2/O5/O6/O7; item 5's
restricted Theorem 1 statement is checked in the library (`Theorem1.antt`) but conditional
on `HasRes` and named L2/L3 model lemmas; item 6 is a partial manifest (see
[`m1-status.md`](m1-status.md)). No analyzer, real x86 checker or runtime preamble is built;
the runtime handshake edits exist only as unbuilt source-level work in a private copy, the
witness candidates were not compiled/run, and the P0 budget prototype passes 27/27 tests.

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
| [research/](research/README.md) | 2026-12-22 expansion (related-work audit, hostile review, evaluation design, Rattle source verification) and the 2026-12-23 batch: draft reports (`Term`/`Witness`/`Theorem1`/`Allow`/L2), certificate-checker, `NoResidualAbort`, `E_sig`/probing, runtime handshake, P0 prototype, witness reproduction, bibliography. Index in `research/README.md`. |
| [research/drafts/](research/drafts/) | Historical isolated-check snapshots of the layers merged in round 3 (`Term.antt` 70, `Witness.antt` 57 + `Theorem1.antt` 13, `Allow.antt` pile); the checked library is under `m1/rattle/logic/stack/src/` at 457 declarations. L2 additions were never a separate draft file. |
| [audit/](audit/) | 2026-12-22 audits (consistency, deep M1 library audit, implementation round 1) and 2026-12-23 reports (`doc-corrections`, `paper-eval-revision`, `implementation-round-2`); round-3 merge check in `research/merge-round3-2026-12-24.md` (457 declarations). |
| [prototype/budget/](prototype/budget/README.md) | P0 canonical budget Python stdlib prototype: parser, normalizer, hashing, evaluator, CLI, 27/27 passing tests; not a P0 implementation. |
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

**2026-12-23 batch, round 3 and 2026-12-24 status reconciliation (read first):** six
independent audits/research passes from 2026-12-22 plus the 2026-12-23 batch are indexed in
[`research/README.md`](research/README.md). Implementation round 1 is reported in
[`audit/implementation-round-1-2026-12-22.md`](audit/implementation-round-1-2026-12-22.md),
round 2 in
[`audit/implementation-round-2-2026-12-23.md`](audit/implementation-round-2-2026-12-23.md),
and round 3 (the draft merge, 2026-12-24, commit `5d4a10b`) in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md). The audits found
that `has_res` was **false as stated** (one `ResProof.args` could not cover a universal
`Keep_B`; P2 at `B = 96` admitted a failing `x = 1` run). Round 1 fixed that design:
`ResProof` is now a family over an admitted-arguments predicate, `no_P2_at_96` is checked, and
the tree was green at 220 declarations. Round 2 added 40 declarations in `Toy.antt`
(`InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven
`StackStep` constructors, `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`,
`no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`), bringing the
library to 279. Round 3 merged all four checked draft layers: `Term.antt` (70),
`Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile with
`Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy
120 → 124), plus the split `d_call.spend` consumed by `ResCtx`/`step_match_enter`; the
library is now **457 declarations in 9 modules**. Still open and outranking the notes below:
`has_res` itself (O2 `K_toy` content/return value, O5 fuel tied to `ResProof`, O6
ending/`MayEndAs` classification, O7 assembly), `project_step` runs decorated→MIR where L3
needs the converse, `Keep_B`'s step repertoire omits MIR steps, the `Allow` pile lacks a
concrete semantic `Resources`/`Table` model instance, and the restricted Theorem 1
(`Theorem1.antt`) is conditional on `HasRes` and named L2/L3 model lemmas. The root notes
were reconciled to the round-3 state on 2026-12-24; the reports hold the full corrections
and repair order.

- **Complete (design):** grounded source reading, formal counterexample, instrumented
  semantics definitions, theorem statement + precondition ledger, L1/L2/L3 proof-obligation
  split, M1 kill-gate design, evaluation plan, related-work capability audit, runtime/witness
  evidence notes.
- **M1 partial (verified under AnTT, M1 NOT green):** the toy library at
  [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) (`antt-project.json`; `Lib`,
  `StackMachine`, `Allow`, `ResJudge`, `Toy`, `Check`, `Term`, `Theorem1`, `Witness`)
  typechecks under Rattle @ `3237c14` with no new `axiom`/trusted primitive: `RattleStack`:
  9 modules, **457 declarations admitted**, 0 rejected, 0 holes; 180 dependency modules
  elaborated (per module: `Allow` 6, `Check` 111, `Lib` 0, `ResJudge` 4, `StackMachine` 72,
  `Toy` 124, `Term` 70, `Theorem1` 13, `Witness` 57; round 2 was 279 = 2/81/0/4/72/120;
  round 1 was 220 with 2/81/0/4/56/77; round 0 was 180 with 2/80/0/4/33/61; partial round-2
  baseline was 239 with 2/81/0/4/72/80). The fresh check uses
  `--arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1` (the old larger memory-limit
  value caused host commit spikes and is stale). Proved: `project_step`,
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
  with no `rootfuel_P2`, ending witnesses `may_end_as_ret0`/`ending_clause_*`; `ToyRes` not
  mechanized); `Witness.antt` (57; `witness_fails_keep_B`, `witness_reaches_fault`,
  `witness_no_resproof`, `codeW_resproof_iff`, `witness_abort_*`, `no_resproof_abort`,
  conditional on `Starts_B`/`henter`); `Theorem1.antt` (13; `T1Hyp`, `L2Model`/`L3Model`,
  `T1Guarantee`, `Theorem1Statement`, `theorem1_restricted`, `theorem1_no_faults`,
  `T1Hyp_no_faults`, `T1Hyp_no_res_below`); the `Allow` pile `Allow`/`drop_cells`/
  `allow_spend`/`Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6) with split `d_call.spend`
  consumed by `ResCtx`/`step_match_enter`; and the L2 additions (`Check` 81 → 111 with
  frame-relative `pages_covered`/`probe_pages_covered`, `Gaps_boundary_at_8193`,
  `valid_frame_at`/`valid_touch_frame`/`valid_probe_at`/`valid_probe_pages_at`/
  `valid_sound_strong`, the `valid_sound_faulted_run` counterexample; `Toy` +4 bridge lemmas
  `keep_B_no_stack_fault`/`keep_B_no_stack_abort`/`keep_no_faults_with_valid`/
  `keep_faults_of_res_and_valid`). `Keep_B`/`ErasedRun` are defined; `HasRes` is a checked
  *type* with obligations O1–O7. `has_res` itself is not proved: open O2 (`K_toy` content/
  return value via `ToyCode`/`ToyRes`), O5 (fuel tied to `ResProof`; `RootFuel` separate, no
  `rootfuel_P2`), O6 (ending classification/`MayEndAs`), O7 (assembly). Also open: a concrete
  toy `Program` satisfying `InToy`, the `valid_sound` → `Keep_B` link, the `Keep_B` step
  repertoire and MIR→decorated replay, absolute-page `PageGapsOK`/`pages_covered_abs`, the
  `PhiAgree`/`L2Sim`/`ValidNoCallFault`/`valid_sound_to_no_stack_fault` bridge, and a
  concrete semantic `Resources`/`Table` model instance for `Allow` (`d_call.spend` is now
  consumed; the restore term is blocked). The historical draft counts were `Term` 349
  (279 + 70), `Witness`+`Theorem1` 349 (279 + 57 + 13), `Allow` 221 on the round-1 tree, and
  L2 313 (279 + 30 + 4); all are now merged at 457. `project_run` is a local `ErasedRun`
  only. See [`m1-status.md`](m1-status.md), [`m1/README.md`](m1/README.md),
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
- **Not built yet:** `has_res` assembly (O2/O5/O6/O7), a concrete toy `Program`, the
  `Keep_B` step-repertoire fix and MIR→decorated replay, the `valid_sound` → `Keep_B` bridge
  and absolute-page coverage, full discharge of the restricted `Theorem1.antt` hypotheses
  (`HasRes`, `L2Model`/`L3Model`, `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`,
  `Handshake_ok`, `Side`, `NoResidualAbort`), a concrete semantic `Resources`/`Table` model
  instance, the real x86 checker/analyzer; runtime preamble and `RuntimeConfig` fields
  `main_stack_budget`/`main_runtime_reserve` (source-level edits in the private copy
  `D:\rq1-work\runtime-handshake` are unbuilt and unproved; main repo unchanged); evaluation
  harness; the generated `STACK-BOUNDED` manifest (the current
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md) is a design-stage partial manifest); a P0
  implementation of [`p0-budget-interface.md`](p0-budget-interface.md) (the
  `prototype/budget/` Python prototype passes 27/27 tests but is not P0). The four
  `witnesses/` candidate sources are surface-syntax verified only; they were never
  compiled, proved or run (no `rattle` binary). The previously-draft `Term`/`Witness`/
  `Theorem1`/`Allow`/L2 layers are merged in round 3, not pending.
- **Open `[check]` research obligations:** model-vs-runtime effective-room lemma (design
  algebra in `research/runtime-handshake-impl-2026-12-23.md` and
  `research/esig-probing-memo-2026-12-23.md`); concrete `T_allow`/`Resources` instance and
  `Leading.Leads`/`Measure` instantiation in AnTT (the `Allow` pile and structural `spend`
  are merged; `d_call.spend` is consumed by `step_match_enter`/`ResCtx`); the `Keep_B` step
  repertoire (`performs`, `violates`, `calls_platform`, `misuses_platform`, `cleans_up`,
  `wakes_up`, `allocate_stack`/`find_thread_local`) and the MIR→decorated projection
  direction; toy-to-real refinement (return-slot bytes, interval rsp); `valid_sound` →
  `Keep_B` bridge (`PhiAgree`/`L2Sim`/`ValidNoCallFault`; the merged
  `valid_sound_faulted_run` counterexample shows `Valid` alone does not imply
  `NoCallFault`); absolute-page `PageGapsOK` (the merged frame-relative `pages_covered` and
  `Gaps_boundary_at_8193` show the current `GapsOK` is not absolute-page coverage);
  `Valid.probe`/`ProbeOK` policy split; path-history probe execution; M2 cumulative dynamic
  stack obligation `H_dynstack`; reconciliation of P0's actual format with the proposed
  [`p0-budget-interface.md`](p0-budget-interface.md). Design memos:
  `research/certificate-checker-design-2026-12-23.md`,
  `research/no-residual-abort-design-2026-12-23.md`,
  `research/esig-probing-memo-2026-12-23.md`.

### M1 kill-gate (status)

**M1 is NOT green.** Green requires all of the following in AnTT with no new
`axiom`/trusted primitive; current state from [`m1-status.md`](m1-status.md):

1. `StackMachine` (`StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, projection)
   typechecks — **GREEN, plus round-2 match layer and merged round-3 fuel layer: all listed
   types including `project_run` typecheck; `project_step` and `project_run`/
   `project_run_of_runs` proved; `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`,
   `step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`,
   `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`,
   `has_res_no_faults` checked; merged `Term.antt` (70) proves the fuel/termination/
   first-actual-move/ending layer (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`, `run_terminates`,
   `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3` but no
   `rootfuel_P2`); no trusted edits/axioms. `project_run` yields a local `ErasedRun`
   (`state`/`step` shape); no fairness or goal transfer into
   `Keep_B`/`RattleMachine.Fairness.Run` yet; the root-frame link to `ResProof.entry_le`
   is checked (`root_step_calls`, `entry_le_is_root_guard`).**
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
   **`Keep_B` defined; `InToy`, the `ResMatch`/`step_match`/`run_match`/no-fault layer,
   `Term.antt` (fuel; separate `RootFuel`, `ToyRes` not mechanized, no `rootfuel_P2`) and
   `Witness.antt` (witness conditional on `Starts_B`/`henter`) are checked;
   `HasResNoFaults`/`has_res_no_faults` prove the two no-fault conjuncts
   `NoStackFault r × NoStackAbort r`; `HasRes` is a checked type with O1–O7; `has_res` itself
   is not proved (open O2 `K_toy` content/return value via `ToyCode`/`ToyRes`, O5 fuel tied
   to `ResProof`, O6 ending classification/`MayEndAs`, O7 assembly); no concrete toy
   `Program`.**
4. Toy L2 `Valid`/`valid_sound` check, N1 fixtures and probe-predecessor/negative-target
   rejections pass — **GREEN, with round-3 L2 additions merged: `Valid`, `N1_rejected`,
   `target_closure`, `drop_rejected`, `jump_probe_rejected_d`/`jump_probe_rejected`,
   Valid-level branch-jump rejection (`jump_valid_rejected`, `jump_valid_rejected_all`),
   positive probed-`sub` `Valid` fixture (`fixtValid`), `ToyState`/`ToyRun`/`NoCallFault`,
   `valid_sound` and `no_gaps_desc` proved. Merged additions (`Check` +30 → 111, `Toy` +4 →
   124): `pages_covered`/`probe_pages_covered` (frame-relative), `Gaps_boundary_at_8193`,
   `valid_frame_at`/`valid_touch_frame`/`valid_probe_at`/`valid_probe_pages_at`/
   `valid_sound_strong`, the `valid_sound_faulted_run` counterexample, and the
   `keep_B_no_stack_fault`/`keep_B_no_stack_abort`/`keep_no_faults_with_valid`/
   `keep_faults_of_res_and_valid` bridge interface lemmas (the `Valid` premise is unused).
   Note: `valid_sound`/`valid_sound_strong` still do not connect to `Keep_B`; absolute-page
   `PageGapsOK` remains open.**
5. Restricted Theorem 1 statement with `IsBuiltFrom_φ`, handshake and ledger as named
   parameters typechecks — **checked statement in the main library (round 3):
   `Theorem1.antt` (13) with `Witness.antt` (57); `T1Hyp`, `L2Model`/`L3Model` named
   parameters, `T1Guarantee`, `Theorem1Statement`, `theorem1_restricted`,
   `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`; executable-side predicates
   are named parameters; `T1Hyp.has_res : HasRes ...` remains a hypothesis (O2/O5/O6/O7
   open); no completed-run elimination beyond `Keep_B`'s witness.**
6. `STACK-BOUNDED.md` checked-versus-assumed manifest — **delivered as design-stage partial
   manifest, not generated build output; refreshed 2026-12-24 with the 457-declaration
   round-3 check and the merged layers.**

If those fail inside the time box, stop and rescope before building the analyzer. Per the
stop rule, do not build the analyzer, real x86 checker, runtime preamble or E1–E10 harness
until item 3 (`has_res` O2/O5/O6/O7), the step-repertoire/projection-direction fix and the
remaining item-2 semantic `Resources`/`Table` model obligation are discharged and criteria
1–4 are green. Details and the 32-week (~7.5-month) breakdown are in
[`m1-killgate.md`](m1-killgate.md) §6.

## Provenance

- Base Rattle tree: [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c14`
  (2026-12-20). Line numbers in the notes refer to that commit unless stated otherwise.
- M1 AnTT library verified on Windows with a locally built `antt` from the `antt/` directory
  at `3237c14`; environment notes and check commands are in [`m1/README.md`](m1/README.md).
- This repository is a standalone research working set; it does not modify the Rattle tree.
- Commit identity for this repository: `cipher` (`user.email = "silver wolf"`). Current
  `main` @ `5d4a10b` ("Round 3: merge Term, Witness, Theorem1, Allow pile + split, L2
  additions (457 decls)", 2026-12-24) on top of `2e1044e` ("Round 2 M1 proofs and 2026-12-23
  research batch"); remotes `origin = rattle-rq1`, `idea = rattle-idea`.
- 2026-12-24 status reconciliation: the four status docs (`m1-status.md`,
  `STACK-BOUNDED.md`, `m1/README.md`, `README.md`) were reconciled during this pass. Round 3
  landed while the pass was in progress (commit `5d4a10b`), so the docs were finalized
  against the current repository state of **457 declarations** and the merged
  `Term`/`Witness`/`Theorem1`/`Allow`/L2 layers (with the pre-merge counts 279, 349, 313, 221
  retained as history); the change log and remaining out-of-scope stale counts are recorded
  in [`research/status-reconciliation-2026-12-24.md`](research/status-reconciliation-2026-12-24.md).
