# Related-work expansion — 2026-12-22

Expansion and correction pass over [`../related-work-notes.md`](../related-work-notes.md) for
*Closing the Escape Hatch: Stack-bounded total correctness from contracts to machine code*
(RQ1, Rattle @ `3237c14`). This file is additive: it does not replace the existing notes and does
not modify any other document.

Method: every entry below was checked on 2026-12-22 against a publisher page, an author PDF, an
official project page, or an OpenAlex record carrying the publisher abstract. Quotations are
verbatim from the cited page. `[unverified]` marks an item whose claim could not be checked
against a primary document; `[check]` marks a claim that is plausible but should be re-checked
before camera-ready. Bibliographic entries in §g carry `[verified]` / `[unverified]` markers.

Level legend (same as the existing notes): **src** = source/functional semantics; **MIR/IR** =
internal language; **asm** = abstract assembly; **MC** = machine-like language with flat memory;
**bin** = final executable bytes; **ELF** = object/executable file format.

---

## (a) Executive delta

Twelve findings change the shape of the related-work section. The first three narrow endpoints the
existing notes already hedge; the rest add citations or correct claims the paper currently makes.

1. **Verified compilation now reaches ELF objects for full x86-64 and RISC-V, not just x86-32.**
   Wu, Wang, Sun, Xu and Song (APLAS 2023) build verified assemblers for the complete X86 and
   RISC-V assembly languages used by CompCert and connect them to Stack-Aware CompCert. The
   connection is explicit that the pretty-printer is still unverified, but the assembler itself
   reaches relocatable ELF objects. **“Final ELF bytes” is therefore not, by itself, a
   differentiator.** The delta must be the *bound/certificate*, not ELF reach.

2. **The Stack-Aware CompCert line continued twice.** Nominal CompCert / Multi-Stack CompCert
   (Wang, Zhang, Shao, Koenig, POPL 2022) gives a multi-stack machine model with a `MAX_STACK`
   parameter; CompCertOC (Zhang, Wang, Liang, Shao, PLDI 2025) verifies compositional compilation
   of cooperative multi-threaded programs with *shared* stacks. Neither derives an absolute stack
   budget, and neither has a runtime check — but both mean the paper cannot say “verified stacks
   stop at single-stack assembly”.

3. **Total correctness for Rust now exists as a semantic result.** Nola (Matsushita and Tsukada,
   PACMPL 2025) introduces **RustHalt**, described by its authors as “the first semantic and
   mechanized foundation for total correctness verification of Rust programs.” Rattle must not
   claim “first total correctness for a Rust-like language”; its claim is the *resource/abort*
   extension of totality, not totality itself.

4. **Certified resource bounds have a much older lineage than the current notes record.**
   Crary and Weirich (POPL 2000) give “a decidable type system capable of specifying and
   certifying bounds on resource consumption” and a compiler that emits certified executables.
   Loidl, MacKenzie, Jost and Beringer (LADC 2009) give a proof-carrying-code infrastructure
   that “independently validate[s] this certificate at the consumer side” for JVM heap bounds.
   Hermenegildo et al. (PPDP 2005) do the same with abstract-interpretation certificates.
   The *certificate-for-a-resource-bound* pattern is prior art; none of it is stack- or
   ELF-specific, and none ties the certificate to a contract logic.

5. **Verified resource analysis reaches a real compiler IR.** Haslbeck and Lammich (ESOP 2021;
   TOPLAS 2022) verify amortized worst-case complexity down to **LLVM IR** with a cost model,
   using “resource currencies” along a refinement chain. It is operation-count/time, not stack
   bytes, and LLVM IR is not the final image — but it is the closest “verified analysis at a
   low-level IR” work and should be cited next to Quantitative CompCert.

6. **Runtime stack checks are old and ubiquitous.** GCC has emitted a runtime stack-limit check
   for decades (`-fstack-limit-register`, `-fstack-limit-symbol`: “If a larger stack is required,
   a signal is raised at run time”), Biswas et al. (CASES 2004) insert compiler run-time checks
   that detect stack/heap overflow “just before they will happen”, Go grows stacks with a
   compiler-inserted overflow check, and Rust’s `stacker`/`psm` implement manually instrumented
   segmented stacks. The paper’s delta is not “a runtime check” but a *checked capacity handshake
   against a proved budget, whose refusal is a specified pre-main outcome outside every contract*.

7. **Stack safety at object-code level is prior art, with absolute bounds.** Regehr, Reid and
   Webb (TECS 2005) statically guarantee stack safety of interrupt-driven AVR software by
   context-sensitive dataflow analysis of **object code**; Kästner and Ferdinand (SAFECOMP 2014)
   describe AbsInt’s whole-program binary stack analysis and state that “it can be formally
   proven that the maximal stack usage will never be underestimated.” Both are trusted
   analyses, not certificates; neither has a runtime handshake or a contract logic.

8. **A 2026 preprint now covers contract vacuity for Rust/Kani.** Clouthier’s *Passing Proofs
   That Prove Nothing* decides postcondition vacuity, precondition satisfiability, and contract
   completeness for Rust and Kani, machine-checked in Lean 4. It is a **preprint, not peer
   reviewed**, and it targets *specification emptiness*, not abort-path vacuity. It must be cited
   to avoid claiming novelty for “noticing vacuity in Rust contracts,” and distinguished
   explicitly.

9. **The Iris credit line is much larger than “time credits”.** Later credits (ICFP 2022), ExpIris
   (2024), Tachis (2024), IrisFit (TOPLAS 2025), Parcas (2026) and Lawyer (2026) cover later
   elimination, expected cost, probabilistic cost, concurrent heap space under GC, work/span
   parallelism, and modular termination. All are step/heap/work credits at the program-logic
   level; none is stack bytes, none reaches machine code, none has an ELF certificate or a
   runtime handshake.

10. **AARA continues but its stack instantiation does not.** The 2022 survey records two decades
    of AARA; Chu, Guo and Hoffmann (2026) extend AARA to exceptions and effects, with soundness
    against a “stack-based abstract machine” (an evaluation stack, not the call stack). The only
    stack-specific AARA-adjacent work remains Campbell (2007) and Vasconcelos (2008), both
    source-level and both predating the current line.

11. **Verus’s own wording is stronger and more useful than the old quote.** The current guide
    says verification promises “panic free, **modulo resource exhaustion**”, and that “While
    Verus verifies decreases clauses, this only provides lightweight termination checking, not
    a guarantee of program termination.” It also says Verus does not verify “absence of resource
    exhaustion, so your program might still run out of memory or stack space.” This is the exact
    gap Rattle targets and should be quoted in the current form.

12. **Several expected items do not exist (negative results, with search log in §h).** I found
    no verified stack-clash/probe-rule proof, no machine-checked WCET analyzer, no verified
    ELF-level resource checker, no formal Rust stack-bound analysis, and no CerCo successor with
    an end-to-end stack theorem. These negatives are useful: they let the paper say “the
    certificate over final bytes is the missing piece” without implying nobody verified
    assemblers or stack analyses.

What the existing notes got right and should keep: the conjunction framing; the
“to our knowledge” hedge; Quantitative CompCert as the real resource-bounds-for-CompCert work;
CompCertELF as an ELF-reach precedent; CakeML’s space-cost semantics as a per-program machine-code
bound; Atmosphere/CertiKOS as trusted static sizing; and the refusal to claim “first stack
analysis” or “first verified compiler”.

---

## (b) Expanded capability table

The existing table in `related-work-notes.md` §1 remains valid for its rows. The rows below are
new or materially revised. “Absolute” means the work derives a concrete numeral (bytes/words) for
the program; “relative” means it preserves or bounds consumption relative to a source semantics or
an oracle.

### b.1 Verified stacks, ELF, and binary-level stack analysis

| System / work | Proof subject | Level | Stack bound? | Resource theorem | Endpoint | Runtime / OS check | What it does NOT do |
|---|---|---|---|---|---|---|---|
| Nominal CompCert / Multi-Stack CompCert (Wang, Zhang, Shao, Koenig, POPL'22) | semantics preservation for nominal memory; multi-stack refinement | src→RealAsm | **Relative**; `MAX_STACK` is a semantics parameter; per-thread stacks finite and contiguous | if source stack consumption is defined, target is defined and consumption ≤ source | RealAsm (multi-stack machine model) | none | no absolute budget; no contract logic; no certificate; no ELF; no OS handshake |
| CompCertOC (Zhang, Wang, Liang, Shao, PLDI'25) | threaded forward simulations over 18 CompCert passes; shared-stack protection | src→asm (CompCert backend) | **Protection/sharing only**; no numeral | compositional correctness for cooperative multi-threaded modules with shared stacks | CompCert assembly-level multi-stack model | none | no stack budget theorem; no certificate; no runtime check; not ELF |
| Verified ELF assemblers (Wu, Wang, Sun, Xu, Song, APLAS'23) | lock-step forward simulation of 4 assembly passes; CSLED-generated encoders | RealAsm→ELF object | inherits Stack-Aware CompCert; **no budget added** | verified translation to relocatable ELF; pretty-printer connection explicitly not fully verified | **ELF object files** (x86-32/64, RISC-V) | none | no resource property; no certificate; no contract logic; no linked executable theorem |
| CompCertCast (Kim et al., OOPSLA'25) | end-to-end compilation with integer–pointer casts (Archmage memory model) | C→asm | **No** | refinement with a formal out-of-memory notion | CompCert assembly | none | no stack bound, no certificate, no handshake |
| Regehr, Reid, Webb (TECS'05) | context-sensitive dataflow analysis of object code | **bin** (AVR object code) | **Absolute**, per program | static guarantee that the call stack does not overflow | object code | none | trusted analyzer; no certificate; no contract logic; no OS handshake; interrupts modeled but not verified in a proof assistant |
| Kästner & Ferdinand / AbsInt StackAnalyzer (SAFECOMP'14) | abstract interpretation over executable code | **bin** | **Absolute**, whole-program | “formally proven that the maximal stack usage will never be underestimated” | final executable | none | qualification, not machine-checked proof; no certificate; no contract logic; no runtime check |
| Verified binary lifting / pointer analysis (Verbeek et al., PLDI'22; ICSE'25) | over-approximative binary lifting; verified pointer analysis | **bin** | **No resource property** | sanity properties (return-address integrity, calling convention, stack-frame non-overwrite) | lifted IR / designations | none | no stack budget; no certificate; no contract logic; no runtime check |
| GCC stack instrumentation (`-fstack-check`, `-fstack-clash-protection`, `-fstack-limit-*`, `-fsplit-stack`) | compiler code generation | asm | **Per-function** for `-fstack-usage`; **runtime limit** for `-fstack-limit-*`; no whole-program bound | `-fstack-limit-*` raises a signal if the stack would exceed a register/symbol; `-fstack-clash-protection` touches one page at a time | machine code | `-fstack-limit-*` check; `-fstack-check` delegates to OS/runtime; guard page for clash | unverified; no certificate; no contract; no proof that the symbol equals the real budget |
| Biswas, Simpson, Barua (CASES'04) | compiler-inserted run-time checks | asm | **Runtime segment bound** only | overflow detected “just before” it happens; optional stack growth | machine code | compiler-inserted check | no static bound; no certificate; no contract; unverified |
| Go contiguous stacks (Go 1.3; design doc) | compiler/runtime mechanism | asm + runtime | **Dynamic**; no static bound | overflow check triggers copy to a larger stack; “double the stack size and try again” | machine code + runtime | compiler-inserted overflow check | no static guarantee; no certificate; no contract; runtime may still fail on allocation |
| Rust `stacker` / `psm` | library-level segmented stacks | Rust library | **Dynamic**; `remaining_stack` query | grow when within a red zone; `maybe_grow` | Rust binary | explicit `maybe_grow` annotations | no static bound; not verified; no OS handshake; no contract integration |
| Ma & Zhong (HotMobile'23) | segmented stacks for MMU/MPU-less embedded systems | asm + runtime | **Dynamic**, per task | “segmented stacks, combined with Rust, can guarantee memory safety without MMU or MPU” | embedded binary | runtime stack switching | no static bound; no certificate; no contract; no OS |
| CakeML flat reachability measure (Gómez-Londoño & Myreen, IFL'21) | new cost semantics, proved in HOL4 | DataLang/WordLang→bin | **Per-program absolute** (successor to OOPSLA'20) | simpler proofs of space safety; “tight memory bounds ensuring no out-of-memory errors” | machine code | external `CML_STACK_SIZE`; no check | no certificate; no contract logic; no handshake; bound copied by hand |

### b.2 Resource logics, termination, and verification tools

| System / work | Proof subject | Level | Bound? | Resource theorem | Endpoint | Runtime check | What it does NOT do |
|---|---|---|---|---|---|---|---|
| Crary & Weirich (POPL'00) | decidable type system + certified compiler | src | **Absolute** (time, argument-dependent) | “certifying bounds on resource consumption”; certified executables | source-level certified code | none | no stack-specific bound; no ELF; no abort-outcome semantics; no runtime check |
| Loidl, MacKenzie, Jost, Beringer (LADC'09) | PCC infrastructure for JVM | JVM bytecode | **Absolute heap** bound | certificate of bounded heap consumption, independently validated | JVM bytecode | none (consumer-side check) | heap only; no stack; no ELF; no contract logic |
| Hermenegildo et al. (PPDP'05) | abstraction-carrying code | bytecode | **Absolute** cost bound | cost certificate checked as a fixpoint of abstract semantics | bytecode | none | no stack; no ELF; no contract logic |
| Namjoshi & Xue (VMCAI'21) | self-certifying compilation for Wasm | Wasm | **No resource bound** | per-optimization proof checked by independent validator | Wasm | none | no resource property; no stack; no ELF |
| Haslbeck & Lammich (ESOP'21; TOPLAS'22) | stepwise refinement + cost model | LLVM IR | **Absolute** operation counts | verified amortized worst-case complexity down to LLVM | LLVM IR | none | time/operations, not stack bytes; not final machine code |
| Later credits (Spies et al., ICFP'22) | Iris separation logic | PL | **Step credits** | “right to eliminate a later” as an ownable resource | program logic | none | not bytes; no stack; no compiler |
| Nola / RustHalt (Matsushita & Tsukada, 2025) | Iris/Rocq library + RustHalt | Rust model | **No resource bound** | total correctness (termination) for Rust programs | program logic | none | no stack bound; no certificate; no compiler; no runtime check |
| ExpIris (Lohse & Garg, 2024) | Iris-based expected-cost logic | PL | **Expected cost** | amortized expected cost for probabilistic programs | program logic | none | not stack bytes; no machine code |
| Tachis (Haselwarter et al., 2024) | higher-order separation logic | PL | **Expected cost** | probabilistic cost credits | program logic | none | not stack bytes; no machine code |
| aert calculus (Batz et al., 2023) | weakest-precondition calculus | probabilistic programs with dynamic memory | **Expected runtime** | amortized expected runtimes via potential method | program logic | none | not stack bytes; no machine code |
| IrisFit (Moine, Charguéraud, Pottier, TOPLAS'25) | Iris space credits | concurrent PL with GC | **Absolute heap** space | safety (“cannot exceed a heap space limit”) + liveness | program logic | none | heap only; no stack; no machine code |
| Parcas (Moine, Westrick, Tassarotti, 2026) | Iris work/span credits | fork-join PL | **Work/span** | parallel time complexity | program logic | none | not stack; no machine code |
| Lawyer (Namakonov et al., 2026) | Iris obligations | concurrent PL | **No resource bound** | modular fair termination | program logic | none | no stack; no resource bytes |
| AARA survey (Hoffmann & Jost, 2022); exceptions/effects AARA (Chu, Guo, Hoffmann, 2026) | type-based potential | src | **Absolute** time/heap | sound bounds vs cost semantics; first AARA with exceptions/effects | source | none | stack instantiation only in Campbell'07/Vasconcelos'08; no machine code |
| Verus (OOPSLA'23; SOSP'24) | SMT verification of Rust | src (ghost erased) | **No** | functional correctness, panic freedom modulo resource exhaustion | rustc/LLVM output unverified | none | explicitly no resource-exhaustion/termination guarantee |
| Kani (ASE'26) | bounded model checking + contracts | MIR | **No** | panic freedom/functional correctness; loop contracts for unbounded proofs | MIR→CBMC | none | no termination proof; no stack bound; bounded unless contracts used |
| Creusot (VSTTE'22; 0.6) | deductive verification of Rust | MIR | **No** | functional correctness; `#[variant]` for termination of loops/recursive functions | SMT-backed verifier | none | termination only; no resource bound; no stack |
| Aeneas (OOPSLA'22) | functional translation of Rust | LLBC | **No** | functional correctness | pure lambda calculus | none | no resource bound; no stack |
| System FR / Stainless (OOPSLA'19) | sized-type soundness | Scala | **No** | safety + normalization/termination | source | none | no resource bound; no stack |
| RefinedC (PLDI'21); CN (POPL'23) | refinement types in Iris | C | **No** | functional correctness/memory safety | source | none | no resource bound; no stack |
| RefinedRust extension (2026) | foundational Rust verification | Rust | **No** | functional correctness incl. traits/closures/iterators | source | none | no resource bound; no stack |
| Dafny (reference manual) | SMT verification | src | **No** | termination metrics for loops/functions; ghost erased | compiled code unverified | none | no resource bound; no stack; no machine-code theorem |
| F\* (tutorial) | semantic termination check | src | **No** | well-founded measures / `decreases`; core functions total | extracted code unverified | none | no resource bound; no stack; no machine-code theorem |
| Clouthier vacuity preprint (2026) | Lean 4 mechanization + Kani queries | Rust/Kani contracts | **No** | decides postcondition vacuity, precondition satisfiability, contract completeness | contract level | none | specification vacuity only; not abort paths; preprint |

---

## (c) Per-system notes for new entries

### c.1 Verified stacks and ELF

#### Nominal CompCert / Multi-Stack CompCert — Wang, Zhang, Shao, Koenig (POPL 2022)

DOI 10.1145/3498686 · https://dl.acm.org/doi/10.1145/3498686

The paper replaces CompCert’s global block memory with a nominal memory model and builds
“Stack-Aware Nominal CompCert” and “Multi-Stack CompCert” on top. The stack semantics is
parameterized: a call allocates a frame of size `stackspace(f)`, and

> “the execution gets stuck if such an allocation overflows the stack (i.e., gets an undefined
> behavior if the consumed stack space exceeds MAX_STACK).”

The preservation theorem is stated as (notation normalized):

`∀P_s P_t, C_sa-nominal-compcert(P_s) = ⌊P_t, stackspace⌋ =⇒ ⟦P_t, stackspace⟧ ⪯ ⟦P_s, stackspace⟧.`

and the multi-stack extension is claimed as

> “the first compiler that supports verified compilation of C programs all the way down to
> multi-stack machines.”

**What it proves:** stack consumption is preserved and each thread’s stack is finite and private
in a realistic multi-stack machine model. **What it does not do:** derive an absolute budget from
the source, provide a contract logic, produce a certificate about bytes, or check anything at
runtime. `MAX_STACK` is a semantic parameter chosen outside the theorem.

*Use in the paper:* cite next to Stack-Aware CompCert when saying “verified compilation already
has realistic finite stacks”; the delta is the *bound and its binding to the contract*, not the
existence of a finite stack.

#### CompCertOC — Zhang, Wang, Liang, Shao (PLDI 2025)

DOI 10.1145/3729276 · https://dl.acm.org/doi/10.1145/3729276

> “We present a compiler verification framework that solves this open problem in the setting of
> cooperative multi-threading. To address the challenges of sharing stack data, we introduce
> threaded Kripke memory relations (TKMR) to support both protection and sharing of stacks in a
> multi-stack memory model.”

> “We apply this framework to 18 passes of CompCert to get CompCertOC, the first optimizing
> verified compiler that supports compositional verification of cooperative multi-threaded
> programs with shared stacks.”

**Proves:** compositional correctness for multi-threaded modules that share stack data, with
protection against unauthorized modification. **Does not:** state or derive any stack-size bound,
provide a certificate, or check capacity at runtime. It is included because it is the most recent
Stack-Aware descendant and because Rattle’s P3.4 (threads) will have to position against it.

#### Verified ELF assemblers — Wu, Wang, Sun, Xu, Song (APLAS 2023)

DOI 10.1007/978-981-99-8311-7_10 · https://link.springer.com/chapter/10.1007/978-981-99-8311-7_10

> “We present a framework that overcomes the above challenges. It works as a template which may be
> instantiated to generate verified assemblers for different architectures targeting ELF object
> files.”

> “To examine their usefulness, we have connected them with the back-end of the newest version of
> Stack-Aware CompCert … to form a full compilation chain from C to ELF objects.”

The limitation is explicit:

> “Note that this connection is not fully verified yet due to limitations in (Stack-Aware)
> CompCert (see Sect. 5.1).”

and §5.1 explains:

> “The pretty printers translate CompCert assembly code into RealAsm code by expanding all the
> pseudo instructions into real assembly instructions. This phase is the only part not yet
> formally verified. … we will need a version of Stack-Aware CompCert with a more concrete memory
> model. This is a non-trivial task and left for future work.”

It also gives a precise comparison with CompCertELF:

> “CompCertELF only supports a subset of X86-32 instructions and this support is hard-coded in its
> implementation. In particular, 89 X86-32 instructions of CompCert are implemented, out of which
> 24 are fully verified.”

**Proves:** a verified assembler from RealAsm to relocatable ELF objects for x86-32/64 and RISC-V,
with a (partly unverified) link to Stack-Aware CompCert. **Does not:** prove anything about stack
budgets, contracts, or runtime capacity. This is the nearest “final ELF” prior art and must be
cited in §4 and §8.

#### CompCertCast — Kim et al. (OOPSLA 2025)

DOI 10.1145/3704881 · https://dl.acm.org/doi/10.1145/3704881

> “This paper presents Archmage, a framework for integer-pointer casting designed for end-to-end
> verification, supporting a wide range of source-level coding patterns, backend optimizations,
> and a formal notion of out-of-memory.”

> “CompCertCast, an extension of CompCert with Archmage to bring a full verified compilation chain
> to integer-pointer casting programs.”

Relevant only as another data point that end-to-end verified chains with a formal out-of-memory
notion exist. It does not derive stack bounds or check capacity.

### c.2 Binary-level stack safety and stack analysis

#### Regehr, Reid, Webb — “Eliminating stack overflow by abstract interpretation” (TECS 2005)

DOI 10.1145/1113830.1113833 · https://dl.acm.org/doi/10.1145/1113830.1113833

> “An important correctness criterion for software running on embedded microcontrollers is stack
> safety: a guarantee that the call stack does not overflow. Our first contribution is a method
> for statically guaranteeing stack safety of interrupt-driven embedded software using an approach
> based on context-sensitive dataflow analysis of object code.”

> “We have implemented a prototype stack analysis tool that targets software for Atmel AVR
> microcontrollers and tested it on embedded applications compiled from up to 30,000 lines of C.”

**Proves:** an absolute stack-safety guarantee at the object-code level, including interrupt
contexts, for a restricted embedded setting. **Does not:** produce a checkable certificate,
connect to a source-level contract, or verify the analyzer in a proof assistant. This is the
closest “stack safety at machine-code level” antecedent and is older than the current notes imply.

#### Kästner & Ferdinand — “Proving the Absence of Stack Overflows” (SAFECOMP 2014)

DOI 10.1007/978-3-319-10506-2_14 · https://link.springer.com/chapter/10.1007/978-3-319-10506-2_14

> “In safety-critical embedded systems the stack typically is the only dynamically allocated memory
> area. However, the maximal stack usage must be statically known: at configuration time
> developers have to reserve enough stack space for each task.”

> “Typically neither testing and measuring nor static source code analysis can provide safe bounds
> on the worst-case stack usage. A safe upper bound can be computed by whole-program static
> analysis at the executable code level. When an Abstract Interpretation based static analyzer is
> used, it can be formally proven that the maximal stack usage will never be underestimated.”

**Proves:** a whole-program absolute bound over the executable, with soundness by abstract
interpretation. **Does not:** machine-check the analyzer, emit a certificate, integrate with a
contract logic, or check anything at runtime. The “formally proven” phrase refers to the
soundness of the abstract-interpretation argument, not to a Coq/Isabelle development — the paper
must keep that distinction.

#### Verified binary analyses — Verbeek et al. (PLDI 2022; ICSE-Companion 2025)

DOI 10.1145/3519939.3523702 · https://dl.acm.org/doi/10.1145/3519939.3523702
DOI 10.1109/ICSE55347.2025.00231 · https://doi.org/10.1109/ICSE55347.2025.00231

Verbeek, Bockenek, Fu and Ravindran present “the first approach to provably overapproximative
x86-64 binary lifting,” with proofs exportable to Isabelle/HOL. Verbeek, Shokri, Engel and
Ravindran later present “an approach to formally proven correct binary-level pointer analysis,”
whose precision is justified partly by the sanity property “that relevant parts of the stack frame
are not overwritten during function execution.”

**Proves:** verified binary-level analyses for lifting and pointer designation, with stack-frame
integrity as a sanity property. **Does not:** derive a stack-size bound, emit a resource
certificate, or check capacity at runtime. These are the “post-Verasco verified binary analysis”
data points; they close the question “does anyone verify binary analyses?” while leaving the
resource question open.

### c.3 Certified resource bounds and the checker pattern

#### Crary & Weirich — “Resource bound certification” (POPL 2000)

DOI 10.1145/325694.325716 · https://dl.acm.org/doi/10.1145/325694.325716

> “We present a decidable type system capable of specifying and certifying bounds on resource
> consumption.”

> “we provide a fully automatic compiler generating certified executables from source-level
> programs.”

**Proves:** a decidable type system certifies resource bounds (time, argument-dependent), and a
compiler emits certified code. **Does not:** target stack bytes, machine code, ELF, or abort
outcomes. This is the earliest “certified resource bound” work in the set and is the right
citation for “certificates for resource bounds are not new”.

#### Loidl, MacKenzie, Jost, Beringer — “A Proof-Carrying-Code Infrastructure for Resources” (LADC 2009)

DOI 10.1109/LADC.2009.13 · https://doi.org/10.1109/LADC.2009.13

> “we present a complete proof-carrying-code (PCC) infrastructure for independent and automatic
> certification of resource bounds of mobile JVM programs.”

> “we are now in a position to automatically infer linear upper bounds on the heap consumption of
> a strict, first-order functional language, generate a certificate encoding a formal proof of
> such bounded heap consumption and independently validate this certificate at the consumer side
> by checking the certificate.”

**Proves:** heap-consumption bounds for JVM bytecode, with a certificate checked independently by
the consumer. **Does not:** handle stack, reach ELF, or connect to a source contract logic. This
is the closest antecedent to Rattle’s “untrusted analyzer + small checker” pattern for a resource
bound, and the paper should say so.

#### Hermenegildo, Albert, López-García, Puebla — “Abstraction carrying code and resource-awareness” (PPDP 2005)

DOI 10.1145/1069774.1069775 · https://dl.acm.org/doi/10.1145/1069774.1069775

> “Proof-Carrying Code (PCC) is a general approach to mobile code safety in which the code supplier
> augments the program with a certificate (or proof). The intended benefit is that the program
> consumer can locally validate the certificate w.r.t. the ‘untrusted’ program by means of a
> certificate checker.”

> “Essentially the information computed by a cost analyzer is used to generate cost certificates
> which attest a safe and efficient use of a mobile code.”

**Proves:** resource-aware certificates from abstract interpretation, checked as a fixpoint.
**Does not:** target native stack bounds or ELF. Another strong “the checker pattern is old”
citation.

#### Namjoshi & Xue — “A Self-certifying Compilation Framework for WebAssembly” (VMCAI 2021)

DOI 10.1007/978-3-030-67067-2_7 · https://link.springer.com/chapter/10.1007/978-3-030-67067-2_7

> “A self-certifying compiler is designed to generate a correctness proof for each optimization
> performed during compilation. The generated proofs are checked automatically by an independent
> proof validator. The outcome is formally verified compilation, achieved without formally
> verifying the compiler.”

**Proves:** per-optimization proofs, independently checked, for Wasm. **Does not:** prove any
resource bound. Useful for the general “certificate over the artifact” framing in §4.

#### Haslbeck & Lammich — “For a Few Dollars More” (ESOP 2021; TOPLAS 2022)

DOI 10.1145/3486169 · https://dl.acm.org/doi/10.1145/3486169

> “We present a framework to verify both, functional correctness and (amortized) worst-case
> complexity of practically efficient algorithms. We implemented a stepwise refinement approach,
> using the novel concept of resource currencies to naturally structure the resource analysis
> along the refinement chain, and allow a fine-grained analysis of operation counts. Our framework
> targets the LLVM intermediate representation. We extend its semantics from earlier work with a
> cost model.”

**Proves:** amortized operation-count complexity down to LLVM IR, with a cost model, in a
machine-checked development. **Does not:** bound stack bytes, reach machine code, or check a
runtime capacity.
This is the strongest “verified resource analysis at a low-level IR” prior and belongs beside
Quantitative CompCert in §8.

### c.4 Total correctness, termination, and resource logics

#### Later credits — Spies, Gäher, Tassarotti, Jung, Krebbers, Birkedal, Dreyer (ICFP 2022)

DOI 10.1145/3547631 · https://dl.acm.org/doi/10.1145/3547631

> “we introduce later credits, a new technique for escaping later-modality quagmires. By leveraging
> the second ancestor of these logics—separation logic—later credits turn ‘the right to eliminate a
> later’ into an ownable resource, which is subject to all the traditional modular reasoning
> principles of separation logic.”

**Proves:** a resource account of later elimination in Iris. **Does not:** count bytes, stack
frames, or machine steps in a compiler. Relevant to the “credit” vocabulary in Rattle’s design
(`Cost`, futex `credit`) and to why `Allow(n)` is not a linear credit.

#### Nola / RustHalt — Matsushita & Tsukada (PACMPL 2025)

DOI 10.1145/3729250 · https://dl.acm.org/doi/10.1145/3729250

> “we propose a novel general framework, Nola, which achieves later-free higher-order ghost state.
> Even in the presence of advanced features such as invariants and borrows, Nola enables natural
> termination verification, allowing arbitrary induction in the meta-logic.”

> “Moreover, to demonstrate the power of Nola, we develop a prototype of RustHalt, the first
> semantic and mechanized foundation for total correctness verification of Rust programs.”

**Proves:** total correctness (termination) for a Rust model, mechanized in Rocq/Iris.
**Does not:** bound stack or heap, produce a compiler, or check runtime capacity. This is the
single most important new “totality” citation: it forces Rattle’s claim to be about
*resource-bounded non-vacuity*, not about being first to total correctness for Rust.

#### ExpIris — Lohse & Garg (arXiv 2024)

arXiv:2406.00884 · https://arxiv.org/abs/2406.00884

> “We present ExpIris, a separation logic framework for the (amortized) expected cost analysis of
> probabilistic programs. ExpIris is based on Iris, parametric in the language and the cost model,
> and supports both imperative and functional languages, concurrency, higher-order functions and
> higher-order state.”

**Proves:** expected-cost bounds with the expected potential method. **Does not:** count stack
bytes or reach machine code. Include only if the paper surveys the credit line; not central.

#### Tachis — Haselwarter, Li, de Medeiros, Gregersen, Aguirre, Tassarotti, Birkedal (2024)

DOI 10.1145/3689753 · https://dl.acm.org/doi/10.1145/3689753

> “We present Tachis, a higher-order separation logic to reason about the expected cost of
> probabilistic programs. Inspired by the uses of time credits for reasoning about the running
> time of deterministic programs, we introduce a novel notion of probabilistic cost credit.”

**Proves:** expected cost with probabilistic credits. **Does not:** stack bytes or machine code.

#### aert calculus — Batz, Kaminski, Katoen, Matheja, Verscht (2023)

DOI 10.1145/3571260 · https://dl.acm.org/doi/10.1145/3571260

> “We develop a weakest-precondition-style calculus à la Dijkstra for reasoning about amortized
> expected runtimes of randomized algorithms with access to dynamic memory — the aert calculus.”

> “Finally, we build the so-called potential method for amortized analysis into the ert calculus,
> thus obtaining the aert calculus.”

**Proves:** amortized expected runtimes with dynamic memory. **Does not:** stack bytes or machine
code. Include if the paper wants a complete expected-cost citation set; otherwise ExpIris/Tachis
suffice.

#### IrisFit — Moine, Charguéraud, Pottier (TOPLAS 2025)

DOI 10.1145/3716312 · https://dl.acm.org/doi/10.1145/3716312

> “We present IrisFit, a Separation Logic with space credits for reasoning about heap space in a
> concurrent call-by-value language equipped with tracing garbage collection and shared mutable
> state.”

> “We prove that IrisFit offers both a safety guarantee—programs cannot crash and cannot exceed a
> heap space limit—and a liveness guarantee—provided enough polling points have been inserted,
> every memory allocation request is satisfied in bounded time.”

**Proves:** heap-space safety and liveness under GC. **Does not:** stack space, machine code, or
a compiler. It is the closest “absolute resource bound + liveness” logic and is a useful contrast:
Rattle’s progress theorem is about termination + stack budget, not allocation liveness.

#### Parcas — Moine, Westrick, Tassarotti (2026)

DOI 10.1145/3828679 · https://dl.acm.org/doi/10.1145/3828679

> “We present Parcas, a concurrent separation logic for verifying the parallel time complexity of
> fork-join programs. … For proving bounds on the work and span, Parcas is equipped with work
> credits and span credits, logical devices that represent permissions to incur costs.”

**Proves:** work/span bounds for parallel programs. **Does not:** stack bytes or machine code.
Peripheral; cite only if the credit survey needs parallelism.

#### Lawyer — Namakonov, Fasse, Jacobs, Birkedal, Timany (2026)

DOI 10.1145/3798240 · https://dl.acm.org/doi/10.1145/3798240

> “we introduce Lawyer — a mechanized program logic for modular verification of (fair) termination
> of concurrent programs.”

> “To the best of our knowledge, Lawyer is the first mechanized program logic that supports
> modular higher-order impredicative liveness specifications of program modules.”

**Proves:** modular fair termination for concurrent modules. **Does not:** resource bounds or
stack. Useful for the liveness/total-correctness framing in §2 and §6 (progress, not just safety).

#### AARA survey and exceptions/effects

Hoffmann & Jost, “Two decades of automatic amortized resource analysis”, MSCS 2022,
DOI 10.1017/S0960129521000487 · https://doi.org/10.1017/S0960129521000487

> “AARA has been introduced by Hofmann and Jost in 2003 as a type system for deriving linear
> worst-case bounds on the heap-space consumption of first-order functional programs with eager
> evaluation strategy.”

> “All these works preserved the defining characteristics of the original paper: local inference
> rules, which reduce bound inference to numeric (usually linear) optimization; a soundness proof
> with respect to an operational cost semantics; and the support of amortized analysis with the
> potential method.”

Chu, Guo, Hoffmann, “Handling Exceptions and Effects with Automatic Resource Analysis”,
PACMPL 2026, DOI 10.1145/3798207 · https://dl.acm.org/doi/10.1145/3798207

> “This paper presents the first automatic resource bound analysis that supports non-local control
> transfer between exceptions or effects and their handlers.”

> “a novel syntactic type-soundness theorem that establishes the correctness of the derived bounds
> with respect to a stack-based abstract machine.”

**Proves:** AARA still does not target native stack bytes; the “stack-based abstract machine” is
the evaluation stack. The stack-specific AARA line remains Campbell (2007) and Vasconcelos (2008),
both source-level.

### c.5 Rust and other verification tools

#### Verus — current guarantee page (and SOSP 2024)

https://verus-lang.github.io/verus/guide/verus-guarantees.html

> “The code is panic free, modulo resource exhaustion (see below).”

> “Verus does not verify the absence of resource exhaustion, so your program might still run out of
> memory or stack space, but even then, Verus ensures exception safety: Verus verifies code
> defensively against unwinding panics that might result from out-of-memory conditions or from
> unverified code.”

> “While Verus enforces termination of specification and proof code (since this is crucial for
> soundness), Verus does not verify that your executable code will terminate. While Verus verifies
> decreases clauses, this only provides lightweight termination checking, not a guarantee of
> program termination.”

The SOSP 2024 paper (DOI 10.1145/3694715.3695952) is the systems-evaluation companion; its abstract
does not claim resource bounds. **Proves:** functional correctness and panic freedom modulo
resource exhaustion for verified Rust code. **Does not:** stack bounds, executable termination,
or verified compilation.

#### Kani — Delmas et al. (ASE 2026)

DOI 10.1145/3832783.3834499 · https://dl.acm.org/doi/10.1145/3832783.3834499

> “We present Kani, an open-source model checker for Rust that pushes bounded model checking beyond
> bug-finding to provide correctness guarantees for these properties.”

> “To extend verification from bounded to unbounded, Kani provides a specification language
> comprising function contracts, loop contracts, quantifiers, and function stubbing.”

**Proves:** bounded correctness/panic freedom; loop contracts extend coverage. **Does not:** prove
termination or stack bounds. Mention only to distinguish “contracts + bounded checking” from a
total-correctness resource theorem.

#### Creusot — Denis, Jourdan, Marché (VSTTE 2022); 0.6 changelog

DOI 10.1007/978-3-031-17244-1_6 · https://doi.org/10.1007/978-3-031-17244-1_6

Creusot’s site documents termination checking:

> “Termination checking … `#[check(terminates)]` … The variant is a quantity that decreases at
> every iteration, ensuring that the loop eventually stops.”
> https://creusot.rs/

The 0.6.0 changelog says:

> “Variants allow proving the termination of recursive functions and loops, which can then be used
> in ghost code.”
> https://github.com/creusot-rs/creusot/blob/master/CHANGELOG.md

**Proves:** functional correctness + termination of annotated loops/recursive functions.
**Does not:** bound stack or any resource; no compiler correctness.

#### Aeneas — Ho & Protzenko (OOPSLA 2022)

DOI 10.1145/3547647 · https://dl.acm.org/doi/10.1145/3547647

> “We present Aeneas, a new verification toolchain for Rust programs based on a lightweight
> functional translation.”

**Proves:** functional correctness via a pure functional semantics for LLBC. **Does not:** resource
bounds, stack, or machine code.

#### System FR / Stainless — Hamza, Voirol, Kunčak (OOPSLA 2019)

DOI 10.1145/3360592 · https://dl.acm.org/doi/10.1145/3360592

> “Our system supports proving safety and termination using preconditions, postconditions and
> assertions.”

> “We formalize a reducibility argument using the Coq proof assistant and prove the soundness of a
> type-checker with respect to call-by-value semantics, ensuring type safety and normalization for
> typeable programs.”

**Proves:** safety and normalization for a Scala subset. **Does not:** resource bounds or stack.

#### RefinedC, CN, RefinedRust extension

RefinedC (PLDI 2021, DOI 10.1145/3453483.3454036): “RefinedC is both automated … and foundational
(producing a proof of program correctness in Coq)”. CN (POPL 2023, DOI 10.1145/3571194): “a
separation-logic refinement type system for C systems software”. RefinedRust extension (PACMPL
2026, DOI 10.1145/3839484): “we show how to extend RefinedRust with these features” (traits,
closures, iterators). **None** proves resource bounds, stack bounds, or machine-code capacity.

#### Dafny — reference manual

https://dafny.org/latest/DafnyRef/DafnyRef

> “The specifications include pre- and postconditions, frame specifications (read and write sets),
> and termination metrics.”

> “Specifications and ghost constructs are used only during verification; the compiler omits them
> from the executable code.”

**Proves:** functional correctness and termination for Dafny programs. **Does not:** resource
bounds, stack, or verified compilation. Useful only as a “termination is standard in
proof-oriented languages” citation.

#### F\* — “Proofs of termination” (tutorial)

https://fstar-lang.org/tutorial/book/part1/part1_termination.html

> “It’s absolutely crucial to the soundness of F\*’s core logic that all functions terminate.”

> “F\* includes a termination check that applies to the recursive definitions of total functions.
> The check is a semantic check, not a syntactic criterion, like in some other dependently typed
> languages.”

> “In order to prove a function terminating in F\* one provides a *measure*: a pure expression
> depending on the function’s arguments. F\* checks that this measure strictly decreases on each
> recursive call.”

**Proves:** totality of the core logic via well-founded measures. **Does not:** resource bounds,
stack, or verified compilation. Cite with Agda/Coq as the “termination is a logic side condition”
family, not as a resource result.

#### Clouthier — “Passing Proofs That Prove Nothing” (Zenodo preprint 2026)

DOI 10.5281/zenodo.21866834 · https://zenodo.org/records/21866834

> “A machine-checked proof can pass and establish nothing. In Rust with the Kani model checker, a
> postcondition like `result.get() > 0` on a `NonZero<u32>` return holds for every value the type
> admits, so every implementation satisfies it and the proof carries no information.”

> “This paper presents **vacuity**, a tool that decides all three with a single verification query
> per clause, and gives each decision a machine-checked justification in Lean 4.”

> “**Nothing here is claimed as new mathematics.** Vacuity detection, its coverage dual, mutation
> adequacy, and the testability-hypothesis framework are prior work, credited in place. The
> contribution is the mechanisation for Rust and Kani contracts, which ship none of these checks.”

**Proves:** specification-level vacuity/satisfiability/completeness checks for Rust/Kani
contracts. **Does not:** address abort paths, resource exhaustion, or stack budgets. It is a
preprint and has not been peer reviewed; cite as such. It is the strongest reason not to claim
“first to apply vacuity to Rust contracts”.

### c.6 Runtime and OS mechanisms

#### GCC program-instrumentation options

https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html

`-fstack-check`:

> “Generate code to verify that you do not go beyond the boundary of the stack. … Note that this
> switch does not actually cause checking to be done; the operating system or the language runtime
> must do that. The switch causes generation of code to ensure that they see the stack being
> extended.”

`-fstack-clash-protection`:

> “When this option is enabled, the compiler will only allocate one page of stack space at a time
> and each page is accessed immediately after allocation. Thus, it prevents allocations from
> jumping over any stack guard page provided by the operating system.”

`-fstack-limit-register` / `-fstack-limit-symbol`:

> “Generate code to ensure that the stack does not grow beyond a certain value, either the value of
> a register or the address of a symbol. If a larger stack is required, a signal is raised at run
> time.”

`-fsplit-stack`:

> “Generate code to automatically split the stack before it overflows. The resulting program has a
> discontiguous stack which can only overflow if the program is unable to allocate any more
> memory.”

**Proves:** nothing (unverified code generation). **Does:** insert runtime limit checks and probing.
This is the closest compiler-level antecedent to the handshake; the delta is that Rattle’s check is
against a *proved* budget and its failure is a specified pre-main refusal.

#### Biswas, Simpson, Barua — “Memory overflow protection for embedded systems using run-time checks, reuse and compression” (CASES 2004)

DOI 10.1145/1023833.1023872 · https://dl.acm.org/doi/10.1145/1023833.1023872

> “First it proposes a low-overhead system of run-time checks by which the out-of-memory errors are
> detected just before they will happen, by using carefully optimized compiler-inserted run-time
> check code.”

> “Such error detection enables the designer to incorporate system-specific remedial action, such
> as transfer to manual control, shutting down of non-critical tasks, or other actions.”

**Proves:** nothing (engineering mechanism). **Does:** detect stack/heap overflow before it
happens and optionally grow the segment. The “detect just before” pattern is exactly a runtime
capacity check; Rattle adds a static proof obligation and a contract-level refusal.

#### Go contiguous stacks — Go 1.3 release notes and design document

https://go.dev/doc/go1.3 · https://go.dev/s/contigstacks

> “Go 1.3 has changed the implementation of goroutine stacks away from the old, ‘segmented’ model
> to a contiguous model. When a goroutine needs more stack than is available, its stack is
> transferred to a larger single block of memory.”

Design document:

> “The stack overflow check is very similar to the overflow check for split stacks. … We also
> don’t even need to know the frame size. Just double the stack size and try again, if it still
> doesn’t fit we’ll hit the overflow check again and double the stack size again.”

**Proves:** nothing. **Does:** a compiler-inserted runtime overflow check with dynamic growth and
copying. This is a *dynamic* answer to stack exhaustion; Rattle’s is a static budget plus a refusal.

#### Rust `stacker`, `psm`, and thread stack size

https://docs.rs/stacker/latest/stacker/ · https://doc.rust-lang.org/std/thread/index.html

> “A library to help grow the stack when it runs out of space. This is an implementation of
> manually instrumented segmented stacks where points in a program’s control flow are annotated
> with ‘maybe grow the stack here’.”

> “`remaining_stack`: Queries the amount of remaining stack as interpreted by this library.”

Rust std:

> “The default stack size is platform-dependent and subject to change. Currently, it is 2 MiB on
> all Tier-1 platforms.”

> “Note that the stack size of the main thread is *not* determined by Rust.”

**Proves:** nothing. **Does:** manual stack switching/growth in library code, and documents a
fixed per-thread stack size. There is no static bound and no check that a program fits the stack.

#### Ma & Zhong — “Bringing Segmented Stacks to Embedded Systems” (HotMobile 2023)

DOI 10.1145/3572864.3580344 · https://doi.org/10.1145/3572864.3580344

> “Due to cost and power constraints, they do not have memory management units (MMUs) or even
> memory protection units (MPUs). As a result, embedded software faces two related challenges both
> concerned with the stack. First, in a multi-tasking environment, physical memory used by the
> stack is usually statically allocated per task. Second, a stack overflow is difficult to detect
> for lower-end microcontrollers without an MPU.”

> “Importantly, we show that segmented stacks, combined with Rust, can guarantee memory safety
> without MMU or MPU.”

**Proves:** an engineering memory-safety argument for segmented stacks on MPU-less embedded
targets. **Does not:** derive a static bound or check one at startup. Useful for P3.4/P3.5 and for
the “runtime stack management without an MPU” discussion.

#### Linux `RLIMIT_STACK` and `sigaltstack`

https://man7.org/linux/man-pages/man2/getrlimit.2.html

> “RLIMIT_STACK: This is the maximum size of the process stack, in bytes. Upon reaching this limit,
> a SIGSEGV signal is generated. To handle this signal, a process must employ an alternate signal
> stack (sigaltstack(2)).”

**Proves:** nothing; it is the OS contract. **Does:** enforce a per-process stack limit and deliver
SIGSEGV on breach, with the alt-stack requirement that Rattle’s `E_sig`/signal-regime ledger must
model. This is the external premise the handshake reads via `getrlimit`.

#### CakeML flat reachability measure — Gómez-Londoño & Myreen (IFL 2021)

DOI 10.1145/3544885.3544887 · https://dl.acm.org/doi/10.1145/3544885.3544887

> “The CakeML project has recently developed a verified cost semantics that allows reasoning about
> the space safety of CakeML programs. With this space cost semantics, compiled machine code can be
> proven to have tight memory bounds ensuring no out-of-memory errors occur during execution. This
> paper proposes a new cost semantics which is designed to make proofs about space safety
> significantly simpler than they were with the original version.”

**Proves:** a simpler HOL4 cost semantics with the same space-safety guarantee. **Does not:** add a
certificate, a contract logic, or a runtime check; copying the bound into `CML_STACK_SIZE` remains
manual. This is the successor the existing notes should cite.

---

## (d) Corrections and updates to existing entries

**C1. Verus quote and guarantee need updating.** The existing entry quotes “Verus does not verify
the absence of resource exhaustion …” and “Verus does not verify that your executable code will
terminate.” Both remain true, but the current page adds “panic free, **modulo resource exhaustion**”
and “While Verus verifies decreases clauses, this only provides lightweight termination checking,
not a guarantee of program termination.” Use the current wording; it is more precise and avoids the
impression that Verus has no termination checking at all.
Evidence: https://verus-lang.github.io/verus/guide/verus-guarantees.html (fetched 2026-12-22).

**C2. CompCertELF’s limitations were understated.** The existing entry says it “reaches ELF” and
“adds no stack-budget theorem,” which is right, but the paper itself lists: only the 32-bit x86
backend; “its output format is a limited subset of ELF and the ELF linker ⊕b only works for this
subset”; GNU `ld` is used for library linking; no static-symbol linking. Add these so the APLAS
2023 successor (full x86-32/64 and RISC-V, with an unverified pretty-printer) can be positioned
correctly.
Evidence: https://dl.acm.org/doi/10.1145/3428265 (OOPSLA 2020, “EVALUATION AND LIMITATIONS”),
https://link.springer.com/chapter/10.1007/978-981-99-8311-7_10.

**C3. “Final ELF bytes” is no longer a unique endpoint.** The APLAS 2023 verified assembler
reaches relocatable ELF objects and is connected (with an unverified pretty-printer) to Stack-Aware
CompCert. The paper must not write “first to reach ELF” or imply CompCertELF is the last word. The
defensible delta is “a *decidable certificate about stack accounting* over the final image,” not
“ELF reach.”
Evidence: quotes in §c.1; https://link.springer.com/chapter/10.1007/978-981-99-8311-7_10.

**C4. The GCC row conflates three different things.** `-fstack-check` does **not** check; it only
ensures the OS/runtime sees the stack being extended. `-fstack-clash-protection` is a probing
mitigation, not a bound. `-fstack-limit-register`/`-fstack-limit-symbol` *do* emit a runtime limit
check and raise a signal. Split the row into “per-function size metadata” / “probing” / “runtime
limit check,” and do not cite GCC as having “no runtime check.”
Evidence: https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html.

**C5. “AbsInt has no checked proof” needs a sharper formulation.** Kästner and Ferdinand say “it
can be formally proven that the maximal stack usage will never be underestimated.” That is a
soundness claim about the abstract interpretation, not a machine-checked development. Keep the
distinction explicit: qualified tool + soundness argument, no Coq/Isabelle proof object, no
certificate, no runtime check.
Evidence: https://link.springer.com/chapter/10.1007/978-3-319-10506-2_14.

**C6. Vacuity is no longer an empty 2023–2026 field.** Clouthier (2026 preprint) decides
postcondition vacuity, precondition satisfiability, and contract completeness for Rust/Kani,
machine-checked in Lean 4. It is *specification* vacuity, not abort-path vacuity, and it is not
peer reviewed. Cite it and state the distinction; do not claim “no one has looked at vacuity for
Rust contracts.”
Evidence: https://zenodo.org/records/21866834.

**C7. CakeML has a 2021 successor and a manual hand-off.** Add the flat reachability measure (IFL
2021) and keep the existing point that the bound is per program and copied into `CML_STACK_SIZE`
by hand. The new paper says the semantics is “designed to make proofs about space safety
significantly simpler,” not that it automates the copy or adds a runtime check.
Evidence: https://dl.acm.org/doi/10.1145/3544885.3544887; existing OOPSLA 2020 quotes stand.

**C8. seL4 Core Platform metadata should be pinned.** The existing note cites a PDF. The APSys
2023 paper is DOI 10.1145/3609510.3609821; its abstract covers functional correctness and CapDL
mapping, not stack bounds. Keep the “We do not yet verify the absence of stack overflows” quote
from the paper, but cite the DOI so the entry is auditable.
Evidence: https://dl.acm.org/doi/10.1145/3609510.3609821.

**C9. “Time credits” should be expanded to the later-credit/expected-cost line.** The existing
entry covers Charguéraud–Pottier and Mével–Jourdan–Pottier. Add later credits (ICFP 2022), Nola
(2025), ExpIris (2024), Tachis (2024), IrisFit (2025), Parcas (2026), Lawyer (2026). All are
step/heap/work credits; none is stack bytes. This both strengthens the “credits are not byte
accounts” argument and prevents a reviewer from thinking the credit line stopped in 2019.
Evidence: §c.4.

**C10. “Stack-Aware CompCert preserves a bound” needs the `MAX_STACK` qualifier.** The existing
entry says “finiteness / preservation via abstract stack history; no absolute source numeral,”
which is right, but the semantics is explicitly parameterized by `MAX_STACK` and an oracle
`stackspace`. Say that: the stack is finite *relative to a chosen parameter*, not because the
compiler derives a numeral. The nominal/multi-stack successor makes the same choice.
Evidence: https://dl.acm.org/doi/10.1145/3498686 (quote in §c.1).

**C11. The “stack clash / probing verification” negative should be stated, not left as `[check]`.**
I found no machine-checked proof of a stack-clash probe rule or of guard-page enforcement in the
2023–2026 literature. GCC and LLVM documents describe the mitigation; no paper proves it. State
“we found no verified probe-rule proof” and keep the search log as evidence, rather than implying
one exists.

**C12. “CerCo successors” negative.** I found no successor with an end-to-end stack theorem.
CerCo remains the 8051 cost-model work. Do not cite a successor.

---

## (e) Closest-prior-work comparison matrix for the three-piece conjunction

Legend: ● = present and central; ◐ = partial/relative/variant; ○ = absent.

| Work | (i) Resource judgment that forbids stack-abort outcomes in a total contract | (ii) Decidable certificate over final bytes binding a weight table | (iii) Checked runtime capacity handshake outside the contract | Where it lands |
|---|---|---|---|---|
| Quantitative CompCert (PLDI'14) | ◐ quantitative Hoare logic for stack weights; safety assumed separately, not integrated with abort outcomes | ◐ verified analyzer emits a derivation in the logic; no separate decidable checker over ELF | ○ `sz` is an external premise | Closest on (i)+(ii) at asm level; no ELF, no runtime |
| Stack-Aware CompCert (POPL'19) | ◐ finite-stack semantics with `MAX_STACK`; no contract logic | ○ | ○ | Closest on finite-stack machine model |
| CompCertELF (OOPSLA'20) | ○ | ○ (verified assembler, no resource certificate) | ○ | ELF reach only |
| APLAS 2023 verified assemblers | ○ | ○ (verified assembler, no resource certificate) | ○ | ELF reach only; nearest endpoint |
| CakeML space cost (OOPSLA'20) | ◐ per-program `stack_max`; top theorem still allows resource-limit exits | ○ (bound is a theorem, not a checkable artifact) | ○ (`CML_STACK_SIZE` manual) | Closest machine-code bound; no certificate/handshake |
| CerCo (FOPARA'13) | ◐ stack cost model with labels; prediction conditional on no exhaustion | ○ | ○ | 8051 object code; no contract logic |
| Regehr et al. (TECS'05) | ○ | ○ | ○ | Absolute object-code stack safety, trusted analysis |
| AbsInt StackAnalyzer (SAFECOMP'14) | ○ | ○ | ○ | Absolute binary stack bound, qualified tool |
| Atmosphere (KISV'23/SOSP'25) | ○ (Verus disclaims stack) | ○ | ○ (boot loader allocates stacks from a trusted analysis; no runtime handshake) | Closest “provisioning” work; trusted analysis+boot |
| CertiKOS (OSDI'16) | ○ | ○ | ○ (static QCC bound < 4 KB, no check) | Static sizing only |
| Crary–Weirich (POPL'00) | ○ | ◐ decidable type system certifies resource bounds; source-level derivation, not final bytes | ○ | Source-level, time, no stack/ELF |
| Loidl et al. (LADC'09) | ○ | ● certificate for heap bounds checked by consumer | ○ | JVM bytecode, heap |
| Hermenegildo et al. (PPDP'05) | ○ | ● abstract-interpretation cost certificate | ○ | Bytecode, cost |
| Haslbeck–Lammich (ESOP'21/TOPLAS'22) | ◐ resource currencies along refinement | ○ (machine-checked proof, not a checker over bytes) | ○ | LLVM IR, operation counts |
| Nola / RustHalt (2025) | ○ termination only, no resource/stack | ○ | ○ | Semantic totality; no resources/compiler |
| Time/later credits (JAR'19; ICFP'22) | ○ step credits, no stack | ○ | ○ | Program logic only |
| IrisFit (TOPLAS'25) | ○ heap space, no stack | ○ | ○ | Heap, concurrent, GC |
| Verus (OOPSLA'23/SOSP'24) | ○ (explicitly disclaims resource exhaustion/termination) | ○ | ○ | Functional correctness only |
| GCC `-fstack-limit-*` / Biswas / Go / stacker | ○ | ○ | ● runtime stack check (unverified, no static bound) | Runtime mechanisms |
| Rattle (proposed) | ● `⊢_res^w p : K@B` forbids `StackFault`/`aborted stack_overflow` | ● `V(φ,E,π,ρ)` over final ELF + `TableAgree` | ● effective-room check + `exit_group(H_fail)` before `main` | The conjunction |

### Where each piece is individually anticipated

**(i) Resource judgment + stack.** Quantitative CompCert’s quantitative Hoare logic is the
strongest antecedent: it proves stack-weight bounds at Clight, and its analyzer emits a derivation
in the logic. But the paper explicitly separates safety: “For clarity, we do not prove the safety of
programs and simply assume that this is done using a different tool such as Appel’s separation
logic for Clight.” It therefore does not treat stack exhaustion as an *outcome of the contract*;
it assumes the program is safe and then bounds its stack. Rattle’s `Keep^B_K` folds the no-fault
condition, the abort-outcome exclusion, and `ensures` into one judgment. That is the real (i)
delta, and it should be stated that way rather than as “first stack resource logic.”

**(ii) Certificate over bytes.** Crary–Weirich, PCC-for-resources, and ACC already do
“untrusted analysis + checkable resource certificate.” CompCertELF and the APLAS 2023 assemblers
already reach ELF. What is missing is the *combination*: a certificate whose subject is the final
linked image's stack accounting (per-PC `rsp` intervals, indirect-target closure, probe
obligations) and whose conclusion is the same weight table the source logic is symbolic in. The
paper should cite the certificate lineage and then say “none of these certificates is about stack
bytes in an ELF image.”

**(iii) Runtime handshake.** GCC’s `-fstack-limit-*`, Biswas et al., Go’s `morestack`, and
`stacker` all check *something* at runtime. Atmosphere and CertiKOS size stacks statically but do
not check the grant. What is missing is a check that (a) compares the *effective* room after
`claim_stack` against the *proved* budget plus runtime/signal reserves, (b) runs before verified
code, and (c) has a specified failure outcome that is outside every `main` contract. The paper
should say “runtime stack checks are old; a checked handshake against a proved budget is not.”

---

## (f) Threat assessment: which new work most weakens the novelty claim, and how to reframe

Ranked by how much of the current wording they threaten.

**T1. Nola / RustHalt (2025) — strongest threat to any “totality for Rust” framing.** The abstract
says “the first semantic and mechanized foundation for total correctness verification of Rust
programs.” If §1 or the abstract says “first total-correctness result for a Rust-like language,”
a reviewer will cite this. **Reframe:** never claim first totality; claim “the first
resource-extended totality that forbids stack-abort outcomes and is connected to machine-code
accounting and a runtime handshake.” Explicitly say Nola/RustHalt establishes termination, not
resource-bounded non-vacuity.

**T2. APLAS 2023 verified ELF assemblers — strongest threat to “final ELF bytes” as a delta.**
Verified assembly to ELF already exists, including full x86-64/RISC-V encodings. **Reframe:** the
delta is the *certificate and the bound*, not the endpoint. Replace “to our knowledge, first to
reach final ELF bytes” with “to our knowledge, first to bind a source-level stack-weight table to a
decidable certificate over the final linked image.” Acknowledge CompCertELF and APLAS 2023 in the
same sentence.

**T3. Crary–Weirich / PCC-for-resources / ACC — strongest threat to “certificate for a resource
bound.”** These already do decidable certification and consumer-side checking, for time/heap and
bytecode. **Reframe:** the novelty is not the certificate pattern; it is (a) stack bytes, (b) the
final ELF image, (c) the `TableAgree` link to a contract logic that quantifies over abort outcomes,
and (d) the runtime handshake. Say “we borrow the analyzer/checker pattern from translation
validation and PCC-for-resources” rather than presenting it as new.

**T4. Nominal/Multi-Stack CompCert and CompCertOC — threat to “verified stacks stop at single-stack
assembly.”** These give realistic multi-stack models, including shared stacks. **Reframe:** cite
them as evidence that verified stack *models* are mature, and locate the gap in *absolute budgets,
contracts, certificates, and runtime checks* — not in stack modeling.

**T5. GCC `-fstack-limit-*`, Biswas et al., Go, `stacker` — threat to “runtime stack check.”**
Compiler-inserted stack checks and manual segmented stacks are decades old. **Reframe:** “runtime
checks exist; what does not exist is a check whose threshold is a *proved* budget and whose failure
is a *specified pre-main outcome* rather than a signal or a library-level grow.” Emphasize the
`getrlimit` + `claim_stack` effective-room comparison, not the existence of a check.

**T6. Regehr et al. and StackAnalyzer — threat to “stack safety at machine code.”** Absolute
object-code stack safety is prior art. **Reframe:** already anticipated in the notes; keep the
“trusted analysis, no certificate, no contract, no handshake” wording, and add that Regehr’s
analysis is object-code-level (so even the “binary” novelty is gone).

**T7. Clouthier (2026) — threat to “first vacuity work for Rust contracts.”** It is a preprint and
about specification vacuity, but it is directly on Rust/Kani contracts. **Reframe:** cite it as
“specification-level vacuity,” then state the distinct notion: a *total contract discharged by an
abort outcome*, where the postcondition is satisfied because the run never returns. Do not claim to
be first to discuss vacuity for Rust contracts.

**T8. Verus’s explicit disclaimers — not a threat, an opportunity.** Verus is the natural
comparison target and explicitly disclaims resource exhaustion and executable termination. Quote
those disclaimers in §1 and §8; they make the gap concrete without requiring a strawman.

**Net assessment.** The conjunction survives, but the paper must move its novelty language from
*endpoints* (“ELF,” “runtime check,” “totality”) to *the binding*: the same weight table appears in
the source judgment, in the certificate checked against the image, and in the runtime threshold.
The sentence to defend is:

> To our knowledge, no prior verified-compilation framework makes a total-correctness contract
> non-vacuous against stack exhaustion by connecting a resource-extended judgment that forbids
> stack-abort outcomes to a decidable certificate over the final linked image and to a checked
> runtime capacity handshake whose refusal is outside every contract.

That sentence is narrower than “first to combine,” but every clause is now backed by a verified
primary source and a named non-claim.

---

## (g) BibTeX for new entries

Markers: `[verified]` = metadata and quoted claim checked against a publisher page, author PDF, or
official documentation on 2026-12-22; `[unverified]` = metadata only or non-peer-reviewed.

```bibtex
% [verified] POPL 2022; DOI + publisher abstract + paper text fetched
@article{wang2022nominal,
  author  = {Yuting Wang and Ling Zhang and Zhong Shao and J{\'e}r{\'e}mie Koenig},
  title   = {Verified compilation of C programs with a nominal memory model},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {6},
  number  = {POPL},
  pages   = {1--31},
  year    = {2022},
  doi     = {10.1145/3498686}
}

% [verified] PLDI 2025; DOI + publisher abstract
@article{zhang2025compcertoc,
  author  = {Ling Zhang and Yuting Wang and Yalun Liang and Zhong Shao},
  title   = {{CompCertOC}: Verified Compositional Compilation of Multi-threaded Programs with Shared Stacks},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {9},
  number  = {PLDI},
  year    = {2025},
  doi     = {10.1145/3729276}
}

% [verified] APLAS 2023; Springer page + full text fetched
@inproceedings{wu2023assemblers,
  author    = {Jinhua Wu and Yuting Wang and Meng Sun and Xiangzhe Xu and Yichen Song},
  title     = {Towards a Framework for Developing Verified Assemblers for the {ELF} Format},
  booktitle = {Programming Languages and Systems (APLAS 2023)},
  series    = {Lecture Notes in Computer Science},
  volume    = {14405},
  pages     = {205--224},
  year      = {2023},
  doi       = {10.1007/978-981-99-8311-7_10}
}

% [verified] OOPSLA 2025; DOI + publisher abstract
@article{kim2025archmage,
  author  = {Yonghyun Kim and Minki Cho and Jaehyung Lee and Jinwoo Kim and Taeyoung Yoon and Youngju Song and Chung-Kil Hur},
  title   = {Archmage and {CompCertCast}: End-to-End Verification Supporting Integer-Pointer Casting},
  journal = {Proceedings of the ACM on Programming Languages},
  year    = {2025},
  doi     = {10.1145/3704881}
}

% [verified] TECS 2005; DOI + publisher abstract
@article{regehr2005stack,
  author  = {John David Regehr and Alastair Reid and Kirk Webb},
  title   = {Eliminating stack overflow by abstract interpretation},
  journal = {ACM Transactions on Embedded Computing Systems},
  volume  = {4},
  number  = {4},
  pages   = {751--778},
  year    = {2005},
  doi     = {10.1145/1113830.1113833}
}

% [verified] SAFECOMP 2014; Springer page + abstract fetched
@inproceedings{kastner2014stack,
  author    = {Daniel K{\"a}stner and Christian Ferdinand},
  title     = {Proving the Absence of Stack Overflows},
  booktitle = {Computer Safety, Reliability, and Security (SAFECOMP 2014)},
  series    = {Lecture Notes in Computer Science},
  volume    = {8666},
  pages     = {202--213},
  year      = {2014},
  doi       = {10.1007/978-3-319-10506-2_14}
}

% [verified] official GCC documentation, fetched 2026-12-22
@misc{gcc_instrumentation,
  author       = {{GCC Team}},
  title        = {Program Instrumentation Options},
  howpublished = {\url{https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html}},
  note         = {GCC documentation, accessed 2026-12-22}
}

% [verified] CASES 2004; DOI + publisher abstract
@inproceedings{biswas2004memory,
  author    = {Surupa Biswas and Matthew S. Simpson and Rajeev K. Barua},
  title     = {Memory overflow protection for embedded systems using run-time checks, reuse and compression},
  booktitle = {Proceedings of the 2004 International Conference on Compilers, Architecture, and Synthesis for Embedded Systems (CASES)},
  pages     = {280--291},
  year      = {2004},
  doi       = {10.1145/1023833.1023872}
}

% [verified] official Go release notes, fetched 2026-12-22
@misc{go13,
  author       = {{The Go Project}},
  title        = {Go 1.3 Release Notes},
  howpublished = {\url{https://go.dev/doc/go1.3}},
  note         = {Accessed 2026-12-22}
}

% [verified] official Go design document, fetched 2026-12-22
@misc{gocontigstacks,
  author       = {{The Go Project}},
  title        = {Contiguous stacks},
  howpublished = {\url{https://go.dev/s/contigstacks}},
  note         = {Design document, accessed 2026-12-22}
}

% [verified] crate documentation, fetched 2026-12-22
@misc{stacker,
  author       = {{stacker contributors}},
  title        = {stacker: a stack growth library},
  howpublished = {\url{https://docs.rs/stacker/latest/stacker/}},
  note         = {Version 0.1.25 documentation, accessed 2026-12-22}
}

% [verified] HotMobile 2023; DOI resolver returned full citation
@inproceedings{ma2023segmented,
  author    = {Zhiyao Ma and Lin Zhong},
  title     = {Bringing Segmented Stacks to Embedded Systems},
  booktitle = {Proceedings of the 24th International Workshop on Mobile Computing Systems and Applications (HotMobile)},
  pages     = {117--123},
  year      = {2023},
  doi       = {10.1145/3572864.3580344}
}

% [verified] POPL 2000; DOI + publisher abstract
@inproceedings{crary2000resource,
  author    = {Karl Crary and Stephanie Weirich},
  title     = {Resource bound certification},
  booktitle = {Proceedings of the 27th ACM SIGPLAN-SIGACT Symposium on Principles of Programming Languages (POPL)},
  year      = {2000},
  doi       = {10.1145/325694.325716}
}

% [verified] LADC 2009; DOI + publisher abstract
@inproceedings{loidl2009pcc,
  author    = {Hans-Wolfgang Loidl and Kenneth MacKenzie and Steffen Jost and Lennart Beringer},
  title     = {A Proof-Carrying-Code Infrastructure for Resources},
  booktitle = {2009 Latin-American Symposium on Dependable Computing (LADC)},
  year      = {2009},
  doi       = {10.1109/LADC.2009.13}
}

% [verified] PPDP 2005; DOI + publisher abstract
@inproceedings{hermenegildo2005acc,
  author    = {Manuel V. Hermenegildo and Elvira Albert and Pedro L{\'o}pez-Garc{\'i}a and Germ{\'a}n Puebla},
  title     = {Abstraction carrying code and resource-awareness},
  booktitle = {Proceedings of the 7th ACM SIGPLAN International Conference on Principles and Practice of Declarative Programming (PPDP)},
  year      = {2005},
  doi       = {10.1145/1069774.1069775}
}

% [verified] VMCAI 2021; Springer page + abstract fetched
@inproceedings{namjoshi2021self,
  author    = {Kedar S. Namjoshi and Anton Xue},
  title     = {A Self-certifying Compilation Framework for {WebAssembly}},
  booktitle = {Verification, Model Checking, and Abstract Interpretation (VMCAI 2021)},
  series    = {Lecture Notes in Computer Science},
  volume    = {12597},
  pages     = {127--148},
  year      = {2021},
  doi       = {10.1007/978-3-030-67067-2_7}
}

% [verified] TOPLAS 2022; DOI + publisher abstract
@article{haslbeck2022dollars,
  author  = {Maximilian P. L. Haslbeck and Peter Lammich},
  title   = {For a Few Dollars More: Verified Fine-Grained Algorithm Analysis Down to {LLVM}},
  journal = {ACM Transactions on Programming Languages and Systems},
  volume  = {44},
  number  = {1},
  year    = {2022},
  doi     = {10.1145/3486169}
}

% [verified] ICFP 2022; DOI + publisher abstract
@article{spies2022later,
  author  = {Simon Spies and Lennard G{\"a}her and Joseph Tassarotti and Ralf Jung and Robbert Krebbers and Lars Birkedal and Derek Dreyer},
  title   = {Later credits: resourceful reasoning for the later modality},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {6},
  number  = {ICFP},
  pages   = {283--311},
  year    = {2022},
  doi     = {10.1145/3547631}
}

% [verified] PACMPL 2025; DOI + publisher abstract
@article{matsushita2025nola,
  author  = {Yusuke Matsushita and Takeshi Tsukada},
  title   = {Nola: Later-Free Ghost State for Verifying Termination in Iris},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {9},
  number  = {PLDI},
  pages   = {98--124},
  year    = {2025},
  doi     = {10.1145/3729250}
}

% [verified] arXiv 2024; abstract page fetched
@article{lohse2024expiris,
  author  = {Janine Lohse and Deepak Garg},
  title   = {An Iris for Expected Cost Analysis},
  journal = {arXiv preprint arXiv:2406.00884},
  year    = {2024},
  doi     = {10.48550/arXiv.2406.00884}
}

% [verified] PACMPL 2024; DOI + publisher abstract
@article{haselwarter2024tachis,
  author  = {Philipp G. Haselwarter and Kwing Hei Li and Markus de Medeiros and Simon Oddershede Gregersen and Alejandro Aguirre and Joseph Tassarotti and Lars Birkedal},
  title   = {Tachis: Higher-Order Separation Logic with Credits for Expected Costs},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {8},
  number  = {OOPSLA2},
  pages   = {1189--1218},
  year    = {2024},
  doi     = {10.1145/3689753}
}

% [verified] TOPLAS 2025; DOI + publisher abstract
@article{moine2025irisfit,
  author  = {Alexandre Moine and Arthur Chargu{\'e}raud and Fran{\c{c}}ois Pottier},
  title   = {Will It Fit? Verifying Heap Space Bounds of Concurrent Programs under Garbage Collection},
  journal = {ACM Transactions on Programming Languages and Systems},
  year    = {2025},
  doi     = {10.1145/3716312}
}

% [verified] PACMPL 2026; DOI + publisher abstract
@article{moine2026parcas,
  author  = {Alexandre Moine and Sam Westrick and Joseph Tassarotti},
  title   = {A Separation Logic for Parallel Time Complexity with Work and Span Credits},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {10},
  number  = {ICFP},
  pages   = {174--203},
  year    = {2026},
  doi     = {10.1145/3828679}
}

% [verified] PACMPL 2026; DOI + publisher abstract
@article{namakonov2026lawyer,
  author  = {Egor Namakonov and Justus Fasse and Bart Jacobs and Lars Birkedal and Amin Timany},
  title   = {Lawyer: Modular Obligations-Based Liveness Reasoning in Higher-Order Impredicative Concurrent Separation Logic},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {10},
  number  = {OOPSLA1},
  pages   = {1099--1125},
  year    = {2026},
  doi     = {10.1145/3798240}
}

% [verified] MSCS 2022; DOI + publisher abstract
@article{hoffmann2022two,
  author  = {Jan Hoffmann and Steffen Jost},
  title   = {Two decades of automatic amortized resource analysis},
  journal = {Mathematical Structures in Computer Science},
  year    = {2022},
  doi     = {10.1017/S0960129521000487}
}

% [verified] PACMPL 2026; DOI + publisher abstract
@article{chu2026exceptions,
  author  = {Ethan D. Chu and Yiyang Guo and Jan Hoffmann},
  title   = {Handling Exceptions and Effects with Automatic Resource Analysis},
  journal = {Proceedings of the ACM on Programming Languages},
  year    = {2026},
  doi     = {10.1145/3798207}
}

% [verified] SOSP 2024; DOI + publisher abstract
@inproceedings{lattuada2024verus,
  author    = {Andrea Lattuada and Travis Hance and Jay Bosamiya and Matthias Brun and Chanhee Cho and Hayley LeBlanc and Pranav Srinivasan and Reto Achermann and Tej Chajed and Chris Hawblitzel and Jon Howell and Jacob R. Lorch and Oded Padon and Bryan Parno},
  title     = {Verus: A Practical Foundation for Systems Verification},
  booktitle = {Proceedings of the ACM SIGOPS 30th Symposium on Operating Systems Principles (SOSP)},
  year      = {2024},
  doi       = {10.1145/3694715.3695952}
}

% [verified] ASE 2026; DOI + publisher abstract
@inproceedings{delmas2026kani,
  author    = {R{\'e}mi Delmas and Zyad Hassan and Qinheping Hu and Rahul Kumar and Felipe R. Monteiro and Thanh Nguyen and Adri{\'a}n Palacios and Celina Val and Michael Tautschnig and Justus Adam and Daniel Schwartz-Narbonne and Carolyn Zech},
  title     = {Kani: A Model Checker for Rust},
  booktitle = {Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE)},
  year      = {2026},
  doi       = {10.1145/3832783.3834499}
}

% [verified] VSTTE 2022; DOI + publisher abstract
@inproceedings{denis2022creusot,
  author    = {Xavier Denis and Jacques-Henri Jourdan and Claude March{\'e}},
  title     = {Creusot: A Foundry for the Deductive Verification of Rust Programs},
  booktitle = {Verified Software. Theories, Tools and Experiments (VSTTE 2022)},
  series    = {Lecture Notes in Computer Science},
  year      = {2022},
  doi       = {10.1007/978-3-031-17244-1_6}
}

% [verified] official changelog and project page, fetched 2026-12-22
@misc{creusot_changelog,
  author       = {{Creusot contributors}},
  title        = {Creusot 0.6.0 changelog},
  howpublished = {\url{https://github.com/creusot-rs/creusot/blob/master/CHANGELOG.md}},
  note         = {Accessed 2026-12-22}
}

% [verified] OOPSLA 2022; DOI + publisher abstract
@article{ho2022aeneas,
  author  = {Son Ho and Jonathan Protzenko},
  title   = {Aeneas: Rust verification by functional translation},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {6},
  number  = {OOPSLA2},
  year    = {2022},
  doi     = {10.1145/3547647}
}

% [verified] OOPSLA 2019; DOI + publisher abstract
@article{hamza2019systemfr,
  author  = {Jad Hamza and Nicolas Voirol and Viktor Kun{\v{c}}ak},
  title   = {System {FR}: formalized foundations for the Stainless verifier},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {3},
  number  = {OOPSLA},
  year    = {2019},
  doi     = {10.1145/3360592}
}

% [verified] PLDI 2021; DOI + publisher abstract
@inproceedings{sammler2021refinedc,
  author    = {Michael Sammler and Rodolphe Lepigre and Robbert Krebbers and Kayvan Memarian and Derek Dreyer and Deepak Garg},
  title     = {{RefinedC}: automating the foundational verification of C code with refined ownership types},
  booktitle = {Proceedings of the 42nd ACM SIGPLAN International Conference on Programming Language Design and Implementation (PLDI)},
  year      = {2021},
  doi       = {10.1145/3453483.3454036}
}

% [verified] OOPSLA 2023; DOI + publisher abstract
@article{pulte2023cn,
  author  = {Christopher Pulte and Dhruv C. Makwana and Thomas Sewell and Kayvan Memarian and Peter Sewell and Neelakantan R. Krishnaswami},
  title   = {{CN}: Verifying Systems C Code with Separation-Logic Refinement Types},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {7},
  number  = {POPL},
  pages   = {1--32},
  year    = {2023},
  doi     = {10.1145/3571194}
}

% [verified] PACMPL 2026; DOI + publisher abstract
@article{gaher2026realworld,
  author  = {Lennard G{\"a}her and Vincent Lafeychine and Sascha Kehrli and Avraham Shinnar and Wojciech Ozga and Guerney D. H. Hunt and Derek Dreyer},
  title   = {Bringing Foundational Verification to Real-World Rust Code},
  journal = {Proceedings of the ACM on Programming Languages},
  year    = {2026},
  doi     = {10.1145/3839484}
}

% [verified] official Dafny manual, fetched 2026-12-22 (no DOI)
@misc{dafnyref,
  author       = {{Dafny Project}},
  title        = {Dafny Reference Manual},
  howpublished = {\url{https://dafny.org/latest/DafnyRef/DafnyRef}},
  note         = {Accessed 2026-12-22}
}

% [verified: record + PDF abstract; not peer reviewed]
@misc{clouthier2026vacuity,
  author       = {Kyle Clouthier},
  title        = {Passing Proofs That Prove Nothing: Deciding Postcondition Vacuity, Precondition Satisfiability, and Contract Completeness for Rust and Kani, Machine-Checked in Lean 4},
  year         = {2026},
  howpublished = {Zenodo preprint},
  doi          = {10.5281/zenodo.21866834},
  note         = {Preprint, not peer reviewed; accessed 2026-12-22}
}

% [verified] IFL 2021; DOI + publisher abstract
@inproceedings{gomez2021flat,
  author    = {Alejandro G{\'o}mez-Londo{\~n}o and Magnus O. Myreen},
  title     = {A flat reachability-based measure for {CakeML}'s cost semantics},
  booktitle = {Proceedings of the 33rd Symposium on Implementation and Application of Functional Languages (IFL)},
  year      = {2021},
  doi       = {10.1145/3544885.3544887}
}

% [verified] Linux man-pages 6.20, fetched 2026-12-22
@misc{man7getrlimit,
  author       = {Michael Kerrisk},
  title        = {getrlimit(2) --- Linux manual page},
  howpublished = {\url{https://man7.org/linux/man-pages/man2/getrlimit.2.html}},
  note         = {Linux man-pages 6.20, accessed 2026-12-22}
}

% [verified] official F* tutorial, fetched 2026-12-22
@misc{fstar_termination,
  author       = {{F* Team}},
  title        = {Proofs of termination},
  howpublished = {\url{https://fstar-lang.org/tutorial/book/part1/part1_termination.html}},
  note         = {Proof-Oriented Programming in F* tutorial, accessed 2026-12-22}
}

% [verified] PLDI 2022; DOI + publisher abstract
@inproceedings{verbeek2022lifting,
  author    = {Freek Verbeek and Joshua A. Bockenek and Zhoulai Fu and Binoy Ravindran},
  title     = {Formally verified lifting of C-compiled x86-64 binaries},
  booktitle = {Proceedings of the 43rd ACM SIGPLAN International Conference on Programming Language Design and Implementation (PLDI)},
  year      = {2022},
  doi       = {10.1145/3519939.3523702}
}

% [verified] ICSE-Companion 2025; DOI + publisher abstract
@inproceedings{verbeek2025binptr,
  author    = {Freek Verbeek and Ali Shokri and D. W. Engel and Binoy Ravindran},
  title     = {Formally Verified Binary-Level Pointer Analysis},
  booktitle = {Proceedings of the 47th International Conference on Software Engineering: Companion Proceedings (ICSE-Companion)},
  year      = {2025},
  doi       = {10.1109/ICSE55347.2025.00231}
}

% [verified] PACMPL 2023; DOI + publisher abstract
@article{batz2023aert,
  author  = {Kevin Batz and Benjamin Lucien Kaminski and Joost-Pieter Katoen and Christoph Matheja and Lena Verscht},
  title   = {A Calculus for Amortized Expected Runtimes},
  journal = {Proceedings of the ACM on Programming Languages},
  volume  = {7},
  number  = {POPL},
  pages   = {1957--1986},
  year    = {2023},
  doi     = {10.1145/3571260}
}

% [unverified: metadata only; abstract not retrieved, no quote used]
@inproceedings{chatterjee2003stack,
  author    = {Krishnendu Chatterjee and Di Ma and Rupak Majumdar and Zhao Tian and Thomas A. Henzinger and Jens Palsberg},
  title     = {Stack Size Analysis for Interrupt-Driven Programs},
  booktitle = {Static Analysis (SAS 2003)},
  series    = {Lecture Notes in Computer Science},
  volume    = {2694},
  year      = {2003},
  doi       = {10.1007/3-540-44898-5_7}
}
```

---

## (h) Search log

All searches 2026-12-22. “OA” = OpenAlex works API (`api.openalex.org/works?search=…`), which was
used for metadata and publisher abstracts because dblp and Semantic Scholar were rate-limited or
blocked. “Fetch” = direct page/PDF retrieval. No claim in this file rests on a search snippet alone
unless marked `[unverified]`.

| # | Query / target | Tool | Result |
|---|---|---|---|
| 1 | `Stack-Aware CompCert follow-up verified stack bound compiler 2024 2025` | websearch | Found SAC paper and CompCertELF; no newer SAC follow-up in results |
| 2 | `"Quantitative CompCert" stack-space bounds follow-up verified stack analysis` | websearch | QCC + Carbonneaux dissertation; confirmed “recursion is not allowed” in analyzer |
| 3 | `CompCertELF successor verified ELF linking 2024 2025 verified assembler` | websearch | **APLAS 2023 verified assemblers**; CompCertM; nominal memory model |
| 4 | `Iris separation logic "later credits" time receipts amortized resource analysis 2024` | websearch | Later credits (2022), ExpIris (2024), heap-space IrisFit (2025) |
| 5 | `Verus termination checking exec functions totality "decreases" 2024 2025` | websearch | Noise; recovered via direct Verus guide fetch |
| 6 | `automatic amortized resource analysis 2024 2025 RaML OCaml resource bounds paper` | websearch | Noise; recovered via OpenAlex |
| 7 | `Rust stack overflow formal verification stack bounds segmented stacks stacker psm` | websearch | Noise; recovered via crate docs and OpenAlex |
| 8 | `verified worst-case execution time analysis WCET formally verified abstract interpretation 2023 2024` | websearch | aiT/AbsInt, WCET workshop; **no machine-checked WCET analyzer found** |
| 9 | `nominal memory model CompCert` | OA | Wang et al. POPL 2022; CompCertOC 2025 |
| 10 | `later credits resourceful reasoning later modality` | OA | Spies et al. ICFP 2022; Nola 2025; Error Credits 2024 |
| 11 | `An Iris for Expected Cost Analysis` | OA | Lohse–Garg arXiv 2406.00884; Tachis 2024 |
| 12 | `Will it Fit Verifying Heap Space Bounds of Concurrent Programs under Garbage Collection` | OA | Moine et al. TOPLAS 2025 |
| 13 | `verified compilation multi-threaded shared stacks` | OA | CompCertOC 2025; nominal CompCert 2022 |
| 14 | `Nola later-free ghost state termination Iris` | OA | Matsushita–Tsukada 2025; Lawyer 2026 |
| 15 | `CakeML cost semantics time` | OA | OOPSLA 2020; **flat reachability measure IFL 2021** |
| 16 | `seL4 stack overflow verification` | OA | Paturel et al. APSys 2023; no stack theorem |
| 17 | `total correctness vacuity verification` | OA | Classical vacuity; “Vacuity in synthesis” 2021; no abort-path vacuity |
| 18 | `Rust stack overflow safety analysis` | OA | Ren–Xu fuzzing 2023; no formal stack bound |
| 19 | `vacuity program verification contracts` | OA | **Clouthier 2026 preprint**; “Contract Smells” 2026 |
| 20 | `certified stack usage analysis` | OA | Aubert et al. “Certifying Complexity Analysis” 2023 (imperative, ICC, not stack) |
| 21 | `worst-case stack usage analysis` | OA | Hausladen 2017; Yu–Cohen 2015; **Kästner–Ferdinand 2014** |
| 22 | `stack overflow formal verification` | OA | Kästner–Ferdinand; otherwise Stack Overflow (the website) noise |
| 23 | `stack bound assembly program verification` | OA | QCC; Stack-based TAL (2002); no new stack-bound verification |
| 24 | `RefinedC foundational verification C code refined ownership` | OA | RefinedC 2021; CN 2023; RefinedRust 2024; RefinedRust extension 2026 |
| 25 | `stack growth Go runtime` | OA | Noise; direct fetch of Go 1.3 notes + `go.dev/s/contigstacks` succeeded |
| 26 | `stack probing` | OA | Antenna/GeneChip noise; **no formal stack-probe verification found** |
| 27 | `binary level stack bound certificate` | OA | Stack Bound Inference for Java Bytecode (2010, operand stack); no native/ELF certificate |
| 28 | `proof carrying code resource bound` | OA | **Crary–Weirich POPL 2000**; **Loidl et al. LADC 2009**; ACC 2005 |
| 29 | `self-certifying compilation proof carrying binary` | OA + Springer | Namjoshi–Xue VMCAI 2021 |
| 30 | `non-vacuity refinement types` | OA | Timed vacuity, GR(1) vacuity; no refinement-type non-vacuity work |
| 31 | `resource analysis exceptions effects` | OA | Chu–Guo–Hoffmann PACMPL 2026 |
| 32 | `stack consumption verified compiler` | OA | No new verified stack-cost compiler after CakeML/CompCert line |
| 33 | `stack safety static analysis embedded` | OA | **Ma–Zhong HotMobile 2023**; CHERIoT; no new verified stack analysis |
| 34 | `call stack bound analysis` | OA | Stack-Aware Hyperproperties (different); PP-CSA (privacy); no new bound work |
| 35 | `stack usage Rust LLVM` | OA | Fuzzing and LLVM general; **no formal Rust stack bound** |
| 36 | `resource bound certification binary` | OA | Preprint noise; no native binary certificate |
| 37 | `worst-case stack analysis abstract interpretation` | OA | Platin WCET 2024; no verified stack analyzer |
| 38 | Citing works of Stack-Aware CompCert (OpenAlex `cites:W2900135310`, 2020+) | OA | CompCertOC 2025; APLAS 2023; CompCertCast 2025; nominal CompCert 2022; **no new absolute-bound work** |
| 39 | Citing works of Quantitative CompCert (OpenAlex `cites:W1963833875`, 2020+) | OA | **Haslbeck–Lammich “For a Few Dollars More”**; aert calculus 2023; under-approximating WCU 2026; no new stack-bound successor |
| 40 | Direct fetch: `dl.acm.org/doi/10.1145/3498686`, `10.1145/3729276`, `10.1145/3547631`, `10.1145/3729250`, `10.1145/3689753`, `10.1145/3716312` | OA DOI endpoint | Abstracts reconstructed from publisher metadata; quotes used in §c |
| 41 | Direct fetch: `link.springer.com/chapter/10.1007/978-981-99-8311-7_10` | Fetch | Full APLAS text; limitations and CompCertELF comparison quoted |
| 42 | Direct fetch: `verus-lang.github.io/verus/guide/verus-guarantees.html` | Fetch | Current guarantee wording quoted in §c.5 and C1 |
| 43 | Direct fetch: `gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html` | Fetch | Exact wording for `-fstack-check`, `-fstack-clash-protection`, `-fstack-limit-*`, `-fsplit-stack` |
| 44 | Direct fetch: `man7.org/linux/man-pages/man2/getrlimit.2.html` | Fetch | `RLIMIT_STACK` + `sigaltstack` quote |
| 45 | Direct fetch: `go.dev/doc/go1.3`, `go.dev/s/contigstacks` | Fetch | Contiguous-stack switch and overflow-check design |
| 46 | Direct fetch: `docs.rs/stacker/latest/stacker/` | Fetch | Segmented-stack library quotes; `remaining_stack` |
| 47 | Direct fetch: `doc.rust-lang.org/std/thread/index.html` | Fetch | 2 MiB default; “main thread … not determined by Rust” |
| 48 | Direct fetch: `zenodo.org/records/21866834` | Fetch | Vacuity preprint metadata + abstract; confirmed preprint status |
| 49 | Direct fetch: `doi.org/10.1145/3572864.3580344` | Fetch | HotMobile 2023 citation, pp. 117–123 |
| 50 | Direct fetch: `dafny.org/latest/DafnyRef/DafnyRef` | Fetch | Termination metrics; ghost erasure |
| 51 | `F* language decreases clause termination tutorial` | websearch + Fetch | F\* tutorial “Proofs of termination”; semantic measure check |
| 52 | OA DOI lookups for `10.1145/3519939.3523702`, `10.1109/ICSE55347.2025.00231`, `10.1145/3571260` | OA | Verified binary lifting, verified binary pointer analysis, aert calculus; abstracts used |
| 53 | OA `select=biblio` for `10.1145/3571260` | OA | Confirmed PACMPL 7(POPL), pp. 1957–1986 |

Negative results worth recording in the paper’s artifact:

- No machine-checked stack-clash/probe-rule proof found (searches 26, 33, 37).
- No verified WCET analyzer found (search 8; aiT is qualified, not proof-assistant verified).
- No verified ELF-level resource checker found (searches 27, 36; APLAS/CompCertELF verify
  translation, not a bound).
- No formal Rust stack-bound analysis found (searches 7, 18, 35; `stacker`/`psm` are libraries,
  Nola is termination only).
- No CerCo successor with an end-to-end stack theorem found (search 32 and citing-work scan).
- No verified semantics for `RLIMIT_STACK` growth or guard-page enforcement found (searches 26,
  37; the man page and GCC docs are the primary sources, not verification papers).

---

### Bottom line for §8

Keep the conjunction claim and the “to our knowledge” hedge, but rewrite the three clauses so each
names its nearest neighbor and its residual delta:

1. **(i)** Cite Quantitative CompCert’s quantitative logic and Stack-Aware CompCert’s finite-stack
   semantics as the nearest resource judgments; state that both separate safety from the bound and
   neither treats stack exhaustion as a forbidden *contract outcome*. Cite Nola/RustHalt as the
   nearest totality result and say it has no resource bound.
2. **(ii)** Cite Crary–Weirich, PCC-for-resources, ACC, CompCertELF, and the APLAS 2023 verified
   assemblers. State that certificates for resource bounds and verified ELF assembly both exist,
   but no certificate binds a *stack-weight table* to the final linked image.
3. **(iii)** Cite GCC `-fstack-limit-*`, Biswas et al., Go’s `morestack`, `stacker`, Atmosphere,
   and CertiKOS. State that runtime stack checks and static stack sizing both exist, but no checked
   handshake compares the OS-granted effective room against a *proved* budget before verified code
   runs, with refusal outside every contract.

That is narrower than “first to combine,” and every clause now has a primary source behind it.
