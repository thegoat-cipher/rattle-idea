# RQ1 working set — index

Project: Phase 3 / RQ1, *Closing the Escape Hatch: Stack-Bounded Total Correctness from
Contracts to Machine Code*. Base repo: `anthropics/rattle` @ `3237c14`.

| File | What it holds | Status |
|---|---|---|
| `first-actions.md` | grounded read of the tree, counterexample, instrumented MIR semantics sketch, `IsBuiltFrom_φ`, restated Theorem 1, first-pass risk list, `total` progress note (§9) | complete (v1) |
| `design-decisions.md` | D1–D6: heap/table/type/permitted-panic residuals, handshake refusal semantics, root-budget config (`main_stack_budget`/`main_runtime_reserve`), allowance-indexed contracts, symbolic weight table `w` + `Side(φ,B,params)`, P0 interface | complete (proposed) |
| `proof-obligations.md` | L1/L2/L3 lemma list (L1.sim/credit/sound/toLogic/instantiate/fair-exists, L2.decode/rsp/abi/dyn/probe/vdso/sig/agree, L3.cert/handshake/strip), ledger E1–E25, trusted/proved/assumed inventory, falsification risks | complete (draft) |
| `evaluation-plan.md` | E1–E10 procedures, metrics, pass conditions, `STACK-BOUNDED` manifest schema, threats to validity | complete (proposed) |
| `related-work-notes.md` | capability table with primary-source URLs, per-system notes, novelty framing, citations, `[check]` list | complete (subagent, verify `[check]`) |
| `paper-outline.md` | §1–§9 outline, abstract draft, claim wording, must/must-not claims checklist, closest-prior framing | complete (draft) |
| `m1-killgate.md` | M1 tiny-subset kill-gate: toy grammar ids 0–5/weights, `StackMachine`, `Allow`, `ResRow`/`ResProof` rules, P0–P3/N1–N2, toy checker, green/stop criteria, 32-week breakdown, risk table | complete (draft, not compiled) |
| `witness-notes.md` | exact surface syntax; 16 MiB array + recursion candidate witnesses; tests/programs scan; anchors | complete (`[check]` compile) |
| `runtime-notes.md` | actual startup sequence (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake insertion, exit statuses, `RuntimeConfig` field/test wiring | complete (grounded) |

## Key corrections carried through all files

1. `MayEndAs _ (aborted _) _ = Unit`; `heap_overflow`, `table_overflow`, `type_overflow`, and
   permitted `user_abort` still satisfy `ensures`. RQ1 closes `stack_overflow` (both
   `StackFault` and explicit `abort stack_overflow`); generic/allocating/panicking code can
   still be vacuous via residual channels.
2. `total` currently means every fair run **halts**; aborts halt. Progress ("∃ completed run")
   is new and needs `NoStackFault` + `NoStackAbort`, `K.total = some A`, `NoResidualAbort(K,p)`,
   a fair non-killed run existing, and a feasible environment.
3. Externally killed runs keep `MeetsClaim`'s `always`/limit/`has_not_crashed` and an MIR
   explanation, not `ensures`.
4. Handshake refusal exits before `main`; it is an explicit launch-failure outcome outside
   the claim (H1; conditioned on `Handshake_ok launch host world B`), not a vacuous success and not a reserved
   numeric status. Other ledger failures promise no terminal outcome.
5. Root budget is `main_stack_budget` (`B_root`), not `RuntimeConfig.stack_size` (the thread
   default, also the fallback/floor for the main claim path). The handshake checks the
   **effective claimed room after `claim_stack`** ≥ `B_root + E_rt + E_sig`, not raw
   `RLIMIT_STACK`; runtime `reserve = 4112` already covers the vDSO page (do not add 4088
   again). New `main_stack_budget` / `main_runtime_reserve` fields proposed.
6. Per-function constant budgets cannot type unbounded recursion; an allowance-indexed
   single-owner ghost cell `Allow(n)` is proposed, with a call rule that spends `m → m − w(g)`
   and restores the caller's `m` only as its conclusion (no free restore entailment; guarded
   `ℕ` arithmetic).
7. Logic is symbolic in the weight table `w`; `Side(w, B, params)` is rechecked at build time
   against the certificate's `φ` under `∀ x ⊨ requires` in checked arithmetic, making
   `Dev` / `-O3` / `--baseline` / `--whole-program` revalidation cheap (`O0/O1/O2` and LTO
   are not exposed by the CLI at this commit).
8. Stack-clash probes (flow-sensitive predecessor check), `E_sig` handler envelope,
   RLIMIT_AS/memory feasibility, and fair-run existence are new ledger obligations, not in
   `CLAIM.md` today. `TableAgree(φ,w,p)` is one signature everywhere.
9. Closest prior work (Quantitative CompCert, Stack-Aware CompCert, CompCertELF, CakeML space
   cost, CerCo, Atmosphere) already covers individual pieces; the defensible novelty is the
   conjunction.

## Not yet built (M1/M2)

- No AnTT code written or checked; M1 kill-gate is the gate before any analyzer.
- No analyzer/checker/runtime preamble implementation.
- Evaluation harness and `STACK-BOUNDED` generator are specified only.
