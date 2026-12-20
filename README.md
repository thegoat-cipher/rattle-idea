# Closing the Escape Hatch

### Stack-bounded total correctness from contracts to machine code

Research working set for **Phase 3 / RQ1** in [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed verified systems language.

This repository is a design and proof-planning repository, not an implementation. Everything
here is checked against the Rattle tree at commit `3237c14` (2026-12-20); proposed definitions
and lemmas are marked **[proposed]** and unresolved points **[check]**. No AnTT code has been
written or checked yet — the M1 kill-gate is the next gate before any analyzer is built.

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
| [evaluation-plan.md](evaluation-plan.md) | E1–E10 procedures/metrics/pass conditions and the `STACK-BOUNDED` manifest schema (P3.5). |
| [paper-outline.md](paper-outline.md) | §1–§9 paper outline, abstract draft, claim wording/hedges, must/must-not claims checklist, closest-prior framing. |
| [related-work-notes.md](related-work-notes.md) | Primary-source capability table (CompCert, Quantitative CompCert, Stack-Aware CompCert, CompCertELF, CakeML space cost, CerCo, Atmosphere, verifier/resource systems, stack analyzers), novelty framing, BibTeX. |
| [runtime-notes.md](runtime-notes.md) | Grounded Rattle runtime startup trace (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake placement, exit statuses, `RuntimeConfig` field/test wiring. |
| [witness-notes.md](witness-notes.md) | Exact surface syntax, 16 MiB local-array and recursion candidate witnesses, `tests/programs` scan and anchors. |

**Reading order:** `first-actions.md` → `design-decisions.md` → `proof-obligations.md` →
`m1-killgate.md` → `evaluation-plan.md` / `paper-outline.md` → `related-work-notes.md` →
`runtime-notes.md` / `witness-notes.md`.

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

- **Complete:** grounded source reading, formal counterexample, instrumented semantics
  definitions, theorem statement + precondition ledger, L1/L2/L3 proof-obligation split,
  M1 kill-gate design, evaluation plan, related-work capability audit, runtime/witness
  evidence notes.
- **Audited:** four independent audit passes (groundtruth, logic/proof, paper/design/eval,
  citations/novelty) were run and their findings fixed; verification passes re-checked the
  fixes. Internal audit transcripts are intentionally not part of this repository.
- **Not built yet:** AnTT libraries for `StackMachine`/`Allow`/`ResRow`/`ResProof`, the toy
  checker, the real x86 checker/analyzer, runtime preamble changes, evaluation harness, and
  the `STACK-BOUNDED` manifest generator.
- **Open `[check]` research obligations:** model-vs-runtime effective-room lemma; `T_allow` /
  `Resources` plumbing and `Leading.Leads` instantiation in AnTT; exact `Run`/`Starts_B`
  packaging; toy-to-real refinement (including return-slot bytes); M2 cumulative dynamic
  stack obligation `H_dynstack`; P0 canonical-syntax interface for weight symbols.

### M1 kill-gate (next)

Green only if, in AnTT with no new `axiom`/trusted primitive:

1. `StackMachine` (`StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, projection) typechecks.
2. `Allow` + `⊢_res^w` rules check P0–P3 with thresholds 96 / 112 / `64+(x+1)·32` / 104;
   negatives N2 fail; no free restore entailment.
3. `Keep^B` defined and `has_res : ResProof → Keep^B` proved for the toy subset.
4. Toy L2 `Valid`/`valid_sound` check, N1 fixtures and probe-predecessor/negative-target
   rejections pass.

If those fail inside the time box, stop and rescope before building the analyzer. Details and
the 32-week (~7.5-month) breakdown are in [`m1-killgate.md`](m1-killgate.md) §6.

## Provenance

- Base Rattle tree: [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c14`
  (2026-12-20). Line numbers in the notes refer to that commit unless stated otherwise.
- This repository is a standalone research working set; it does not modify the Rattle tree.
- Commit identity for this repository: `cipher <silver wolf>`.
