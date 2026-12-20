# RQ1 working set — index

Project: Phase 3 / RQ1, *Closing the Escape Hatch: Stack-Bounded Total Correctness from
Contracts to Machine Code*. Base repo: `anthropics/rattle` @ `3237c14`.

| File | What it holds | Status |
|---|---|---|
| `first-actions.md` | grounded read of the tree, counterexample, instrumented MIR semantics sketch, `IsBuiltFrom_φ`, restated Theorem 1, first-pass risk list, `total` progress note (§9) | complete (v1) |
| `design-decisions.md` | D1–D6: table/type residual treatment, handshake refusal semantics, root-budget config, allowance-indexed contracts, symbolic weight table `w`, P0 interface | complete (proposed) |
| `proof-obligations.md` | L1/L2/L3 lemma list (L1.sim/credit/sound/toLogic/fair-exists, L2.decode/rsp/abi/dyn/probe/vdso/sig/agree, L3.cert/handshake/strip), ledger E1–E24, trusted/proved/assumed inventory, falsification risks | complete (draft) |
| `evaluation-plan.md` | E1–E10 procedures, metrics, pass conditions, `STACK-BOUNDED` manifest schema, threats to validity | complete (proposed) |
| `related-work-notes.md` | capability table with primary-source URLs, per-system notes, novelty framing, citations, `[check]` list | complete (subagent, verify `[check]`) |
| `paper-outline.md` | §1–§9 outline, abstract draft, claim wording, must/must-not claims checklist, closest-prior framing | complete (draft) |
| `m1-killgate.md` | M1 tiny-subset kill-gate: toy grammar ids 0–5/weights, `StackMachine`, `Allow`, `ResRow`/`ResProof` rules, P0–P3/N1–N2, toy checker, green/stop criteria, 26-week breakdown, risk table | complete (draft, not compiled) |
| `witness-notes.md` | exact surface syntax; 16 MiB array + recursion candidate witnesses; tests/programs scan; anchors | complete (`[check]` compile) |
| `runtime-notes.md` | actual startup sequence (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake insertion, exit statuses, `RuntimeConfig` field/test wiring | complete (grounded) |

## Key corrections carried through all files

1. `MayEndAs _ (aborted _) _ = Unit`; `table_overflow`/`type_overflow` still satisfy `ensures`.
   RQ1 closes `stack_overflow` only; generic `total` can still be vacuous via tables.
2. `total` currently means every fair run **halts**; aborts halt. Progress ("∃ completed run")
   is new and needs `NoStackFault`, a fair run existing, and a feasible environment.
3. Externally killed runs keep only `MeetsClaim`'s `always`/limit, not `ensures`.
4. Handshake refusal exits before `main`; it must be an explicit launch-failure outcome, not a
   vacuous success. Theorem conditioned on `HandshakeOk` and resource feasibility.
5. Root budget is the claimed main-stack limit (`RLIMIT_STACK`), not `RuntimeConfig.stack_size`
   (spawned-thread default). New `main_stack_budget` / `main_runtime_reserve` fields proposed.
6. Per-function constant budgets cannot type unbounded recursion; allowance-indexed ghost
   `Allow(n)` with guarded `ℕ` subtraction is proposed.
7. Logic is symbolic in the weight table `w`; `Side(w,B)` is instantiated with the final
   certificate's `φ` in checked arithmetic — this is what makes O0–O3/LTO re-validation cheap.
8. Stack-clash probes, `E_sig` handler envelope, RLIMIT_AS/memory feasibility, and fair-run
   existence are new ledger obligations, not in `CLAIM.md` today.
9. Closest prior work (Quantitative CompCert, Stack-Aware CompCert, CakeML space cost, CerCo,
   Atmosphere) already covers individual pieces; the defensible novelty is the conjunction.

## Not yet built (M1/M2)

- No AnTT code written or checked; M1 kill-gate is the gate before any analyzer.
- No analyzer/checker/runtime preamble implementation.
- Evaluation harness and `STACK-BOUNDED` generator are specified only.
