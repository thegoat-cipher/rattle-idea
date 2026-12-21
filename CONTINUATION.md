# CONTINUATION PROMPT — RQ1 working set (paste into the next chat)

You are continuing **Phase 3 / RQ1** of the Rattle research plan:
*"Closing the Escape Hatch: Stack-Bounded Total Correctness from Contracts to Machine Code"*
(Rattle = `github.com/anthropics/rattle` at commit `3237c14`, read on 2026-12-20).

**Current state (2026-12-21): M1 is NOT green, but a substantial partial M1 AnTT toy
library exists and typechecks.** Repo paths: [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/)
(drop-in copy of `rattle/logic/stack/`), [`m1/README.md`](m1/README.md),
[`m1-status.md`](m1-status.md), [`STACK-BOUNDED.md`](STACK-BOUNDED.md),
[`p0-budget-interface.md`](p0-budget-interface.md). Verified check on Rattle @ `3237c14`
with the folder at `logic/stack`, exit 0:
`antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src`
→ `RattleStack`: 6 modules, 180 declarations admitted, 0 rejected, 0 holes; 137 dependency
modules elaborated (per module: `Allow` 2, `Check` 80, `Lib` 0, `ResJudge` 4,
`StackMachine` 33, `Toy` 61; `--arena-nodes 33554432` is reliable, `16777216` intermittently
failed to open a session). Proved: `project_step`, `project_run`/`project_run_of_runs` (local
`ErasedRun {state, step}` shape via `erased_some`/`erased_same`/`stepB_erased`; no fairness or
goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet), P0–P3 positives (96 / 112 /
`64+(x+1)·32` / 104), threshold necessity `P0_threshold`/`P1_threshold`/`P3_threshold`
(96 / 112 / 104) plus `P0_need`/`P1_need`/`P3_need`, P2 `P2_need` (`32*x ≤ n`) and
conditional `P2_threshold_args : p.args ≡ [ int u8 (pos x) ] → 64 + (x+1)*32 ≤ B`,
`rec_need_eq`, toy L2 `ToyState`/`ToyRun`/`NoCallFault` and `valid_sound` (live-state
`δ`/depth bound, `used ≤ B`, indirect-target containment), `N1_rejected`, `target_closure`,
`drop_rejected`, `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level),
Valid-level branch-jump rejection `jump_valid_rejected`/`jump_valid_rejected_all`, and the
positive probed-`sub` `Valid` fixture `fixtValid : Valid codePosFixt [] fixtCert`
(`fixt_probe_witness`, `fixtCheck`); `Keep_B` and `ErasedRun` defined. Missing: `has_res`,
`InToy`/toy `Program`/`CodeTable` ↔ `Program` link, stored N2/below-threshold negative
fixtures, an unconditional `P2_threshold` over arbitrary `ResProof.args` (not provable from
the current `ResProof`/Row design — `[check]`/design limitation), the `first-actions §2`
witness mechanization, the restricted Theorem 1 statement, and the `valid_sound` → `Keep_B`
link. These M1 artifacts are uncommitted in the working tree (parent reviews/commits); HEAD
`60cf96a` predates them.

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
10. `m1-status.md`, `m1/README.md`, `STACK-BOUNDED.md`, `p0-budget-interface.md` — M1
    library status (items 1–6, threshold necessity, `valid_sound`, deviations, stop
    triggers, ad hoc N2 evidence, check result), drop-in/check instructions, design-stage
    partial manifest, P0 budget interface.
11. `m1/rattle/logic/stack/` — verified M1 AnTT toy library (`antt-project.json`, `src/*.antt`);
    read before continuing M1.

Repository: **https://github.com/thegoat-cipher/rattle-rq1** (private, standalone repo;
author/committer identity `cipher <silver wolf>`; branch `main`; HEAD `60cf96a` on 2026-12-21;
M1 partial artifacts currently uncommitted in the working tree).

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
  carries a return stack; `valid_sound` (proved) constrains live states only (`δ`/depth,
  `used ≤ B`, indirect-target containment) and takes no separate `NoCallFault` premise —
  `toy_stop` is terminal at faulted states and `NoCallFault` is defined separately; toy-to-real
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
2. AnTT plumbing for `T_allow` / toy `Resources` and `Leading.Leads` instantiation:
   `Allow`/`Res` are currently section-parameterized over `{R : Resources}`/`(T : Table ℕ)`
   (no concrete instance built; stop trigger (b) not fired); generic `Leads`/`Measure` rules
   are not built (P1 finite unrolling, P2 structural recursion instead; trigger (c)/(d) not
   exercised).
3. Exact `Run` / `Starts_B` / `Terminates` packaging for the toy: `FairB` is a custom
   single-thread toy fairness record (no `to_writes`); `Starts_B` starts with `frames = []`,
   `used = 0` and does not charge the root frame (reconcile with `ResProof.entry_le`).
   `valid_sound` is proved for the toy L2 machine but does not yet connect to `Keep_B`.
   `project_run`/`project_run_of_runs` produce a local `ErasedRun {state, step}` only — no
   fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet.
4. Toy-to-real refinement (toy `used : ℕ`, no return-slot push; real L2 uses bytes and
   `L2.abi` return slots).
5. M2 cumulative dynamic-stack obligation `H_dynstack` (sum of `for_scope`/`allocate_stack`/TLS
   room ≤ frame weight) as an explicit L1/L3 hypothesis until discharged.
6. P0 canonical budget syntax + weight symbols interface (D6): proposed in
   `p0-budget-interface.md`; reconciliation with P0's actual format remains `[check]`.
7. `NoResidualAbort(K,p)` precise realizability check (heap/table/type/panic reachability).
8. `ResProof.args` / unconditional P2 threshold: arbitrary `ResProof.args` blocks an
   unconditional `P2_threshold` (only `P2_need` + conditional `P2_threshold_args` are proved);
   redesign `ResProof` (constrain/index `args`) or record the gap as a `[check]` design
   limitation.
9. Stored negative fixtures: N2a/N2b and named below-threshold reject corollaries for P0–P3
   (P0/P1/P3 threshold necessity and conditional P2 necessity exist, but no fixtures stored;
   ad hoc `Neg.antt` evidence only).

## Current open work / next steps

- **Finish M1 (M1 is not green — kill-gate items 1 and 4 are now green; stop rule in force:
  do not build the analyzer, real x86 checker, runtime preamble or E1–E10 harness until
  item 3 `has_res`, the remaining item-2 pieces (stored negatives + unconditional P2
  `ResProof.args` design issue) and Theorem 1 are discharged and criteria 1–4 are green):**
  work in `m1/rattle/logic/stack/src/` (keep LF; re-copy to a Rattle tree at `logic/stack` and
  run the check command above):
  1. **`has_res` / `InToy`**: define `InToy`/toy program link (or a concrete toy `Program`;
     relate `CodeTable`/`ResProof` to Rattle `Program`/`Function`/denotation) and prove
     `has_res : ResProof w code K_toy B → Keep_B p w K_toy B`; reconcile `Starts_B`
     (`frames = []`, `used = 0`) with root `entry_le`; prove `NoStackFault`, `NoStackAbort`,
     ending/`MayEndAs` and total/`K.total = some it` existence clauses; use `used_eq` in a
     credit theorem; link `valid_sound` to `Keep_B`; add the `first-actions §2` witness item
     if mechanizable;
  2. **Unconditional P2 / `ResProof.args`**: record the design limitation or redesign
     `ResProof` so `args` is constrained/indexed (today only `P2_need` and conditional
     `P2_threshold_args : p.args ≡ [ int u8 (pos x) ] → 64+(x+1)*32 ≤ B` are proved);
  3. **Stored negative fixtures**: N2a, N2b, and named below-threshold reject corollaries
     for P0–P3 in whatever form AnTT can check, replacing the ad hoc `Neg.antt` evidence
     (`bad : 32 ≤ zero; bad = omega` → `TacticRefused`, exit 1, deleted); optionally other
     N1 mutations (wrong per-PC offset, missing return offset);
  4. **Restricted Theorem 1 statement** in AnTT with `IsBuiltFrom_φ`, `Handshake_code`/
     `Handshake_ok`, `TableAgree(φ,w,p)`, `Side(φ,B,params)`, `NoResidualAbort(K,p)` and
     L2/L3 lemmas as named parameters;
  5. refresh `m1-status.md`, `m1/README.md`, `STACK-BOUNDED.md` and this file; run the
     four-scope audit / mechanical pass (UTF-8, LF, balanced fences, relative links, no
     stale `rq1/`/private-QA refs, `.antt` byte-identical to the verified tree); then review
     and commit (parent handles commit this round). Do not build the analyzer until M1 is
     green (criteria 1–4 + Theorem 1 statement).
- Keep `p0-budget-interface.md` as the D6 reconciliation; P0 itself is not implemented.
- Only after M1 green (criteria 1–4 + Theorem 1 statement): real x86 certificate
  checker/analyzer, `RuntimeConfig` (`main_stack_budget`, `main_runtime_reserve`) + preamble
  implementation using `runtime-notes.md` §4 wiring, evaluation harness, generated
  `STACK-BOUNDED` manifest, E1–E10 runs.
- Later phases: P3.2 heap, P3.3 FFI, P3.4 threads, bounded tables; keep residual channels
  listed, never claim "all vacuity removed".

## House rules

- Documents live at the repo root; keep relative Markdown links working (`README.md` is the
  main readme). M1 AnTT sources live under `m1/rattle/logic/stack/` and must stay LF.
- Commit as `cipher <silver wolf>` (already configured; branch `main`, remote `origin`).
- Keep private QA history outside the repository; do not publish it.
- Before pushing anything that changes definitions, re-run the four-scope audit style check
  (groundtruth / logic / paper-eval / citations) or at minimum a fresh mechanical pass:
  UTF-8, balanced fences, relative links, no stale `rq1/` references, no stale private-QA
  references.
