# Hostile peer-review audit — "Closing the Escape Hatch"

**Working set audited:** `README.md`, `first-actions.md`, `design-decisions.md`,
`proof-obligations.md`, `paper-outline.md`, `m1-killgate.md`, `m1-status.md`,
`evaluation-plan.md`, `related-work-notes.md`, `STACK-BOUNDED.md`, plus the M1 AnTT
library under `m1/rattle/logic/stack/src/`.

**Simulation:** three reviewers, one pass each, no cross-talk. R1 is a PLDI/POPL
proof-and-compiler reviewer. R2 is a logic/type-theory reviewer. R3 is a systems/runtime
reviewer. Severity labels: **Kills** = the paper's central claim is unsupported or false as
written; **Major** = fixable, but the paper's shape or theorem statement must change;
**Rebuttable** = the authors have a defensible answer, a scope cut, or a wording fix.

**Ground truth caveat.** Where the audit cites a base-Rattle path (`Guarantee.antt`,
`Machine.antt`, `Fairness.antt`, `Program.antt`, `launch.rt`, `Reserve.antt`), the line
numbers are from the tree at `3237c14` as quoted in the working set; the working-set
file:line citations are the ones a reviewer can check in this repository.

---

## (a) Overall verdict and score estimate

The working set is a **careful, unusually honest design document with a real but small
mechanized core**. It is not a submittable research paper at PLDI, POPL or OOPSLA. The
central theorem is stated, not proved; the only mechanized link between the logic and a
machine is a one-directional projection that runs the wrong way for the composition; the
"checker" is a proof relation, not a checker; the "handshake" is proposed, not built; and
the loop case — the case that makes "total correctness" mean anything — is a three-trip
syntactic unrolling. The authors know most of this, and say so in `README.md:12–18` and
`m1-status.md:3–17`. But the abstract and title do not reflect it, and the M1 artifacts are
being asked to carry claims they cannot carry.

The idea is good. The diagnosis is genuine, the specification is the most valuable part,
and the toy library is real evidence of proof shape. The gap is between "we have a
specification and a toy" and "we have closed the escape hatch".

| Venue | Current working set | MVP-A: specification + mechanized core (~1 month) | MVP-B: core + `has_res` + checker (~4 months) | MVP-C: full x86/ELF + runtime + evaluation (~18 months) |
|---|---:|---:|---:|---:|
| POPL | 1 (strong reject) | 2 | 4 | 6 |
| PLDI | 2 (reject) | 3 | 4 | 7 |
| OOPSLA | 2 (reject) | 3 | 5 | 7 |
| CPP (Certified Programs and Proofs) | 3 (weak reject) | 5 | 7 | 8 |
| ITP | 3 (weak reject) | 5 | 6 | 8 |
| CAV | 2 (reject) | 4 | 6 | 7 |
| HATRA / Rust-verification workshop | 5 (weak accept) | 7 | 8 | 8 |

Reading the table: POPL/PLDI/OOPSLA reject on evidence, not on idea — the paper has neither
a proved end-to-end theorem nor an evaluation. CPP/ITP reward mechanization and
specification, so the toy is enough for a weak accept once the claims are fixed. CAV wants
a checker, which is the missing `Dec`. HATRA is the best fit for the diagnosis plus the core.

Scale: 1 = strong reject, 4 = borderline, 7 = strong accept. These are reviewer estimates
for the artifact as it stands, not for the idea. The "Current" column assumes only wording
fixes; the MVP columns assume the work listed in §(e). MVP-A is the recommended near-term
target.

**One-line diagnosis.** The design is ahead of the artifact, and the artifact is ahead of
the paper's claims only in honesty, not in coverage: the paper's abstract claims an
end-to-end result that the artifact explicitly disclaims.

---

## (b) Objections table, grouped by reviewer, ranked

### R1 — PLDI/POPL proof-and-compiler reviewer

| ID | Objection (one line) | Sev | Where it lands | Authors' strongest current counter | Concrete fix (effort) |
|---|---|---|---|---|---|
| R1-01 | Theorem 1 is stated, not proved: no `has_res`, no restricted T1 in AnTT; the only mechanized results are toy rules and threshold arithmetic. | Kills | `m1-status.md:56, 228–236, 357–363`; `README.md:12–17`; `paper-outline.md:11–13` | "This is a specification + partial mechanization; the toy proves the shapes and the arithmetic." | Prove `has_res` for P0 (3–6 w) and write the restricted T1 statement with named parameters (1 w); or reframe the paper as a specification paper (1 w). Acceptance test: a checked `has_res : ResProof T toy_w codeP0 K_toy B → Keep_B p toy_w K_toy B` for a defined `InToy`. |
| R1-02 | The simulation runs the wrong way: `project_step` proves decorated → MIR; L3 needs MIR (the actual `Explanation` run) → decorated, which is false for the static `exhausts` branch and is not proved. | Kills | `StackMachine.antt:163–222, 339–350`; `proof-obligations.md:67` (`L1.sim`), `:132` (`L3.cert`) | "`project_run` is the projection; L3's replay is future work and is exactly what L3.cert states." | Prove `L1.replay : (MIR run with no stack-exhaust step) + (Σw ≤ B at each call) → decorated run` and use it in L3 (3–6 w). Acceptance test: a P0 MIR run is replayed; a run that takes `exhausts` at `for_frame` is rejected. |
| R1-03 | `Runs_B`/`Keep_B` do not cover MIR's step repertoire: no `performs`, `calls_platform`, `violates`, `cleans_up`, `allocate_stack`, `find_thread_local`; clause 1 ("same system calls") is unstatable, and `Keep_B` is vacuous for any program whose fair run must take a missing step (e.g. a reachable `system_call`). | Kills | `StackMachine.antt:61–131`; `m1-killgate.md:74–82`; `proof-obligations.md:56–58, 19` | "`InToy` restricts `p` to the toy grammar; the toy needs only the seven cases." | Add inert constructors for the missing `StepBy` cases (frames/used unchanged), prove `lift_step`, and add a P4 with a `system_call`; or explicitly restrict the paper's `p` grammar (2–3 w). Acceptance test: a P4 trace with a `write` is in `Runs_B`. |
| R1-04 | `V` is a relation, not a checker: `Cert` is function-valued (infinite), `Valid` is a Prop, there is no `Dec`, no `Bytes` decode, and the word "decidable" is unsupported. | Major | `paper-outline.md:116`; `first-actions.md:416`; `Check.antt:30–34, 105–130`; `m1-status.md:342–344` | "`Valid` is the checker's specification; the executable checker and its `Dec` instance are future work." | Define a finite `Cert` (list of entries), `decode : Bytes → Option Cert`, `check : Cert → Bool`, and `check_sound : check c = true ↔ Valid c` (2–4 w). Acceptance test: the checker rejects N1 by computation, not by `¬ Valid`. |
| R1-05 | `TableAgree`, `Cover`, and `IsBuiltFrom_φ` are undefined; premise (ii) of Theorem 1 is a placeholder, and there is no `L2.agree`. | Major | `proof-obligations.md:128–131`; `STACK-BOUNDED.md:330–333`; `paper-outline.md:118–119` | "They are definitions to be given; the composition is standard." | Define all three, prove `L2.agree`, and add a `Cover(ρ, crates)` check (2–3 w). Acceptance test: a certificate whose `φ` disagrees with `w` on a reachable id is rejected. |
| R1-06 | L3's `Explanation` → instruction-stream gap: `has_cause` gives snapshot-level MIR runs, not instruction correspondence; clauses 1–2 are unproved. | Major | `proof-obligations.md:132`; `paper-outline.md:184–188` | "Use the model's case-1 correspondence via `RunsAs`/`is_defined`; the paper says so." | Prove the link, or weaken clause 1 to "the same `Explanation` trace" and state the gap (4–8 w). |
| R1-07 | `Side(w, B, params)` is not "closed arithmetic": it is a ∀-input formula and a constraint on `w`; there is no `Side` record and no symbolic theorem. | Major | `design-decisions.md:286–293`; `proof-obligations.md:16`; `p0-budget-interface.md:229–234` | "At instantiation `φ` is concrete, so the check is linear arithmetic; `∀ x` is an AnTT proof obligation." | Define the `Side` schema and prove `P0_sym`/`P2_sym` for arbitrary `w` (2–4 w). Acceptance test: the same proof term instantiates at two different `φ` tables. |
| R1-08 | The 96/112/`64+(x+1)·32`/104 thresholds are toy-only and under-count the return-address slot and alignment; they are not evidence for real bounds. | Major | `README.md:200`; `m1-killgate.md:273–278`; `proof-obligations.md:247` | "They are labelled toy numbers." | Label every occurrence as toy; add 8/16 bytes in the toy `call` and re-prove, or state the refinement (3 d). |
| R1-09 | The 25-premise ledger includes undefined premises (`E_sig`, `Handshake_ok`, `NoResidualAbort`, `Cover`), so T1 is a schema, not a checkable statement. | Major | `proof-obligations.md:182–210`; `first-actions.md:467–497` | "The explicit ledger is a contribution; every premise is named." | Add a definition/checker table for every premise and mark hypothesis vs. proved vs. checked (1 w). |
| R1-10 | `φ(f) = max hi(pc)` in the paper is wrong for red-zone/`[rsp+disp]` accesses; the design's own definition is the access-inclusive one. | Rebuttable | `paper-outline.md:110–111` vs. `proof-obligations.md:94` | "Outline shorthand; the design note is correct." | One-paragraph edit in §4; hours. |
| R1-11 | No alignment (`rsp mod 16`) in the toy; an ABI-violating callee can fault (`SIGSEGV`), which `MayEndAs faulted = ⊥` forbids. | Rebuttable | `Check.antt:86–97`; `proof-obligations.md:94` | "The toy ISA omits alignment; L2.abi is future work." | Add alignment to `δ`/`Valid` (1 w). |
| R1-12 | `K.total = some A` with `usual_assumptions` excludes I/O; the "total" fragment is pure-only, but the paper sells all `#[total]` programs. | Rebuttable | `Guarantee.antt:32–36` (base); `first-actions.md:110–119`; `paper-outline.md:60–65` | "The `total` corpus is pure; `never_panics` covers I/O programs." | State the purity/`Assumptions` restriction in §1 and §6 (1 d). |
| R1-13 | "Green" for M1 items 1/4 overstates: item 4's "N1 fixtures return false" is `¬ Valid`, not a checker; `valid_sound` is live-state only and not fault-free. | Rebuttable | `README.md:14–17, 160–172`; `m1-status.md:54, 57, 329–336` | "Green against the toy criterion; the notes say so." | Rename the statuses (`GREEN_TOY_RELATION`, `GREEN_LIVE_STATES_ONLY`) (hours). |
| R1-14 | `⊢_res` is not an extension of the existing `Logic` triples: `ResProof` carries no old `⊢` derivation, `L1.toLogic` is assumed, and there is no `Rule.Logic` instance; so `ensures`/`MeetsClaim` are not connected to the stack judgment. | Major | `proof-obligations.md:60, 70`; `STACK-BOUNDED.md:316`; `m1-status.md:191–196` | "`L1.toLogic` reuses `Guarantees.Proofs`; the stack component is separate and composes at L3." | Make `ResProof` carry the old `Logic` derivation (or a `Claim`/`Fold` component) and prove `L1.toLogic`; 2–4 w. |

### R2 — logic/type-theory reviewer

| ID | Objection (one line) | Sev | Where it lands | Authors' strongest current counter | Concrete fix (effort) |
|---|---|---|---|---|---|
| R2-01 | `ResProof.args` is a field, not an index; `Keep_B` quantifies `args` independently of `inv.arguments`; `has_res` cannot relate them, so the "∀ x" theorem is false as stated. | Kills | `ResJudge.antt:58–63`; `StackMachine.antt:278–295`; `m1-status.md:177–184` | "`P2 : (x) → …` is a family; `RequiresToy` bounds the root argument." | Index `ResProof` (and `RunB`) by `inv.arguments`, or make `Keep_B` quantify over `inv.arguments` only; prove `has_res` for P0/P2 (1–2 w). Acceptance test: the P2 theorem is unconditional in `args`. |
| R2-02 | `Allow` is epiphenomenal: `allow_spend` is `change` with an unused guard, `spend` is never consumed, and a restore entailment is derivable by `change`; "no free restore" is false as a property of the logic. | Kills | `Allow.antt:14, 23–27`; `ResJudge.antt:45`; `Toy.antt` (`spend` never consumed); `m1-killgate.md:171–181` | "The arithmetic is carried by the `n` index; `Allow` is the ghost for the paper's resource story; the type of `spend` pins the value." | Seal `Allow` (abstract resource; `change` not exported) or drop it and prove a no-increase metatheorem (2 w / 3 d). Acceptance test: `change` is not exported for `T_allow`, and the only `Allow`-eliminator is the call rule. |
| R2-03 | Loops are unmechanized: `Res` is inductive over finite trees; P1 is a three-trip unrolling; no `Leads`/`Measure`; unbounded loops have no derivation. | Kills | `Toy.antt:70–81`; `ResJudge.antt:39–41`; `m1-status.md:191–196, 382`; `m1-killgate.md:197` | "`Leading.Leads` is the design; finite loops suffice for the toy." | Define `Res` as a `Leads` derivation and prove P1's unrolling as an instance, or scope the paper to bounded loops (4–8 w). |
| R2-04 | `Keep_B` is not `Keep^B_K`: it omits `Effects`/`Allowed` and the partial-claim `ensures` clause; it is vacuous for `args` not matching `RequiresToy`. | Major | `StackMachine.antt:285–295` vs. `first-actions.md:352–359` / `proof-obligations.md:58` | "`Effects` is vacuous in the toy (no world steps); the partial case is vacuous because `K.total = some`." | Add the missing conjuncts and prove them; make `args` the invocation's (1 w). |
| R2-05 | `d_reserve` accepts any `Room` with no charge, including `for_scope`/`for_tables`; it is unsound for dynamic stack and contradicts the design ("`for_tables` absent"). | Major | `ResJudge.antt:36–38`; `m1-killgate.md:185`; `proof-obligations.md:56, 69` (`H_dynstack`) | "The toy excludes `for_scope`; `H_dynstack` is an explicit hypothesis." | Split `d_scope` from `d_reserve`, add a credit and a `stack_fault` at the dynamic sites (2–3 w). |
| R2-06 | No positivity/coverage of `w`: `toy_w _ = 0`; a call to an unknown id is free; `Cover`/`TableAgree` are undefined. | Major | `Toy.antt:50–57`; `ResJudge.antt:33–48`; `proof-obligations.md:102` | "`TableAgree`/`Cover` handle the real system; the toy uses ids 0–5." | Add `Cover(w,p)` with `∀ f ∈ Reach(p). 0 < w f` and `w f ≥ frame_min`; prove it for `toy_w` (2 d). |
| R2-07 | `Res` has no abort rules; `⊢_res` cannot type `may_panic = true`; the residual channels are non-derivations, not residuals; `NoResidualAbort` is unformalized. | Major | `ResJudge.antt:35–48`; `proof-obligations.md:23, 208`; `design-decisions.md:30–35` | "The fragment is abort-free; the real logic adds the residual rules." | Add `d_abort` guarded by `K.may_panic`; define `NoResidualAbort` as a judgment (2–4 w). |
| R2-08 | `FairB` is not `IsFair`; `project_run` gives a `Run`-shaped `ErasedRun` but no `IsFair`/`Settles`/`may_block`, so `Terminates`/`Meets` cannot be applied. | Major | `StackMachine.antt:246–263, 335–350`; `m1-status.md:98–110`; base `Fairness.antt:26–28, 78–100` | "The toy fairness is a token; L3 will transfer it." | Prove `FairB → IsFair` for the single-thread, no-write case and add `Settles` (1–2 w). |
| R2-09 | `Res` is a whole-program predicate over a `CodeTable`, not a modular judgment; `⊢_res^w p` is a type error until `code_of : Program → CodeTable` is defined. | Major | `ResJudge.antt:28–29`; `m1-status.md:228–230`; `m1-killgate.md:18` | "`InToy`/`code_of` is future work; the shape is right." | Define `code_of` from `enter`/`program.functions`, prove `InToy`, or rename the judgment to "code-table judgment" (2–4 w). |
| R2-10 | `Claim {0,0}` universe restriction; real claims can be higher and the logic's universe polymorphism is untested. | Minor | `ResJudge.antt:58–59`; `Toy.antt:60` | "AnTT universe plumbing; routine." | Universe-polymorphic `ResProof` (1 w). |
| R2-11 | `d_choose` for `arity = ω` requires a choice for every `ℕ`; a real loop/world choice has no finite derivation. | Minor | `ResJudge.antt:39–41`; `Toy.antt:71–72` | "The toy uses `fin`; `ω` is out of the subset." | Fold into R2-03 (`Leads`). |
| R2-12 | `T_allow` is a section parameter; no concrete `Resources` instance; the hard integration was assumed away. | Rebuttable | `Allow.antt:16`; `ResJudge.antt:31`; `m1-status.md:383, 407` | "`RattleSep.Proofs.Model.build_model` exists; no trusted edits were needed." | Build the concrete instance and compose with `Rule.Logic` (3–6 w). |
| R2-13 | `Keep_B`'s total clause is not derivable from `Res` for infinite call trees; `Res`'s well-foundedness is the only termination argument; loops need a measure. | Rebuttable | `StackMachine.antt:293–295`; `ResJudge.antt` (no measure) | "`Res` is inductive, so an inhabited derivation implies a well-founded call tree; `L1.toLogic` supplies termination." | Split safety and termination in `Keep_B`; prove the termination part from `Res` or `Measure` (2–4 w). |
| R2-14 | `P2_need` is per-call, not per-program; the conditional `P2_threshold_args` is not a threshold theorem. | Rebuttable | `Toy.antt:467–500`; `m1-status.md:177–184` | "The conditional form is the available one; the design fix is known." | Same as R2-01 (index `args`); 3 d after the refactor. |
| R2-15 | Symbolic vs. concrete: `w` is only a parameter; every theorem is instantiated at `toy_w`; there is no theorem `(w) → Side → ResProof w`, so D5's optimization-independence story is untested. | Major | `Toy.antt:143–262` (all `toy_w`); `p0-budget-interface.md:229–234`; `design-decisions.md:286–293` | "The shapes are symbolic; instantiation is L1's job." | Prove `P0_sym`/`P3_sym` for arbitrary `w` with a `Side` record (2–3 w). |

### R3 — systems/runtime reviewer

| ID | Objection (one line) | Sev | Where it lands | Authors' strongest current counter | Concrete fix (effort) |
|---|---|---|---|---|---|
| R3-01 | The handshake checks a limit, not memory: `pick_most` uses total mem+swap, `claim_stack` probes one page, and OOM/overcommit/cgroup can kill or refuse later; E7 is not checked by the runtime. | Kills | `runtime-notes.md:16–22, 40–42`; `design-decisions.md:116–171`; `proof-obligations.md:192, 200` | "The theorem conditions on E7/E15 and non-killed runs; the handshake is a limit check." | Add a free-memory/cgroup check, or state the limitation in the abstract and §5; measure (2–4 w). |
| R3-02 | The vDSO 4088 is not covered by `reserve` for a user-code `clock_gettime` at depth: `reserve` is below `r15`, user code runs above it, so a verified call can consume 4088 uncharged bytes. | Kills | `proof-obligations.md:100` (E10); `runtime-notes.md:15, 42`; `design-decisions.md:163–171` | "The vDSO call is pre-main (`record_clock`); `try_clock` is the later path." (The counter is wrong for the later path.) | Charge a 4096-byte pseudo-frame at every user `clock_gettime`, or route it through the reserve (1–3 w). Acceptance test: a `clock_gettime` at depth with `B = max depth` overflows unless 4096 is charged. |
| R3-03 | `E_rt` is asserted, not measured: `StartAll`/`make_tables`/`fill_in_pointers`/`rt_sigaction` frames are unknown; `BYTES_ABOVE_PATH` is above entry (a category error); the default `B = 8 MiB` plus `E_rt` cannot fit a default 8 MiB rlimit. | Major | `runtime-notes.md:21–22, 30, 42`; `design-decisions.md:163–171, 178–179`; `STACK-BOUNDED.md:383–392` | "`E_rt` is a proposal with a `[check]` algebra; the default is a policy proposal." | Measure `rsp` at `main` entry; define `E_rt` below entry; fix the default to `rlimit − E_rt − E_sig` (2–3 w). |
| R3-04 | The `rt_sigprocmask(3, …)` probe relies on `copy_from_user` happening before `how` validation; this is not a documented ABI, and a kernel reorder makes the probe a no-op; `-EFAULT`/`-EINVAL` are conflated. | Major | `runtime-notes.md:19, 40`; base `launch.rt:35, 197–200` | "The base runtime proof models the probe (`specs/Launch.antt:94–127`)." | Add a `ProbeContract` premise and a runtime test; or use `mincore`/`msync` (1 w). |
| R3-05 | Signal handlers: `E_sig` is one frame, not a nesting depth; `rt_sigaction` is allowed by a `none` limit; handler stack is unchecked (`CLAIM.md` L12); `sigaltstack` is excluded but not forbidden. | Major | `proof-obligations.md:100, 196` (E11); `design-decisions.md:156–157, 171–172` | "The fragment excludes handlers; `E_sig = 0` when none is subscribed." | Define `E_sig = depth × frame`, or add a syntactic no-handler side condition (1–2 w). |
| R3-06 | `clone`/`fork`/`execve` via `system_call` bypass the no-spawn premise; `K.limit` is not required to forbid them; E25 is only a syntactic `spawn` exclusion. | Major | `proof-obligations.md:210` (E25); `design-decisions.md:33`; base `Machine.antt:135–150` | "`K.limit` can forbid them; E13's seccomp filter covers the usual calls." | Define `NoSpawn(p,K)` with `K.limit` forbidding the process-creating calls (1 w). |
| R3-07 | The certificate is over file bytes, but the executed image includes kernel relocations/IFUNC; there is no `NoCodeRelocs`/base-invariance lemma; preamble and checker are trusted, so "checked handshake" is overstated. | Major | `proof-obligations.md:178`; `paper-outline.md:120–122, 217`; base `DETAILS.md:98–104` | "Static-pie, no interpreter, only relative relocations; `IsBuiltFrom` already assumes loadability." | Classify relocations, prove base-invariance, and add `NoCodeRelocs(E)` to `V` (2–3 w). |
| R3-08 | `B + E_rt + E_sig` can overflow `u64`; `B_root` is user config; no well-formedness check. | Rebuttable | `design-decisions.md:173–181`; `STACK-BOUNDED.md:376–380` | "Config is trusted; use saturating arithmetic." | Build-time well-formedness `B_root + E_rt + E_sig < 2^64` and saturating add (1 d). |
| R3-09 | `H_fail` is indistinguishable from a legal `u8` return; the "no vacuous success" story is not observable; a `main` returning the same status is legal. | Rebuttable | `design-decisions.md:93–112`; `runtime-notes.md:49–54` | "H1 puts the refusal outside the claim; a diagnostic line helps." | State the limitation; use a stderr marker/`always` clause, not a status (1 d). |
| R3-10 | `RLIMIT_STACK` can be lowered by another process after the check; "throughout" is point-in-time. | Rebuttable | `proof-obligations.md:191` (E6), `:200` (E15); `design-decisions.md:84–85` | "U7/E6 state it; killed/refused runs are outside the claim." | Weaken the wording; add `prlimit64` to the excluded calls/seccomp (3 d). |
| R3-11 | `MAP_GROWSDOWN`/`mprotect` on the own stack/`sigaltstack` are not forbidden; out of scope, but the "no fault" conclusion is inherited from the base. | Rebuttable | E11/E12 in `proof-obligations.md:196–200`; base `DETAILS.md:60–64` | "Threat model; the base theorem already assumes them." | State in §8 (hours). |
| R3-12 | `claim_stack` can be fooled by a pre-existing mapping below the stack; there is no check that the probed page is stack; it relies on `CLAIM.md` L13/`stack_guard_gap`. | Rebuttable | `proof-obligations.md:190` (E5); `runtime-notes.md:19` | "L13's `mmap_base` gap is the model's premise." | `mincore`/maps check, or state L13 (1–2 w). |
| R3-13 | `r15` checks are only at prologue/routine calls; dynamic `for_scope`/`allocate_stack` may move `rsp` below `r15` without a check; the certificate is the only defense, and it is a toy. | Rebuttable | `runtime-notes.md:29`; `design-decisions.md:151–161`; `proof-obligations.md:98` | "The certificate's `φ`/probe covers it; runtime checks are a second line." | Add `r15` checks for dynamic adjustments, or prove the certificate covers them (1–2 w). |
| R3-14 | TLS/dtors/constructors: `cleans_up` (thread-local cleanup on return) is a `StepBy` case absent from `StackStep`; `.init_array`/`StartAll` constructors run before `main` and are not in `E_rt`; `exit_group` bypasses dtors but not constructors. | Major | `proof-obligations.md:56–58`; `runtime-notes.md:21–22`; base `Machine.antt:129–133`; `DETAILS.md:98–104` | "The toy has no TLS; the runtime is static-pie and its constructors are bounded by `E_rt`." | Add `E_ctor`/`E_tls` to `E_rt` and measure, or exclude TLS/constructors syntactically (1–2 w). |

---

## (c) Detailed top-10 objections with fixes

### 1. R1-01 — Theorem 1 is not proved, and `has_res` is the missing link

**Objection.** `Theorem 1` (`first-actions.md:467–497`, `proof-obligations.md:13–23`) is a
specification with 25 premises. The M1 artifacts contain no `has_res`, no `InToy`, no
concrete toy `Program`, no `Program ↔ CodeTable` relation, and no restricted T1 statement
(`m1-status.md:56, 228–236, 357–363`). The `README` is explicit that M1 is not green
(`README.md:12–18`), but the abstract says "we show … and close it" (`paper-outline.md:11–13`).

**Why it is killing.** A PLDI/POPL reviewer reads the abstract, then looks for the theorem.
The theorem is a named "Theorem 1" in the paper outline, but its proof is a decomposition
(`L1/L2/L3`) with every central lemma marked "to build" / "OBLIGATION"
(`STACK-BOUNDED.md:303–347`). The only checked soundness statements are
`project_step`/`project_run` (a projection, not the link) and `valid_sound` (a toy L2
invariant that does not connect to `Keep_B`). A paper whose headline theorem is a plan is
a specification paper, not a result paper.

**Strongest current counter.** "The contribution is the specification, the obligation
ledger, and the mechanized core; the toy proves the shapes, and the paper says what
remains." That is a defensible CPP/ITP paper, but not the paper the abstract promises.

**Fix.** Two options. (a) Prove `has_res` for P0 only: define `InToy` (or a concrete toy
`Program`), relate `CodeTable` to `Program` via `enter`, reconcile `Starts_B`'s empty
frames with `ResProof.entry_le`, and prove `Keep_B`. This is 3–6 weeks if the `CodeTable`
relation is kept simple. (b) Reframe: rename "Theorem 1" to "Specification S1 (target
theorem)", move the 25-premise ledger to §3, and make the toy the contribution. This is
1 week and is the recommended near-term move. Acceptance test for (a): a checked
`has_res` for P0 and a checked `¬ ResProof … B` for `B = 95`.

### 2. R1-02 — The simulation direction is wrong for the composition

**Objection.** `project_step` (`StackMachine.antt:163–222`) maps a decorated step to a
trusted MIR step. `project_run` (`:339–350`) maps a fault-free decorated run to an
`ErasedRun`. L3 needs the opposite: given the actual MIR `Explanation` run of the
executable (`RunsWell.has_cause`, `proof-obligations.md:132`), produce a decorated run
whose `used` is the weighted sum and whose calls satisfy `used + w ≤ B`. That direction is
false in general: a MIR run may take `StepBy.exhausts` at `for_frame` (the static
`runs_out` at `Machine.antt:59`), and the decorated machine has no `exhausts` constructor.
The paper's `L1.sim` is the easy direction; `L3.cert` assumes the hard one.

**Why it is killing.** The whole point is to rule out the executable's overflow. The
projection only says "decorated steps are MIR steps"; it does not say "the executable's MIR
run is a decorated run". Without a replay/decorate lemma, `Keep_B` (a universal over
decorated runs) does not constrain the executable's run. This is the theorem's central gap,
not a detail.

**Strongest current counter.** "The executable's `r15` check and the certificate ensure the
MIR run never takes the `exhausts` branch; L3.cert composes this." True in outline, but the
lemma is not stated: the certificate bounds the *code's* frame, not the *MIR* run's choice
of the static `exhausts` branch; the two are related only by the `Explanation`/`RunsAs`
correspondence, which is the L3 gap (`proof-obligations.md:132`).

**Fix.** State and prove `L1.replay`:

```
replay : (r : MIR run from start) → (no stack-exhaust step in r)
       → (∀ call sites in r, Σ w ≤ B) → (decorated run with used = Σ w)
```

The proof is by induction on the MIR run; the call case uses `L2.rsp`/the certificate for
`Σ w ≤ B`; the `reserves`/`return`/`halt` cases are direct. Then L3.cert uses `replay` on
the `Explanation` run, and the no-exhaust premise is discharged by the certificate plus
`r15`. Effort: 3–6 weeks; the hard part is the `Explanation` → MIR-run extraction, which is
R1-06.

### 3. R1-03 — `Runs_B`/`Keep_B` do not cover MIR; clause 1 is unstatable

**Objection.** `StackStep` has seven constructors: `chooses`, `reserves`, `calls`,
`calls_fault`, `returns`, `halts`, `table_exhausts` (`StackMachine.antt:61–131`). MIR's
`StepBy` also has `performs`, `violates`, `calls_platform`, `misuses_platform`, `exhausts`,
`cleans_up`, `spawns`, `spawn_fails` (`Machine.antt:79–150`). The missing ones are not
"ordinary steps carried unchanged" as `proof-obligations.md:56–58` claims. Consequence:
a program with a `system_call`/`on_world` step has no decorated step, so its decorated run
is stuck; `FairB` (`StackMachine.antt:246–263`) then fails eventually, so there is no
`Runs_B` and `Keep_B` holds vacuously. Clause 1 of T1 ("makes the same system calls as a
matching run in `Runs_B`", `proof-obligations.md:19`) is therefore not just unproved, it is
unstatable: `Runs_B` has no system calls. The same applies to `cleans_up` (TLS/drop) and to
`allocate_stack`/`find_thread_local`.

**Why it is killing.** The theorem's conclusion is supposed to be about the executable,
which does make system calls. A specification that is vacuous for every program with I/O is
not a specification of the executable fragment. The toy's exclusion is fine for M1, but the
paper's `Runs_B` definition claims to be the general one; it is not.

**Strongest current counter.** "`InToy` restricts `p`; the paper's theorem is for the
sequential, no-I/O fragment, and the toy only needs the seven cases." Then the paper must
say the fragment has no `system_call`/`on_world`/TLS, and drop clause 1. The current text
says "ordinary steps, world calls, atomics, faults, spawn-refusals take the MIR rule
unchanged" (`proof-obligations.md:56`), which is false of the artifact and unsupported by
any rule in the paper.

**Fix.** Add inert constructors for `performs`, `calls_platform`, `violates`, `cleans_up`
(frames/used unchanged), and a `lift_step` lemma for all non-stack-exhaust MIR steps. Add a
P4 case with one `system_call` and prove `Keep_B` non-vacuously. Effort: 2–3 weeks. If the
fragment is cut instead, rewrite `Runs_B` to say "no `on_world`/`system_call`/`allocate_stack`/
`find_thread_local`/`cleans_up` in `p`" and remove clause 1.

### 4. R2-01 — `ResProof.args` is a field, not an index; the ∀-input theorem is false

**Objection.** `ResProof` (`ResJudge.antt:58–63`) has `args : List Value` as a field of a
record whose type does not mention `args`. `Keep_B` (`StackMachine.antt:285–295`) quantifies
`(inv : Invocation) (args : List Value)` and `RequiresToy inv args`, where `inv` carries its
own `arguments`; `Runs_B` (`:252–263`) only sees `inv`. The two `args` are unrelated. A
proof object stores one argument list; `Keep_B` demands the property for every `args` that
satisfies the predicate, including arguments the proof object never covered. For P2, the
only threshold theorem is conditional on `p.args ≡ [int u8 (pos x)]`
(`P2_threshold_args`, `Toy.antt:489`); an arbitrary `p.args` gives no bound, and `has_res`
cannot extract the correspondence from the type.

**Why it is killing.** The paper's T1 is "for every input `x ⊨ requires`". The artifact is a
per-input proof object with an unconstrained field. This is not a missing arithmetic lemma;
it is a type-level design error. The authors record it as a "design limitation"
(`m1-status.md:177–184`), but it blocks the ∀-input theorem, not just the unconditional P2
threshold.

**Strongest current counter.** "`P2 : (x) → x < 256 → … → ResProof …` is a family of
proofs indexed by `x`; `RequiresToy` bounds the root argument." True, but the family is
not connected to `Keep_B`'s `args`; a `ResProof` for `x = 3` is the same type as one for
`x = 7`, so the type does not say which input it covers.

**Fix.** Make `args` an index: `ResProof (args : List Value) w code K B`, or make `RunB`
take `args` and define `Keep_B` over `inv.arguments` only. Then `P2 : (x) → … → ResProof
[ int u8 (pos x) ] …` and `has_res` can pattern-match the run's invocation. Effort: 1–2
weeks, mostly mechanical changes to `Toy.antt`'s proofs. Acceptance test: an unconditional
`P2_threshold : ResProof args … B → 64 + (x+1)·32 ≤ B` with `args = [x]`.

### 5. R2-02 — `Allow` is decorative; `change` makes the "no free restore" claim false

**Objection.** `Allow T n = variable T 0 whole n` (`Allow.antt:18–19`) is a Rattle ghost
variable. `allow_spend` is proved by `change T 0 m (m - w)` (`Allow.antt:27`); the guard
`w ≤ m` is a hypothesis that the proof term does not use. `change` is imported from
`RattleSep.Ghost` (`Allow.antt:14`), so any client can derive `Allow (n−w) ⊢ upd (Allow n)`
by `change T 0 (n−w) n`. The paper's "there is no free restore entailment" is therefore a
statement about the library's exported lemmas, not about the logic. Worse, the `spend`
field of `d_call` (`ResJudge.antt:45`) is never consumed anywhere in `Toy.antt`: the
allowance cell has no effect on any threshold. All thresholds come from the pure `ℕ` index
`n` and the `le` premise.

**Why it is killing.** The `Allow` cell is the paper's answer to "why can't you inflate the
budget?" (`first-actions.md:437–455`, `design-decisions.md:218–239`). If the cell is not
load-bearing and `change` is open, the answer is "because we don't write the bad lemma",
which is not a soundness argument.

**Strongest current counter.** "The arithmetic is in `n`; the cell is the ghost that makes
the resource story; `spend`'s type pins the post-value, so a client cannot change it to a
different value at that point." The type pins the *value of the cell* after the spend, but
not the *derivation*; `change` is exactly how the type is inhabited, and the guard is
unused.

**Fix.** Either (a) seal `Allow`: make it an abstract resource whose only eliminator is the
call rule, with no exported `change`; this is 2 weeks of library work and composition with
`Resources`; or (b) drop `Allow` and present `⊢_res` honestly as an index-passing calculus
(`n` decreases at calls, no increase along a path), with a metatheorem "no derivation
increases `n`". Option (b) is 3 days and matches the artifact. If the paper keeps the ghost,
it must prove "no `change`-based restore is derivable in the fragment" — which is false as
long as `change` is importable.

### 6. R2-03 — Loops are unmechanized, and `Res` is the wrong shape for them

**Objection.** `Res` is an inductive data type indexed by a finite body tree
(`ResJudge.antt:33–48`). P1 is three syntactic unrollings of `loop_step` (`Toy.antt:70–81`);
there is no `Leading.Leads`, no `Measure`, and no `α : ℕ → Measure`. A real `Tree.iterate`
loop is infinite, so `Res` (an inductive derivation) is uninhabited for it. The design says
the loop case will use `Leading.Leads` (`m1-killgate.md:197`), but the artifact explicitly
avoids it (`m1-status.md:191–196, 382`). The paper's §3 sells "loop/least-fold" as if it
were designed and checked; it is neither.

**Why it is killing for the "total correctness" claim.** Most terminating programs have
loops. A logic that can only type finite unrollings is a bounded-loop logic; it does not
establish the paper's headline. The toy's P1 is a *shape* test, not a loop test.

**Strongest current counter.** "`Leading.Leads` is the intended general rule; the toy's
finite cases are enough to validate the call/return/choice shapes." The call/return shapes
are validated; the loop shape is not, and `Res`'s type would have to change (a `Leads`
derivation over states, not a structural recursion over a tree).

**Fix.** Define `Res` as a `Leads` derivation over `(code, g, n, tree)` with
`by_step`/`by_way_of`/`by_cases`, or add a `ResLeads` layer and prove P1's unrolling as an
instance. This is 4–8 weeks and is the real M2 work. If not done, scope the paper to
"bounded loops with a static trip count" and say so in the abstract.

### 7. R1-04 — `V` is not a checker; "decidable" is unsupported

**Objection.** `Cert` (`Check.antt:30–34`) is a record of total functions
`FunctionId → …`, i.e., an infinite object; `Valid` (`:105–130`) is a record of
propositions over `get_elem?`, not a boolean; there is no `decode : Bytes → Option Cert`,
no `check : Cert → Bool`, and no `Dec (Valid …)`. `N1_rejected : ¬ Valid …`
(`:168`) is a proof of non-validity, not a checker returning false. `m1-status.md:342–344`
admits `Valid` is not a decidable boolean `check` function. Yet the abstract says "a small
checker validates" (`paper-outline.md:14–16`) and §4 says "decidable"
(`paper-outline.md:116`).

**Why it is major.** The untrusted-analyzer/checked-checker architecture is one of the
paper's three pillars. A relation is a specification of a checker; the paper needs the
checker, or it must stop calling it one. The E3 mutation-testing plan (`evaluation-plan.md:130–159`)
cannot be run against a proof relation.

**Strongest current counter.** "`Valid` is the checker spec; the executable checker is a
small refinement and its soundness is `Valid`." That is true only if the refinement is
proved; no such theorem exists.

**Fix.** Define a finite certificate (a sorted list of entries), a decoder from the image
bytes, and a boolean `check`; prove `check c = true ↔ Valid c` and a `Dec` instance. The
toy ISA makes this tractable: 2–4 weeks. Acceptance test: `N1` is rejected by `check`
evaluating to `false`, not by a proof of `⊥`.

### 8. R3-01 — The handshake checks a limit, not memory

**Objection.** `pick_most` sets `r14 = total memory + total swap` (`runtime-notes.md:16`,
base `launch.rt:116–118`), not free/available memory; `pick_sizes` caps the claim at
`r14`; `claim_stack` probes one page at the bottom and halves on refusal
(`runtime-notes.md:19`). A successful probe proves the limit region is growable *at that
page*, not that the pages are backed. Under overcommit, a cgroup memory limit, or memory
pressure, later touches can be OOM-killed (an external fatal signal) or fail. The theorem's
E7 premise (`proof-obligations.md:192`) says "RLIMIT_AS/commit/RAM+swap allow memory
covering B bytes"; the handshake does not check it, and `sysinfo` total ≠ available. So
`Handshake_ok` can hold while the run is killed, and the abstract's "confirms the effective
claimed stack room covers that budget" (`paper-outline.md:18–19`) is not what the runtime
checks.

**Why it is killing.** The handshake is one of the three contributions. If it checks a
different predicate than the theorem's premise, the "three linked pieces" story is broken:
the theorem assumes E7, the runtime checks E6 only, and the user sees a successful
handshake then an OOM kill.

**Strongest current counter.** "The theorem is conditioned on E7 and on a non-killed run;
the handshake is a limit check, and the ledger owns the memory premise." That is coherent,
but then the abstract and §5 must say "the handshake checks the limit; memory availability
is an environment premise", and the `Handshake_ok` definition must not be presented as
covering `B` bytes of memory.

**Fix.** Either add a free-memory check (`sysinfo.freeram + bufferram + freeswap`, with a
margin; or a cgroup v2 `memory.max` read, which adds an `open`/`read` syscall and breaks
`new_syscalls: []`), or weaken the claim. The former is 2–4 weeks and needs a new syscall
budget; the latter is 1 day of wording. Acceptance test: under `ulimit -v` and a cgroup
limit, the handshake refuses (or the paper says it may not).

### 9. R3-02 — The vDSO 4088 is not covered by `reserve` for user-code calls

**Objection.** The paper counts the vDSO's 4088 caller bytes through the runtime's
`reserve = 4112` (`proof-obligations.md:100`, `design-decisions.md:163–171`,
`runtime-notes.md:42`). But `reserve` is the region `[claimed_bottom, r15)` *below* the
compiler-visible stack limit; user code runs *above* `r15`. `try_clock` does
`Lea rsp, -8; CallIndirect; Lea rsp, +8` (`runtime-notes.md:15`) on the *caller's* stack,
so a `clock_gettime` call from user code at depth uses up to 4088 bytes below the user's
`rsp`, which is not in `reserve` and is not charged to any `φ(f)`. The certificate's `φ`
for the calling function does not include the vDSO frame. A verified `total` program that
reads the clock at depth can therefore overflow by ~4 KiB beyond `Σφ ≤ B`.

**Why it is killing.** It is a concrete, uncharged 4088-byte frame in the common path
(any program that reads the clock), and the paper's own accounting explicitly says "do not
add 4088 again" (`design-decisions.md:165–167`). The advice is right for the pre-main
`record_clock`; it is wrong for the later `try_clock` path.

**Strongest current counter.** "The vDSO call happens only in the preamble; `record_clock`
is before `main`." `runtime-notes.md:15` distinguishes `record_clock` (pre-main) from
`try_clock` (later clock-read path); the later path is the one that matters, and the notes
say so.

**Fix.** Charge a 4096-byte pseudo-frame at every user `clock_gettime` call site: add a
`vDSO` weight to the call rule (the callee is a runtime routine, not a MIR function), or
route the clock read through a stub that switches to the reserve (not possible without a
stack switch). The former is 1–3 weeks: a new `Builtin`/`Room` weight and a `Res` rule.
Acceptance test: a program whose `B` is exactly `Σφ` and which calls `clock_gettime` at
max depth must be rejected unless 4096 is charged.

### 10. R3-03 — `E_rt` is asserted, not measured; the default budget cannot fit the default rlimit

**Objection.** `E_rt` is composed from constants: thunk 8, `reserve` 4112, `ENTRY_BYTES`
16, `BYTES_ABOVE_PATH` 9216 (`design-decisions.md:163–171`, `runtime-notes.md:42`). Three
problems. (i) `BYTES_ABOVE_PATH` is the initial-stack slack *above* the verified `main`
entry `rsp` (`runtime-notes.md:12, 30`); including it in a threshold for room *below*
entry is a category error (it is conservative, but it shows the algebra is not pinned).
(ii) `StartAll` calls `Runtime::Table(routine::START)` items and `make_tables` before
`main` (`runtime-notes.md:21–22`); their frames are not in the 8/4112/16 constants. "Runtime
helpers below `r15` use ≤16 bytes, or a clock page" (`runtime-notes.md:42`) is asserted,
not measured; one `make_tables` loop with a 64-byte frame invalidates the threshold.
(iii) The proposed default `B_root = 8 MiB` (`design-decisions.md:178–179`,
`STACK-BOUNDED.md:392`) plus `E_rt` (~13 KiB) exceeds a default 8 MiB `RLIMIT_STACK`
(8,388,608 bytes); the handshake would refuse every default build. The docs' own "usable
room above `r15` ≈ `round_down(r12) − 4096 − reserve`" (`runtime-notes.md:30`) already says
`B` must be below the rlimit by more than `E_rt`.

**Why it is major.** The handshake threshold is the one number that decides whether the
paper's default configuration works. As written, it is either wrong (category error) or
unusable (default refusal). A systems reviewer will run `ulimit -s 8192` and the default
build and see a refusal.

**Strongest current counter.** "`E_rt` is a proposal with a `[check]` algebra; the default
is a policy proposal, not a theorem." The `[check]` is doing too much work: the paper's
`Theorem 1` uses `E_rt` as a premise, so it must be defined, not just proposed.

**Fix.** Measure: instrument `rsp` at `main` entry and at the handshake point on a real
binary with `StartAll`/clock, and record `entry_main_rsp − r15`; define `E_rt` as the
measured max plus a margin, below entry (drop `BYTES_ABOVE_PATH`). Set the default
`B_root = rlimit − E_rt − E_sig` (or 8 MiB − 64 KiB) and document that `B_root` is not the
rlimit. Effort: 2–3 weeks. Acceptance test: a default build with `ulimit -s 8192` passes
the handshake; `B = 8 MiB` refuses with a diagnostic naming the actual room.

**Near-misses (11–13).** R2-04 (`Keep_B` omits `Effects`/`Allowed` and the partial clause)
and R2-07 (no abort rules; `NoResidualAbort` unformalized) are the next two: they are
"major" because they change the definition, not just the proof. R1-06 (`Explanation` gap)
and R1-14 (`⊢_res` is not an extension of the old `Logic`; `L1.toLogic` is assumed) are the
next: they are the technical content of R1-02's fix. R2-15 (symbolic `w` untested) and
R3-14 (TLS/constructors) are the ones a reviewer will raise after the top ten.

---

## (d) Abstract and claim-wording audit

### D.1 The current abstract, sentence by sentence

Source: `paper-outline.md:9–24`.

| # | Sentence (condensed) | Verdict | Why | Rewrite |
|---|---|---|---|---|
| 1 | A verified language can promise `#[total]` termination and still be satisfied by an immediate stack overflow. | **Supported** | The base tree's `MayEndAs _ (aborted _) _ = Unit` (`Guarantee.antt:68–71`) and `runs_out` (`Machine.antt:57–64`) establish it; the witness is `first-actions.md:232–291`. | Keep. Add "at its first call/entry". |
| 2 | Rattle's end-to-end theorem admits a stack overflow at any call and treats any non-panic abort as satisfying `ensures`. | **Supported** | Same; `THREAT_MODEL_DETAILS.md:21–27` is quoted in `first-actions.md:77–82`. | Keep; say "at any `reserve for_frame`/call site" (the static site is `for_frame`, not the call). |
| 3 | We show the escape hatch exists and **close it** for sequential programs. | **Overreach** | No T1 proof; `has_res` missing (`m1-status.md:56`); the artifact is a toy. | "We make the escape hatch precise and specify a closure for sequential programs; we mechanize a core of the argument." |
| 4 | The logic is parametric in a stack-weight table. | **Partial** | `w` is a parameter in `Res`/`ResProof`/`Keep_B`, but there is no symbolic theorem and no `Side` record (`p0-budget-interface.md:229–234`). | "The judgment is parameterized by a weight table; the symbolic side-condition theorem is future work." |
| 5 | At build time a certificate on the final executable supplies the table, which a small checker validates. | **Unsupported** | No ELF checker; `Valid` is a relation over a toy ISA (`Check.antt:105–130`); `Cert` is function-valued. | "We define a certificate relation over a toy ISA and a checker architecture for the final image; the ELF checker is future work." |
| 6 | Per-PC stack invariants, indirect target closure, page probing. | **Partial** | Toy ISA has `δ`, `targets`, `ProbeWitness`; no `[rsp+disp]` accesses, no ELF (`Check.antt:17–34`). | "In the toy: per-PC `rsp` offsets, target closure, probe witnesses." |
| 7 | The build's side conditions are checked in closed arithmetic. | **Unsupported** | No `Side`; the actual obligation is `∀ x ⊨ requires. Side(φ, B, params(x))`, not closed (`proof-obligations.md:16`). | "The side conditions are a ∀-input arithmetic obligation; only the toy's literal thresholds are checked." |
| 8 | The logic proves the weighted sum along every active chain stays within the budget. | **Unsupported** | No `has_res`; the thresholds are per-input toy theorems; the sum is not linked to runs. | "The judgment tracks an allowance index; the link from derivations to runs is the missing `has_res`." |
| 9 | A runtime handshake confirms the effective claimed room covers the budget before verified code runs. | **Overreach** | It checks a limit at one point, not memory (`runtime-notes.md:16–22`); the preamble is trusted; the `H_fail` path is outside the claim. | "A trusted preamble compares the claimed limit against the budget at launch and refuses before `main` if it is too small." |
| 10 | The resulting theorem is, to our knowledge, the first to combine (i)+(ii)+(iii). | **Overreach** | There is no proved theorem; the novelty is a statement, not a result. | "We give, to our knowledge, the first statement of this conjunction, and a mechanized core of its proof." |
| 11 | Other abort channels remain and are listed; progress needs a residual-abort-free fragment. | **Supported** | Accurate and important (`README.md:83–96`). | Keep; move earlier and make it a sentence of its own. |

### D.2 Tightened abstract (~200 words)

> A verified systems language can promise that a `#[total]` program terminates and meets its
> contract, and still be satisfied by a program that runs out of stack at its first call:
> Rattle's end-to-end theorem admits a stack overflow at any function entry and treats every
> non-panic abort as satisfying `ensures`, so a `#[total]` `main` whose compiled frame exceeds
> the stack can be "correct" without making progress. We make this escape hatch precise at
> the MIR/executable boundary and specify a closure for sequential programs: a
> stack-allowance-indexed judgment whose machine semantics forbids stack-exhaustion
> outcomes; a per-function weight table tied to a certificate relation over the final image;
> and a launch-time stack-claim check that turns an infeasible environment into an explicit
> refusal. We give the full statement, a 25-item precondition ledger, and a mechanized core
> in AnTT: an instrumented MIR machine with a projection theorem, the allowance rules, the
> four toy derivations with threshold necessity, and a certificate-soundness theorem for a
> toy ISA. We do **not** yet have the end-to-end theorem: the logic-to-runs link, the
> executable checker, and the runtime preamble remain obligations, which we list precisely.
> Heap, table, type, panic, thread and FFI channels remain open.

This is honest, still interesting, and matches the artifact. It also gives the reviewer a
reason to read on: the specification and the ledger are the contribution.

### D.3 Must-claim / must-not-claim

| Claim | Status | Use this wording | Evidence / where |
|---|---|---|---|
| The escape hatch is real and precisely located. | Must claim | "Rattle's guarantee admits a stack overflow at any function entry, and `MayEndAs _ (aborted _) _ = Unit` lets any non-panic abort satisfy `ensures`." | `Guarantee.antt:59–72`; `Machine.antt:57–64`; `first-actions.md:232–291`. |
| The stack channel is the one closed; heap/table/type/panic remain. | Must claim | "We close the stack channel for the sequential fragment; heap, table, type, permitted panic, threads and FFI remain open and are listed." | `README.md:83–96`; `design-decisions.md:9–57`. |
| The specification `Keep^B_K` and the judgment `⊢_res` are contributions. | Must claim | "We give the specification and a mechanized core of its proof." | `first-actions.md:347–379`; `StackMachine.antt:285–295`. |
| The analyzer is untrusted; the checker is the trust boundary. | Must claim | "The analyzer is untrusted; the checker is the trust boundary (and its executable form is future work)." | `paper-outline.md:114–122`; `first-actions.md:416`. |
| The artifact is a toy MIR/ISA core, not an ELF/x86 pipeline. | Must claim | "The mechanized core is a toy MIR machine and a toy ISA; the x86/ELF checker and analyzer are future work." | `m1-status.md:3–17`; `STACK-BOUNDED.md:399–418`. |
| "We prove Theorem 1" | **Must not** | "We state Theorem 1 (target) and prove a core." | No `has_res`; `m1-status.md:56`. |
| "We close the escape hatch" (present tense, end-to-end). | **Must not** | "We specify a closure and mechanize a core." | No end-to-end theorem. |
| "Decidable checker" / "the checker validates". | **Must not** | "A checker relation `V`; the executable checker is future work." | `Check.antt:105–130`; `m1-status.md:342–344`. |
| "Verified/checked runtime handshake". | **Must not** | "A trusted preamble checks the claimed limit at launch." | `proof-obligations.md:178`; `design-decisions.md:93–112`. |
| "Certificate on the final ELF bytes". | **Must not** | "A certificate relation over a toy ISA; an ELF certificate is future work." | `Check.antt:17–34`; `STACK-BOUNDED.md:76–90`. |
| "The logic proves the weighted sum …". | **Must not** | "The judgment tracks an allowance index; the run link is future work." | No `has_res`. |
| "Loops and recursion are handled". | **Must not** | "Finite unrollings and structural recursion are mechanized; `Leads`/`Measure` are future work." | `m1-status.md:191–196, 382`. |
| "The `Allow` cell enforces no free restore". | **Must not** (as a theorem) | "We do not export a restore rule; the cell is an index-level device." | `Allow.antt:14, 23–27`; `R2-02`. |
| "The handshake confirms memory covers the budget". | **Must not** | "The handshake checks the stack limit; memory availability is an environment premise." | `runtime-notes.md:16–22`. |
| "First" anything beyond the hedged conjunction. | **Must not** | "To our knowledge, the first statement of this conjunction." | `related-work-notes.md:128–146` lists the prior art. |
| "All vacuity removed" / "total now guarantees progress". | **Must not** | "Progress requires `K.total`, `NoResidualAbort`, a feasible environment and a fair run." | `README.md:92–96`; `first-actions.md:507–511`. |

### D.4 Title and section edits

- **Title.** `Closing the Escape Hatch: Stack-bounded total correctness from contracts to
  machine code` (`README.md:1–3`) promises a pipeline that does not exist. Use
  *Closing the Escape Hatch: Specifying and Mechanizing Stack-Bounded Totality* (or
  *…: A Specification and Mechanized Core*).
- **§1 contribution bullets** (`paper-outline.md:55–59`): change "we prove" → "we specify";
  "prototype" → "mechanized core"; "E1–E10" → "planned evaluation"; delete "end-to-end".
- **§4** (`paper-outline.md:108–124`): "decidable" → "a checker relation; the executable
  checker is future work"; `φ(f) = max hi(pc)` → the access-inclusive definition
  (`proof-obligations.md:94`).
- **§5** (`paper-outline.md:126–172`): "the handshake confirms" → "the preamble compares
  the limit"; add the memory-vs-limit caveat and the `E_rt` measurement obligation.
- **§6** (`paper-outline.md:174–192`): "Theorem 1" → "Specification S1 (target theorem)";
  "proof sketch" → "proof plan"; list the missing `has_res`, `V` checker, and preamble.
- **§7** (`paper-outline.md:194–201`): "evaluation" → "planned evaluation / pilot"; remove
  "headline numbers filled by M3" until M3 exists.
- **§8** (`paper-outline.md:203–247`): add the vDSO-from-user-code, limit-vs-memory,
  `E_rt` measurement, `Allow`/`change`, and `ResProof.args` limitations; these are the
  ones a reviewer will find.
- **§9** (`paper-outline.md:249–252`): the artifact is the toy library + status + manifest,
  not the full pipeline.

### D.5 M1 evidence vs. claims — flags

| Claim | Where | Verdict | Correction |
|---|---|---|---|
| "Kill-gate items 1 and 4 are green." | `README.md:14–17` | Overstated | Item 1's `project_run` is a `Run`-shaped `ErasedRun` with no fairness transfer (`m1-status.md:98–110`); item 4's "N1 fixtures return false" is `¬ Valid`, not a checker (`m1-status.md:342–344`). Say "green against the toy reading; not a checker, not connected to `Keep_B`". |
| "Proved: … `valid_sound` …". | `README.md:160–172` | True but over-read | `valid_sound` constrains live states only; it does not prove `NoCallFault` and does not connect to `Keep_B` (`m1-status.md:329–336`). Rename `valid_sound_live`. |
| "P0/P1/P3 necessity implies non-inhabitance; P2 conditionally." | `m1-status.md:185–190` | True | But the kill-gate asked for stored negatives; the only N2 evidence is an ad hoc `Neg.antt` (`m1-status.md:420–441`). Store named `¬ ResProof` corollaries. |
| "Unconditional P2 threshold is a design limitation." | `m1-status.md:177–184` | Understated | It blocks the ∀-input theorem, not just one threshold (`R2-01`). Say "blocks the ∀-input statement until `args` is indexed". |
| "`stack_overflow: CLOSED_FOR_TOY_SUBSET_ONLY`." | `STACK-BOUNDED.md:112–116` | Overstated | `has_res` is unproved, so the channel is *defined* as forbidden, not *proved* closed. Use `DEFINED_NOT_LINKED`. |
| "Positive probed-`sub` `Valid` fixture." | `STACK-BOUNDED.md:85–90` | True but not a checker run | `fixtValid` is a proof of `Valid`, not a checker acceptance (`Check.antt:705`). Say "proof fixture". |
| "A runtime handshake confirms the room covers the budget." | `paper-outline.md:18–19` | Unsupported | It checks a limit at one point, not memory (`R3-01`). |
| "A small checker validates / decidable." | `paper-outline.md:14–16, 116` | Unsupported | `Valid` is a relation; no `Dec`/`check` (`R1-04`). |
| "Thresholds 96/112/…". | `README.md:200` | Toy-only | Label as toy; the real `φ` includes return slots/alignment (`R1-08`). |
| "Headline numbers filled by M3." | `paper-outline.md:196` | M3 does not exist | Replace with "planned"; no evaluation has been run. |

---

## (e) Minimal viable paper recommendation

### E.1 The smallest defensible contribution set

**MVP-A — "Specification + mechanized core" (recommended; ~4 weeks of work).**
Target: CPP or ITP (5–7), a Rust-verification workshop (7), not PLDI/POPL.

Content:
1. The diagnosis and the formal witness (`first-actions.md:232–291`), including the
   MIR/executable two-layer distinction.
2. `Keep^B_K` and the `⊢_res^w` specification (`first-actions.md:347–379`), with the
   `Allow` discipline reframed as an index discipline (not a claimed resource theorem).
3. The 25-premise ledger as a *contribution*: a precise list of what an end-to-end theorem
   needs (`proof-obligations.md:182–210`), with each premise typed and classified.
4. The mechanized toy: `StackMachine` + `project_step`/`project_run`, `Res`/`ResProof`,
   P0–P3 positives and threshold necessity, `Valid`/`valid_sound`, N1/target/probe
   rejections, `fixtValid`.
5. A "what remains" table: `has_res`, `V` checker, loops, `E_rt`, ELF, runtime, evaluation.

Cut: the end-to-end theorem, the ELF/x86 checker, the analyzer, the runtime preamble,
E1–E10, the "first" claims, the "decidable" claim, the "verified handshake" claim, the
"∀ x" claim, the "loops" claim, and the `Allow` ghost as a mechanism.

**MVP-B — "Core + the link" (~4 months).** Add `has_res` for P0/P2, the `args` index fix,
`P0_sym`/`P2_sym`, a `Dec` checker for the toy, `FairB → IsFair`, the `Keep_B` fixes, and a
P4 with a syscall to show non-vacuity. Target: CPP/ITP strong (6–7), OOPSLA borderline
(5). This is the smallest version that can honestly use the word "theorem" in the title.

**MVP-C — "Full PLDI" (~18 months).** Add the real x86/ELF checker, the untrusted
analyzer, the runtime preamble + measured `E_rt`, the vDSO charge, the memory check, the
`NoCodeRelocs`/base-invariance lemmas, and E2/E3/E6/E8 on a corpus. Target: PLDI/OOPSLA
(6–7). The current 32-week plan is M1 only (`m1-killgate.md:375–381`); the full pipeline is
a multi-year project, not a 7.5-month one.

### E.2 What to cut now (and why)

- **Cut "from contracts to machine code"** from the title. There is no machine code.
- **Cut "Theorem 1" as a proved result.** Rename it "Specification S1 (target theorem)".
- **Cut the "decidable checker" claim.** Keep `V` as a relation; say the executable checker
  is future work.
- **Cut the "verified/checked handshake" claim.** The preamble is trusted code; say so.
- **Cut the "final ELF" claim.** The toy ISA is not an ELF; the checker is not a decoder.
- **Cut the "∀ x" claim for P2.** The artifact is per-input; fix `args` first or scope it.
- **Cut the "loops are handled" claim.** The artifact is finite unrollings; say "bounded
  loops" or add `Leads`.
- **Cut E1–E10 as results.** Keep them as a "planned evaluation" section; no numbers.
- **Cut the "first" claims** except the hedged "first statement of the conjunction".

### E.3 Ordered next four weeks

1. Week 1: Rewrite the abstract/title/§1 claims (D.2–D.4); add the "what remains" table;
   fix the M1 status words (D.5). No new proofs.
2. Week 2: Fix `ResProof.args` (index, not field) and re-run the P2 proofs; add the
   `Cover(w,p)` positivity condition and `toy_w` proof. This is the highest-value type-level
   fix.
3. Week 3: Prove `has_res` for P0. If it does not close, the stop rule fires; reframe as
   MVP-A and do not build the analyzer.
4. Week 4: Add `FairB → IsFair`, the `Keep_B` missing conjuncts, and a P4 with a
   `system_call`; write the restricted S1 statement with named parameters. Re-run `antt`.
5. Then decide: CPP/ITP submission (MVP-A/B) or continue to MVP-C.

---

### E.4 Missing experiments and artifacts a reviewer will demand

These are not "more experiments"; they are the specific artifacts that decide whether the
paper's claims are checkable. Grouped by the claim they support.

**Logic and mechanization (needed for any paper that uses the word "theorem").**

| # | Artifact | Supports | Cost |
|---|---|---|---|
| 1 | `has_res` for P0 (with `InToy` or a concrete `Program`) | The only mechanized link from `ResProof` to `Keep_B`; without it the logic is a type system with no semantics. | 3–6 w |
| 2 | `ResProof` indexed by `args`, and an unconditional `P2_threshold` | The `∀ x` theorem; currently only `P2_threshold_args` is conditional (`m1-status.md:177–184`). | 1–2 w |
| 3 | `P0_sym`/`P2_sym` for arbitrary `w` with a `Side` record | The symbolic/optimization-independence claim (`design-decisions.md:286–293`). | 2–4 w |
| 4 | `FairB → IsFair` (single-thread, no writes) and `Settles` | Connecting `Keep_B` to `Terminates`/`Meets`; currently `FairB` is a custom token (`m1-status.md:98–110`). | 1–2 w |
| 5 | `Keep_B` with the `Keep^B_K` conjuncts (`Effects`, partial `ensures`) | The paper's definition and the artifact's definition are not the same (`first-actions.md:352–359` vs. `StackMachine.antt:285–295`). | 1 w |
| 6 | `Dec`/`check` for the toy `Valid` | The word "checker"; `Valid` is a Prop (`Check.antt:105–130`). | 2–4 w |
| 7 | `Cover(w,p)` and `TableAgree` definitions + `L2.agree` | The weight table is total with default 0 (`Toy.antt:57`); an unweighted call is free. | 2–3 w |
| 8 | P4 with a `system_call`, P5 with `for_scope`, P6 with `abort user_abort` under `may_panic` | `Keep_B` non-vacuity, `H_dynstack`, and the residual/abort rules; the toy's seven constructors do not exercise them. | 2–4 w |

**Runtime and ELF (needed for the "from contracts to machine code" claim).**

| # | Artifact | Supports | Cost |
|---|---|---|---|
| 9 | Measured `rsp` at `main` entry vs. `entry_rsp − r15`, with `StartAll`/`make_tables`/clock on/off; a table of `E_rt` | `E_rt` is asserted from constants (`runtime-notes.md:42`); the default budget arithmetic (`R3-03`). | 2–3 w |
| 10 | `clock_gettime` at max depth with `B = Σφ`, with and without a 4096 charge | The vDSO-from-user-code hole (`R3-02`); currently "covered by reserve" is wrong for `try_clock`. | 1–2 w |
| 11 | `ulimit -s 8192`, `-s unlimited`, `-v`, overcommit=2, cgroup memory limit matrix | `Handshake_ok` vs. E7; whether the handshake refuses or OOM-kills (`R3-01`). | 1–2 w |
| 12 | A probe-contract test (`mmap` a page at the probe address, check `-EINVAL`; `munmap`, check `-EFAULT`), or a `mincore` fallback | The `rt_sigprocmask(3,…)` probe relies on an undocumented kernel ordering (`R3-04`). | 1 w |
| 13 | `readelf -r` classification + ASLR on/off + base-invariance test | The certificate is over file bytes, not the loaded image (`R3-07`). | 2–3 w |
| 14 | `clone` via `system_call`, `rt_sigaction` handler, `main` returning each `u8` | The no-spawn premise, `E_sig`, and `H_fail` indistinguishability (`R3-06`, `R3-05`, `R3-09`). | 1–2 w |

**Evaluation (needed only for the PLDI/OOPSLA version).**

| # | Artifact | Supports | Cost |
|---|---|---|---|
| 15 | E2 on `W-frame`/`W-rec`/`W-heap` at the baseline and under `⊢_res` | "The vacuous programs lose the verdict"; currently a plan (`evaluation-plan.md:74–128`). | 3–4 w |
| 16 | E3 mutation testing on 20 certificates (toy or real) | "The checker rejects unsound certificates" (`evaluation-plan.md:130–159`); no checker yet. | 2–3 w |
| 17 | E6: 5 programs × Dev/`-O3`/`--baseline`/`--whole-program`, with `φ` tables and `Side` rechecks | Symbolic-proof/optimization independence (`evaluation-plan.md:213–239`). | 3–5 w |
| 18 | E8 precision on 3 programs, same-image `rsp` observation | The bound is not vacuous (`evaluation-plan.md:274–301`). | 2–3 w |
| 19 | E9 target-set histogram + budget inflation on real trait-object programs | The indirect-call abstraction is usable (`evaluation-plan.md:303–333`). | 2–4 w |
| 20 | Byte-identical `STACK-BOUNDED.json` rebuild + manifest hash chain | P3.5; currently a design-stage partial manifest (`STACK-BOUNDED.md:3–13`). | 2–3 w |

If the authors do only items 1–8, they have MVP-B (CPP/ITP). Items 9–14 are required before
the words "machine code" or "handshake" can appear in the title. Items 15–20 are required
before a PLDI/OOPSLA submission.

---

## (f) Reviewer-style summary

> The paper identifies a real and under-appreciated hole in a verified language's guarantee:
> a `#[total]` program can be "correct" by aborting on its first frame, and the contract
> logic cannot tell the difference. The specification is careful, the ledger of 25 premises
> is unusually honest, and the toy mechanization is real evidence that the proof shapes
> close. But the submission is a design document with a partial toy, not a paper: the
> central link from the judgment to runs (`has_res`) is missing; the projection runs the
> wrong way for the composition; the loop case is a three-trip unrolling; the "checker" is a
> relation with no `Dec`; the `Allow` cell is decorative and `change` makes the "no free
> restore" claim false; and the runtime accounting has concrete holes (the vDSO's 4088 bytes
> from user code, a limit check presented as a memory check, an asserted `E_rt`, and a
> default budget that cannot fit the default rlimit). The authors are honest about much of
> this, which is to their credit, but honesty about gaps does not make a paper. I would
> encourage a resubmission as a specification-and-mechanized-core paper at CPP/ITP after
> proving `has_res` for at least one case, making the toy checker executable, and fixing the
> vDSO/`E_rt` accounting; the PLDI version needs the real x86/ELF checker, the analyzer, and
> the runtime, which is a multi-year project.

**Recommendation:** reject at PLDI/POPL/OOPSLA in the current form; encourage a resubmission
to CPP/ITP (or a Rust-verification workshop) with the MVP-A/MVP-B scope.

---

## Appendix: citation key

**Working-set docs (primary citations).** `README.md:12–18` (M1 not green; no analyzer/real
checker/runtime), `:83–96` (residual scope), `:160–172` (proved toy items), `:200` (toy
thresholds). `first-actions.md:347–379` (`Keep^B`), `:411–422` (`IsBuiltFrom_φ`, `V`),
`:437–455` (`Allow`), `:467–497` (T1), `:507–511` (Corollary 2). `design-decisions.md:93–112`
(H1), `:116–181` (D3; `E_rt`, default), `:218–239` (D4), `:286–293` (D5), `:30–35`
(`NoResidualAbort`). `proof-obligations.md:13–23` (T1), `:56–58` (`Runs_B`), `:67–68`
(L1.sim/credit), `:94` (`φ`), `:100` (E10), `:128–132` (`IsBuiltFrom_φ`, L3 gap),
`:182–210` (ledger). `m1-killgate.md:74–82` (`StackStep`), `:171–181` (`Allow`), `:185`
(`res_for_tables`), `:197` (`Leads`), `:273–278` (toy-to-real). `m1-status.md:54–59`
(items 1–6), `:98–110` (`project_run`), `:177–184` (P2 args), `:191–196` (toy deviations),
`:329–336` (`valid_sound`), `:382` (P1 unrolling), `:420–441` (`Neg.antt`). `paper-outline.md:9–24`
(abstract), `:110–111` (`φ`), `:116` (decidable), `:196` (M3), `:254–272` (checklist).
`evaluation-plan.md:130–159` (E3), `:213–239` (E6), `:366–434` (manifest). `runtime-notes.md:15`
(`try_clock`), `:16–22` (startup), `:30` (usable room), `:40–42` (handshake/`E_rt`),
`:49–54` (H_fail). `STACK-BOUNDED.md:112–116` (residual status), `:330–347` (obligations),
`:383–392` (`E_rt`/default). `related-work-notes.md:128–146` (novelty).

**M1 AnTT files (primary citations).** `Allow.antt:14` (`change` import), `:18–19`
(`Allow`), `:23–27` (`allow_spend`). `ResJudge.antt:28–29` (`CodeTable`), `:33–48`
(`Res`/`d_call`), `:36–38` (`d_reserve`), `:52–55` (`ResRow`), `:58–63` (`ResProof`).
`StackMachine.antt:61–131` (`StackStep`), `:163–222` (`project_step`), `:246–263`
(`FairB`/`Starts_B`), `:278–295` (`RequiresToy`/`Keep_B`), `:335–350` (`ErasedRun`/
`project_run`). `Toy.antt:50–57` (`toy_w`), `:70–81` (P1 unrolling), `:143–172` (P0/P1),
`:182–224` (P2), `:254–262` (P3). `Check.antt:17–34` (`Instr`/`Cert`), `:45–83`
(`TouchSeq`/`GapsOK`/`Avoids`/`ProbeWitness`), `:86–130` (`StepOK`/`FrameOK`/`Valid`),
`:168` (`N1_rejected`), `:614–625` (`valid_sound`), `:705` (`fixtValid`).

**Base-tree facts (secondary, as quoted in the working set).** `Guarantee.antt:59–72`
(`MayEndAs`), `:116–133` (`IsCorrect`, `starts`, `terminates`); `Machine.antt:51–64`
(`ending`/`runs_out`), `:79–150` (`StepBy`); `Fairness.antt:26–28` (`Run`), `:78–100`
(`IsFair`/`Terminates`); `Fold.antt:55–87` (`Allows`/`MayAbort`); `Limit.antt:44–54`
(`DoesOnly`); `Program.antt:78–88` (`IsBuiltFrom`); `launch.rt:35` (`NO_SUCH_OPERATION=3`),
`:154–201` (`claim_stack`/`probe`); `Reserve.antt:18–22` (`reserve=4112`);
`DETAILS.md:11, 46, 98–105` (stack/rlimit/vDSO/limits).
