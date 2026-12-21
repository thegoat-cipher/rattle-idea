# CONTINUATION PROMPT — RQ1 working set (paste into the next chat)

You are continuing **Phase 3 / RQ1** of the Rattle research plan:
*"Closing the Escape Hatch: Stack-Bounded Total Correctness from Contracts to Machine Code"*
(Rattle = `github.com/anthropics/rattle` at commit `3237c14`, read on 2026-12-20).

## What is done (read these files first, in this order)

1. `first-actions.md` — grounded Rattle-tree reading; formal vacuous-`total` counterexample;
   instrumented MIR semantics (`Runs_B`, `StackThread`, `Keep^B_K`); `IsBuiltFrom_φ(p,E,w,B)`;
   restated Theorem 1 + corollaries; "total is halting, not progress" note (§9).
2. `design-decisions.md` — D1–D6 decisions (residual aborts, handshake H1, root budget,
   allowance-indexed contracts, symbolic weights, P0 interface).
3. `proof-obligations.md` — L1/L2/L3 lemma list, ledger **E1–E25**, trusted/proved/assumed
   inventory, falsifiers.
4. `m1-killgate.md` — M1 toy design + hard green/stop criteria.
5. `evaluation-plan.md` — E1–E10 + `STACK-BOUNDED` manifest schema.
6. `paper-outline.md` — §1–§9 outline, abstract, claim checklist.
7. `related-work-notes.md` — primary-source capability table + corrected BibTeX.
8. `runtime-notes.md`, `witness-notes.md` — grounded runtime/startup and surface-witness evidence.
9. `README.md` — root project page (flattened repo layout; no `rq1/` subfolder).

Repository: **https://github.com/thegoat-cipher/rattle-rq1** (private, standalone repo;
author/committer identity `cipher <silver wolf>`; branch `main`; HEAD `11b903d` on 2026-12-21).
Internal audit transcripts (initial + verification passes) are **not** in the repo; they live in
`C:\Users\Avi\AppData\Local\Temp\opencode\rq1-audits\`.

## Audit state

Four parallel audit agents (groundtruth, logic/proof, paper/design/eval, citations/novelty)
plus four verification passes were run. All **BLOCKER** findings are closed and the main
SHOULD-FIX items are fixed or explicitly marked `[check]`. Do **not** re-derive facts from an
older chat; these documents are the source of truth. If you find a contradiction, fix it in
place and cite the Rattle tree at `3237c14`.

## Non-negotiable invariants (do not regress)

- `MayEndAs _ (aborted _) _ = Unit` (`Guarantee.antt:69–71`): heap/table/type aborts and
  permitted `user_abort` satisfy `ensures`; `total` only says every fair run halts. Progress
  ("∃ completed run") is new and needs `NoStackFault` + `NoStackAbort` + `K.total = some A` +
  `NoResidualAbort(K,p)` + a fair non-killed run + a feasible environment (handshake ok).
- `Keep^B_K` forbids **both** `StackFault` **and** explicit `aborted stack_overflow`
  (`NoStackAbort`; `Denotation.antt:240`, `Machine.antt:53`).
- `Allow` is a single-owner linear ghost cell `variable T_allow 0 whole n`; the call rule
  spends `m → m − w(g)` guarded by `w(g) ≤ m`, and restoration is the call rule's conclusion —
  there is **no** free `Allow(k) ⊩ Allow(l)` entailment for `l > k` (B1 fix).
- Toy L2: `static_table` is fixed program data (not a certificate field); probe rule is
  flow-sensitive (predecessor dominance; no branch into the probe sequence); `ToyState`
  carries a return stack; `valid_sound` requires `NoCallFault`/live-state bounds; toy-to-real
  refinement (return-slot bytes etc.) is an explicit M2 obligation, not proven in M1.
- The logic is symbolic in `w`; the build checks `∀ x ⊨ requires. Side(φ, B, params(x))` and
  links via `TableAgree(φ, w, p)`; `IsBuiltFrom_φ(p,E,w,B)` contains
  `Handshake_code(E, B)` — do not mix the code relation with the run/world premise
  `Handshake_ok launch host world B`.
- Handshake: check the **effective claimed room after `claim_stack`** (not raw `RLIMIT_STACK`)
  against `B + E_rt + E_sig` (`E_sig = 0` when no handlers). Runtime `reserve = 4112` already
  covers the vDSO page and helpers below `r15` — count it once. On failure,
  `exit_group(H_fail)` before `main` is a pre-main launch-failure outcome outside the claim
  (H1; no reserved numeric status exists).
- `RuntimeConfig.stack_size` is the thread default (and a fallback/floor in the main claim
  path), not the root budget; propose `main_stack_budget` / `main_runtime_reserve` fields
  (CLI `--main-stack-budget` default 8 MiB, `0` = no check; still `[check]`).
- Available optimization levels at the commit: `Dev`, `-O3`, `--baseline`,
  `-O3 --whole-program` (no O0/O1/O2 or LTO). CLI has no `rattle verify` step.
- Optimization-robustness expectation: symbolic proof unchanged; side conditions rechecked per
  image; a `Side(φ,B,params)` failure is a **budget rejection**, not an analyzer/checker bug.
- `TableAgree(φ, w, p)` is the single signature everywhere; no `(φ,p)`-only variant.

## Key corrected citations/novelty facts

- Quantitative CompCert (PLDI'14), Stack-Aware CompCert (POPL'19), CompCertELF (OOPSLA'20),
  CakeML space cost (OOPSLA'20), CerCo (FOPARA 2013/2014) and Atmosphere (KISV'23 + SOSP'25)
  already cover individual pieces; the defensible claim is the **conjunction** ("to our
  knowledge, first verified-compilation framework to make a total-correctness contract
  non-vacuous against stack exhaustion by (i)+(ii)+(iii)").
- Corrected metadata: Kupferman–Vardi STTT 2003 (vacuity), Kupferman CONCUR 2006 (single
  author), Roberto M. Amadio (CerCo), Xiangdong Chen et al. (Atmosphere), Charguéraud–Pottier
  JAR DOI `10.1007/s10817-017-9431-7`, Leroy JAR DOI `10.1007/s10817-009-9155-4`, Verus is
  OOPSLA'23, Tristan–Leroy 2008 is POPL. Do not cite unverified titles (`tucked types`,
  `Verisim`, `The Bedrock of Totality`, `FH/FVAP`) — they remain `[check]`/nonexistent.

## Remaining `[check]` research obligations (not audit errors)

1. Model-vs-runtime effective-room lemma (from `Launch-valid`/`stack_size_at` to
   `room_after_claim launch host world`); `Handshake_ok` is run/world dependent.
2. AnTT plumbing for `T_allow` / toy `Resources` and `Leading.Leads` instantiation
   (M1 stop triggers (b)/(c) still apply).
3. Exact `Run` / `Starts_B` / `Terminates` packaging for the toy.
4. Toy-to-real refinement (toy `used : ℕ`, no return-slot push; real L2 uses bytes and
   `L2.abi` return slots).
5. M2 cumulative dynamic-stack obligation `H_dynstack` (sum of `for_scope`/`allocate_stack`/TLS
   room ≤ frame weight) as an explicit L1/L3 hypothesis until discharged.
6. P0 canonical budget syntax + weight symbols interface (D6).
7. `NoResidualAbort(K,p)` precise realizability check (heap/table/type/panic reachability).

## Current open work / next steps

- **M0/M1 (next big step):** in AnTT, build the toy `rattle/logic/stack/` library per
  `m1-killgate.md`: `StackMachine`, `Allow` spike against toy `Resources` (stop trigger (b) if
  hostile), `ResRow`/`ResProof` rules, P0–P3 derivations with thresholds 96 / 112 /
  `64+(x+1)·32` / 104, N1/N2 negatives, toy `Valid`/`valid_sound`, then `has_res : ResProof →
  Keep^B`. No new `axiom`/trusted primitives; green requires all four M1 items.
- Reconcile P0's canonical budget syntax with D6 before M2 (weight symbols, `need_f`).
- Only after M1 green: real x86 certificate checker/analyzer, `RuntimeConfig` + preamble
  implementation using `runtime-notes.md` §4 wiring, evaluation harness, `STACK-BOUNDED`
  generator, E1–E10 runs.
- Later phases: P3.2 heap, P3.3 FFI, P3.4 threads, bounded tables; keep residual channels
  listed, never claim "all vacuity removed".

## House rules

- Documents live at the repo root; keep relative Markdown links working (`README.md` is the
  main readme).
- Commit as `cipher <silver wolf>` (already configured; branch `main`, remote `origin`).
- Treat audit/transcripts outside the repo as private QA history; do not publish them.
- Before pushing anything that changes definitions, re-run the four-scope audit style check
  (groundtruth / logic / paper-eval / citations) or at minimum a fresh mechanical pass:
  UTF-8, balanced fences, relative links, no stale `rq1/` references, no stale audit references.
