# RQ1 paper outline and claim wording

Working outline for *Closing the Escape Hatch: Stack-Bounded Total Correctness from
Contracts to Machine Code* (alternates: *Totality That Can't Be Cheated* / *No Free Abort*).
This fixes the wording of claims so that the theorem, abstract, and artifact manifest agree.

## Abstract shape (draft, ~180 words)

> A Rust-like verified systems language can promise that a `#[total]` program terminates and
> meets its contract, and still be satisfied by a program that runs out of stack at its first
> call: Rattle's end-to-end theorem admits a stack overflow at any call and treats any
> non-panic abort as satisfying `ensures`. We show the escape hatch exists in the current
> guarantee and close it for sequential programs. The logic is parametric in a stack-weight
> table; at build time a certificate on the final executable supplies the concrete table,
> which a small checker validates (per-PC stack invariants, indirect target closure, page
> probing) and the build's side conditions are checked in closed arithmetic. The logic
> proves that the weighted sum along every active call chain stays within the budget; a
> runtime handshake confirms the process's effective claimed stack room covers that budget
> before verified code runs. The resulting theorem is, to our knowledge, the first to
> combine a resource-extended judgment that makes a total-correctness contract non-vacuous
> against stack exhaustion, certified final-machine-code stack accounting tied to the ELF
> bytes, and a checked runtime capacity handshake end-to-end. Other abort channels
> (`heap_overflow`, `table_overflow`, `type_overflow`, permitted `user_abort`) remain and
> are listed; progress needs a residual-abort-free fragment.

Hedges: "for sequential programs"; "to our knowledge, first verified-compilation framework
to make a total-correctness contract non-vacuous against stack exhaustion by this conjunction"
(not merely "first with this combination"); "other abort channels remain". Do not say "first
stack analysis", "first verified compiler", "first verified stack bounds", "first OS stack
sizing", "no vacuous verdicts", "removes all aborts".

## §1 Introduction

- The attractive claim: verified executable with `total`/`never_panics`; read "no panics"
  without caveats.
- The hole, quoted: `THREAT_MODEL.md:15` and `THREAT_MODEL_DETAILS.md:21–27`.
- The formal witness (preview): `main` returns `0` in MIR, its compiled frame exceeds
  the stack; at the MIR layer `MayEndAs _ (aborted _) _ = Unit` makes `ensures status = 0`
  hold; at the executable layer `KeepsClaim` sees only an overflow (`overflowed`), which is
  not `exited`, so `ensures` is not demanded (first-actions §2; do not mix the two layers).
- Why this is not fixed by safety: the guarantee is about safety of returns; termination
  includes aborting halts; no statement forces one completed run. Formal distinction:
  partial correctness of returns, halting, and progress.
- Why other verifier statements don't already close it (short pointer to §8; don't overclaim
  there). Closest prior work is already strong on pieces: Quantitative CompCert (PLDI'14)
  proves source-inferred stack bounds through to x86 assembly with finite-stack semantics;
  Stack-Aware CompCert (POPL'19) preserves stack finiteness to a machine-like model;
  CakeML's space-cost semantics (OOPSLA'20) rules out OOM/stack exits from per-program
  bounds at machine code; CerCo predicts stack cost for 8051 object code; Atmosphere
  (KISV'23/SOSP'25) computes per-entry stack bounds and sizes CPU stacks at boot, with
  trusted analysis and boot. The delta is the *conjunction*: a contract logic that forbids
  stack aborts as outcomes, a shared weight table bound to a decidable certificate over the
  **final ELF bytes**, and a checked runtime handshake whose refusal is outside `main`'s
  contract. `related-work-notes.md` holds the capability table and exact wording.
- Contribution bullets: (1) diagnosis + witness; (2) resource-bounded claim semantics +
  proof obligations; (3) certified final-image stack accounting with untrusted analyzer /
  trusted small checker; (4) end-to-end Stack-Bounded Totality with explicit ledger and
  handshake; (5) prototype and evaluation E1–E10 including how many formerly vacuous programs
  are rejected and what remains residual.
- Preview of the answer: for sequential, statically laid-out programs with no reachable
  heap/table/type abort and with `may_panic = false`/no permitted `user_abort`
  (`NoResidualAbort(K,p)`), `K.total = some A`, and a feasible environment (effective claimed
  room `≥ B + E_rt + E_sig`, fair non-killed run, handshake ok), every fair non-killed run
  cannot stack-abort and ends `exited` with `ensures`; a completed run exists. Without the
  residual-abort guard the theorem still gives stack safety only.

## §2 Vacuity today

- Rattle architecture in one paragraph: contracts on MIR, `IsVerified`
  (`logic/guarantees/src/Verified.antt:50`) / `IsCorrect` (`Guarantee.antt:116`),
  `IsBuiltFrom` (`compiler/backend/codegen/specs/Program.antt:78–88`), `MeetsClaim`
  (`DETAILS.md §From a contract to the process`).
- Define `MayEndAs` outcomes; show `Unit` for `aborted _`; show `total` quantifies
  `Terminates` (every fair run halts). `Limit.DoesOnly` (no stack), `Fold.MayAbort/Allows`
  (no stack ban), `Machine.runs_out` sites.
- State Proposition (current guarantee is satisfiable by immediate overflow): formal object,
  assumptions, proof 5 lines. Include the MIR-level abstract version and the surface witness
  (large local array, surface syntax `[check]` until compiled; exact syntax in
  `witness-notes.md`).
- Safety vs progress corollary: the old verdict is still a safety verdict (no UB before
  abort if MIR faults excluded); what's missing is progress. Example consequences: wrong
  algorithm, a solver that never outputs, a library whose proof is "vacuous on overflow".
- Table of all five abort kinds and which are admitted by `ensures`/limits:
  user_abort (panic allowed only if may_panic), stack_overflow (always), heap_overflow
  (limit can ban), table_overflow (always, generic code), type_overflow (always, layout).
  This table is the "residual" map; it explains D1.

## §3 Resource-bounded claims and logic

- Instrumented machine `Runs_B` (frames + weight `w(f)`), StackFault, relation to trusted
  `Machine`; all four stack-exhaust sites treated as covered by weight; `for_tables` left as
  residual (decision D1).
- `Keep^B_K` definition (first-actions §3.2 / design-decisions); handling of killed runs and
  fair-run existence; partial vs total.
- `⊢_res^w p : K@B` judgment: symbolic in weight table `w`, closed arithmetic side
  conditions `Side(w, B, params)`, instantiation at `φ` (decision D5). This is the key to
  optimization independence.
- Ghost allowance `Allow(n)` (decision D4): definition, call rule `n ≥ w(g)`, callee gets
  `n − w(g)`, return restores, recursion closed by `Measure`; why not a constant numeral and
  why not linear credit/Cost.
- Function contracts: closed parameter-dependent budget where expressible, otherwise
  allowance-indexed clause; generic/trait propagation (E10 preview).
- Canonical budget syntax (P0 dependency): closed arithmetic, named parameters, weight
  symbols; no tactics; checked `ℕ` arithmetic (AnTT 32-bit wrap history).
- What `⊢_res` does and doesn't say: stack only; no heap, tables, types, threads; partial
  claims don't gain existence.

## §4 Split accounting

- Certificate format (first-actions §4.1): per-PC `rsp` offset invariants and ranges,
  function cost `φ(f) = max hi(pc)`, dynamic adjustments only path-bounded, call-site
  target sets (dyn/fn-ptr closure), stack-clash probe flags; optional fields for TLS/scope
  allocations.
- Analyzer untrusted; runs on final ELF; works across the repo's optimization levels
  (`Dev`, `-O3`, `--baseline`, `--whole-program`) by construction.
- Small checker: inputs (image bytes, cert, `φ` table); decidable; source proved in L2;
  rejects malformed/absent/probe-less certs; never sees analyzer logs.
- `IsBuiltFrom_φ` definition; `TableAgree`; existing `IsBuiltFrom` record unchanged,
  new relation composes.
- Trust story: checker source proved in Rattle/AnTT, but the checker binary used at build
  time is in the same trusted-bootstrap category as the compiler binary (`THREAT_MODEL.md`
  trusted base); say so in §8. Not a proof-free oracle.
- Why per-PC invariants rather than `S(f)=F(f)+max S(g)` (tail calls, red zone, outgoing
  arg areas, dynamic adjustments, indirect targets; the formula is intuition only).

## §5 Machine-model deltas

- The target: x86-64-v3 + Linux 6.18 model `CLAIM.md`; what is already assumed vs new.
- Already-known relevant assumptions (with anchors): L11 vDSO (`Settings.usual.vdsoStack`
  is 256 in the model; compiler assumes 4088 for the real vDSO, `DETAILS.md:46`;
  `CLAIM.md:258`), L13 stack within limit at start (line 264), L18 growth/pagingError
  (line 280), L20 program duties (282–290), U7 outside process can change stack limit
  (line 200), fairness (299–314), launch resources (THREAT_MODEL.md:38; DETAILS.md:58–59).
- **The runtime already implements a stack claim** (`runtime-notes.md`): `run_program` reads
  `getrlimit(RLIMIT_STACK)`, caps by memory/swap, probes the stack via `rt_sigprocmask(3,
  rbx, 0, 8)` in `claim_stack` (halving on refusal), sets `r15 = claimed_bottom + reserve`
  (`reserve = 4112`), and calls `main` through a thunk that checks `rsp` against `r15`;
  codegen prologues/routine calls also check `r15`. The paper's handshake therefore extends
  an existing protocol: add `main_stack_budget`/`main_runtime_reserve` to `RuntimeConfig`,
  compare the **effective claimed room after `claim_stack`** (raw `RLIMIT_STACK` alone is
  capped/halved) against `B + E_rt + E_sig` (`E_sig = 0` when no handlers are
  subscribed), and redirect the failure path from the
  current `Runtime::Overflow` breakpoint to `exit_group(H_fail)` before `main`. Both
  syscalls are already emitted/permitted (`IsAlwaysNeeded` includes `getrlimit`, `sysinfo`,
  `exit_group`, `rt_sigprocmask` arg0=3; `DETAILS.md:66`). No `mmap` switch for `main`.
  `E_rt` pulls from known constants: thunk 8, `reserve` 4112 (which already includes the
  runtime helper room below `r15` and the vDSO page; do not add 4088 separately),
  `ENTRY_BYTES` 16, `BYTES_ABOVE_PATH` 9216 (above verified `main` entry `rsp`); the exact
  accounting vs `r15` and verified `main` entry `rsp` is a new runtime-spec lemma
  ([check] `runtime-notes.md` §4.4).
- **Pre-main failure contract:** no exit status is reserved today (`main` returns any `u8`,
  `exit_group(rax)`), so `H_fail` is a new outcome convention, not a magic number; the
  theorem is conditioned on the handshake succeeding (design-decisions D2).
- New obligations:
  1. probe semantics for large straight-line `rsp` drops (`sub rsp imm ≥ 4096`) — not in
     CLAIM.md today; define and prove as a program duty analogous to L20;
  2. `E_sig` bound for subscribed handler frames + kernel signal frame; L12 currently says
     handler stack size is not checked strictly;
  3. preamble handshake: add an **effective claimed-room check after `claim_stack`**
     (not just `getrlimit`) comparing against `B + E_rt + E_sig`, and an `exit_group(H_fail)`
     on failure before `main`; runtime calls already in `NeedsCall`/`IsAlwaysNeeded`
     (`sysinfo`, `getrlimit`, `rt_sigprocmask` arg0=3, `rt_sigaction`, `exit_group`;
     DETAILS.md:66; `runtime-notes.md` §1–§2);
  4. root budget config fields `main_stack_budget`/`main_runtime_reserve` (D3), separate from
     `RuntimeConfig.stack_size` (Budget.antt:26–31).
- Environment ledger table (summary; full table in proof-obligations notes): effective
  claimed room after `claim_stack` ≥ `B + E_rt + E_sig`, RLIMIT_AS/commit/RAM+swap covering
  `B` bytes (not "B pages"), other process limit unchanged, no debugger/special files, no
  foreign code, signals regime, vDSO covered once through `reserve`, probe obligation,
  handshake ok, a fair non-killed run exists, external fatal kills handled per MeetsClaim.
- No mmap switch for `main` (keeps Linux-stack growth premise, avoids ABI/trusted startup
  growth).

## §6 Theorem 1 and proof

- Statement (first-actions §4.3 refined by proof-obligations): sequential subset (no reachable
  `spawn`, E25), `K.total = some A`, `NoResidualAbort(K,p)` for progress, symbolic
  `⊢_res^w` + `Side(φ,B,params)` build check, `TableAgree(φ,w,p)`, environment ledger with
  effective claimed room, handshake, killed runs per MeetsClaim. Without
  `NoResidualAbort` the theorem gives stack safety (`NoStackFault`/`NoStackAbort`) only.
- Corollaries: stack escape removed (stack-scoped, including explicit `abort stack_overflow`);
  non-vacuity of progress given satisfiable `requires`, feasible environment, fair run,
  `K.total = some A`, `NoResidualAbort`; specification consistency out of scope.
- Proof architecture diagram: MIR proof (`⊢_res^w` + Side) + instrumented machine (L1) + checker
  soundness (L2) + `IsBuiltFrom`/`MeetsClaim_φ` composition (L3) ⇒ Theorem.
- Proof sketch: L1 invariant (frames/Allow, no free restore entailment), induction; L2
  per-cluster lemmas (interval rsp invariant, abi, flow-sensitive probe, targets, vdso/signal,
  table agreement); L3 composition and handshake outcome.
- Trusted vs proved table (which definitions trusted in `semantics`, which lemmas in new
  libraries, which new model duties).
- Limit of non-vacuity: `requires` unsatisfiable, resource infeasible environment,
  `heap_overflow`/`table_overflow`/`type_overflow`/permitted `user_abort` residuals.

## §7 Evaluation

Summarize E1–E10 from `evaluation-plan.md` with the headline numbers filled by M3. Lead
with E2 (teeth) and E9 (precision) and E10 (interface) because they answer "does it work".
Include E6 certificate robustness across the repo's levels (`Dev`, `-O3`, `--baseline`,
`--whole-program`) and the symbolic-weight design (symbolic proof unchanged; `Side(φ,B,params)`
rechecked per build; failures are budget rejections, not bugs). `STACK-BOUNDED` manifest shown
as a figure.

## §8 Limitations and related work

Limitations (own up front):
- Stack only. `heap_overflow` (allocator-limited; P3.2), `table_overflow` (OPEN residual;
  generic code), `type_overflow`, permitted `user_abort` (`may_panic`), threads/spawn (P3.4),
  foreign code (P3.3).
- `heap_overflow`/`table_overflow`/`type_overflow`/permitted panic mean `total` can still be
  vacuous for generic/allocating/panicking code; progress requires `NoResidualAbort(K,p)`.
  Do not hide.
- Frontend trusted: source-to-MIR lowering and contract reading remain trusted (Phase 2);
  canonical budget syntax depends on P0; weight symbols check against P0 (D6).
- Machine model reality gap inherited from CLAIM.md; probe obligation added by us; vDSO
  code not proved; handler stacks not strictly checked; `CLAIM.md` assumes no debugger, no
  `/proc/self/mem`, etc.; external kills handled per MeetsClaim only.
- Checker binary/bootstrap trust same as compiler binary.
- Untrusted analyzer correctness does not matter for soundness, but analyzer bugs show up
  as rejected builds or missing coverage (E1/E9).
- Non-vacuity of progress excludes inconsistent preconditions, infeasible environments
  (claimed room too small -> handshake refuses; no claim), partial claims (needs
  `K.total = some A`), and residual aborts (needs `NoResidualAbort`).
- Empirical evaluation corpus limited (E9/E10); E8 observations only sampled inputs.

Related work: use `related-work-notes.md` (verified capability table). Frame the novelty as
the *conjunction*, not any ingredient: stack annotations, verified compilers, resource
analysis, translation validation, stack-usage analyzers all exist separately. Do not claim
first stack annotations/analysis (GCC/Clang/rustc flags, AbsInt StackAnalyzer), first
verified stack bounds source-to-machine-code (Quantitative CompCert reaches x86 asm;
Stack-Aware CompCert reaches MC; CakeML space cost reaches machine code; CerCo reaches 8051
object code), or first compile-time bound coupled to OS stack sizing (Atmosphere/CertiKOS;
trusted build steps, not a checked runtime handshake). Missing directly relevant prior work:
CompCertELF (OOPSLA'20) reaches verified ELF object files via a verified assembler but has
no stack budget/resource contract logic/handshake — cite it and keep the delta as the
conjunction. Defensible claim, hedged: "to our knowledge, the first verified-compilation
framework to make a total-correctness contract non-vacuous against stack exhaustion by (i) a
resource-extended judgment whose machine semantics treats stack exhaustion as a forbidden
terminal outcome, (ii) a per-function weight table bound to a decidable certificate checked
against the final executable's bytes (indirect-target closure, ABI entry offsets, probe
obligations), and (iii) a checked runtime stack-claim handshake (room from `getrlimit` plus
`claim_stack`, not raw `getrlimit`) whose failure sits outside every `main` contract."
Verify all citations before submission; `related-work-notes.md` marks unverified items
`[check]`.

Future: P3.2 heap budget/reserved arena; P3.4 threads/per-thread budgets/spawn sizes,
thread-local destructors, signal–thread interaction; P3.3 FFI boundary certificates;
bounded tables; P3.5 artifact and residual ledger.

## §9 Conclusion / artifact

One paragraph; artifact includes `STACK-BOUNDED` manifest, corpus harnesses E1–E10, proofs,
and residual-channel list. All claims trace to the theorem + manifest.

## Claims checklist (must / must not)

Must:
- "removes the stack-overflow escape hatch for the sequential stack-bounded fragment."
- "non-vacuity of progress given satisfiable requires, feasible environment, a fair run,
  `K.total = some A`, and `NoResidualAbort(K,p)`."
- "residual abort channels listed in the manifest."
- "to our knowledge, first verified-compilation framework to make a total-correctness
  contract non-vacuous against stack exhaustion by the (i)+(ii)+(iii) conjunction."

Must not:
- "all vacuity removed" / "total now guarantees progress for every program" (generic
  tables, type layout, heap, threads, FFI).
- "first stack analysis", "first verified resource analysis", "first translation validator".
- "the analyzer is verified" (it is untrusted; the small checker is proved).
- "every fair run including SIGKILL satisfies ensures" (external kills per MeetsClaim).
- "preamble failure satisfies the contract" (it does not; it is an observable refusal).
- "the runtime handshake is proved on real Linux" (it rests on the model and on bootstrap
  code, as stated in the ledger).
