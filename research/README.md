# Research expansion — 2026-12-22

Six independent audits/research passes over the working set, run against the repository and
the Rattle checkout at `3237c14`. Each report is self-contained; none of the root notes were
modified by the agents. This index records what landed, what it changes, and what to do next.

| Report | Scope | Headline |
|---|---|---|
| [`../audit/consistency-audit-2026-12-22.md`](../audit/consistency-audit-2026-12-22.md) | Cross-document consistency, numeric claims, cross-references, LF/byte checks | The 180-declaration check was re-run and confirmed. Gate-definition conflict, non-reproducible 102-declaration note, `φ` formula conflict, commit-date label, dangling refs. |
| [`../audit/m1-library-audit-2026-12-22.md`](../audit/m1-library-audit-2026-12-22.md) | Deep audit of the six `.antt` modules | Checker green, no axioms, but **`has_res` is false as stated** (P2 at `B=96` accepted, `x=1` admitted, run spends 128 and faults). `Allow` guard inert; `GapsOK` admits descending probe sequences; `valid_sound` is a live-state invariant for a different machine and never consumes `Valid.frame`/`Valid.probe`. Contains the dependency-ordered repair plan and a concrete `InToy`. |
| [`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md) | Round 1 repairs to the toy library | Green at **220 declarations**. `ResProof` is now a family over `Admitted` arguments; `RequiresToy` constrains the invocation; P0/P1/P3 universal; P2 per-`x` plus universal at 8256; stored N2/below-threshold negatives; strict `GapsOK`; root-credit and `used_eq` lemmas. `HasRes` is a checked type with O1–O7; `has_res` itself still open. |
| [`related-work-expansion-2026-12-22.md`](related-work-expansion-2026-12-22.md) | 2023–2026 literature, primary-source verification, BibTeX | 28 new capability rows, 44 sourced entries, 53-query log. Endpoint claims must be softened: verified ELF assemblers exist (APLAS'23), Stack-Aware CompCert continues (POPL'22, PLDI'25), Rust totality exists semantically (Nola/RustHalt 2025), PCC-for-resources is old (Crary–Weirich POPL'00). The conjunction claim survives. |
| [`reviewer-audit-2026-12-22.md`](reviewer-audit-2026-12-22.md) | Hostile peer review (PLDI/POPL, logic, systems) | 43 objections; current scores POPL 1, PLDI 2, OOPSLA 2, CPP 3, ITP 3. Top kills: `has_res` missing; `project_step` direction is decorated→MIR while L3 needs MIR→decorated; `Runs_B`/`Keep_B` omit MIR steps (`performs`, `calls_platform`, `cleans_up`, `allocate_stack`, `find_thread_local`). Recommends a CPP/ITP specification-plus-core paper near-term. |
| [`evaluation-expansion-2026-12-22.md`](evaluation-expansion-2026-12-22.md) | Evaluation design E1–E10 and artifact plan | E2 and E6 cannot fail as written; E3/E8/E9 observation methods contradict the same-image requirement; E1 mixes per-program budgets with per-function coverage. Adds 20 microbenchmarks, 8 real programs, 24 adversarial cases with pre-registered verdicts, full baseline set, 24-row threat model, falsification-first E11', revised E1'–E12' matrix. |
| [`rattle-source-verification-2026-12-22.md`](rattle-source-verification-2026-12-22.md) | Claim-by-claim verification against the checkout | HEAD is exactly `3237c1496...` ("Initial release", 2026-12-17); 18 sampled files byte-identical. `E_rt` double-counts `reserve`; `find_thread_local` is not a per-call frame charge; the probe rule as stated rejects the current safe backend; several citation line fixes; new stack sites (`allocate_storage`, open-type locals, witness pools, move-first signal windows, `trap_for`, child unmapping). |

## The five findings that change the plan

1. **`has_res` is false, not unproved.** `ResProof` stores a single arbitrary `args` while
   `RequiresToy` quantifies over all admitted inputs. A proof for one argument shape cannot
   cover a universal `Keep_B`. Fix: index the proof by an admitted-arguments predicate (or
   require rows for all admitted args) before any soundness work. This is the M1 item-3
   blocker, not a missing lemma.
2. **The simulation runs the wrong way.** `project_step` maps decorated steps to MIR steps.
   L3 needs the actual MIR `Explanation` run to produce a decorated run. The static
   `exhausts` branch makes the naive converse false. The direction and the step repertoire
   must be fixed together.
3. **`Keep_B` is under-specified.** It quantifies over a step relation missing
   `performs`/`calls_platform`/`cleans_up`/`allocate_stack`/`find_thread_local`. As written,
   the "same system calls" clause is unstatable and the definition is vacuous for programs
   that must take a missing step.
4. **The runtime accounting is wrong in the docs.** `room = entry_rsp − r15` already excludes
   `reserve`, so `E_rt = reserve + 16` double-counts it. Correct forms are in the source
   verification report. The probe rule also needs the move-first signal window, not a
   codegen page-probe over already-claimed room.
5. **The novelty language must move from endpoints to the conjunction.** No prior work found
   combines a stack-abort-forbidding judgment, a decidable certificate over the linked image,
   and a checked runtime capacity handshake whose refusal is outside the contract. Every
   individual piece is anticipated.

## What survives intact

- The source reading of the escape hatch (`MayEndAs _ (aborted _) _ = Unit`, `runs_out`
  stack sites, `Limit`/`Fold` gaps) — verified against the checkout.
- The AnTT check: 180 declarations at audit time; **220 after round 1**, 6 modules, 0
  rejected, 0 holes; per-module counts exact.
- No `axiom`/trusted primitive; only `trusted` comments.
- P0–P3 positive derivations (P0/P1/P3 universal over `ToyArgs`); P0/P1/P3 threshold
  necessity; P2 `P2_need`, per-`x` `P2_threshold_args`, and universal `P2_threshold` at 8256;
  stored N2/below-threshold negatives; strict `GapsOK`; root credit and `used_eq`.
- `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected(_d)`,
  `jump_valid_rejected(_all)`, `fixtValid`, `valid_sound` (as a live-state invariant).
- The design decisions D1–D6 and the handshake placement analysis.

## Before any paper or harness work

1. ~~Fix `ResProof`/`RequiresToy`~~ — done in round 1 (220 declarations).
2. ~~Fix `GapsOK`; add stored N2a/N2b and below-threshold negatives~~ — done in round 1.
3. ~~Reconcile `Starts_B` root credit with `entry_le`; prove the `used_eq` invariant~~ —
   done in round 1; the `RunB` first-move wrapper remains.
4. Add `InToy`, `ResMatch`/`step_match`/`run_match`, termination/fuel, ending/`MayEndAs`,
   then assemble `has_res`.
5. Repair the step repertoire and projection direction for `Keep_B`; make the
   `Allow`/H1 guard load-bearing.
6. Add full probe/page coverage and decide whether `valid_sound` consumes
   `Valid.frame`/`Valid.probe`.
7. Apply the citation/number fixes from the consistency and source reports.
8. Re-run the full check and update `m1-status.md`, `STACK-BOUNDED.md`, and the README
   together — do not let another status drift.

## Implementation round 1

Landed and independently re-checked on 2026-12-22: 6 modules, **220 declarations admitted, 0
rejected, 0 holes**. The report is
[`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md).
It changes the toy status: the old `has_res` counterexample is excluded by construction
(`no_P2_at_96`), and `HasRes` is now a checked type with O1–O7 rather than an undefined
obligation. The remaining critical path is unchanged: `InToy`, `ResMatch`/`step_match`/
`run_match`, termination/fuel, ending/`MayEndAs`, then `has_res`; separately, the
`Allow`/H1 guard and the `Keep_B` step repertoire/projection direction.
