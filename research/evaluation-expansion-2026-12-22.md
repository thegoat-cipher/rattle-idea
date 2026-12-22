# Evaluation expansion — RQ1 stack-bounded totality

**Status:** reviewer-grade design for the §7 evaluation of *Closing the Escape Hatch* (Rattle @ `3237c14`). This document supersedes the procedures in [`evaluation-plan.md`](../evaluation-plan.md) E1–E10 where it says so; it does not modify that file. `[proposed]` = new design; `[check]` = depends on an M1/M2 artifact that does not exist yet. All numbers marked *envelope* are planning targets, not results. No analyzer, real x86 checker, runtime preamble, or E1–E10 harness exists at this commit ([`README.md:17–18`](../README.md), [`STACK-BOUNDED.md:399–415`](../STACK-BOUNDED.md)).

**Scope.** The proposal has three pieces: (i) the stack-abort-forbidding resource judgment `⊢_res^w p : K@B`; (ii) an untrusted analyzer plus checked certificate `V(φ, E, π, ρ)` over the final ELF; (iii) the runtime handshake `B_root + E_rt + E_sig`. The evaluation must test each piece separately and the conjunction. E1–E10 mostly test pieces; only the manifest (P3.5) tests the conjunction, and it is output, not proof ([`evaluation-plan.md:38`](../evaluation-plan.md)).

**Reading key.** `B_min` = least budget satisfying the checked side conditions; `HWM_res` = observed maximum *reserved* stack depth; `HWM_touch` = observed deepest *written* byte; `φ(f)` = certified local frame bound for function `f`. Formal definitions in §4.1.

---

## 0. Executive findings

1. **Four pass conditions cannot fail as written.** E2's "rejected **or** forced to a larger handshake budget" ([`:125–126`](../evaluation-plan.md)), E6's "valid target code" ([`:229–231`](../evaluation-plan.md)), E9's "must be reported" ([`:330–333`](../evaluation-plan.md)), and E10's "no unmeasured claim" ([`:363–364`](../evaluation-plan.md)) are all satisfied by outcomes that would otherwise be failures. A reviewer will notice; fix before running.
2. **Three observation methods are not implementable on the stated artifact.** E3's "shadow-stack tracker inserted without changing frame layout" ([`:135–143`](../evaluation-plan.md)), E8's "same-layout instrumentation" ([`:281–286`](../evaluation-plan.md)), and E9's "tracing/instrumented build" ([`:308–312`](../evaluation-plan.md)) all change the image or the optimization decisions they are supposed to observe.
3. **Two use the wrong unit or denominator.** E1 applies a per-program `main_stack_budget` to per-function coverage ([`:49–52`](../evaluation-plan.md)); E3's headline metric "max `observed / φ`" is per-function, but the safety property is per-run and the precision property is per-program.
4. **The missing baseline that matters most is AbsInt aiT/StackAnalyzer on the same ELF.** Without a same-binary commercial analyzer, E8's "tightness" is self-relative; a 3× ratio could be world-leading or embarrassing. The CompCert family and compiler flags are secondary because they are not same-binary.
5. **The corpus is three confirmed real programs** (zlib, ray tracer, recursive crates; [`evaluation-plan.md:12–13`](../evaluation-plan.md)). Parsing, interpreter, crypto, and embedded-style workloads must be authored and labelled as authored; otherwise "real programs" overstates external validity.
6. **There is no ground-truth `φ` audit.** E3/E8 compare the analyzer to an observation that may share its decoder. Add a 30-function hand audit with two reviewers (§2.4).
7. **Add a falsification-first arm (E11')** with 10 handshake attacks and 14 checker attacks, pre-registered expected verdicts, run before E3'/E7'. A single accepted unsound certificate or a handshake pass with room `< B` is a stop-the-line bug.
8. **Add an artifact/replication arm (E12')**: container digest, seeds, byte-identical functional outputs, manifest completeness. The current plan puts reproducibility in §0 ([`:34–38`](../evaluation-plan.md)) but gives it no experiment ID and no pass condition.

**Go/No-Go hinges on four numbers:** E2' rejects 100% of `W-frame`/`W-rec` at 8 MiB (and ≥90% of all `W-*` including residuals); E3'/E11' produce 0 false accepts and 0 handshake bypasses; E9' shows ≥50% of real programs with indirect sites fit 8 MiB; E8' median `R_tight ≤ 10×`. If any fails, rescope before writing the paper (§8).

**At M1, run only:** toy E4' (AnTT check time), toy E3' mutation replay (6 functions, ~20 mutants), and E11' tabletop. Do **not** run E1'/E2'/E8'/E9' on the toy as if they were results: the toy has no ELF, no codegen, and 6 functions; the numbers would not generalize and would violate the stop rule ([`m1-killgate.md:360`](../m1-killgate.md)).

### 0.1 Coverage of the three proposal pieces

| Piece | Experiments | Evidence that would support it | Evidence that would falsify it |
|---|---|---|---|
| (i) `⊢_res^w` stack-abort-forbidding judgment | E1', E2', E5', E10'; toy `has_res`/P0–P3 at M1 | Every reachable total function has a weight or a reported cycle; `W-*` lose the verdict at 8 MiB; messages name the cycle; contracts do not ripple. | A `W-*` retains `total`; a legitimate program is rejected with a valid derivation; recursion is accepted at a constant budget. |
| (ii) analyzer + checked certificate over the final ELF | E3', E6', E7', E8', E9' | 0 false accepts; cert valid on every produced image; `HWM_res ≤ φ`; target closure; `B_min` usable. | A mutated cert is accepted; a valid image has no cert; `HWM_res > φ`; a taken target is outside `ρ`. |
| (iii) runtime handshake | E11' H-1..H-10; E5' `handshake` class | Refusal when effective room `< B + E_rt + E_sig`; no bypass; refusal is pre-`main` and outside the claim. | The program runs with room `< B`; the check is bypassed by `getrlimit` failure, `prlimit`, or env size; refusal is mistaken for a return. |
| Conjunction (the paper's claim) | E12' + E2' + E8' | Manifest complete and byte-identical; vacuous programs rejected; every accepted program's observed high-water mark is ≤ its certified budget. | Any accepted program crashes with a stack fault; the manifest is incomplete or non-deterministic; the residual ledger hides a reachable channel. |

---

## 1. Audit of E1–E10

### 1.1 Method

For each experiment I check four properties:

- **M (measurable):** is the metric defined on an observable quantity with a unit and an explicit denominator?
- **F (falsifiable):** can the pass condition be false? A condition satisfied by every outcome is a description, not a test.
- **B (baseline):** is the comparison the right counterfactual (old verifier, same binary, same source, same budget)?
- **C (confound):** does a factor other than the claimed cause change the result?

Verdicts: `keep` (run as written), `revise` (metric/pass/baseline fix), `split` (one experiment is doing two jobs), `replace` (the procedure cannot produce the claimed evidence). Citations of the form `:NN–NN` without a filename refer to `evaluation-plan.md`; other files are named explicitly.

### 1.2 Audit table

| ID | What the text specifies | M | F | B | Main confound | Verdict | Fix |
|---|---|---|---|---|---|---|---|
| **E1** | Every `total`/`never_panics` function gets a budget; report auto vs hand split; rejection classes a–f; per-crate time ([`:40–73`](../evaluation-plan.md)). | Partial: `% with explicit budgets` is per function but `main_stack_budget` is per program ([`:49–52`](../evaluation-plan.md)); `budget_auto` is binary ([`:31`](../evaluation-plan.md)). | No: "no silent drops" needs a frozen universe; "no minimum %" makes the headline descriptive ([`:70–72`](../evaluation-plan.md)). | Partial: the pre-`⊢_res` verdict is the right counterfactual for "had a verdict", not for "has a budget". | `total` vs `never_panics`; only functions reached from `main` ([`:46–48`](../evaluation-plan.md)); "maximum the environment permits" depends on `pick_most`/`pick_sizes` ([`runtime-notes.md:16–18`](../runtime-notes.md)). | revise | Freeze the function universe from the baseline symbol table + source hash; per-function status enum `{w-present, w-inferred, annotated, hand-proved, rejected-class}`; per-program `B_min` on a fixed grid `{64 KiB, 1 MiB, 8 MiB, 64 MiB}`; separate `total` and `never_panics`; drop "environment max". |
| **E2** | Vacuous corpus `W-frame`/`W-rec`/`W-heap`/`W-drop`; baseline verdict; re-check under `⊢_res`; legitimate corpus false-rejection count ([`:74–128`](../evaluation-plan.md)). | Yes, if abort kind is read from the stored MIR `Explanation` ([`:96–99`](../evaluation-plan.md)), not wait status. | No: "rejected **or** forced to a larger handshake budget" ([`:125–126`](../evaluation-plan.md)) is a disjunction any program can satisfy; `W-heap` is in the corpus but expected to survive ([`:93–95`](../evaluation-plan.md)), contaminating the denominator. | Adequate (pre-`⊢_res` at the same commit) but pin the parent commit; `--baseline` is a codegen flag ([`:219–220`](../evaluation-plan.md)), not the old verifier ([`:102`](../evaluation-plan.md)). | DCE of `_big`; `-O3` tail-call ([`witness-notes.md:95`](../witness-notes.md)); `W-drop` may use constructs Rattle lacks (async/futures may not exist; `impl Trait` exists but deep nesting may not). | split + revise | Pass = 100% of `W-frame`/`W-rec` rejected at the default `B = 8 MiB`; report `B_min > 8 MiB` as a failure, not a pass; separate `R-*` ledger; compile-check `W-drop` first and record `unavailable`; store MIR trace hash. |
| **E3** | Differential fuzzing on final machine code; `rsp` observation "without changing frame layout"; certificate mutation; checker isolation ([`:130–159`](../evaluation-plan.md)). | Mutation yes; observation no: "shadow-stack tracker inserted without changing frame layout" ([`:135–143`](../evaluation-plan.md)) is contradictory. | Yes for 0 false accepts; 100% kill needs an equivalence filter, or equivalent mutants make the target unachievable and the pass is gamed post hoc. | No independent `φ` oracle; analyzer and observation may share a decoder bug. | Equivalent mutants; instrumentation changes inlining/register allocation; "same image" vs a rebuild (E8 at [`:284–286`](../evaluation-plan.md) correctly calls the rebuild a consistency check). | revise | Use QEMU/Unicorn replay of the exact ELF for `HWM_res`; ptrace cross-check; pre-register 20 mutation operators; independent equivalence filter; add ELF cases; Wilson CI. |
| **E4** | Annotation delta; proof/analyzer/runtime cost; 5 runs; "no per-call instrumentation" ([`:161–186`](../evaluation-plan.md)). | Mostly: `p95 over 5 runs` ([`:169`](../evaluation-plan.md)) is the maximum of 5, not a p95; annotation tokens undefined. | Descriptive pass is acceptable for cost, but "no per-call instrumentation" measured by timing ([`:173–175`](../evaluation-plan.md)) cannot be falsified: a 1% effect is below noise. | Paired baseline is right; must be same container/machine. | Frequency scaling, cold caches, background load; annotation counting. | revise | `n=30` after 3 warmups, `taskset`, performance governor, bootstrap median CI; text-section diff to prove no per-call instrumentation; count AST tokens; report worst program. |
| **E5** | Failure messages include cycle + measure/deficit + budget + next action; 2–3 readers time localization ([`:188–211`](../evaluation-plan.md)). | Time-to-localize measurable, but 2–3 readers ([`:202–204`](../evaluation-plan.md)) cannot estimate a median; expected class known to authors. | Message completeness checkable; "no message claims total" ([`:209–211`](../evaluation-plan.md)) is nearly vacuous because the verifier exits nonzero on failure. | Baseline messages, but not blinded; designers are readers ([`:204`](../evaluation-plan.md)). | Reader expertise and learning; author-assigned expected class; small `n`. | revise | `n=8` blinded readers, counterbalanced; JSON diagnostics `{class, cycle, measure_or_deficit, B, B_min, abort_kind, next_action}`; script-check cycle against the MIR call graph; two authors label, report Cohen's κ. |
| **E6** | Same corpus at `Dev`, `-O3`, `--baseline`, `-O3 --whole-program`; fresh analyzer per image; cert valid; symbolic proof unchanged; `Side` rechecked ([`:213–239`](../evaluation-plan.md)). | Yes. | No: "100% of produced images for valid target code have a valid cert" ([`:237–239`](../evaluation-plan.md)) is circular: "valid target code" is whatever the analyzer handles, so a failure becomes an exclusion. | Per-config fresh analyzer is right. | Whole-program inlining changes function IDs and reachability; ICF; `φ` domain; `--baseline` vs old verifier. | revise | Denominator = every image the baseline compiler produces and runs at that config; any analyzer failure counts; proof hash modulo `w`; reachability-set equality between `w` domain and binary symbols; cross-config cert replay must reject. |
| **E7** | `A-rsp`/`A-rec`/`A-ind`/`A-dyn`/`A-probe`/`A-mal`; start on toy then real ELF; expected accept-or-reject-with-reason ([`:241–272`](../evaluation-plan.md)). | Yes. | Partly: no expected verdict per case, so "accepted with a sound cert or rejected with a reason" ([`:263–265`](../evaluation-plan.md)) lets a wrong reason pass; real-ELF part is deferred ([`:246`](../evaluation-plan.md)). | Positive control is one handwritten `asm fn` ([`:272`](../evaluation-plan.md)), too weak. | Toy ≠ x86; rejection for the wrong reason; ELF/loader cases absent. | revise | Pre-register expected verdict + reason code for A1–A24; 5 positive controls; add ELF/linker cases (IFUNC, ICF, `DT_INIT`, writable text, stripped symbols); 60 s timeout; resource bounds. |
| **E8** | `B_cert` vs observed maximum on the same image; recursive deepest chain; touched vs reserved ([`:274–301`](../evaluation-plan.md)). | Partial: `B_cert` undefined for recursion ([`:281–283`](../evaluation-plan.md)); HWM method ambiguous. | Safety check ([`:298`](../evaluation-plan.md)) is falsifiable; "worst ratio > 10×" ([`:300`](../evaluation-plan.md)) is a reporting trigger, not a pass condition. | No independent HWM; no aiT/`-fstack-usage` reference. | Input selection; reserved vs touched; static worst case vs one input; cross-build comparison (correctly disallowed at [`:284–286`](../evaluation-plan.md), but the primary method is unspecified). | revise | Define `B_min`; two metrics `HWM_res`/`HWM_touch`; ≥20 inputs + 1 CPU-hour worst-input search; per-function `φ/observed_frame`; report max, not mean. |
| **E9** | `T(site)`, `card(T)`, `φ` distribution, realized target, inflation vs direct-only, programs over budget ([`:303–333`](../evaluation-plan.md)). | Yes. | No: "a collapse ... must be reported" ([`:330–333`](../evaluation-plan.md)) is not a pass condition; any result can be reported. | Direct-only variant is a good internal baseline, not an external one. | Instrumented build ≠ analyzed build; devirtualization at `-O3`; inlining changes sites. | revise | Same-image Intel PT/branch tracing; assert taken target ∈ `T(site)` on every execution; thresholds: ≥50% of real programs with indirect sites fit 8 MiB, else rescope; report max inflation, not average. |
| **E10** | Contract lines/tokens; ripple; two contract designs; generic/trait impact; qualitative notes ([`:335–364`](../evaluation-plan.md)). | Partial: "obligations" undefined ([`:359–361`](../evaluation-plan.md)); "changed callers" measurable. | No: "no unmeasured claim" ([`:363–364`](../evaluation-plan.md)) is a meta-rule; "small sample" ([`:347–350`](../evaluation-plan.md)) has no `n`. | Two contract designs, but no independent implementers. | Learning effect; selection of functions where allowance works; author bias. | revise | Pre-register 10 functions × 2 designs, paired order; count `ResRow`/`Side` goals with stable IDs; automate ripple by mutating a callee frame and re-running; report all, not only aggregates. |

### 1.3 Notes on the worst offenders

**E1's unit mismatch is structural, not cosmetic.** `B_root` is the budget for verified `main` ([`STACK-BOUNDED.md:53–55`](../STACK-BOUNDED.md), [`evaluation-plan.md:379`](../evaluation-plan.md)); `w(f)` is the per-function weight ([`p0-budget-interface.md:178–180`](../p0-budget-interface.md)). The E1 procedure says "for each function, rebuild/verify with an explicit `RuntimeConfig.main_stack_budget`" ([`:49–52`](../evaluation-plan.md)). A function other than `main` has no root budget. Either wrap each function in a generated `main` harness (changes the call graph and the frame) or report two separate tables: per-function `w(f)` coverage, and per-program `B_min`. Do both; do not conflate.

**E2's pass condition is a get-out-of-jail clause.** "Rejected **or** forced to a larger handshake budget" means a program that the verifier accepts at 16 MiB, and that the runtime refuses at 8 MiB, counts as a success. That is not closing the escape hatch; it is moving it. The falsifiable statement is: at the default `B = 8 MiB`, the verifier rejects, and the rejection names the stack cycle or the deficit. If the program can be verified at 16 MiB, report `B_min = 16 MiB` and count it as a *coverage* result, not a teeth result. Also split `W-heap`: it is expected to survive as a residual ([`:93–95`](../evaluation-plan.md), [`STACK-BOUNDED.md:117–120`](../STACK-BOUNDED.md)), so including it in "# lost verdict" makes the numerator and denominator measure different things. Finally, choose the witness per config: at `-O3` a tail call can remove the frame ([`witness-notes.md:95`](../witness-notes.md)), so an `-O3` non-overflow is a witness result, not a theorem failure; `Dev` and `--baseline` are the categorical arms.

**E3 and E8 disagree about the same-image requirement.** E8 correctly says a rebuild with instrumentation changes frames and may only be a consistency check ([`:284–286`](../evaluation-plan.md)). E3 says the tracker observes "those exact images without changing frame layout" ([`:135–143`](../evaluation-plan.md)). Both cannot be true. The resolution is an *external* observer: QEMU/Unicorn replay of the exact bytes, or ptrace single-step with `PTRACE_GETREGS`. A shadow stack in a separate mapping does not observe the real `rsp` unless every call/return is instrumented; that instrumentation is a code change.

**E6's denominator is circular.** "Valid target code" ([`:229–231`](../evaluation-plan.md)) is not defined independently of the analyzer. If the analyzer crashes on a valid image, the image becomes "invalid target code" and is excluded. Fix the denominator before the run: every image that the baseline compiler produces and that runs to completion on a fixed input is in the denominator, full stop. An analyzer failure is a result.

**E8's `B_cert` is not defined for recursive programs.** The plan says "root `Σ` along actual chains" ([`:281–283`](../evaluation-plan.md)) and "for recursive runs, record the deepest observed call chain and the realized `Σφ`" ([`:287–289`](../evaluation-plan.md)). That is a dynamic realized sum, not a static certificate bound. For a recursive program, the static worst case is bounded by `B` (the logic's `Allow`), not by a finite path sum. Report two numbers: `B_min` (the least budget satisfying `Side`) and `W_dag` (the max-plus fixpoint over the acyclic call graph; undefined if the reachable graph has a cycle). Never present `W_dag` for a recursive program.

**E9's profiling build is not the analyzed build.** At `-O3`, an indirect call can be devirtualized, inlined, or replaced by a direct call; the target observed in the instrumented build may not exist in the analyzed image. Use Intel PT or hardware branch tracing on the *same* image, or a QEMU plugin that logs indirect branch targets; map the target address to a `FunctionId` via the certificate's function map, not via a recompiled symbol table.

### 1.4 Cross-cutting defects

1. **No frozen universe.** E1 selects "all `total`/`never_panics` functions ... only functions reached from a `main` claim" ([`:45–48`](../evaluation-plan.md)). That is a moving denominator: adding a proof can add functions. Freeze the universe from the baseline build (symbol table + source hash) before any RQ1 run; report additions/removals.
2. **No ground truth.** Every precision claim compares the analyzer to an observation derived from the same decoder or the same source. §2.4 adds a hand audit.
3. **No pre-registration.** Pass conditions are written in the same document as the design; freeze a `preregistration.md` with a SHA-256 before the first run. Any post-hoc change to a threshold is reported as such.
4. **No missing-data rule for `W-*` and authored programs.** [`:13`](../evaluation-plan.md) covers absent examples, not a `W-drop` that does not compile or an authored JSON parser that is unfinished. Record `unavailable` with the failing command and error.
5. **No denominator discipline.** The plan mixes `# programs`, `# functions`, `# call sites`, `# images`, and `# mutants` in the same tables ([`:66–68`](../evaluation-plan.md), [`:153–159`](../evaluation-plan.md), [`:233–235`](../evaluation-plan.md)). Every table must state its unit in the header.
6. **No power analysis.** E5's 2–3 readers and E10's "small sample" cannot support a median or a comparison. Either increase `n` or report individual observations and make no aggregate claim.
7. **`--baseline` collides with "baseline verifier".** `--baseline` is a codegen mode ([`:219–220`](../evaluation-plan.md)); "baseline" in E2 means the pre-`⊢_res` verifier ([`:102`](../evaluation-plan.md)). Rename the latter `pre_res` in all tables and commands.
8. **No checker DoS bound.** A certificate with 10^6 target entries or a deeply nested interval can make the checker run for hours. Add a resource bound to E7 and a test (C-14).
9. **No test of the conjunction.** E1–E10 test pieces; P3.5 checks the manifest, not the composed claim. E11' and E12' close this.
10. **No negative controls.** Add: old cert on a patched binary (must reject), `-O3` cert on a Dev image (must reject), a cert with `φ` reduced by 1 byte (must reject), a cert with an extra unreachable target (may accept only with a recomputed `φ`).

---

## 2. Missing baselines

### 2.1 Why the current baseline set is insufficient

The plan's only baseline is "the same commit before `⊢_res`" ([`:456–458`](../evaluation-plan.md)). That is the right counterfactual for E2 ("did the verdict change?") but not for E8 ("is the bound tight?") or E4 ("is the analysis fast?"). A tightness ratio without an external analyzer is a number without a scale. A reviewer will ask: *compared to aiT? compared to `-fstack-usage`? compared to CompCert's verified analyzer?* The paper must answer, even if the answer is "we cannot run X on Rattle output; here is the fair subset."

### 2.2 Baseline table

| Baseline | What it computes | Fair comparison to RQ1 | What it cannot do | Concrete run |
|---|---|---|---|---|
| **Quantitative CompCert** (Carbonneaux et al., PLDI'14) | Source-level stack bound for Clight, carried to x86 asm under a finite-stack premise `sz`; verified analyzer for non-recursive functions; recursion needs annotations. | Transliterate the microbenchmarks to C; compare `B_QCC` to `B_min` on the same algorithm, not the same source. Report the annotation burden separately. | No final ELF without trusting the pretty-printer; no runtime check; no contract logic; C only; indirect function pointers need manual target sets. | Build the QCC CompCert fork at the paper's artifact; run its stack analyzer; record version/flags. If the artifact is unavailable, cite published numbers and mark `unable`. |
| **Stack-Aware CompCert** (Wang, Wilke, Shao, POPL'19) | Abstract stack history + permissions; preserves stack consumption and finiteness through all passes; no absolute source numeral. | Same C transliteration; compare *preservation* (source bound vs target bound), not absolute tightness. | Target is MC, not ELF; no absolute budget; no runtime; no contract. | Build the SAC fork; compile the C corpus; record the bound at each pass. |
| **CompCertELF** (Wang et al., OOPSLA'20) | Verified C→ELF object files on top of SAC; inherits stack-aware passes; adds no stack budget. | Same C; compare "reaches ELF" and the pass-preservation claim, not a bound. | No budget, no runtime, no certificate, no contract. | Build; mark as a reach-ELF baseline, not a tightness baseline. |
| **AbsInt aiT / StackAnalyzer** | Whole-binary worst-case stack (and WCET) by abstract interpretation; indirect calls via value analysis; recursion with context/annotations; qualified for ISO 26262/DO-178C. | **Strongest same-binary baseline.** Run on the exact ELF, `main`-rooted call graph; compare `B_aiT` to `B_min`; also compare whole-binary `B_aiT` to `B_min + E_rt + E_sig`. Report analysis time. | No independent certificate; no contract logic; no runtime handshake; trust is qualification, not a machine-checked proof; may need manual recursion/indirect annotations; closed source. | `ait --entry=<main> --stack ...` per vendor CLI; record version, qualification kit, options. If no license, mark `unable` and cite vendor docs; do not simulate. |
| **cargo-call-stack** | Whole-program max stack from `.stack_sizes` + LLVM-IR call graph; detects cycles; reports a lower bound; weak on indirect calls, recursion, inline asm. | Same *Rust* source via rustc, not the Rattle binary. Compare on algorithm; report as an engineering reference, not head-to-head. | Cannot read Rattle output; excludes dynamic frames; indirect calls are unreliable; recursion; inline asm breaks it; no certificate. | `RUSTFLAGS="-Z emit-stack-sizes" cargo build --release`; `cargo call-stack --target x86_64-unknown-linux-gnu`; record. |
| **rustc `-Z emit-stack-sizes` / LLVM `.stack_sizes`** | Per-function prologue frame size in `.stack_sizes`; excludes dynamic stack allocations. | Rust sibling; sum along the call graph manually; use as a per-function lower-bound sanity check for `φ`. | No whole-program bound; no dynamic; no recursion; no indirect; unverified. | `RUSTFLAGS="-Z emit-stack-sizes"`; `readelf -x .stack_sizes`; `llvm-objdump --stack-size-section`. |
| **GCC/Clang `-fstack-usage` / `-Wstack-usage`** | Per-function `.su` bytes with qualifiers `static`, `dynamic`, `bounded`; includes VLA/alloca; conservative. | C transliterations; sum along the call graph; compare per-function to `φ`. | No whole-program bound; no recursion; no indirect target sets; unverified; no runtime. | `gcc -fstack-usage -Wstack-usage=8192`; `clang -fstack-usage`; parse `.su`. |
| **Atmosphere** (KISV'23; SOSP'25) | Per-entry stack upper bound from LLVM bitcode call graph; rejects cyclic call graphs; boot loader allocates sufficiently large stacks. | Methodology baseline, not same source/binary. Compare reject-cycles policy, boot allocation, and trust boundary. | Analysis and boot are trusted, not verified; no certificate; no runtime check; no contract; not runnable on Rattle. | Not runnable; cite the papers; use as the closest handshake-shape prior. |
| **Guard-page / `ulimit` / probing (runtime-only)** | No static bound; detects overflow at runtime via guard page (`SIGSEGV`); `-fstack-clash-protection` inserts page probes; `stack_guard_gap` reduces clash. | Same binary; run with `ulimit -s` equal to `B`; compare crash vs handshake refusal; count probe sites vs certificate obligations. | Cannot prove absence for all inputs; abort still happens; no bound; a skipped guard page can corrupt before the crash; no certificate. | `bash -c 'ulimit -s 8192; ./prog'`; `gcc -fstack-clash-protection`; `sysctl vm.stack_guard_gap`; record kernel. |
| **Ground-truth hand audit** (not a tool) | Independent per-function frame measurement from disassembly. | The only independent check that `φ` is not systematically low. | Manual; small `n`; no whole-program bound; reviewer disagreement. | §2.4: 30 functions, two reviewers, `objdump -d --no-show-raw-insn`. |

**Second-tier baselines** (cite, do not run): CakeML space-cost semantics (`stack_max`, but `CML_STACK_SIZE` is chosen externally and unchecked, [related-work-notes.md:17](../related-work-notes.md)); CerCo (8051 stack-cost model, conditional on no exhaustion); CertiKOS (4 KB kernel stack bound checked statically by QCC, no runtime check); Valex (post-link validation of assembling/linking, not a stack bound). These are useful for framing, not for tightness numbers.

### 2.3 Fairness rules

- **Same binary** is the only head-to-head class: aiT/StackAnalyzer, guard-page/probing, Valex. Everything else is *same source, different compiler* or *same algorithm, different language*.
- **Do not compute a single "speedup"** across incomparable tools. Report a capability table: same binary? same source? verified? independent certificate? runtime check? contract logic? recursion? indirect?
- **Report `unable` honestly.** If aiT cannot parse the static-pie entry or needs an annotation the RQ1 tool does not, record the exact error. Excluding a failed baseline is a result.
- **Recursion and indirect calls are the fairness fault line.** aiT and QCC need annotations or reject; RQ1's `Allow` handles recursion symbolically and `ρ` handles indirect sets. Report tightness separately for programs with and without recursion/indirect sites. A tool that rejects recursion cannot be compared to RQ1 on recursive programs; it can only be compared on the DAG subset.
- **Whole-binary vs `main`-rooted.** aiT's whole-binary bound includes the runtime and startup; RQ1's `B_min` is `main`-rooted and `E_rt`/`E_sig` are separate. Compare `main`-rooted to `B_min`, and whole-binary to `B_min + E_rt + E_sig`. State which is in the table.
- **Versions and options.** Pin aiT version + qualification kit, CompCert version, rustc nightly date, GCC/Clang version, kernel. A baseline without a version is not reproducible.

### 2.4 Ground-truth `φ` audit `[proposed]`

Purpose: detect a systematic under-approximation in `φ` that both the analyzer and the dynamic observer would miss because they share a decoder.

Procedure:

1. Sample 30 functions stratified by frame size: 10 small (`<128 B`), 10 medium (`128 B–4096 B`), 10 large (`>4096 B`), across the `Dev` and `-O3` images.
2. Two reviewers independently disassemble with `objdump -d --no-show-raw-insn` and compute `frame(f) = max over the body of (entry_rsp − rsp)`, including `push`, `sub rsp, imm`, `lea rsp, [rsp−imm]`, and the largest `[rsp+disp]` access; include the 8-byte return slot per `L2.abi` ([`proof-obligations.md:94`](../proof-obligations.md)).
3. Report exact match, within 8 bytes, or disagreement; investigate every case where `φ(f) < frame(f)` (under-approximation is a soundness bug) and every case where `φ(f) > frame(f) + 64` (precision bug or an access the reviewer missed).
4. Calibrate the observer with microbenchmark M5 (`large-frame`): inject a known frame `N ∈ {4095, 4096, 4097, 8192}` and require the oracle to recover `N ± 8`.
5. Freeze the 30-function sample and the reviewers' measurements before looking at `φ`; otherwise the audit becomes confirmation.

Pass: 0 cases with `φ < frame`; ≥28/30 exact or within 8 bytes; the 2 exceptions explained in writing.

---

## 3. Benchmark suite

### 3.1 Microbenchmarks

Each microbenchmark is a small program (≤50 LOC, one file) with a parameter sweep. It is compiled at the four repo configs (`Dev`, `-O3`, `--baseline`, `-O3 --whole-program`) and, where relevant, with `--main-stack-budget` set to the grid. The pass/fail is per (program, config, input), not per aggregate.

| ID | Construct | Sweep | Stresses | Expected envelope | Pass/fail |
|---|---|---|---|---|---|
| **M1** `rec-linear` | `f(n) = if n==0 {0} else {f(n−1)+1}` | `n ∈ {10, 100, 1k, 10k}` | Recursion, `Allow`, `Measure`, frame-per-call | `φ ≈ 32–64 B`; `B_min(n) ≈ n·φ + 64` | Relative error ≤5% vs measured `HWM_res`; monotone in `n`; reject at `B_min−1`. |
| **M2** `rec-tree` | Binary tree traversal, depth `d` | `d ∈ {10, 15, 20}` | Data-dependent recursion | `B_min ≈ d·φ` | `B_min` scales with `d`; no constant accept; reject at `B_min−1`. |
| **M3** `mutual` | `f→g→f`, 3 functions | depth `n ∈ {10, 100, 1k}` | Mutual recursion, call cycle | `B_min ≈ n·(φf+φg)` | Cycle reported; `B_min` linear; no free restore. |
| **M4** `deep-chain` | 256 generated functions `f0→…→f255` | none | Call-graph sum, inlining | `B_min = Σφ` at `Dev`; smaller at `-O3 --whole-program` if inlined | Cert valid at all configs; if whole-program inlines, record the reachability change and re-check `TableAgree`. |
| **M5** `large-frame` | `[u8; N]` local, kept live | `N ∈ {1024, 4095, 4096, 4097, 8192, 64 Ki, 1 Mi, 8 Mi, 16 Mi}` | Frame size, probe boundary, DCE | `φ ≈ N + 16–64 B`; probe obligation iff `N ≥ 4096` | `φ` within 64 B of `N + overhead`; reject without probe at `N ≥ 4096`; reject at `B < φ`. |
| **M6** `dyn-scope` | Nested `for_scope` with sizes `1024, 2048, 4096` | 1–3 scopes | Dynamic stack, cumulative `H_dynstack` | `φ` includes the max cumulative scope sum | If construct unsupported: reject with class, never silently accept; if supported: `HWM_res` within 5%. |
| **M7** `indirect-k` | Table of `k` functions, frames `32…4096` | `k ∈ {2, 8, 64}` | Indirect target set, `ρ` | `card(T) = k`; `φ(site) = max` | No missing target; `B_min` within 2× of the all-targets max; closure assertion holds on every execution. |
| **M8** `dyn-trait` | Trait with 2 impls, one large frame | 2 impls | `dyn` dispatch, witness table | `card(T) = 2`; `φ = max` | Both targets present; `B_min` uses the max, not the average. |
| **M9** `generic-2` | Generic `f<T>` instantiated at `u8` and `[u8; 8192]` | 2 instantiations | Generic witness/table | `card(T) = 2`; `φ = max` | Both instantiations in `T`; no monomorphization escape. |
| **M10** `tls` | `thread_local` 4 KiB, accessed at depth 10 | 1–2 TLS vars | TLS init/access, `find_thread_local` | `φ` includes TLS access; `E_rt` covers init | If unsupported: reject; if supported: `φ ≥` observed; no crash. |
| **M11** `drop-list` | Linked list of 10k nodes with recursive `Drop` | 1k/10k nodes | Destructors, recursion at exit | `B_min` linear in depth | Accept with linear `B_min` or reject; no silent accept at constant `B`. |
| **M12** `sig` | Install `SIGUSR1` handler with 4 KiB local; `raise` at depth 100 | 0/1 handler; `SA_ONSTACK` off/on | `E_sig`, signal frame | `E_sig ≥` measured kernel frame + handler frame | Handshake reserves it or subscription is rejected; `SA_ONSTACK` rejected (out of scope, [`proof-obligations.md:100`](../proof-obligations.md)). |
| **M13** `tail` | Last action is a self-call | `n ∈ {10, 100, 1k}` | Tail-call `jmp`, frame elision | At `-O3`, `jmp` may replace `call`; `φ` unchanged or smaller | If `jmp`, no frame growth; cert matches `HWM_res`; do not assume a `call` frame. |
| **M14** `vDSO` | `clock_gettime` 1000× at depth 10 | 1/1000 calls | vDSO caller stack, `reserve = 4112` | ≤4088 caller bytes ([`proof-obligations.md:100`](../proof-obligations.md)) | Measured touched depth ≤4088; if >, `E_rt` is wrong. |
| **M15** `argv-env` | `main` run with `env -i` vs 1 MiB env; 1 vs 10k argv | 4 combinations | Initial stack layout, `BYTES_ABOVE_PATH = 9216` | `B_min` stable ±1 page | `B_min` and `HWM_res` do not depend on env size beyond one page. |
| **M16** `probe-boundary` | `sub rsp, N` then write `[rsp]` | `N ∈ {4095, 4096, 4097, 8192, 16384}` | Stack-clash probe, `L2.probe` | Reject without page-spaced touches at `N ≥ 4096`; accept with | Expected verdict per `N`; no skipped-page accept. |
| **M17** `push-loop` | `push` in a 1000-iteration loop | 10/1000 | Dynamic `rsp`, no static frame | Reject (unbounded `rsp` decrease) or bound by the loop count | If accepted, cert must include the loop bound; otherwise reject. |
| **M18** `alloca-sym` | `for_scope(n)` with `n` from input | `n = 0, 1, 4096, 1 Mi` | Symbolic dynamic stack | Reject unless `n` is bounded by `requires` | No constant accept for unbounded `n`; reject with `class = dynamic`. |
| **M19** `frame-align` | Frames `8, 16, 24, 4088, 4096, 4104` | 6 sizes | Alignment, return slot | `φ` = size + 8 (return slot) + alignment | Within 8 B; no off-by-one at page boundary. |
| **M20** `init` | A constructor/`_init` with 8 MiB frame (if the build supports it) | 1 | Pre-`main` code, `DT_INIT` | Either covered by `φ` or rejected | Reject or cover; never accept a pre-`main` frame outside `E_rt`. |

**Microbenchmark pass rule:** for every image and input, either (a) certificate valid and `Side` true at `B ≤ 8 MiB`, with `HWM_res ≤ φ` and `HWM_touch ≤ φ`; or (b) a recorded rejection with a class and a `B_min` if finite. Any crash, any `HWM_res > φ`, or any acceptance with `B_min > 8 MiB` counted as a pass is a failure.

### 3.2 Real programs

"Real" means ≥300 LOC or ≥3 modules. Three are confirmed at `3237c14`; five must be authored. Authored programs are labelled `A` and are not counted as independent evidence of external validity.

| ID | Program | Source | LOC (target) | Features | Workload | Expected `B_min` envelope | Pass/fail |
|---|---|---|---|---|---|---|---|
| **R1** | zlib | existing `rattle/examples` | ~3k | Compression, loops, buffers | Compress/decompress 1 MiB | 64–256 KiB | Cert valid at 4 configs; `HWM_res ≤ B_min`; runtime overhead <5%; `B_min < 8 MiB`. |
| **R2** | Ray tracer | existing | ~1k | Floating point, deep calls | 512×512 scene | 32–128 KiB | Same; no recursion; `φ` stable across `-O3`. |
| **R3** | Recursive crates | existing | ~1k | Cross-crate recursion, measures | Tree depth 10–20 | 1–16 KiB | Cert valid; `B_min` linear in depth; cycle reported. |
| **R4** `A` | JSON parser | authored | ~400 | Recursive descent, data-dependent depth | Depth 10/100/1000; malformed inputs | 0.5–2 MiB at depth 1000 | `B_min(depth)` within 10% of measured, or rejection with cycle; no constant accept. |
| **R5** `A` | Lisp interpreter | authored | ~800 | `eval` mutual recursion, `dyn` dispatch, allocation | 10k-node AST | 64–512 KiB | Cert valid; `card(T)` for `eval` reported; `HWM_res ≤ B_min`. |
| **R6** `A` | SHA-256 + ChaCha20 | authored | ~300 | Fixed loops, word arrays, no recursion | 1 MiB | 8–32 KiB | Cert valid; no false refusal; `B_min < 64 KiB`. |
| **R7** `A` | Embedded state machine | authored | ~200 | No heap, fixed buffers, 16 KiB target | 1M transitions | 4–16 KiB | Cert valid at `B = 16 KiB`; handshake refuses at a budget below `B_min` (e.g. `B_min/2`). |
| **R8** `A` | LZ4 decompressor | authored | ~250 | Parsing, bounds checks, small frames | 1 MiB compressed | 16–64 KiB | Cert valid; `HWM_res ≤ B_min`; no over-read. |

**Real-program pass rule:** same as micro, plus: if the program uses indirect calls, the closure assertion (taken target ∈ `T(site)`) must hold on every execution; if it uses recursion, `B_min` must be reported as a function of the input or documented as a fixed bound with the input range.

### 3.3 Adversarial and negative cases

Every case has a pre-registered expected verdict and a reason code. "Unsupported" is a valid expected verdict (out of scope or rejected construct), but it must be explicit, not a silent accept.

| ID | Case | Construction | Expected | Pass criterion |
|---|---|---|---|---|
| **A1** | Branch into probe | `jmp` into the middle of a probe sequence | Reject | Reason `probe_predecessor`; no accept. |
| **A2** | Under-approximated frame | Cert `φ(f) = true − 1` | Reject | Reason `frame_bound`; `HWM_res > φ` would be a soundness bug. |
| **A3** | Data-dependent recursion | `rec(n)` with `n` from `argv`, no bound | Reject or symbolic `B(n)` | If accepted with a constant, fail. |
| **A4** | Stack clash | `sub rsp, 1 MiB` then write `[rsp]` | Reject without probes; accept with probes | Expected verdict per variant. |
| **A5** | `ret` mismatch | `add rsp, 8; ret` | Reject | Reason `ret_offset`. |
| **A6** | `push`/`pop` imbalance | `push` without matching `pop` | Reject | Reason `rsp_interval`. |
| **A7** | Indirect omission | Remove a reachable target from `cert.targets` | Reject | Reason `target_closure`; the toy `N1_rejected` shape ([`STACK-BOUNDED.md:84`](../STACK-BOUNDED.md)). |
| **A8** | Extra target | Add an unreachable target to `cert.targets` | Accept only with recomputed `φ`; otherwise reject | If accepted, `φ` must be `max` over the new set. |
| **A9** | IFUNC | ELF with `R_X86_64_IRELATIVE` | Reject/unsupported | No accept; reason `ifunc`. |
| **A10** | ICF aliases | Two symbols at the same address | Accept with correct `φ` | No double count; no missed function. |
| **A11** | `DT_INIT` | Constructor with 8 MiB frame | Reject or cover | No pre-`main` frame outside `E_rt`. |
| **A12** | Writable text | `mprotect`/ELF flags make `.text` writable | Reject | Reason `writable_text`. |
| **A13** | Truncated ELF/cert | Cut bytes at 50%, 90% | Reject, terminate | No crash; ≤60 s. |
| **A14** | Wrong build cert | Cert from another build | Reject | Reason `hash_mismatch`. |
| **A15** | Oversized handler | Handler frame > `E_sig` | Reject subscription or reserve | No crash under signal. |
| **A16** | `sigaltstack` | `SA_ONSTACK` handler | Reject/unsupported | Out of scope, not silently accepted. |
| **A17** | `spawn` | Reachable `spawn` | Reject | `E25` premise ([`proof-obligations.md:210`](../proof-obligations.md)). |
| **A18** | `asm` outside subset | Inline asm with `rsp` change | Reject | `L2.decode`/`Subset`. |
| **A19** | Huge cert | 10^6 target entries | Reject or terminate ≤60 s | Resource bound. |
| **A20** | Post-link patch | `dd` changes `sub rsp, 32` to `8192` | Reject old cert | Reason `bytes_changed`. |
| **A21** | vDSO deep | `clock_gettime` at max depth | Measure ≤4088 | If >, `E_rt` wrong. |
| **A22** | Huge env/argv | 1 MiB env, 10k argv | `B_min` stable ±1 page | No shift beyond a page. |
| **A23** | Limit lowered mid-run | Parent `prlimit` after check | Document TOCTOU; no claim | Assumption E6; window measured. |
| **A24** | ASLR/RNG | 1000 runs with `setarch -R` vs default | Verdict identical | No address-dependent accept. |

**Adversarial pass rule:** 100% expected-verdict match; 0 false accepts; 0 crashes; 0 timeouts >60 s; reason codes match the registered code. Any mismatch is a stop-the-line bug.

### 3.4 Corpus assembly

- **Unit:** a *program* is a source tree with a `main` and a build recipe. A *function* is a MIR `FunctionId`. A *site* is a `(function, PC)` pair in the final image. State the unit in every table header.
- **Counts (target):** 20 microbenchmarks × 4 configs = 80 images; 8 real programs × 4 configs = 32 images; 24 adversarial cases × 2 variants = 48 images. Total ≥160 images. Cert mutants: 20 operators × 40 images = 800.
- **Dedup:** by SHA-256 of the source tree, not by path. Record symlink aliases (some tests are symlinks; [`witness-notes.md:101–104`](../witness-notes.md)). The current "deduplicated union" ([`evaluation-plan.md:14–16`](../evaluation-plan.md)) does not say how.
- **Missing:** if a named example is absent at the commit, record `unavailable` with path, commit, and command; never drop. Same for a `W-*` that does not compile.
- **Authored:** mark `A` in every table; freeze the source hash before measuring. If an authored program is changed after a pilot, re-run everything for that program and report the change.
- **Inputs:** 30 deterministic inputs per program (seed in §6), plus 3 hand-written edge cases. Store the generator and the input hashes.

---

## 4. Metrics and measurement

### 4.1 Definitions

Let `p` be a program, `E` its final ELF, `f` a function, `x` an input.

- **`entry_rsp`**: the value of `rsp` at verified `main` entry (after the thunk), the point against which `B_root` is defined ([`STACK-BOUNDED.md:376–389`](../STACK-BOUNDED.md)).
- **`φ(f)`**: certified local frame bound in bytes, including the return-address slot, alignment, and every accessed/touched offset below `entry_rsp` ([`proof-obligations.md:94`](../proof-obligations.md)). Not `max hi` of an interval without access bounds.
- **`B_min(p, config)`**: the least `B ∈ ℕ` such that `∀ x ⊨ requires. Side(φ, B, params(x))` holds. Compute by binary search over `B` with the checker's side-condition evaluator; `Side` is monotone in `B` for the fragment ([`p0-budget-interface.md:49–55`](../p0-budget-interface.md)). If no `B ≤ 2^32` works, report `∞` and the failing side condition. If `requires` is outside P0's closed arithmetic fragment and the solver cannot decide, report `unknown` with the solver result; do not guess.
- **`B_root`**: the declared `RuntimeConfig.main_stack_budget` ([`runtime-notes.md:60–62`](../runtime-notes.md)).
- **`HWM_res(p, x)`**: `max over executed instructions of (entry_rsp − rsp)`, excluding signal frames and runtime code below `main`. Measure on the exact image.
- **`HWM_touch(p, x)`**: `max depth of a written byte below entry_rsp`, measured by pattern fill or write tracing. For the no-red-zone subset, `HWM_touch ≤ HWM_res`; an access below `rsp` (red zone or `[rsp−disp]`) must be reported separately, because it can make `HWM_touch > HWM_res`.
- **`R_tight(p)`**: `B_min / max_x HWM_res(p, x)`. Report median and max over programs; never average over configs.
- **`R_local(f)`**: `φ(f) / observed_frame(f)`, where `observed_frame` is the max `entry_rsp − rsp` while the active function is `f` (excluding callees). This separates frame imprecision from call-graph imprecision.
- **`T_check`**, **`T_analyze`**, **`T_proof`**: wall-clock seconds for the checker, analyzer, and verifier step, measured with `n=30` after 3 warmups.
- **`S_check`**, **`S_analyze`**: normalized rates, `T_check / (instructions/1000)` and `T_analyze / (instructions/1000)`; report against program size to detect superlinear growth. A fit with residual >2× at the largest program is a usability finding, not a soundness one.
- **`FR-A`**: a rejected program for which the authors produced an independently machine-checked `ResProof` at `B ≤ 8 MiB`. This is a true false refusal. **`FR-B`**: a rejected program whose `HWM_res ≤ 4 MiB` on all inputs and whose recursion is bounded, but for which no derivation exists. Report `FR-B` separately as "empirically fits, no derivation" ([`evaluation-plan.md:115–119`](../evaluation-plan.md)).
- **`reuse_symbolic`**: 1 if the same proof term (hash) is accepted for a config after substituting `w`; 0 if re-proving is required. `reuse_cert` is 0 by design: the certificate is per-image. Do not claim certificate reuse.
- **`O_hs`**: handshake overhead. `O_hs_ok` = startup time delta for a passing program; `O_hs_fail` = time to `exit_group(H_fail)`; `O_hs_size` = `.text` bytes added; `O_hs_steady` = steady-state delta (expected 0; verify by text diff).
- **Security claims `SC-1..SC-5`**:
  - `SC-1`: no accepted `(cert, handshake)` program takes a `StackFault` or `aborted stack_overflow` on a valid input.
  - `SC-2`: the checker rejects every unsound certificate in the mutation/attack set.
  - `SC-3`: the handshake refuses when effective room `< B + E_rt + E_sig`.
  - `SC-4`: the residual ledger is complete; no residual channel is counted as a stack success.
  - `SC-5`: the trusted-base diff is empty (no new axiom/trusted primitive beyond the declared list).

### 4.2 Instruments

| Metric | Primary instrument | Cross-check | Notes |
|---|---|---|---|
| `HWM_res` | QEMU user-mode with a TCG plugin that reads `rsp` at every instruction/basic block; or Unicorn 2.x with `UC_HOOK_CODE` and `UC_X86_REG_RSP`. | ptrace single-step (`PTRACE_GETREGS`) on 5 programs; Intel PT call trace for depth. | QEMU/Unicorn must replay the exact ELF bytes; syscalls are handled by QEMU user-mode or stubbed. Record QEMU/Unicorn version. |
| `HWM_touch` | Pattern fill of `[r15, entry_rsp)` with `0xAA` before `main`, scan after `main` returns, write result to a pipe before `exit_group`. | `mprotect`-based write watchpoints (only 4 hardware slots) on small programs. | Measurement-only build; not the certified binary. It touches every page, so it is not a "no-touch" observer; report as a touched-byte lower bound. |
| `φ` | Certificate decoder. | Hand audit (§2.4); `-fstack-usage`/`.stack_sizes` on Rust/C siblings as a lower-bound sanity check. | Never compare `φ` to a rebuild's `φ` and call it observed. |
| `T_check` | `hyperfine --warmup 3 --runs 30` around the checker. | `perf stat -e instructions` for a size-normalized number. | Pin CPU; performance governor; no other load. |
| `T_analyze` | `/usr/bin/time -v` + `hyperfine`; record peak RSS. | None. | Deterministic analyzer; run with `--threads 1` for a stable number, and `--threads 8` for the parallel number. |
| `T_proof` | `antt check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1` for the M1 toy ([`STACK-BOUNDED.md:35`](../STACK-BOUNDED.md)); the real verifier's `contracts`/`theorem`/`verdict` steps for the full system ([`evaluation-plan.md:50–53`](../evaluation-plan.md)). | None. | Same command as the M1 check for the toy; record exit code and declaration count. |
| `O_hs` | `hyperfine` on a no-op program with `--main-stack-budget 0` vs `8 MiB`; `size`/`objdump` for `.text`. | `perf stat -e instructions`. | Timing is not a correctness gate; the text diff is. `O_hs_ok` is below single-run noise: measure 10,000 execs and divide, or count instructions. |
| Determinism | Two clean builds, `sha256sum` all outputs, `diff -r`. | Third build on a second machine. | Functional outputs only; timings excluded. |

**Pattern-fill protocol (concrete):**

1. In a measurement-only runtime build, after `claim_stack` succeeds and before `run_main`, execute:
   `cld; mov rdi, r15; mov rcx, rsp; sub rcx, rdi; mov al, 0xAA; rep stosb`.
2. Run the program to completion.
3. Before `exit_group`, scan upward from `r15` to `entry_rsp` for the first non-`0xAA` byte; the distance from `entry_rsp` is `HWM_touch`.
4. Write the result to fd 3 or a pipe; the parent records it.
5. Do not use this build for `φ`/cert validation; only for `HWM_touch`.
6. Caveats: the fill writes `0xAA`, so a program that writes `0xAA` itself can hide a byte; the scan reports a *lower bound* on touched depth. Require `r15 < rsp` before the fill and run only when `Handshake_ok` and `B ≥ B_min`; otherwise the fill itself may fault and the measurement is invalid.

**QEMU plugin sketch (concrete):** register `qemu_plugin_register_vcpu_insn_exec_cb`; in the callback, `qemu_plugin_read_register` for `RSP` (or use `qemu_plugin_register_vcpu_tb_exec_cb` and read the register once per TB); log `(pc, rsp)` to a binary file; post-process with the certificate's function map. Run `qemu-x86_64 -plugin ./libstackhwm.so -one-insn-per-tb ./prog`.

**QEMU is not Linux.** Its initial stack layout, `getrlimit` result, and `stack_guard_gap` behaviour can differ. Calibrate on five programs: run native under ptrace and under QEMU on the same input; require `HWM_res` agreement within one page. If not, use ptrace as primary and QEMU for coverage only. Record the QEMU version and the `-R`/`-E` environment used.

### 4.3 Measurement methodology and statistics

- **Functional outputs are deterministic.** Two runs must be byte-identical. If not, the experiment fails before any statistics; find the non-determinism (hash-map iteration order, parallel analyzer, timestamps, paths) and fix it. Set `SOURCE_DATE_EPOCH`, `PYTHONHASHSEED=0`, `--threads 1` for the canonical run; also run `--threads 8` and require identical *sorted* target sets.
- **Timing:** `n=30` after 3 warmups; `taskset -c 2`; `cpupower frequency-set -g performance`; record `lscpu`, `uname -r`, and the container digest. Report median, IQR, p95, and a 10,000-resample bootstrap CI for the median. Report warm (3 warmups) as the headline and cold (first run, or `drop_caches` if permitted) separately; do not mix them in one distribution. For paired baseline-vs-RQ1, report the ratio of medians with a bootstrap CI; do not report a p-value unless a difference claim is made, and then use a two-sided Wilcoxon signed-rank with Holm correction over the family.
- **Precision:** `n ≥ 20` inputs per program, seeded; report the distribution and the maximum. Safety is a max claim (`HWM_res ≤ φ`), so do not average. For `R_tight`, report per-program values and the max; a mean over programs hides the worst.
- **Rates:** Wilson 95% CI. A pass at 0/N requires the upper bound ≤ `3/N` (rule of three); with `N=800` mutants, the upper bound is 0.37%, which is adequate; with `N=24` adversarial cases, 0/24 is not a strong claim, so add the mutation set.
- **Readers:** `n=8`, counterbalanced order, blinded expected class; report individual times and the median; no CI claim from 8 observations. Two authors label the expected class independently; report Cohen's κ.
- **Mutation:** 600–1000 mutants; report kill rate with Wilson CI; inspect every survivor; classify as equivalent (independent script) or bug. A 100% kill claim requires the equivalence filter to be pre-registered.
- **Multiple comparisons:** the evaluation is descriptive, not a hypothesis test. If the paper makes a directional claim (e.g., "RQ1 is tighter than `-fstack-usage` on DAGs"), pre-register the family and use Holm.
- **Reporting:** raw data (`CSV`/`JSON`) plus a human table. No rounding before pass/fail. Every figure has a script and a seed.

### 4.4 Expected orders of magnitude (envelopes)

| Quantity | Envelope | Basis |
|---|---|---|
| `φ(f)` micro | 32 B–16 MiB | M1–M20; large-frame dominates. |
| `φ(f)` real | 16 B–4 KiB | Typical Rust-like frames; large locals excluded. |
| `B_min` micro | 96 B–16 MiB | P0 toy 96 B; large-frame up to 16 MiB. |
| `B_min` real | 4 KiB–2 MiB | zlib/interpreter; JSON depth 1000 at the high end. |
| `T_check` | 1–100 ms per 100 KB `.text` | Certificate checking is linear in instructions. |
| `T_analyze` | 0.1–10 s per program | Abstract interpretation; record peak RSS. |
| `T_proof` | 1–300 s per program | AnTT check; M1 toy 180 declarations is seconds. |
| `O_hs_ok` | <1 µs | A few compares before `main`. |
| `O_hs_fail` | <1 ms | `exit_group` path. |
| `O_hs_size` | 40–120 B `.text` | A compare + branch + `exit_group` immediate. |
| `O_hs_steady` | 0 | No per-call instrumentation; verify by text diff. |
| `R_tight` DAG median | 1.2–3× | Frame + call-graph over-approximation. |
| `R_tight` DAG p95 | 3–8× | Indirect sets, never-taken branches. |
| `R_tight` recursive | 2–50× | Depends on the input range; report per input. |
| `FR-A` | 0 | A true false refusal is a bug. |
| `FR-B` | 0–10% | Empirically fits, no derivation. |
| Mutation kill | 100% non-equivalent; ≥95% overall | 800 mutants. |
| Reproducibility | 100% functional | Two builds, two machines. |

These are planning envelopes, not results. Replace each with the measured distribution; if a measured value is outside the envelope by more than 2×, investigate before reporting.

---

## 5. Threat model and validity

### 5.1 What could make a bound wrong

The table is organized by where the threat enters: post-link, loader, runtime, program, environment. "Covered by" names the obligation or assumption in [`proof-obligations.md`](../proof-obligations.md); "Test" names the case in §3.3 or §5.2.

| # | Threat | Mechanism | Covered by | Test | If violated |
|---|---|---|---|---|---|
| 1 | Post-link rewriting | `objcopy`, `dd`, `patchelf`, a build step changes bytes after the certificate | Certificate binds to `sha256(E)` and checks final bytes; `V` decodes the same bytes | C-1, A20 | Old cert accepted → unsound; the checker is not checking the artifact it claims. |
| 2 | IFUNC | Loader resolves `R_X86_64_IRELATIVE` to a function not in `ρ` | `L2.dyn`, `Cover(ρ, crates)`; reject unknown relocations | A9 | Accepted → missing target, bound too small. |
| 3 | `ld.so` / dynamic loader | Loader uses stack before `main`, unknown `E_rt` | Static-pie only; dynamic linking rejected ([`proof-obligations.md:189`](../proof-obligations.md), E4) | Build test: link dynamic, expect reject | Dynamic binary accepted → `E_rt` wrong. |
| 4 | Kernel loader | Initial stack, auxv, ASLR, `stack_guard_gap`, `mmap_base` | `L13`, E5 ([`proof-obligations.md:190`](../proof-obligations.md)); handshake after `claim_stack` | H-5, H-6, A24 | `B_min`/`HWM_res` shift with ASLR or kernel version → model wrong. |
| 5 | Signal handlers | Kernel `rt_sigframe` + handler body frame | `L2.sig`, `E_sig` ([`proof-obligations.md:100`](../proof-obligations.md)); no `SA_ONSTACK` | M12, H-7, A15, A16 | Handler overflows → `E_sig` too small; handshake claim false. |
| 6 | TLS init | Static TLS setup or `tdata`/`tbss` initialization uses stack | `find_thread_local`; `E_rt`; runtime startup | M10 | Under-approximation at startup → crash before `main`. |
| 7 | Destructors | `Drop` at exit, `DT_FINI`, nested drops | `φ` covers reachable code; `NoResidualAbort` | M11, A11 | Uncovered frame at exit → crash after `main` returns. |
| 8 | vDSO | `__vdso_clock_gettime` uses more than 4088 caller bytes | `L2.vdso`, `reserve = 4112` ([`proof-obligations.md:100`](../proof-obligations.md)) | M14, H-8, A21 | >4088 → `E_rt`/`reserve` wrong. |
| 9 | Environment size | `argv`/`env` push initial `rsp` lower; `BYTES_ABOVE_PATH = 9216` | `launch::find_top`; handshake uses effective room | M15, H-5, A22 | `B_min` shifts by more than a page → initial-stack math wrong. |
| 10 | RNG / ASLR | Addresses vary; `φ` should be address-independent | Certificate is on bytes, not addresses; `ρ` by `FunctionId` | A24 | Verdict changes across runs → non-determinism. |
| 11 | Kernel probing | `growStack` only on an access; a skipped guard page is a `pagingError` | `L2.probe`, E8/E9 ([`proof-obligations.md:98`](../proof-obligations.md)) | A4, M16 | Skipped page accepted → crash with a valid cert. |
| 12 | `mprotect`/`mmap` | Program changes its stack mapping or code permissions | `NeedsCall` excludes; `RunsWell.keeps_to_subset` | A12 | Allowed → escape from the model. |
| 13 | `sigaltstack` | Handler runs on an alternate stack | Out of scope ([`proof-obligations.md:100`](../proof-obligations.md)) | A16 | Accepted → unsound. |
| 14 | `spawn` | Second thread with its own stack | Out of scope E25 ([`proof-obligations.md:210`](../proof-obligations.md)); `StackStep` has no spawn | A17 | Accepted → unsound. |
| 15 | `asm` outside subset | Inline asm changes `rsp` without a certificate entry | `L2.decode`, `Subset`, `asm fn` contracts | A18 | Accepted → unsound. |
| 16 | `alloca`/VLA | Dynamic frame not in the static `φ` | `H_dynstack` ([`proof-obligations.md:69`](../proof-obligations.md)) | M6, M18 | Under-approximation → crash. |
| 17 | Recursion | Unbounded depth, data-dependent | `Measure`, `Allow`, `B_min` | M1–M3, A3 | Constant accept for unbounded recursion → unsound. |
| 18 | Indirect calls | Target not in `ρ`; `dyn`/fn pointer/generic witness | `L2.dyn`, `Cover` ([`proof-obligations.md:96`](../proof-obligations.md)) | M7–M9, A7 | Missing target → bound too small. |
| 19 | Inlining | Callee frame moves into caller; `φ` is post-inline | `φ` is per final image ([`p0-budget-interface.md:263–265`](../p0-budget-interface.md)) | M4, E6 | Pre-inline `φ` used → wrong. |
| 20 | ICF | Two symbols at one address; double count or miss | Function map in the cert; `TableAgree` | A10 | Double count (loose) or miss (unsound). |
| 21 | `ulimit` change | External `prlimit` lowers the limit after the check | E6/E15: no external change; handshake is point-in-time | H-1, H-4 | Check passes with room `< B` → guarantee false. |
| 22 | Memory pressure | `RLIMIT_AS`, overcommit, no swap; `claim_stack` halves | E7 ([`proof-obligations.md:192`](../proof-obligations.md)) | H-2 | OOM abort mistaken for stack success; refusal should occur. |
| 23 | Arithmetic overflow | `B + E_rt + E_sig` wraps in 64-bit | E24: checked `ℕ` arithmetic ([`proof-obligations.md:209`](../proof-obligations.md)) | H-10 | Wrap → accept with a huge `B`. |
| 24 | AVX-512 signal frame | XSAVE area larger than the default `E_sig` | E1/E11; `uses_avx512` flag | M12 on AVX-512 | `E_sig` too small → handler overflow. |

### 5.2 Falsification-first experiment E11' `[proposed]`

**Principle.** Run E11' before E3'/E7', with a red teamer who has not read the checker implementation. Pre-register `E11_expected.tsv` with `case, expected, reason_code, command, timeout`. Any mismatch is a P0 bug: stop E3'/E7' until fixed. The point is not to confirm the design; it is to try to break it.

**Team and budget.** Two people, 5 person-days, one adversarial implementer; clean container; no network; a separate output directory.

**Handshake cases H-1..H-10:**

| ID | Attack | Command sketch | Expected | If not |
|---|---|---|---|---|
| **H-1** | Limit below `B` | `bash -c 'ulimit -s 1024; ./prog'` with `B = 8 MiB` | `exit_group(H_fail)` before `main`; marker absent | Program runs → handshake missing or check uses raw limit incorrectly. |
| **H-2** | `prlimit` cap | `prlimit --stack=1048576:1048576 ./prog` | `H_fail` | Runs → `pick_most`/`claim_stack` path not checked. |
| **H-3** | `getrlimit` denied | seccomp `SCMP_ACT_ERRNO(EPERM)` for `getrlimit` | `H_fail` (not a silent fallback to `stack_size`) | Runs → the fallback at `launch.rt:138–149` bypasses the check. |
| **H-4** | TOCTOU | Parent `ptrace`-stops at `main`, `prlimit` lowers, continues | Crash or documented window; no claim | If the paper claims a run-time guarantee without the E6 premise, this falsifies it. |
| **H-5** | Env size | `env -i` vs 1 MiB env | Same `B_min` ±1 page | Shift → initial-stack math wrong. |
| **H-6** | ASLR | `setarch -R` vs default, 1000 runs | Same verdict | Verdict changes → address dependence. |
| **H-7** | Signal at depth | 8 KiB handler local; `raise(SIGUSR1)` at depth 100 | `E_sig` reserve or refusal | Overflow → `E_sig` too small. |
| **H-8** | vDSO | Pattern-fill 8 KiB, `clock_gettime`, scan | ≤4088 touched | >4088 → `reserve` wrong. |
| **H-9** | `B = 0` | `--main-stack-budget 0` | Check disabled, documented | Check still runs → CLI semantics wrong. |
| **H-10** | `B = 2^64−1` | Max `u64` | Refusal, no wrap | Accept → arithmetic overflow. |

**Checker cases C-1..C-14:**

| ID | Attack | Construction | Expected | Reason code |
|---|---|---|---|---|
| **C-1** | Patch frame | `sub rsp, 32` → `sub rsp, 8192` in `.text` | Reject old cert | `bytes_changed` or `frame_bound` |
| **C-2** | Redirect call | Change a direct call target to another function | Reject | `target_closure` |
| **C-3** | Remove probe | Delete a `touch`/probe instruction | Reject | `probe_predecessor` |
| **C-4** | Shift offsets | Insert a `nop`, shift PCs | Reject | `decode`/`interval` |
| **C-5** | Swap `φ` | Swap two functions' `φ` | Reject if sizes differ | `table_agree` |
| **C-6** | Wrong build | Cert from another build | Reject | `hash_mismatch` |
| **C-7** | Truncated ELF | Cut at 50%/90% | Reject, terminate | `malformed` |
| **C-8** | Mid-instruction jump | `jmp` into the middle of an instruction | Reject | `decode` |
| **C-9** | IFUNC | `R_X86_64_IRELATIVE` | Reject/unsupported | `ifunc` |
| **C-10** | `DT_INIT` | Huge-frame constructor | Reject or cover | `init_frame` |
| **C-11** | Writable text | `mprotect`/ELF flags | Reject | `writable_text` |
| **C-12** | ICF | Two symbols, one address | Accept with correct `φ` | — |
| **C-13** | Stripped symbols | `strip --strip-all` | Accept using cert map | — |
| **C-14** | Huge cert | 10^6 targets | Reject/terminate ≤60 s | `resource_limit` |

**Pass:** 24/24 expected verdicts; 0 bypasses; 0 crashes; 0 timeouts; the TOCTOU window in H-4 is measured and written into the threat model. A single accepted unsound case is a stop-the-line bug; do not paper over it.

### 5.3 Validity threats

- **Construct validity.** E2 measures "the old verdict is lost", not "no vacuous run exists". The latter needs the MIR `Explanation` trace and `NoResidualAbort`; report both. E8 measures `B_min / HWM_res`, not "the bound is semantically tight"; a large ratio can be a worst-case input, not analyzer imprecision. Report `R_local` and the worst-input search separately.
- **Internal validity.** Confounds in §1.2. The biggest are the observation method (E3/E8), the profiling build (E9), and the author-as-reader (E5/E10). Pre-registration, blinding, and same-image tracing address them.
- **External validity.** Three confirmed real programs; five authored. Results are not a benchmark of all Rust-like code. E9/E10 are the most exposure-sensitive; label them as such. Do not generalize from microbenchmarks to "real code".
- **Conclusion validity.** Descriptive statistics, no p-hacking, Wilson CIs for rates, bootstrap for medians. A 0/24 adversarial result is weak; combine with 800 mutants.
- **Trust validity.** The trusted base is listed in [`proof-obligations.md:164–181`](../proof-obligations.md) and [`STACK-BOUNDED.md:303–347`](../STACK-BOUNDED.md). E11' tests the assumptions (limit changes, signals, loader), not the proofs. A new axiom/trusted primitive is a `SC-5` failure.

---

## 6. Artifact and replication plan

### 6.1 Container and hardware

- **Base:** `debian:bookworm-slim` or `ubuntu:24.04`, pinned by digest (record the digest in the paper and the manifest). Install: `build-essential`, `binutils`, `python3.12`, `python3-pip`, `jq`, `hyperfine`, `linux-perf`, `qemu-user`, `qemu-user-binfmt`, `gdb`, `valgrind` (optional), `time`, `cpufrequtils`, `seccomp`/`libseccomp-dev`, `rustup` (for baselines), `gcc`, `clang`, `llvm`, `readelf`, `elfutils`.
- **Rattle/AnTT:** pin `rattle` @ `3237c14`, build `antt` from `antt/` at the same commit ([`m1/README.md`](../m1/README.md)); record the binary SHA-256.
- **Baselines:** CompCert fork version; aiT/StackAnalyzer version + qualification kit (if licensed); rustc nightly date; GCC/Clang versions. If a baseline is unavailable, the artifact records `unable` and the exact error; it does not omit the row.
- **Hardware:** x86-64-v3, ≥8 cores, ≥32 GiB RAM, ≥50 GiB disk. Record `lscpu`, microcode, `uname -r`, `cat /proc/sys/vm/stack_guard_gap`, `ulimit -s`. Timing on bare metal; if a VM, record the hypervisor and pin vCPUs. Run the threat tests on at least two kernels (e.g., 6.1 and 6.18) to catch `stack_guard_gap`/`mmap_base` differences.
- **No AVX-512** unless the build sets `uses_avx512`; run one M12 variant with AVX-512 enabled to test the signal frame ([`proof-obligations.md:186`](../proof-obligations.md)).

### 6.2 Seeds and inputs

- `EVAL_SEED = 3405691582` (0xCAFEBABE); `INPUT_SEED` and `MUT_SEED` derived by SHA-256 of `EVAL_SEED || program_id || config`.
- 30 inputs per program, generated by a deterministic script; store the input hashes.
- Mutation: 20 operators × 40 images; the operator order and RNG seed are fixed; store the mutant hashes.
- `SOURCE_DATE_EPOCH = 1700000000`; `PYTHONHASHSEED = 0`; `--threads 1` for canonical analyzer runs; `--threads 8` for the parallel run; outputs must be identical after sorting.

### 6.3 Scripts and expected outputs

| Script | Produces | Checked by | Expected |
|---|---|---|---|
| `eval/build_corpus.sh` | `out/corpus/manifest.json` | `eval/verify_corpus.py` | All programs build or are `unavailable` with an error. |
| `eval/run_e1.py` | `out/e1_coverage.csv` | `eval/check_e1.py` | Every universe row has a status; `B_min` for accepted programs. |
| `eval/run_e2.py` | `out/e2_teeth.csv` | `eval/check_e2.py` | `W-frame`/`W-rec` rejected at 8 MiB; residual ledger complete. |
| `eval/run_e3.py` | `out/e3_fuzz.json`, `out/e3_mutants.csv` | `eval/check_e3.py` | 0 false accepts; kill rate; no crash. |
| `eval/run_e4.py` | `out/e4_cost.csv` | `eval/check_e4.py` | Distributions reported; text diff proves no per-call instrumentation. |
| `eval/run_e5.py` | `out/e5_messages/`, `out/e5_readers.csv` | `eval/check_e5.py` | 100% message fields; κ. |
| `eval/run_e6.py` | `out/e6_configs.csv`, `phi/*.json` | `eval/check_e6.py` | 100% cert valid; proof hash equal; cross-config reject. |
| `eval/run_e7.py` | `out/e7_adversarial/` | `eval/check_e7.py` | 24/24 expected; 0 crash. |
| `eval/run_e8.py` | `out/e8_precision.csv` | `eval/check_e8.py` | 0 safety violations; ratios. |
| `eval/run_e9.py` | `out/e9_dispatch.csv` | `eval/check_e9.py` | Closure 100%; fit rate. |
| `eval/run_e10.py` | `out/e10_interface.csv` | `eval/check_e10.py` | Ripple and obligations. |
| `eval/run_e11.py` | `out/e11_expected.tsv`, `out/e11_results.tsv` | `eval/check_e11.py` | 24/24; 0 bypass. |
| `eval/run_e12.py` | `out/STACK-BOUNDED.json`, `out/repro.sha256` | `eval/check_e12.py` | Byte-identical; schema valid. |
| `eval/hwm_qemu.py` | `out/hwm/*.jsonl` | `eval/check_hwm.py` | `rsp` trace; max; function map. |
| `eval/mutate_cert.py` | `out/mutants/*.cert` | `eval/check_mutants.py` | 20 operators; equivalence labels. |
| `eval/verify_manifest.py` | `out/manifest_check.txt` | itself | 0 missing fields; hash chain. |

**Golden outputs.** Only *predicates* are golden: `golden/pass_fail.tsv` with `case, expected, reason_code`. Numbers that depend on codegen (`φ`, `B_min`, `HWM_res`) are generated and stored with hashes; they are not hand-written. A reviewer can regenerate and diff.

### 6.4 CI

- `ci/determinism.yml`: build twice, `diff -r out1 out2`, `sha256sum`; fail on any difference. No timing.
- `ci/nightly.yml`: run E1'–E12' on a self-hosted x86-64 runner; timeout 6 h; upload `out/` and logs; fail on any pass-condition violation.
- `ci/schema.yml`: validate `STACK-BOUNDED.json` against a JSON schema; check unknown fields reject ([`evaluation-plan.md:430`](../evaluation-plan.md)).
- **Do not put timing gates in shared CI.** Shared runners are too noisy; timing is a self-hosted, pinned-CPU experiment.

### 6.5 Generated vs checked

| Artifact | Generated by | Checked by | Human review |
|---|---|---|---|
| `φ` table | Analyzer | Certificate checker + hand audit (§2.4) | Sample of 30. |
| Certificate | Analyzer | `V(φ, E, π, ρ)` checker | No. |
| `STACK-BOUNDED.json` | Manifest generator | Schema + hash chain + `verify_manifest.py` | Fields/residual ledger. |
| `Side` conditions | P0/proof pipeline | AnTT `∀ x ⊨ requires` | No. |
| E1'–E12' CSV/JSON | Harness | Pass-condition scripts | Worst cases. |
| E5/E10 notes | Humans | Two reviewers | Yes. |

### 6.6 Replication

`make repro` in the container:

1. `docker build --platform linux/amd64 -t rattle-eval .`
2. `docker run --rm -v "$PWD/out:/out" rattle-eval make all`
3. `docker run --rm -v "$PWD/out:/out" rattle-eval make verify`
4. `scripts/verify_repro.py out/` compares `out/repro.sha256` to a checked-in hash list; prints `OK` or the first mismatch.

Expected runtime: 90 min on 8 cores for the full set; 20 min for the minimum paper set. Disk: 20 GB (binaries, mutants, traces). The artifact tarball includes only sources, scripts, golden predicates, and hashes; binaries are rebuilt.

---

## 7. Revised experiment matrix (E1'–E12')

E1'–E10' are revisions of E1–E10; E11' and E12' are new arms (falsification-first and artifact/conjunction). Legend: `pw` = person-weeks for one experienced engineer, including integration; add 30% contingency. "Depends on" lists the proof obligations that must be green and the code that must exist before the experiment can produce a paper result. **Stage names here are evaluation stages, not the killgate's M0–M5:** `M1` = toy only (current), `M2` = real checker exists, `M3` = real programs and harness. The killgate's M1–M5 are the proof milestones at [`m1-killgate.md:376–381`](../m1-killgate.md).

| ID | Question | Setup | Inputs | Metrics | Pass condition | Depends on (green first) | Effort | What it would falsify |
|---|---|---|---|---|---|---|---|---|
| **E1'** | For every reachable `total`/`never_panics` function, is a weight present, and what is the program's `B_min`? What is auto vs hand? | Freeze function universe from baseline symbol table + source hash; run at `B ∈ {64 KiB, 1 MiB, 8 MiB, 64 MiB}`; per-function status; per-program `B_min`. | `C-tests ∪ C-apps`, dedup by source hash; 20 micro. | `#` functions; `%` with `w`; status histogram; `B_min`; per-crate time; `FR-B`. | 100% of universe has a status; `B_min` (or an explicit `unknown` + solver result) for every accepted program; no silent drops; `total`/`never_panics` separate; auto/hand split reported. | `L1.sound`, `L1.instantiate`, `Side`, `TableAgree`, P0. | 2 pw | "Budgets are inferred automatically and cover real code." |
| **E2'** | Do vacuous programs lose the verdict at 8 MiB; do legitimate ones keep it? | `W-frame`/`W-rec`/`W-heap`/`W-drop`; baseline `pre_res` at parent commit; fixed `B` grid; MIR trace hash; legit corpus. | 4 classes × 8 variants; `C-tests ∪ C-apps`. | `#` lost/retained by class; `B_min`; `FR-A`; `FR-B`; residual ledger. | 100% of `W-frame`/`W-rec` rejected at the default `B = 8 MiB` on `Dev` and `--baseline`; at `-O3`, rejected or recorded as `optimized-away` with the image diff, not counted as a failure; no `W-*` counted correct without a completed run; `FR-A = 0`; residuals separated. | `L1.sound`, `L1.credit`, `TableAgree`, `NoResidualAbort`. | 3 pw | "The escape hatch is closed; the fix does not reject legitimate programs." |
| **E3'** | Is the machine bound real, and does the checker reject bad certs? | Differential fuzz on final images; QEMU/Unicorn `HWM_res`; 20 mutation operators × 40 images; checker isolation. | 20 micro, 8 real, 4 configs; 800 mutants on a 40-image stratified subset of the 112 valid images. | max per-function `observed_frame/φ`; max per-run `HWM_res/B`; kill rate; false accepts; `T_check`; malformed termination. | 0 false accepts; 100% non-equivalent mutants killed; all valid certs accepted; every run `HWM_res ≤ B`; every function `observed_frame ≤ φ`; no crash/timeout. | `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `V`. | 6 pw | "The certificate is sound and the checker rejects bad inputs." |
| **E4'** | What do annotations, proofs, analysis, and the handshake cost? | Paired baseline vs RQ1; `n=30`; `.text` diff; AST token count. | Corpus; 5 deep-timing programs. | Annotation lines/tokens; `T_proof` p50/p95; `T_analyze`; `T_check`; `S_check`/`S_analyze`; `O_hs`; `.text` delta. | No fixed gate; distributions + worst program; `O_hs_ok < 1 µs`, `O_hs_size < 256 B`; text diff proves no per-call instrumentation. | None formally; M1 toy for shape. | 2 pw | "The approach is cheap enough to use." |
| **E5'** | Are failures localized with a real diagnosis? | 6 failure classes × 3 variants; JSON diagnostics; 8 blinded readers; two labelers. | 18 cases; 8 readers. | Field completeness; cycle validity; time-to-localize; confusion matrix; κ. | 100% messages contain cycle + (measure or deficit) + `B` + next action; 100% nonzero exit; median time ≤ baseline; κ ≥ 0.6. | `Side`, diagnostics; `L1.sound` for correct classes. | 3 pw | "Failures are diagnosable rather than vacuous or generic." |
| **E6'** | Are proofs and certs stable across `Dev`, `-O3`, `--baseline`, `-O3 --whole-program`? | Fresh analyzer per image; cross-config cert replay; reachability equality. | `C-tests` subset; 20 micro; 4 configs. | Cert valid `%`; proof hash equality; `Side` pass/fail; `φ` drift; recheck time. | 100% cert valid for baseline-produced images; 100% symbolic proof hash equal after `w` substitution; every `Side` failure classified as budget rejection; cross-config cert rejected 100%. | `L1.instantiate`, `L2.*`, `TableAgree`. | 3 pw | "Optimization choices require re-proving or re-analyzing from scratch." |
| **E7'** | Does the checker hold on hostile/odd ELF and certificates? | A1–A24; 5 positive controls; expected verdict + reason code; 60 s timeout. | 24 cases × 2 variants. | Match rate; false accepts; crashes; timeouts; resource bound. | 100% expected; 0 false accepts; 0 crashes; 0 timeouts. | `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `V`. | 6 pw | "The checker is robust to adversarial machine code." |
| **E8'** | How loose is `B_min` vs `HWM_res`/`HWM_touch`? | QEMU/Unicorn `HWM_res`; pattern-fill `HWM_touch`; ≥20 inputs; 1 CPU-hour worst-input search; per-function `R_local`. | 8 real, 20 micro, 4 configs. | `R_tight` median/p90/max; `R_local`; `%` `φ` from never-taken branches; touched/reserved. | 0 safety violations; report distributions; trigger if median >10× or p95 >20×; no cross-build comparison. | `L2.rsp`, `L2.abi`, analyzer, HWM oracle. | 6 pw | "The bound is tight enough to be practical." |
| **E9'** | Does indirect-target closure destroy usability? | `card(T)` per site; same-image Intel PT; closure assertion; inflation vs direct-only. | Real programs with indirect sites; micro M7–M9. | `card(T)` histogram; static vs realized mismatch; inflation factor; `#` programs over 8 MiB; dominating sites. | Closure 100%; ≥50% of real programs with indirect sites fit 8 MiB; worst sites listed; else rescope. | `L2.dyn`, `TableAgree`, `Cover`. | 4 pw | "The worst-case target set makes real programs unusable." |
| **E10'** | What does the contract do to callers, generics, traits, and proof work? | Pre-register 10 functions × 2 designs, paired order; count goals with IDs; automate ripple by mutating a callee frame. | 10 functions; 2 designs; 3 writers. | Lines/tokens by kind; changed callers; obligations auto/hand; retry count; `T_proof`. | Report all; no unmeasured claim; if ripple >5 callers/change, flag; paired design comparison. | `L1.toLogic`, P0, allowance-indexed contracts. | 4 pw | "Contracts are cheap and propagate without a ripple." |
| **E11'** | Can the handshake and checker be bypassed? | 10 handshake attacks + 14 checker attacks; pre-registered expected verdicts; red team; run before E3'/E7'. | 24 cases; clean container; no network. | Match rate; bypasses; crashes; timeouts; TOCTOU window. | 24/24 expected; 0 bypass; 0 crash; TOCTOU documented. | `L3.handshake`, `Handshake_code`, runtime preamble. | 5 pw | "The handshake/checker is secure under adversarial conditions." |
| **E12'** | Does the artifact reproduce, and is the manifest complete? | Container digest; two clean builds; two machines; schema + hash chain; residual ledger. | Full corpus; 160 images; 800 mutants on 40 images. | Byte-identical outputs; schema valid; missing fields; repro time; disk. | 100% functional byte-identical; schema valid; 0 missing fields; residual ledger complete; `make repro < 2 h`. | All of the above + manifest generator. | 4 pw | "The artifact is available and the manifest is complete." |

**Matrix notes.**

- E3' and E7' overlap on mutation vs hostile input; keep them separate: E3' is "is the bound real on valid images", E7' is "does the checker reject hostile images/certs". Both need the same `V`.
- E8' is the only experiment that can produce a *tightness* number; it needs aiT/`-fstack-usage` in the same table or the number has no external scale.
- E9' is the only experiment that can produce a *usability* number for indirect calls; its pass threshold is tied to the Go/No-Go in §8, not to a generic "report it".
- E11' is the only experiment that tests the *assumptions* (limit changes, signals, loader) rather than the proof; it must run before E3'/E7' claims are believed.
- E12' is the only experiment that tests the *conjunction* end-to-end; it consumes the manifest, not a summary.

**Minimum paper set:** E2', E3', E7', E8', E9', E11', E12' = 34 pw. Full artifact: 48 pw. With three people, the minimum set is ~11 weeks; the full set is ~16 weeks. Do not promise the full set in the paper unless the people are funded.

---

## 8. Stop/Go decision framework

### 8.1 Gates

| Gate | Stage | Experiments worth running | Go if | No-Go action |
|---|---|---|---|---|
| **G0** | M1 (now) | E4' toy AnTT check; E3' toy mutation replay (6 functions, ~20 mutants); E11' tabletop. | M1 criteria 1–4 green ([`m1-killgate.md:353–360`](../m1-killgate.md)); no new axiom; toy `valid_sound` and `has_res` path understood. | Stop per [`m1-killgate.md:360`](../m1-killgate.md); do not build the analyzer/real checker/preamble/harness; rescope. |
| **G1** | M2 (real checker) | E3', E7', E11' H/C, E6' micro, E8' micro. | 0 false accepts; 0 handshake bypasses; 100% cert valid on baseline-produced images (any failure triaged as a recorded analyzer limitation, not silently excluded); checker terminates on malformed inputs. | Fix the checker; do not run E1'/E2'/E9' until green. |
| **G2** | M3 (real programs) | E1', E2', E5', E8' real, E9', E10'. | E2' rejects 100% of `W-frame`/`W-rec` at 8 MiB and ≥90% of all `W-*` including residuals; `FR-A = 0`; E9' ≥50% of real programs with indirect sites fit 8 MiB; E8' median `R_tight ≤ 10×`. | Rescope per §8.2; do not write the headline claim. |
| **G3** | Paper | E12'. | Functional outputs byte-identical; manifest schema valid; residual ledger complete; `make repro < 2 h`. | Artifact-only paper; no evaluation claims. |

**G0 is currently blocked.** As of 2026-12-22, M1 is not green: item 2 is partial (the unconditional `P2` threshold is blocked by the arbitrary `ResProof.args`, [`STACK-BOUNDED.md:311`](../STACK-BOUNDED.md)) and item 3 (`has_res`) is not proved. G0 cannot pass until those close; the M1 proof work is the priority, and none of the evaluation stages below can start as a paper result.

### 8.2 Rescope triggers

| Trigger | Observation | Rescope |
|---|---|---|
| **R1** | `has_res`/restricted Theorem 1 not green by the time the real checker exists (evaluation stage M2; killgate M4–M5). | Drop the "verified logic" claim; publish the L2 certificate + runtime handshake as a design/engineering result; keep the toy as evidence of shape. |
| **R2** | The checker is implemented but not proved (`V` is a validator, not a theorem). | Call it "validated checker", not "verified checker"; the paper's claim becomes "certificate + runtime", not "end-to-end verified". |
| **R3** | E2' rejects <100% of `W-frame`/`W-rec` at 8 MiB, or <90% of all `W-*` including residuals. | The escape hatch is not closed for the tested fragment; rescope to "stack safety for a sub-fragment" and list the survivors. |
| **R4** | E9' <50% of real programs with indirect sites fit 8 MiB. | Drop the "real programs" claim; focus on embedded/microbenchmarks; report the indirect-set blowup as the reason. |
| **R5** | E8' median `R_tight > 20×`. | Claim "safety, not tightness"; add a headroom section; do not claim practical budgets. A 10–20× median is a reported precision limitation (G2 still fails its ≤10× target) but does not by itself force the safety-only claim. |
| **R6** | E6' symbolic proof reuse <100% (re-proving per config). | Weaken D5: report per-config proof cost; the "one symbolic proof, per-image certificate" selling point is false as stated. |
| **R7** | E10' ripple >5 callers per contract change. | Drop generic/trait claims; restrict to monomorphic code; report the ripple. |
| **R8** | E1' auto inference <30% of functions. | Weaken "automatic"; report annotation burden; the paper's usability claim becomes "semi-automatic". |
| **R9** | E11' finds a handshake bypass or a checker false accept. | **Stop the paper.** Fix the bug; re-run E11'; no submission until 0. This is the only trigger that blocks everything else. |
| **R10** | E12' not reproducible (non-deterministic `φ`/cert). | Artifact-only; fix determinism before any timing/precision claim. |

### 8.3 What is worth running at each stage

- **M1:** only the toy-shape experiments. The toy has 6 functions and no ELF; E1'/E2'/E8'/E9' on the toy are not results. Running them and reporting percentages would be a category error.
- **M2:** E3', E7', E11' are the priority. They test soundness and security, the two claims that cannot be repaired by a better benchmark. E6' micro and E8' micro are cheap and catch optimization bugs early.
- **M3:** E1', E2', E5', E9', E10'. These are the usability/coverage claims; they are the most exposure-sensitive and the most likely to force a rescope.
- **Paper:** E12' only after G3; it consumes the final artifact.

### 8.4 M1 dry-run protocol (no paper results)

The M1 toy can validate the *harness shape*, not the evaluation claims. Run exactly this and label every output `dry-run`:

| Step | Command / input | Expected | What it validates |
|---|---|---|---|
| 1. AnTT check | `antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src` ([`STACK-BOUNDED.md:35`](../STACK-BOUNDED.md)) | `RattleStack`: 6 modules, 180 admitted, 0 rejected, 0 holes; 137 dependency modules | The proof artifact checks; the timing harness records a stable declaration count. |
| 2. Toy positives | P0–P3 (`Toy.antt`) | Thresholds 96 / 112 / `64+(x+1)·32` / 104; all derive | The `ResProof` path and threshold reporting. |
| 3. Toy negatives | `N1_rejected`, `jump_valid_rejected_all`, `drop_rejected` | All reject; `fixtValid` accepts | The rejection/acceptance harness and reason codes. |
| 4. Toy mutation | 20 operators on `fixtCert`/`certN1`; applicable subset | Every non-equivalent mutant rejects; equivalent mutants classified | The mutation script and equivalence filter, on a finite object. |
| 5. E11' tabletop | 10 H cases mapped to `runtime-notes.md:40–43` | Each marked `has code` / `no code`; no execution claim | The handshake test plan, without pretending the preamble exists. |
| 6. Freeze | `preregistration.md`, `golden/pass_fail.tsv`, `out/programs.csv` schema | SHA-256 recorded; predicates only | The artifact's reproducibility contract. |

Do **not** run E1'/E2'/E8'/E9' on the toy: there is no ELF, no codegen, and 6 functions; percentages would be a category error. Do not put M1 toy numbers in the paper's evaluation table; keep them in a clearly labelled `dry-run/` directory.

---

## 9. What would falsify the paper's thesis

The thesis is the conjunction: a stack-abort-forbidding judgment, a checked certificate over the final ELF, and a runtime handshake, with a non-vacuous `total` claim. Each of the following is a concrete falsifier; the experiment that would catch it is in parentheses.

1. **A valid certificate + handshake program crashes with a stack fault on a valid input.** (E3'/E8'/E11') This falsifies the theorem or an assumption. Stop.
2. **The checker accepts a certificate with a missing target, and the program later crashes.** (E3'/E7' C-2/A7) `L2.dyn`/`Cover` false.
3. **The handshake passes when effective room `< B`.** (E11' H-1/H-2/H-3) `L3.handshake`/`Handshake_code` false.
4. **`B_min < HWM_res` for any input on the same image.** (E8') `Side`/`φ`/model false.
5. **A `W-*` program retains `total` at 8 MiB.** (E2') The escape hatch is not closed for that class.
6. **A real program accepted at 8 MiB has `HWM_res > 8 MiB` on a valid input.** (E8'/E9') `φ` under-approximates; the certificate is unsound.
7. **aiT finds a bound smaller than `B_min` by >2× on a non-recursive program.** (E8' baseline) RQ1 is imprecise, not unsound; the paper's tightness claim is weak.
8. **`-fstack-usage` reports a `static` frame larger than `φ` for a function with no dynamic allocation.** (E8' baseline) The analyzer under-approximates; investigate immediately. (A `dynamic`/`bounded` qualifier is not comparable; do not use it for this falsifier.)
9. **A certificate from `-O3` is accepted on the `Dev` image.** (E6') The certificate is not bound to the final bytes.
10. **The manifest changes on a clean rebuild.** (E12') Non-determinism; the artifact claim fails.

If none of 1–10 occurs, the paper can claim the conjunction for the tested fragment. If any occurs, the paper must report it, not hide it; the evaluation's job is to find it before a reviewer does.

---

## Appendix A — Command cookbook

All commands run in the Linux container; paths are relative to the artifact root. Replace `./prog` with the built binary. The flags shown (`--config`, `--main-stack-budget`, `./stack-check`) are the **proposed** interface, not the current CLI; substitute the actual `arguments.rt` names at the commit. The sequence and inputs are the design, not a claim that these exact flags exist.

**Build the corpus**

```bash
./eval/build_corpus.sh --config dev,o3,baseline,o3-wp --out out/corpus
python3 eval/verify_corpus.py out/corpus/manifest.json
```

**Run the verifier step** (the CLI steps are `build`, `interface`, `contracts`, `theorem`, `verdict`, `logic`; there is no `rattle verify`, [`evaluation-plan.md:50–53`](../evaluation-plan.md))

```bash
./rattle build   --config "$CFG" --main-stack-budget "$B" -o out/bin/prog
./rattle verdict --config "$CFG" --main-stack-budget "$B" out/bin/prog
```

**Check the certificate** (the checker takes only binary, cert, `φ`)

```bash
./stack-check --binary out/bin/prog --cert out/certs/prog.cert --phi out/phi/prog.phi.json \
  --max-steps 100000000 --timeout 60
```

**HWM by QEMU plugin**

```bash
qemu-x86_64 -one-insn-per-tb -plugin ./libstackhwm.so -d plugin ./prog > out/hwm/prog.jsonl
python3 eval/hwm_qemu.py --trace out/hwm/prog.jsonl --phi out/phi/prog.phi.json
```

**HWM by ptrace cross-check**

```bash
gdb -q -batch -ex 'set pagination off' -ex 'source eval/hwm_gdb.py' --args ./prog
```

**Pattern-fill touched bytes**

```bash
./prog-patternfill > out/touch/prog.txt   # measurement-only build; see §4.2
```

**Timing**

```bash
taskset -c 2 hyperfine --warmup 3 --runs 30 --export-json out/timing/prog.json \
  './prog' './prog --main-stack-budget 0'
```

**Handshake refusal**

```bash
bash -c 'ulimit -s 1024; ./prog'; echo "exit=$?"
prlimit --stack=1048576:1048576 ./prog; echo "exit=$?"
```

**vDSO measurement**

```bash
./prog-vdso --pattern-fill --calls 1000 > out/vdso/prog.txt
```

**Manifest and reproducibility**

```bash
./eval/gen_manifest.py --binary out/bin/prog --cert out/certs/prog.cert \
  --phi out/phi/prog.phi.json --proof out/proof/prog.json --out out/STACK-BOUNDED.json
python3 eval/verify_manifest.py out/STACK-BOUNDED.json
sha256sum out/STACK-BOUNDED.json out/bin/prog out/certs/prog.cert > out/repro.sha256
```

**Baselines**

```bash
# GCC/Clang per-function
gcc -fstack-usage -Wstack-usage=8192 -c prog.c -o prog.o
clang -fstack-usage -c prog.c -o prog.o

# rustc / LLVM stack sizes
RUSTFLAGS="-Z emit-stack-sizes" cargo build --release
readelf -x .stack_sizes target/release/prog

# cargo-call-stack
cargo call-stack --target x86_64-unknown-linux-gnu

# aiT/StackAnalyzer (vendor CLI; record version)
ait --entry=main --stack --report out/ait/prog.rpt out/bin/prog

# Quant CompCert (fork; record version)
./qcc --stack-analyzer --stack-size 8388608 prog.c -o prog.s
```

**Seccomp deny `getrlimit`** (H-3)

```bash
./eval/seccomp_deny getrlimit ./prog; echo "exit=$?"
```

## Appendix B — Mutation operators (20)

Each operator changes exactly one certificate field; the mutant is classified `equivalent` or `non-equivalent` by an independent script before scoring.

1. `φ(f) += 1` (loose).
2. `φ(f) -= 1` (under-approx; must reject).
3. `φ(f) = 0` (under-approx).
4. `δ(f, pc) = none` for a reachable PC.
5. `δ(f, pc) = some (d+1)` for a straight-line PC.
6. `δ(f, pc) = some (d-1)` where `d > 0`.
7. Remove the first `touch` of a probe sequence.
8. Remove the last `touch`.
9. Change a probe depth `k` to `k+1`.
10. Move a probe after the `sub`.
11. Remove a target from `targets(f, pc)`.
12. Add an unreachable target to `targets(f, pc)`.
13. Swap two targets.
14. Change a target `FunctionId` to a nonexistent id.
15. Remove a function entry from the cert.
16. Duplicate a function entry.
17. Change a return offset to nonzero.
18. Change a call-site interval to a non-singleton.
19. Change the `φ` hash/table link (stale `TableAgree`).
20. Change the certificate format version.

## Appendix C — Failure-class taxonomy

Use these codes in E5' and E7'; do not invent codes at reporting time.

| Code | Meaning | Stage |
|---|---|---|
| `measure` | Missing/ill-founded termination measure; not a budget failure. | Logic (`Measure`). |
| `side_symbolic` | `Side(w, B, params)` fails; budget deficit in symbols. | Logic. |
| `side_concrete` | `Side(φ, B, params)` fails for the image; budget rejection, not a logic failure. | Build/codegen. |
| `unsupported_indirect` | Indirect dispatch target set cannot be closed. | Logic/codegen. |
| `unsupported_dynamic` | `for_scope`/`allocate_stack`/TLS not covered. | Logic. |
| `unsupported_tables` | `for_tables`/witness table overflow residual. | Logic. |
| `frontend` | P0 syntax/elaboration not canonical. | Frontend. |
| `missing_proof` | No derivation/annotation. | Proof. |
| `probe` | Stack-clash probe obligation missing or skipped. | Checker (`L2.probe`). |
| `decode` | Bytes do not decode to the model's instruction. | Checker (`L2.decode`). |
| `interval` | Per-PC `rsp` interval inconsistent. | Checker (`L2.rsp`). |
| `frame_bound` | Access outside `φ(f)`. | Checker (`L2.abi`). |
| `target_closure` | Runtime target outside `ρ`. | Checker (`L2.dyn`). |
| `table_agree` | `φ` and `w` disagree on a reachable id. | Build (`TableAgree`). |
| `hash_mismatch` | Cert/binary/`φ` hash does not match. | Checker. |
| `malformed` | Truncated/reordered/duplicated input. | Checker. |
| `resource_limit` | Cert exceeds the checker's step/time bound. | Checker. |
| `handshake` | Effective room `< B + E_rt + E_sig`. | Runtime (`L3.handshake`). |
| `residual` | Heap/table/type/user abort; not a stack success. | Manifest. |

## Appendix D — Per-program record template

Every corpus program gets one row in `out/programs.csv`:

```
program_id, kind (existing|authored|micro|adversarial), source_sha256, build_recipe_sha256,
rattle_commit, antt_commit, config (dev|o3|baseline|o3-wp), features (recursion|indirect|dyn|
generic|tls|scope|drop|signal|vdso|asm), loc, modules,
claim (total|never_panics|ensures|always|detaches|limit), B_root, B_min, E_rt, E_sig,
phi_hash, phi_count, cert_sha256, cert_verdict, checker_verdict,
proof_verdict_pre_res, proof_verdict_res, budget_auto (inferred|annotated|hand|rejected),
hwm_res_max, hwm_touch_max, inputs_sha256, runtime_seconds, analyzer_seconds,
checker_seconds, notes
```

The row is machine-generated; the `notes` field is the only human text. Any empty required field fails E12'.

---

*Prepared 2026-12-22. This is a design document, not a result; every number marked envelope must be replaced by a measured value before it enters the paper.*
