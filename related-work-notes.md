# Related-work notes for Rattle — stack-bounded total correctness

Scope: checked against primary sources (papers, project docs, artifact pages), 2026-12-20. **[check]** marks items not settled from a primary document; do not assert them in the paper. Only §3 speaks about Rattle.

Level legend: **src** = source/functional semantics; **MIR/IR** = internal language; **asm** = abstract assembly (no ELF); **MC** = low-level machine-like language with flat memory; **bin** = final executable bytes.

## 1. Capability table

| System / work | Proof subject | Level | Stack bound? | Ending / resource theorem | Endpoint | Runtime / OS handshake |
|---|---|---|---|---|---|---|
| CompCert 3.x (Leroy) | trace refinement, every pass | src→asm | **No**; frames allocated as blocks, allocation always succeeds | if source does not go wrong, target trace ⊆ source trace | Asm; print/assemble/link unverified (Valex optional) | none |
| Quantitative CompCert (PLDI'14) | quantitative refinement preserving call/return trace weight | C/Clight→x86 asm | **Yes**: source-inferred bound `W_M ≤ sz` carried to asm | given finite stack `sz`, target refines source and does not go wrong | x86 asm with finite-stack semantics | none; `sz` is an external premise |
| Stack-Aware CompCert (POPL'19) | stack consumption + permissions preserved through all passes | src→MC | **Finiteness / preservation** via abstract stack history; no absolute source numeral | source stack bound preserved; finite flat stack | MC (flat finite memory; not ELF) | none |
| CompCertELF (OOPSLA'20) | verified C→ELF separate compilation on Stack-Aware CompCert via a verified assembler | src→ELF | **No stack budget** added; inherits stack-aware passes | verified ELF object files; no resource contract logic | **ELF object files** | none |
| CompCertS (JAR'19) | memory consumption preserved, finite memory, alloc can fail | src→asm | **Relative only**: target uses no more memory than source | if source does not exhaust memory, neither does asm | asm | none |
| CakeML compiler (POPL'14; JFP'19) | end-to-end compiler correctness to real machine code | src→bin | **No** in base theorem; early OOM/stack exits allowed | `machine_sem ⊆ extend_with_resource_limit (semantics)` | x86-64/ARM/RISC-V machine code | none |
| CakeML space cost semantics (OOPSLA'20) | sound space-cost semantics incl. `stack_max`; per-program bounds | DataLang/WordLang, sound to StackLang→bin | **Yes**, per verified program (heap+stack words) | rule out OOM/OOS exits; transfer liveness to machine code | machine code | `CML_STACK_SIZE` chosen externally; no check that sized ≥ bound |
| CerCo (FOPARA'13) | verified C→8051 compiler with cost labels | src→obj | **Yes**, stack cost model, conditional on no exhaustion | cost prediction holds for runs within stack | 8051 object code | none |
| CertiKOS (OSDI'16) | contextual refinement of concurrent kernel | C/asm | uses Quant. CompCert analyzer: compiled kernel stack < 4 KB (one page per kernel thread stack) | functional correctness with bound | kernel binary | none; bound checked statically by QCC analyzer, no runtime check |
| AbsInt StackAnalyzer / aiT | abstract-interp worst-case stack / WCET | bin | **Yes**; "formally prove the absence"; qualification kits, no checked proof found | static bound for all inputs | final executable | none |
| AbsInt Valex | a posteriori validation of assembling/linking | asm vs ELF | no resource property | linked exe refines CompCert abstract asm | final ELF | none |
| RustCompCert (2026) | verified Rust frontend + CompCert backend; borrow-check soundness | Rustlight→asm | **No** | backward simulation; safety preserved | asm | none |
| RustBelt (POPL'18) | soundness of λRust + std APIs | src model (Iris) | **No** | memory/thread safety | none | none |
| RefinedRust (PLDI'24) | refinement type system for safe+unsafe Rust | src model (Coq) | **No** | functional correctness | none | none |
| VerusBelt (PLDI'26) | soundness of Verus proof-oriented types | src model (Iris) | **No** | soundness of Verus subset | none | none |
| Verus (OOPSLA'23; guide) | SMT functional verification of Rust | src (ghost erased) | **No**; explicitly disclaims stack/OOM | total specs, but no exec termination guarantee, no resource bounds | rustc/LLVM output not verified | none |
| RAML / AARA (POPL'11; CAV'12) | type-based amortized bounds | src | resource-parametric; stack instantiations exist | type soundness vs cost semantics; LP inference | source | none |
| Sized types / stack prediction (Campbell'07; Vasconcelos'08) | type/effect analyses of stack+heap cost | src | **Yes**, at source level | soundness vs source cost semantics | source | none |
| Time credits sep. logic (JAR'19; ESOP'19) | step-counting logic | PL/OCaml | time only, no bytes | adequacy: credits ≥ steps; closed term terminates within n steps | none | none |
| Translation validation (TACAS'98; PLDI'00; POPL'10) | per-run equivalence/refinement | IR/asm | **No** | refinement for one compilation | asm/IR | none |
| Verasco (POPL'15) | verified abstract interpreter | C→asm | **No** stack-size analysis (recursion excluded) | no runtime errors, carried to CompCert asm | asm | none |
| GCC `-Wstack-usage`/`-fstack-usage`, Clang `-fstack-usage`/`-fstack-size-section`, rustc `-Z emit-stack-sizes` | per-function frame sizes | bin/obj metadata | per-function only, unverified: GCC conservative; LLVM/rustc `.stack_sizes` is prologue-only and excludes dynamic frames (can under-estimate); no whole-program bound | none (per-function estimate; not whole-program) | `.su` / `.stack_sizes` | none |
| cargo-call-stack | whole-program stack from `.stack_sizes` + LLVM IR call graph | bin/LLVM IR | bound or lower bound; weak on indirect calls, recursion, inline asm | engineering analysis only | binary | none |
| Stack-clash mitigations (Qualys'17; GCC/LLVM; Linux `stack_guard_gap`, STACKLEAK) | probing + guard pages | asm/kernel | "no jump over guard page"; no static budget | runtime mitigation | machine code / kernel | kernel enforcement |
| Atmosphere (KISV'23; SOSP'25) | Verus kernel correctness; separate stack analysis | src + LLVM/Rust | compile-time upper bound per entry point; reject if call graph cyclic | bound provisions stacks | Rust/LLVM binary | **boot loader allocates ≥ bound per CPU**; analysis and boot trusted, unverified |
| seL4 (+ binary verification) | functional and binary correctness | C/bin | **No** stack-bound theorem found | no stack overflow proof (sel4cp paper: "do not yet verify") | bin | none |
| Vacuity lit. (Beer et al. CAV'97; Kupferman–Vardi STTT 2003; Kupferman CONCUR 2006) | model-checking vacuity / sanity checks | temporal specs | n/a | different notion (precondition unsat, irrelevant subformulas) | n/a | n/a |
| Agda / Coq / Verus `decreases` | totality of recursive definitions / spec+proof code | proof language | **No** | guard condition / well-founded measure | none (ghost erased) | none |

## 2. Per-system notes (exact wording + URLs)

### 2.1 CompCert family

**CompCert (Leroy, CACM 2009; JAR 2009).** Target is Asm with pseudo-instructions `Pallocframe`/`Pfreeframe`; frames are separate blocks and allocation always succeeds. AbsInt: "Currently the verified part of the compilation tool chain ends at the generated assembly code. ... Valex validates the assembling and linking stages a posteriori." https://compcert.org/doc — https://www.absint.com/compcert/structure.htm — https://xavierleroy.org/publi/compcert-backend.pdf

**Quantitative CompCert (Carbonneaux, Hoffmann, Ramananandro, Shao, PLDI 2014).** This is the real "resource bounds for CompCert" work; no separate paper titled "Resource Bounds for CompCert" was found **[check]**. Abstract: "The source language is CompCert Clight and the target language is x86 assembly. ... The compiler fills in these low-level details during compilation and generates a concrete stack-space bound that applies to the produced machine code. The verified stack analyzer is guaranteed to automatically derive bounds for code with non-recursive functions." TR: "allocating a stack frame always succeeds, thus CompCert does not model stack overflow." Theorem 1 fixes a finite stack `sz < 2^32`, assumes source traces have weight `≤ sz`, and concludes the target refines the source and cannot go wrong. Caveat: finite-stack semantics is an abstract x86 assembly semantics; the pretty-printing that turns block frames into pointer arithmetic is unverified (per talk), so no theorem reaches final ELF without trusting it. No runtime check of `sz`.
https://dl.acm.org/doi/10.1145/2594291.2594301 — http://www.cs.cmu.edu/~janh/papers/veristack2013TR.pdf — http://normalesup.org/~ramanana/research/certikos/stack

**Stack-Aware CompCert (Wang, Wilke, Shao, POPL 2019).** "enrichment of CompCert's memory model with an abstract stack that keeps track of the history of stack frames to bound the stack consumption ... reprove the correctness of the full compilation chain of CompCert, including all the optimization passes ... enforces the finiteness of the stack and fine-grained stack permissions." Target MC has "code, data and stack ... laid out in finite flat memory spaces like the actual machine code" (not ELF). It tracks concrete stack consumption and preserves bounds; it does not derive a closed source budget; no runtime handshake.
https://dl.acm.org/doi/10.1145/3290375 — https://jhc.sjtu.edu.cn/~yutingwang/files/papers/popl19.pdf

**CompCertELF (Wang, Xu, Wilke, Shao, OOPSLA 2020).** Verified separate compilation of C programs into ELF object files on top of Stack-Aware CompCert, with a verified assembler/relocation chain. It reaches **ELF** (so our "final ELF bytes" delta must acknowledge it), but adds no stack-budget theorem, no resource contract logic, and no runtime handshake; the bound is a per-component property on the stack-aware machine. The delta remains the conjunction (contract logic forbidding stack-exhaustion outcomes + shared weights + ELF-byte certificate + checked runtime handshake). https://hal.science/hal-03114583/document — https://dl.acm.org/doi/10.1145/3428265

**CompCertS (Besson, Blazy, Wilke, JAR 63(2) 2019; ITP 2017).** Finite memory with allocation may fail; instruments C semantics with an oracle for per-function stack-frame sizes. "ensures that if the source code does not exhaust the memory, then neither does the assembly code." Preserves absence of memory overflow; computes no absolute budget; target is assembly ("4 front-end passes, 12 of 14 back-end passes").
https://inria.hal.science/hal-02401182/document — https://people.rennes.inria.fr/Frederic.Besson/compcertSext.pdf

**CertiKOS (Gu et al., OSDI 2016).** Uses Quantitative CompCert; "the stack usage of our compiled kernel is less than 4KB, so stack overflows cannot occur inside the kernel." The bound is checked statically by the external QCC analyzer (OSDI'16 ref [12]); one 4 KB page per kernel thread stack; no runtime check. https://www.usenix.org/system/files/conference/osdi16/osdi16-gu.pdf

### 2.2 CakeML

**Base compiler (Kumar et al. POPL 2014; Tan et al. JFP 2019).** Top-level theorem (JFP'19 Fig. 8): `machine_sem mc ffi ms ⊆ extend_with_resource_limit (semantics ffi prog)`. ITP 2021: "The CakeML compiler's correctness statement has always contained an irritating get-out clause: ... allows the generated machine code to exit early due to out-of-memory errors. ... To address this wart ... we have defined a space cost semantics [15]." Target is real machine code (x86-64, ARMv6/8, MIPS-64, RISC-V).
https://cakeml.org/jfp19.pdf — https://drops.dagstuhl.de/storage/00lipics/lipics-vol193-itp2021/LIPIcs.ITP.2021.1/LIPIcs.ITP.2021.1.pdf

**Space cost semantics (Gómez-Londoño, Åman Pohjola, Syeda, Myreen, Tan, OOPSLA 2020).** Adds `space` and `stack_max` ghost state to DataLang/WordLang; `stack_size` sums frame sizes, "the empty stack is one word long, and installing an exception handler requires three words of stack space"; concrete frame sizes obtained "by evaluating the compiler in logic down to StackLang." Soundness across WordLang→StackLang: "early exits due to out-of-stack errors never happen unless thus predicted." Cost semantics is at DataLang level but "results proved at that level map directly to the space cost of the compiler-generated machine code"; positive answers "transfer liveness ... to liveness guarantees about the generated machine code." Bounds are per concrete program; copying the bound into `CML_STACK_SIZE` (or the wrapper's `malloc(cml_heap_sz + cml_stack_sz)`) is manual and unchecked.
https://dl.acm.org/doi/10.1145/3428272 — https://cakeml.org/oopsla20.pdf — https://github.com/CakeML/cakeml/blob/master/how-to.md — https://raw.githubusercontent.com/CakeML/cakeml/v3479/basis/basis_ffi.c

### 2.3 CerCo

**CerCo (Amadio et al., FOPARA 2013).** Verified C compiler in Matita to 8051 object code with source-level cost annotations (labels) for time and stack. "The stack usage is bounded using the stack usage model that is computed by the compiler," and "We show the correctness of the prediction only for those programs that do not exhaust the available stack space." No runtime check.
https://www.pure.ed.ac.uk/ws/files/17744654/fopara13_author_final.pdf — https://dominicpm.github.io/publications/amadio-certified-2013.pdf

### 2.4 Rust

**RustCompCert (Wu, Wang, Yu, Meng, 2026, arXiv:2602.07455).** Ongoing: unverified parser; verified Rustlight→Clight frontend (drop elaboration, borrow checking) + CompCert backend via CompCertO. Backward simulation `⟦M_t⟧ ⩽ ⟦M_s⟧`; end-to-end safety transfer to Asm. No stack/resource bound or handshake. https://arxiv.org/abs/2602.07455

**RustBelt (Jung, Jourdan, Krebbers, Dreyer, POPL 2018).** First machine-checked safety proof for a realistic λRust subset + std APIs. Semantic only; no compiler, resource bound, or stack analysis. https://plv.mpi-sws.org/rustbelt/popl18/

**RefinedRust (Gäher, Sammler, Jung, Krebbers, Dreyer, PLDI 2024).** Foundational refinement type system for safe+unsafe Rust in Coq; functional correctness only. https://dl.acm.org/doi/10.1145/3656422

**VerusBelt (Hance et al., PLDI 2026).** "the first semantic soundness proof for a significant subset of Verus"; models proof-oriented types; no resource bounds. https://iris-project.org/pdfs/2026-pldi-verusbelt.pdf

**Verus (Lattuada et al., OOPSLA 2023; guide).** "Verus does not verify the absence of resource exhaustion, so your program might still run out of memory or stack space" and "Verus does not verify that your executable code will terminate." Recursive spec/proof functions need `decreases`; exec code gets lightweight termination checking only; ghost code erased before rustc. This is the gap stack-bounded `total` targets (modulo tables/type aborts). https://verus-lang.github.io/verus/guide/verus-guarantees.html — https://dl.acm.org/doi/10.1145/3586037

### 2.5 Resource type systems / separation-logic credits

**RAML/AARA (Hoffmann, Aehlig, Hofmann, POPL'11; TOPLAS'12; CAV'12).** Multivariate polynomial bounds for a first-order functional language; LP inference; soundness vs big-step cost semantics. Resource-parametric; default targets time/heap. Stack versions exist: Campbell PhD *Type-based amortized stack memory prediction* (Edinburgh 2007) and Vasconcelos PhD *Space Cost Analysis Using Sized Types* (St Andrews 2008), both source-level only.
https://www.raml.co/publications — https://homepages.inf.ed.ac.uk/bcampbe2/thesis/thesis-final.pdf — https://research-repository.st-andrews.ac.uk/handle/10023/564

**Unidentified working titles.** "FH / FVAP", "tucked types", "A Logical Basis for Subtyping", and "Verisim" could not be matched to relevant primary work: searches return unrelated subtyping logic, sized-types logic-programming papers, and network simulation **[check]**. "Resource-parametric type system" occurs as terminology inside AARA papers. Do not cite these as named prior art without a verified reference.

**Time credits (Charguéraud–Pottier, ITP'15/JAR'19; Mével, Jourdan, Pottier, ESOP'19).** One credit per computation step (`tick`); "credits in precondition ≥ steps taken + credits in postcondition"; Iris adequacy: closed term "must terminate in at most n steps." Step/time credits at PL level, not bytes, not machine code, no stack bound or handshake. Rattle's `Cost`/futex `credit` are similarly not byte accounts (`first-actions.md` §4.2).
https://doi.org/10.1007/s10817-017-9431-7 — https://link.springer.com/chapter/10.1007/978-3-030-17184-1_1

### 2.6 Translation validation / verified analysis

**Translation validation.** Pnueli, Siegel, Singerman (TACAS 1998): per-run validation, common semantics + refinement + simulation. Necula (PLDI 2000, pp. 83–94; author PDF header 83–95) validates GCC passes; no resource property. Verified validators: Tristan–Leroy (POPL 2008, pp. 17–27; software pipelining POPL 2010) and Rideau–Leroy (CC 2010) with Coq-proved soundness — semantics only. The *pattern* (untrusted analyzer emits certificate, small verified checker validates against artefact) is what `IsBuiltFrom_φ` borrows.
https://dl.acm.org/doi/10.1007/BFb0054170 — https://dl.acm.org/doi/10.1145/358438.349314 — https://xavierleroy.org/publi/validation-softpipe.pdf

**Verasco (Jourdan, Laporte, Blazy, Leroy, Pichardie, POPL 2015).** Verified abstract interpreter for most of ISO C99 (no recursion/dynamic allocation); proves absence of runtime errors; linked to CompCert so it carries to assembly. No stack-size analysis. https://dl.acm.org/doi/10.1145/2676726.2676966 — http://compcert.inria.fr/verasco

### 2.7 Static stack analysis and stack-clash tooling

**AbsInt StackAnalyzer / aiT.** "automatically determines the worst-case stack usage ... and lets you find any stack overflows, or formally prove the absence thereof"; "directly analyzes binary executables, exactly as they are executed in the final system"; supports CompCert; qualification kits for ISO 26262/DO-178C. Their 2006 paper describes abstract interpretation over `%esp` values per routine + call graph; assurance is qualification, not a Coq/Isabelle proof. `Valex` validates assembling/linking a posteriori. Commercial prior art already does qualified whole-binary stack analysis; the paper must qualify "certified".
https://www.absint.com/stackanalyzer/index.htm — https://www.absint.com/aiT_StackAnalyzer.pdf

**Compiler flags (unverified, per-function).** GCC `-Wstack-usage`: "Warn if the stack usage of a function might exceed byte-size. The computation done to determine the stack usage is conservative. Any space allocated via alloca, variable-length arrays, or related constructs is included..."; `-fstack-usage` writes `.su`. Clang `-fstack-usage` and `-fstack-size-section`. rustc `-Z emit-stack-sizes` makes LLVM emit stack-size metadata to `.stack_sizes` (ELF-only); LLVM's `llc -stack-size-section` docs state "stack size values only include the space allocated in the function prologue. Functions with dynamic stack allocations are not included" (this sentence is LLVM text, not rustc). `cargo-call-stack` builds whole-program bounds from `.stack_sizes` + LLVM-IR call graph, but gives at least a lower bound, is unreliable with indirect calls, recursion, "Inline assembly breaks LLVM's stack usage analysis."
https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html — https://clang.llvm.org/docs/ClangCommandLineReference.html — https://doc.rust-lang.org/unstable-book/compiler-flags/emit-stack-sizes.html — https://github.com/japaric/cargo-call-stack

**Stack clash (Qualys 2017) and mitigations.** Large `rsp` moves can jump the guard page into adjacent mappings. GCC `-fstack-clash-protection` (GCC 8) and Clang (2020, x86/S390X/PPC, later AArch64) split allocations into page chunks with probes; Linux 4.12 set `stack_guard_gap` to 1 MiB; STACKLEAK checks `alloca` depth. Unverified mitigations; no verified probe-rule proof found **[check]**. Rattle's probe obligation is a proof obligation over final bytes, not the mitigation.
https://www.qualys.com/2017/06/19/stack-clash/stack-clash.txt — https://blog.llvm.org/posts/2021-01-05-stack-clash-protection — https://developers.redhat.com/blog/2020/05/22/stack-clash-mitigation-in-gcc-part-3 — https://lwn.net/Articles/725832

### 2.8 Verified OS / runtime boundaries

**Atmosphere (KISV 2023; SOSP 2025)** is the closest existing handshake. KISV paper: "Verus cannot guarantee the absence of stack overflows since it does not model the hardware ... To ensure that microkernel has sufficient stack space, we statically compute the maximum stack size that may be used by the microkernel on all possible execution paths. During compilation, Rust summarizes the stack sizes of individual functions. We rely on the LLVM bitcode and extract the call graph ... The binary is rejected if the upper bound cannot be found, which can occur in the presence of cycles in the call graph. The boot loader then allocates sufficiently big microkernel stacks on each CPU." Handshake *shape* exists, but analysis and boot are trusted, not verified, and the bound is not discharged in Verus.
https://par.nsf.gov/servlets/purl/10549642 — https://dl.acm.org/doi/10.1145/3625275.3625401 — https://mars-research.github.io/doc/2025-sosp-atmo.pdf

**seL4 / seL4 Core Platform.** seL4 proves functional and binary correctness and safety implications, but its assumptions page lists assembly, boot code, hardware; no stack-bound theorem found. seL4 Core Platform paper: "We do not yet verify the absence of stack overflows." No RLIMIT-style handshake.
https://sel4.systems/Verification/assumptions.html — https://trustworthy.systems/publications/papers/Paturel_SH_23.pdf

### 2.9 Vacuity, progress, totality

**Vacuity** in formal methods is a model-checking notion: Beer, Ben-David, Eisner, Rodeh (CAV 1997), Kupferman–Vardi (STTT 4(2):224–233, 2003), Kupferman (CONCUR 2006): a spec holds vacuously when preconditions never fire or subformulas are irrelevant. Nothing found on resource-exhaustion abort paths discharging total-correctness contracts vacuously in verified compilation. Related facts: partial-correctness vacuity under abnormal termination (textbook Hoare logic) and CakeML's OOM "get-out clause" (a safety-only theorem). The "escape hatch" diagnosis appears novel; re-search before asserting **[check]**.
https://link.springer.com/chapter/10.1007/3-540-63166-6_28 — https://link.springer.com/article/10.1007/s100090100062 — https://link.springer.com/chapter/10.1007/11817949_3

**Totality in proof assistants.** Agda: "Agda accepts only these recursive schemas that it can mechanically prove terminating" (structural recursion / sized types); Coq uses guard condition + well-founded recursion (`Program Fixpoint`, `Equations`); Verus requires `decreases` for spec/proof functions and explicitly not for exec termination. These exclude divergence in the logic; they do not bound runtime stack. "The Bedrock of Totality" returned only unrelated hits (BFT platform "Bedrock"); treat as non-existent until a reference is supplied **[check]**.
https://agda.readthedocs.io/en/latest/language/termination-checking.html — https://dl.acm.org/doi/10.1145/3341690 — https://verus-lang.github.io/verus/guide/verus-guarantees.html

## 3. Novelty framing

Hedge with "to our knowledge" and anchor novelty to the conjunction, not the parts. Defensible wording:

> To our knowledge, Rattle is the first verified-compilation framework to make a total-correctness contract *non-vacuous against stack exhaustion* by (i) a resource-extended judgment whose machine semantics treats stack exhaustion as a forbidden terminal outcome rather than a satisfied postcondition, (ii) binding the contract's per-function stack weight table to a decidable certificate checked against the final executable's bytes (indirect-target closure, ABI entry offsets, stack-clash probe obligations), and (iii) making the executable refuse to exploit a stack budget it cannot get from the OS via a checked runtime stack-claim handshake (room from `getrlimit` plus `claim_stack`) whose failure is outside every `main` contract.

The unusual combination is (i)+(ii)+(iii) for a **Rust-like abort-capable** language whose contract logic already quantifies over abort outcomes, plus the corollary that no `B` lets a `total` proof be discharged by a stack abort. The allowance-indexed contract treatment of recursion (dependent ghost allowance rather than a fixed numeral) was also not found in the prior work above **[check recent AARA/refinement stack work]**.

Claims **not** to make:

- Not "first stack annotation/analysis": GCC/Clang/LLVM/rustc flags and StackAnalyzer predate; CerCo and Quantitative CompCert already do verified stack-cost annotations.
- Not "first verified compiler" (CompCert, CakeML) nor "first resource analysis" (AARA, sized types, time credits).
- Not "first certified stack analysis": StackAnalyzer is qualified commercial tooling for DO-178C/ISO 26262; Quantitative CompCert has a verified stack analyzer; CerCo has a verified stack cost model. The delta is a *proof certificate tied to final bytes*, not stack analysis.
- Not "first verified stack bounds from source to machine code": Quantitative CompCert reaches x86 asm (abstract finite-stack semantics), Stack-Aware CompCert reaches MC, CompCertELF reaches ELF object files, CakeML space cost semantics reaches real machine code per program. Rattle's delta: final ELF bytes + shared weight table + contract logic + runtime refusal.
- Not "first stack-overflow-aware verified semantics": CompCertS and Quantitative CompCert both model allocation failure; Rattle models four stack-fault sites plus a `StackFault` terminal outcome in the logic.
- Not "first compile-time stack bound coupled to OS stack allocation": Atmosphere rejects unbounded call graphs and its boot loader sizes stacks; CertiKOS uses 4 KB-bounded kernel stacks checked statically by the external QCC analyzer. Those are trusted build/analysis/boot steps, not a theorem about a verified runtime check; claim the *checked* handshake, not the idea of sizing stacks.
- Not "first to discuss vacuity": model-checking vacuity is decades old and Hoare-logic abnormal-termination vacuity is textbook; cite for context, claim only the resource-abort/contract-specific instance.
- Not "removes all vacuity": `table_overflow`, `type_overflow`, heap OOM, user aborts, externally killed runs remain; keep stack-scoped wording from `first-actions.md` §1.2.
- Do not use "first" for "tucked types", "A Logical Basis for Subtyping", "FH/FVAP", "Verisim", or "The Bedrock of Totality" — none verified here.

## 4. Recommended citations

```bibtex
@article{leroy2009cacm, author={Xavier Leroy}, title={Formal verification of a realistic compiler}, journal={Communications of the ACM}, volume={52}, number={7}, pages={107--115}, year={2009}, doi={10.1145/1538788.1538814}, url={https://xavierleroy.org/publi/compcert-CACM.pdf}}
@article{leroy2009jar, author={Xavier Leroy}, title={A formally verified compiler back-end}, journal={Journal of Automated Reasoning}, volume={43}, number={4}, pages={363--446}, year={2009}, doi={10.1007/s10817-009-9155-4}}
@inproceedings{carbonneaux2014stack, author={Quentin Carbonneaux and Jan Hoffmann and Tahina Ramananandro and Zhong Shao}, title={End-to-end verification of stack-space bounds for C programs}, booktitle={PLDI}, pages={270--281}, year={2014}, doi={10.1145/2594291.2594301}}
@article{wang2019stackaware, author={Yuting Wang and Pierre Wilke and Zhong Shao}, title={An abstract stack based approach to verified compositional compilation to machine code}, journal={PACMPL (POPL)}, volume={3}, number={POPL}, pages={62:1--62:30}, year={2019}, doi={10.1145/3290375}}
@article{wang2020compcertelf, author={Yuting Wang and Xiangzhe Xu and Pierre Wilke and Zhong Shao}, title={CompCertELF: verified separate compilation of C programs into ELF object files}, journal={PACMPL (OOPSLA)}, volume={4}, number={OOPSLA}, pages={197:1--197:28}, year={2020}, doi={10.1145/3428265}}
@article{besson2019compcerts, author={Fr\'ed\'eric Besson and Sandrine Blazy and Pierre Wilke}, title={CompCertS: a memory-aware verified C compiler using a pointer as integer semantics}, journal={Journal of Automated Reasoning}, volume={63}, number={2}, pages={369--392}, year={2019}, doi={10.1007/s10817-018-9496-y}}
@inproceedings{kumar2014cakeml, author={Ramana Kumar and Magnus O. Myreen and Michael Norrish and Scott Owens}, title={CakeML: a verified implementation of ML}, booktitle={POPL}, pages={179--191}, year={2014}, doi={10.1145/2535838.2535841}}
@article{tan2019cakeml, author={Yong Kiam Tan and Magnus O. Myreen and Ramana Kumar and Anthony Fox and Scott Owens and Michael Norrish}, title={The verified CakeML compiler backend}, journal={Journal of Functional Programming}, volume={29}, pages={e2}, year={2019}, doi={10.1017/S0956796818000229}}
@article{gomez2020space, author={Alejandro G\'omez-Londo\~no and Johannes \AA man Pohjola and Hira Taqdees Syeda and Magnus O. Myreen and Yong Kiam Tan}, title={Do you have space for dessert? A verified space cost semantics for CakeML programs}, journal={PACMPL (OOPSLA)}, volume={4}, number={OOPSLA}, pages={204:1--204:29}, year={2020}, doi={10.1145/3428272}}
@inproceedings{gu2016certikos, author={Ronghui Gu and others}, title={CertiKOS: an extensible architecture for building certified concurrent OS kernels}, booktitle={OSDI}, year={2016}}
@inproceedings{jourdan2015verasco, author={Jacques-Henri Jourdan and Vincent Laporte and Sandrine Blazy and Xavier Leroy and David Pichardie}, title={A formally-verified C static analyzer}, booktitle={POPL}, pages={247--259}, year={2015}, doi={10.1145/2676726.2676966}}
@inproceedings{pnueli1998tv, author={Amir Pnueli and Michael Siegel and Eli Singerman}, title={Translation validation}, booktitle={TACAS}, volume={1384}, pages={151--166}, year={1998}, doi={10.1007/BFb0054170}}
@inproceedings{necula2000tv, author={George C. Necula}, title={Translation validation for an optimizing compiler}, booktitle={PLDI}, pages={83--94}, year={2000}, doi={10.1145/358438.349314}}
@inproceedings{tristan2008validator, author={Jean-Baptiste Tristan and Xavier Leroy}, title={Formal verification of translation validators: a case study on instruction scheduling optimizations}, booktitle={POPL}, pages={17--27}, year={2008}, doi={10.1145/1328438.1328444}}
@inproceedings{tristan2010validator, author={Jean-Baptiste Tristan and Xavier Leroy}, title={A simple, verified validator for software pipelining}, booktitle={POPL}, pages={83--92}, year={2010}, doi={10.1145/1706299.1706311}}
@article{jung2018rustbelt, author={Ralf Jung and Jacques-Henri Jourdan and Robbert Krebbers and Derek Dreyer}, title={RustBelt: securing the foundations of the Rust programming language}, journal={PACMPL (POPL)}, volume={2}, number={POPL}, pages={66:1--66:34}, year={2018}, doi={10.1145/3158154}}
@article{gaher2024refinedrust, author={Lennard G\"aher and Michael Sammler and Ralf Jung and Robbert Krebbers and Derek Dreyer}, title={RefinedRust: a type system for high-assurance verification of Rust programs}, journal={PACMPL (PLDI)}, volume={8}, number={PLDI}, pages={1115--1139}, year={2024}, doi={10.1145/3656422}}
@article{lattuada2023verus, author={Andrea Lattuada and others}, title={Verus: verifying Rust programs using linear ghost types}, journal={PACMPL (OOPSLA)}, volume={7}, number={OOPSLA1}, pages={286--315}, year={2023}, doi={10.1145/3586037}}
@inproceedings{hance2026verusbelt, author={Travis Hance and Laila Elbeheiry and Yusuke Matsushita and Derek Dreyer}, title={VerusBelt: a semantic foundation for Verus's proof-oriented extensions to the Rust type system}, booktitle={PLDI}, year={2026}, doi={10.1145/3808325}, url={https://iris-project.org/pdfs/2026-pldi-verusbelt.pdf}}
@misc{wu2026rustcompcert, author={Jinhua Wu and Yuting Wang and Liukun Yu and Linglong Meng}, title={RustCompCert: a verified and verifying compiler for a sequential subset of Rust}, year={2026}, note={arXiv:2602.07455}}
@inproceedings{hoffmann2011multivariate, author={Jan Hoffmann and Klaus Aehlig and Martin Hofmann}, title={Multivariate amortized resource analysis}, booktitle={POPL}, year={2011}}
@phdthesis{campbell2007stack, author={Brian Campbell}, title={Type-based amortized stack memory prediction}, school={University of Edinburgh}, year={2007}, note={repository record dates 2008}}
@phdthesis{vasconcelos2008space, author={Pedro B. Vasconcelos}, title={Space cost analysis using sized types}, school={University of St Andrews}, year={2008}}
@article{chargueraud2019unionfind, author={Arthur Chargu\'eraud and Fran\c{c}ois Pottier}, title={Verifying the correctness and amortized complexity of a Union-Find implementation in separation logic with time credits}, journal={Journal of Automated Reasoning}, volume={62}, number={3}, pages={331--365}, year={2019}, doi={10.1007/s10817-017-9431-7}}
@inproceedings{mevel2019credits, author={Glen M\'evel and Jacques-Henri Jourdan and Fran\c{c}ois Pottier}, title={Time credits and time receipts in Iris}, booktitle={ESOP}, volume={11423}, pages={3--29}, year={2019}, doi={10.1007/978-3-030-17184-1_1}}
@inproceedings{amadio2013cerco, author={Roberto M. Amadio and others}, title={Certified Complexity (CerCo)}, booktitle={FOPARA}, volume={8552}, pages={1--18}, year={2014}, doi={10.1007/978-3-319-12466-7_1}}
@misc{absint_stackanalyzer, author={{AbsInt}}, title={StackAnalyzer: stack usage analysis}, howpublished={\url{https://www.absint.com/stackanalyzer/index.htm}}}
@misc{absint_compcert_structure, author={{AbsInt}}, title={The structure of CompCert (Valex)}, howpublished={\url{https://www.absint.com/compcert/structure.htm}}}
@misc{qualys2017stackclash, author={{Qualys}}, title={Stack Clash}, year={2017}, howpublished={\url{https://www.qualys.com/2017/06/19/stack-clash/stack-clash.txt}}}
@inproceedings{atmosphere2023, author={Xiangdong Chen and Zhaofeng Li and Lukas Mesicek and Vikram Narayanan and Anton Burtsev}, title={Atmosphere: towards practical verified kernels in Rust}, booktitle={KISV}, pages={9--17}, year={2023}, doi={10.1145/3625275.3625401}}
@inproceedings{atmosphere2025, author={Xiangdong Chen and Zhaofeng Li and Jerry Zhang and Vikram Narayanan and Anton Burtsev}, title={Atmosphere: practical verified kernels with Rust and Verus}, booktitle={SOSP}, year={2025}, doi={10.1145/3731569.3764821}}
@misc{verus_guarantees, author={{Verus project}}, title={What Verus guarantees}, howpublished={\url{https://verus-lang.github.io/verus/guide/verus-guarantees.html}}}
@misc{agda_termination, author={{Agda documentation}}, title={Termination checking}, howpublished={\url{https://agda.readthedocs.io/en/latest/language/termination-checking.html}}
@article{kupferman2003vacuity, author={Orna Kupferman and Moshe Y. Vardi}, title={Vacuity detection in temporal model checking}, journal={STTT}, volume={4}, number={2}, pages={224--233}, year={2003}, doi={10.1007/s100090100062}}
@inproceedings{beer1997vacuity, author={Ilan Beer and Shoham Ben-David and Cindy Eisner and Yoav Rodeh}, title={Efficient detection of vacuity in ACTL formulas}, booktitle={CAV}, year={1997}, doi={10.1007/3-540-63166-6_28}}
@inproceedings{kupferman2006sanity, author={Orna Kupferman}, title={Sanity checks in formal verification}, booktitle={CONCUR}, volume={4137}, pages={37--51}, year={2006}, doi={10.1007/11817949_3}}
```

Bibliography caveats: the vacuity references, CerCo and Atmosphere author lists, time-credits DOI and URL, Verus venue, POPL 2008 entry, Necula pagination, and the LLVM quote were checked and fixed on 2026-12-22 (2026-12-23: the earlier undefined checklist IDs were removed, F-18); remaining author-list abbreviations (`and others`) and the Campbell thesis year (2007 thesis vs 2008 repository award) should be checked against linked PDFs before camera-ready. Verify the arXiv entry (RustCompCert) and the SOSP'25 Atmosphere entry at submission.
