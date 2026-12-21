# Closing the Escape Hatch

### Stack-bounded total correctness from contracts to machine code

Research working set for **Phase 3 / RQ1** in [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed verified systems language.

This repository is a design, proof-planning and M1-spike repository, not a full implementation.
Everything here is checked against the Rattle tree at commit `3237c14` (2026-12-20); proposed
definitions and lemmas are marked **[proposed]** and unresolved points **[check]**. A partial
M1 toy AnTT library now exists and has been checked under AnTT
([`m1/rattle/logic/stack/`](m1/rattle/logic/stack/)); **M1 is not green** — `has_res`/`InToy`,
stored negative fixtures, the arbitrary-`ResProof.args` limitation on an unconditional `P2`
threshold, and the restricted Theorem 1 statement remain. Kill-gate items **1 and 4 are now
green** (`project_step`/`project_run` as a local `ErasedRun`; `Valid`-level branch-jump
rejection and positive probed-`sub` `Valid` fixture); criteria 2/3/5/6 are partial or pending
(see [`m1-status.md`](m1-status.md)). No analyzer, real x86 checker or runtime preamble is
built.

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
| [m1-status.md](m1-status.md) | Current M1 kill-gate status: items 1–6 against §6, what typechecks/proved, what remains, toy deviations and `[check]`s, stop-trigger assessment (a–f), ad hoc N2 evidence, verified check command/result. **M1 is not green.** |
| [STACK-BOUNDED.md](STACK-BOUNDED.md) | M1 partial design-stage `STACK-BOUNDED` manifest (adapts evaluation-plan §11): exact toy checked/defined declarations, residual channels, assumptions/obligations, proposed handshake fields. Not a generated build output. |
| [p0-budget-interface.md](p0-budget-interface.md) | Proposed P0 canonical budget grammar, weight symbols `w(f)`, table/side-condition hashing, `need_f(params)` vs allowance-indexed clause, reconciled with D6 and the AnTT toy (`[check]` against actual P0). |
| [m1/](m1/README.md) | Verified partial M1 AnTT toy library at `m1/rattle/logic/stack/` (LF, byte-identical to the checked copy): drop-in instructions, exact check commands/result, environment note. |
| [evaluation-plan.md](evaluation-plan.md) | E1–E10 procedures/metrics/pass conditions and the `STACK-BOUNDED` manifest schema (P3.5). |
| [paper-outline.md](paper-outline.md) | §1–§9 paper outline, abstract draft, claim wording/hedges, must/must-not claims checklist, closest-prior framing. |
| [related-work-notes.md](related-work-notes.md) | Primary-source capability table (CompCert, Quantitative CompCert, Stack-Aware CompCert, CompCertELF, CakeML space cost, CerCo, Atmosphere, verifier/resource systems, stack analyzers), novelty framing, BibTeX. |
| [runtime-notes.md](runtime-notes.md) | Grounded Rattle runtime startup trace (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake placement, exit statuses, `RuntimeConfig` field/test wiring. |
| [witness-notes.md](witness-notes.md) | Exact surface syntax, 16 MiB local-array and recursion candidate witnesses, `tests/programs` scan and anchors. |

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

- **Complete (design):** grounded source reading, formal counterexample, instrumented
  semantics definitions, theorem statement + precondition ledger, L1/L2/L3 proof-obligation
  split, M1 kill-gate design, evaluation plan, related-work capability audit, runtime/witness
  evidence notes.
- **M1 partial (verified under AnTT, M1 NOT green):** the toy library at
  [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) (`antt-project.json`; `Lib`,
  `StackMachine`, `Allow`, `ResJudge`, `Toy`, `Check`) typechecks under Rattle @ `3237c14`
  with no new `axiom`/trusted primitive: `RattleStack`: 6 modules, 180 declarations admitted,
  0 rejected, 0 holes; 137 dependency modules elaborated (per module: `Allow` 2, `Check` 80,
  `Lib` 0, `ResJudge` 4, `StackMachine` 33, `Toy` 61). Proved: `project_step`,
  `project_run`/`project_run_of_runs` (local `ErasedRun` `state`/`step` shape; no fairness or
  goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet), the P0–P3 derivations
  (thresholds 96 / 112 / `64+(x+1)·32` / 104), threshold necessity for P0/P1/P3
  (`P0_threshold` 96, `P1_threshold` 112, `P3_threshold` 104), P2 `P2_need` (`32·x ≤ n`) and
  conditional `P2_threshold_args` (`p.args ≡ [ int u8 (pos x) ] → 64+(x+1)·32 ≤ B`),
  `rec_need_eq`, toy L2 `valid_sound : Valid code table cert → (r : ToyRun code table cert B) →`
  over `ToyState`/`ToyRun` (live states only: `δ`/depth bound, `used ≤ B`, indirect-target
  containment; no `NoCallFault` premise — faulted states are vacuous and `toy_stop` is
  terminal), `N1_rejected`, `target_closure`,
  `not_in_5_4`, `drop_rejected`, `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness
  level), Valid-level branch-jump rejection `jump_valid_rejected`/`jump_valid_rejected_all`,
  and the positive probed-`sub` `Valid` fixture `fixtValid : Valid codePosFixt [] fixtCert`
  (`fixt_probe_witness`, `fixtCheck`); `Keep_B` and `ErasedRun` are defined. Still missing:
  `has_res : ResProof → Keep_B`, `InToy`/concrete toy `Program`/`CodeTable`↔`Program` link,
  stored N2/below-threshold negative fixtures, an unconditional `P2_threshold` (blocked by
  the arbitrary `ResProof.args` design — recorded `[check]`/design limitation), the
  restricted Theorem 1 statement in AnTT, the `first-actions §2` witness mechanization, and
  the `valid_sound` → `Keep_B` link; `project_run` is a local `ErasedRun` only.
  See [`m1-status.md`](m1-status.md), [`m1/README.md`](m1/README.md),
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
- **Not built yet:** `has_res`/`InToy`, stored negative fixtures, unconditional `P2` threshold
  (design limitation) and its `ResProof.args` issue, Theorem 1 statement (M1 item 2/3/5
  remaining pieces); the real x86 checker/analyzer; runtime preamble and `RuntimeConfig`
  fields `main_stack_budget`/`main_runtime_reserve`; evaluation harness; the generated
  `STACK-BOUNDED` manifest (the current [`STACK-BOUNDED.md`](STACK-BOUNDED.md) is a
  design-stage partial manifest); a P0 implementation of
  [`p0-budget-interface.md`](p0-budget-interface.md).
- **Open `[check]` research obligations:** model-vs-runtime effective-room lemma; concrete
  `T_allow`/`Resources` instance and `Leading.Leads`/`Measure` instantiation in AnTT;
  exact `Run`/`Starts_B` packaging (custom toy `FairB`, root-frame charging); toy-to-real
  refinement (return-slot bytes, interval rsp); M2 cumulative dynamic stack obligation
  `H_dynstack`; reconciliation of P0's actual format with the proposed
  [`p0-budget-interface.md`](p0-budget-interface.md).

### M1 kill-gate (status)

**M1 is NOT green.** Green requires all of the following in AnTT with no new
`axiom`/trusted primitive; current state from [`m1-status.md`](m1-status.md):

1. `StackMachine` (`StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, projection)
   typechecks — **GREEN: all listed types including `project_run` typecheck; `project_step`
   and `project_run`/`project_run_of_runs` proved; no trusted edits/axioms. `project_run`
   yields a local `ErasedRun` (`state`/`step` shape); no fairness or goal transfer into
   `Keep_B`/`RattleMachine.Fairness.Run` yet; root-frame link to `ResProof.entry_le` remains
   for `has_res`.**
2. `Allow` + `⊢_res^w` rules check P0–P3 with thresholds 96 / 112 / `64+(x+1)·32` / 104;
   negatives N2 fail; no free restore entailment — **`Allow`/`ResJudge` and all four
   positives proved; threshold necessity proved for P0/P1/P3 (96 / 112 / 104); P2 `P2_need`
   and conditional `P2_threshold_args` proved; no restore entailment; an unconditional
   `P2` threshold over arbitrary `ResProof.args` is not provable from the current
   `ResProof`/Row design (`[check]`/design limitation); generic `Rule.Logic`/`Leads`/`Measure`
   rules and stored below-threshold/N2 negatives remain (N2 evidence ad hoc); subtraction
   guards are separate explicit `≤` premises (strict wording caveat).**
3. `Keep^B` defined and `has_res : ResProof → Keep^B` proved for the toy subset —
   **`Keep_B` defined; `has_res` not proved; no `InToy`/concrete toy `Program`; witness not
   mechanized.**
4. Toy L2 `Valid`/`valid_sound` check, N1 fixtures and probe-predecessor/negative-target
   rejections pass — **GREEN: `Valid`, `N1_rejected`, `target_closure`, `drop_rejected`,
   `jump_probe_rejected_d`/`jump_probe_rejected`, Valid-level branch-jump rejection
   (`jump_valid_rejected`, `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture
   (`fixtValid`), `ToyState`/`ToyRun`/`NoCallFault` and `valid_sound` proved. Note:
   `valid_sound` does not yet connect to `Keep_B`; N2/below-threshold fixtures remain under
   item 2.**
5. Restricted Theorem 1 statement with `IsBuiltFrom_φ`, handshake and ledger as named
   parameters typechecks — **not written.**
6. `STACK-BOUNDED.md` checked-versus-assumed manifest — **delivered as design-stage partial
   manifest, not generated build output; refreshed with the 180-declaration check.**

If those fail inside the time box, stop and rescope before building the analyzer. Per the
stop rule, do not build the analyzer, real x86 checker, runtime preamble or E1–E10 harness
until item 3 (`has_res`), the remaining item-2 pieces and Theorem 1 are discharged and
criteria 1–4 are green. Details and the 32-week (~7.5-month) breakdown are in
[`m1-killgate.md`](m1-killgate.md) §6.

## Provenance

- Base Rattle tree: [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c14`
  (2026-12-20). Line numbers in the notes refer to that commit unless stated otherwise.
- M1 AnTT library verified on Windows with a locally built `antt` from the `antt/` directory
  at `3237c14`; environment notes and check commands are in [`m1/README.md`](m1/README.md).
- This repository is a standalone research working set; it does not modify the Rattle tree.
- Commit identity for this repository: `cipher <silver wolf>`.
