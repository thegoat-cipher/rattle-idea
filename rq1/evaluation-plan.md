# RQ1 evaluation plan (E1–E10) and the `STACK-BOUNDED` manifest

Status: draft for the paper's §7 and the P3.5 artifact. Paths refer to `anthropics/rattle` @
`3237c14` unless marked proposed. **[proposed]** = harness design; **[check]** = depends on
how the prototype/M1 lands.

## 0. Common harness

Corpus grades:

- `C-tests`: everything under `rattle/tests/programs`, plus `rattle/examples` (zlib, ray
  tracer, recursive crates) as named in the brief.
- `C-vacuous`: the witnesses from E2 (old-verdict programs that only made progress if the
  walk did not overflow).
- `C-synthetic`: small generated programs against the analyzer/checker (E3, E7, E8).

For every corpus program record a row:

| field | meaning |
|---|---|
| `source_id`, `source_hash` | path + SHA-256 of source and build recipe |
| `rattle_commit`, `antt_commit`, `config` | the exact toolchain/build inputs (opt level, feature flags, `RuntimeConfig`) |
| `claim` | canonical claim (`total`, `ensures`, `always`, `detaches`, `limit`) |
| `B_root`, `E_rt`, `E_sig` | declared budgets and envelopes |
| `phi_hash` | SHA-256 of the canonical `FunctionId → ℕ` table from the certificate |
| `cert_verdict`, `checker_verdict` | analyzer output and small-checker output (must be `valid`) |
| `proof_verdict_before`, `proof_verdict_after` | verdict under the baseline (pre-`⊢_res`, same commit) and under `⊢_res` |
| `budget_auto` | yes = inferred/discharged automatically; no = hand-annotated or hand-proved |
| `stack_observed_max` | from E8 (when available) |

All tables are produced from a single command and checked for reproducibility: two clean
runs with the same seeds and inputs must produce identical rows (excluding timing fields).
No evaluation result is read into the proof; the report is checked output, not a proof
(P3.5).

## 1. E1 — Coverage

**Question:** do real total functions get explicit budgets, and how much is automatic?

**Procedure.**
1. Select all `total`/`never_panics` functions in `C-tests` and `C-apps` (public entry points
   plus functions their proofs rely on). Initial pass: only functions reached from a `main`
   claim.
2. For each, run `rattle verify` with a fixed `B_root` (report both a default such as 8 MiB
   and the maximum the environment permits) and collect: had an explicit budget already;
   budget inferred automatically; proof discharged automatically; hand proof required;
   rejected.
3. For rejections, classify the reason: (a) stack-recursion cycle (call cycle whose summed
   `φ` cannot be bounded by a closed budget), (b) budget too small, (c) unsupported
   construct (indirect dispatch, dynamic stack, TLS, tables, unhandled abort), (d) missing
   proof/annotation, (e) frontend/P0 syntax not canonical.
4. Publish a rejected-with-cycle report: for (a), list the cycle `f₀ → … → f_k → f₀`, each
   `φ(f_i)`, and the smallest budget under which the cycle would be admissible if the
   recursion were depth-bounded.

**Metrics.** # total functions; % with explicit budgets; auto vs hand split
(inferred/discharged/annotated); rejection counts by class; per-crate runtime; sources with
zero hand annotations.

**Pass condition.** Every function that previously carried a verdict gets either a budget
or a reported cycle/reason; no silent drops. The auto/hand split is reported honestly — no
minimum % is required.

## 2. E2 — Teeth

**Question:** do formerly-accepted vacuous programs lose the verdict, and do legitimate
ones keep it?

**Vacuous corpus (built at the baseline commit, before `⊢_res`).**
No existing `tests/programs` test deliberately overflows the stack (largest local is 8 KiB;
`witness-notes.md` §3), so this corpus is new. Use the baseline where `#[total]` may be
satisfied by a stack abort (syntax anchors and ``[check]`` status in `witness-notes.md`):
- `W-frame`: large local arrays (16 MiB for default RLIMIT; the 5 MB case from
  `THREAT_MODEL_DETAILS.md:23`, plus `1<<30` and several sizes at O0–O3 so the frame-size
  growth with `O0` is exercised; keep the local live so it survives DCE);
- `W-rec`: "immediate recursion" — mutually recursive functions whose frames drive the
  stack over the limit before any progress; include the accepted `tests/programs` variants
  that prove a contract via an aborting body (see `variants.sh`), plus
  `std::alloc::out_of_memory` calls (`THREAT_MODEL_DETAILS.md:27`);
- `W-heap`: `from_elem(0u8, !0)` and huge `from_elem` (heap/type overflow, should be
  classified residual, not counted as stack success);
- `W-drop`: stack-heavy `drop` nests, stack-pinned futures, deeply nested `impl Trait`/
  iterator types, recursive layout types (record which abort kind actually fires).

**Procedure.**
1. For each `W-*`, establish the baseline verdict with the exact source + build flags: it
   must have a `total` (or non-panic) verdict at baseline and its executable's first
   progress step must be the overflow (or an abort before any user-visible return). Store
   the baseline executable hash and the run trace showing the abort.
2. Re-check under `⊢_res`: record whether the old proof is rejected, whether *any* valid
   budget exists for the claimed `B_root`, and which failure message it gets (links E5).
3. Separately mark `R-table` / `R-type` residuals: programs whose old proof only depends on
   `table_overflow`/`type_overflow`. They are **expected to keep a vacuous verdict** unless
   RQ1 also budgets tables. Do not count them as E2 failures; report them in the residual
   ledger so the scope of Corollary 1 is clear.
4. Legitimate corpus: run `C-tests` + `C-apps` under both baseline and `⊢_res` at the same
   budget. Count every previously-passing program that now fails (false rejections), grouped
   by cause. A false rejection is any program that actually runs within `B` on the harness
   but has no `⊢_res` derivation for that `B`.

**Metrics.** per-class: # at baseline, # lost verdict, # retained with valid budget, # still
accepted via residual channel; legitimate: # preserved / # false rejections, and the
envelope sizes needed. Report exact reproduction commands.

**Pass condition.** `W-frame` and `W-rec` lose the verdict for budgets below their need and
are rejected or forced to a larger handshake budget; no `W-*` program is counted as
"correct total" without a completed run; false rejections are enumerated and explained.

## 3. E3 — Certificate soundness

**Question:** is the machine-side bound real, and does the checker reject bad inputs?

**Procedure.**
1. Differential fuzzing: generate small MIR programs covering call/return, recursion,
   indirect call, dynamic stack adjustments, large frames, TLS access, `for_scope`; compile
   at O0–O3. On the instrumented MIR interpreter, record the actual call-chain stack use
   (and the MIR-level sum of `φ`); compare with the certificate's bound for every function
   and every observed call chain: assert `observed ≤ φ(f)` and `sum ≤ B`. Use random inputs
   and seeds; run a sanitizer build of the interpreter.
2. Mutation testing of certificates: flip one field at a time — a PC offset, a range
   endpoint, a target-set entry (remove a reachable target), a probe flag, `φ(f)` relative
   to the table, frame-boundary offset, missing function. The checker must reject 100% of
   mutants. Also feed truncated/malformed binaries and certificates; the checker must
   terminate and reject without relying on analyzer output.
3. Checker isolation: the checker receives only (binary bytes, certificate, `φ` table) —
   never analyzer logs or source. Re-run with the analyzer's output renamed/corrupted to
   prove independence.

**Metrics.** # programs × configs × seeds; max `observed / φ`; # mutations and kill rate;
# false accepts (target 0); checker time distribution.

**Pass condition.** No acceptance of an unsound certificate or missing-target certificate;
all in-bounds cases verified; the soundness theorem's hypotheses match the checker's actual
input format.

## 4. E4 — Cost

**Question:** what does the new proof/annotation layer cost?

**Procedure.** Measure per program, paired against baseline:
- annotations: added lines and tokens per function for budget/allowance clauses, split
  auto-inserted vs hand-written;
- proof checking overhead: wall-clock for `rattle verify` (median and p95 over 5 runs), and
  the size of new printed obligations;
- analyzer: time and peak memory on the final image, by program size and optimization
  level;
- runtime: wall-clock of a fixed workload with and without the preamble handshake, plus
  a check that no per-call runtime instrumentation exists (expected ~0; report noise and
  measurement method).

Use warm/cold caches separately; state CPU, OS, and Rattle version. Timing is not part of
`STACK-BOUNDED`; package numbers with the harness.

**Metrics.** per-function annotation delta; verify-time ratio p50/p95; analyzer seconds per
1000 instructions; runtime delta and its confidence interval.

**Pass condition.** No fixed threshold gates the claim; the paper reports the distributions
and identifies the worst program. If verify time becomes non-interactive for the corpus,
that is a usability failure reported in E10, not a soundness failure.

## 5. E5 — Failure UX

**Question:** does an unbounded stack cycle produce a useful diagnosis rather than a
vacuous (or generic "stack overflow") verdict?

**Cases.** naive recursion without a decreasing argument; recursion whose budget cannot be
closed; missing budget on `main`; too-small `B_root`; missing target in indirect set;
unsupported dynamic stack adjustment; too-large single frame.

**Procedure.** Run the verifier; collect full stderr/stdout. Check the report includes:
the call cycle with source locations, the per-function `φ` values and the sum, the claimed
budget and why it fails, the abort kind that would occur, and a next action (e.g. add a
depth/measure bound or lower recursion). Have 2–3 independent readers (people who know
Rattle, plus one who does not) time how long it takes to find the source of failure; compare
with baseline messages. Do not use designers-only as readers.

**Metrics.** % messages containing cycle + weights + budget; median time-to-localize;
classification confusion matrix vs expected class; readability notes.

**Pass condition.** Every unbounded-recursion case names the cycle and the budget deficit;
no message claims the program is total when it is not.

## 6. E6 — Optimization robustness

**Question:** the scheme must be independent of optimizer choices.

**Procedure.** Take the same `C-tests` subset and compile at O0, O1, O2, O3, and LTO (if
supported at the commit) with one toolchain build. For each produced image: run the
analyzer fresh, validate its certificate with the small checker against *that exact image*,
and record `φ` per function. Assert: (a) every certificate validates; (b) logic proofs need
no change (logical weights may be re-instantiated to the new image's table, but the
program's `⊢_res` structure is unchanged once the table is bound); (c) different `φ` tables
across levels are expected and each is paired with its own certificate.

Also test linker variations if available (inlining across crates/LTO) and record
`phi_hash` per build. A build that fails certification at any level is a bug in the analyzer
or checker, not a rejected program.

**Metrics.** # programs × configs; # valid certificates; # verify-time changes attributable
only to table re-binding; image hashes; worst `φ` inflation across levels.

**Pass condition.** 100% of produced images for valid target code have a valid cert, and
no logical proof changed.

## 7. E7 — Adversarial machine-code validation

**Question:** does the checker hold against hostile or odd code, and does it never trust
the analyzer?

**Cases (start on the E3 toy machine, then real x86-64 ELF).**
- `A-rsp`: unaligned/odd `rsp` adjustments, `push`/`pop` imbalance, `ret` with nonzero
  `rsp` delta, frame pointer vs stack pointer modes.
- `A-rec`: call cycles, self-recursion, mutual recursion, tail-call-like `jmp` (if allowed;
  otherwise rejected), unusually deep dynamic call path.
- `A-ind`: indirect calls where the target set omits a reachable `dyn` implementation or a
  function pointer stored into a struct/table; duplicate targets; generic `dyn` methods.
- `A-dyn`: `sub rsp, reg`/`and rsp, imm` (unbounded adjustment), stack switches,
  `sigaltstack` (out of scope), `asm fn` bodies that pass and bodies that fail the
  certificate checker (`rattle/logic/assembly`, `compiler/backend/refinement/assembly`).
- `A-probe`: `rsp` drop of `4096`, `4097`, `8192`, one probe missing, probe of a wrong
  address; check acceptance iff the certificate's probe obligation is met.
- `A-mal`: malformed, truncated, reordered, duplicated, or analyzer-tainted certificates;
  certificates with wrong function ids or with `φ` mismatching the logic's table.

Expected: every case is either accepted with a cert that the checker proves sound, or
rejected with a specific reason; no crash; no case where the analyzer's absence prevents
checking.

**Metrics.** cases × variants, accepted/rejected/errored, checking latency, and a diff of
the cert positions that caused rejection.

**Pass condition.** No hostile case is accepted with an unsound certificate. For `A-probe`
and `A-ind`, omitted obligations reject. The checker accepts at least one handwritten
valid `asm fn` example to show it is not rejecting everything.

## 8. E8 — Budget precision

**Question:** how loose is `φ` and the summed budget relative to reality?

**Procedure.** For a subset of `C-tests`/`C-apps` with small deterministic runs:
1. Record the certified upper bound `B_cert(f)` for each invoked function and the root
   bound `B_root`.
2. Record an empirical maximum stack depth: on a separate instrumented build, log `rsp`
   at every call/entry/probe or use a shadow-stack instrumentation generated from the same
   machine code; run each program on its reference inputs plus a small stress set. This
   measurement is only for evaluation and is not part of the proof or trusted base.
3. For recursive runs, record the deepest observed call chain and the realized `Σφ`.
   Separate static worst-case (all call sites could fire with worst-case targets) from
   dynamic realized bound at each observed call path.

**Metrics.** `B_cert / observed` ratio per program (median, p90, p95, max); the number of
functions whose largest frame comes from a never-taken branch or unreachable call site;
blocks of stack use with no call (`φ` reserved vs touched). For E8, the interesting
sensitivity is how much of `B_cert` is the frame's reserved region versus actually written
bytes; report both `φ` (reserved) and touched-stack if distinguished.

**Pass condition.** No safety violation (`observed > φ` never occurs); a precision failure
is reported if the worst ratio exceeds, say, 10× or if budgets become unusable (link E9/E10).
No threshold should be hidden from the reader.

## 9. E9 — Indirect-dispatch precision

**Question:** does the worst-case target-set abstraction destroy usability?

**Procedure.**
1. For each indirect call site in `C-tests`/`C-apps`, extract the checker's admissible
   target set `T(site)`; record `|T|`, the `φ` distribution among targets, and
   `max_{g∈T} φ(g)` versus the actually-taken target on the workload.
2. Identify the source of each target-set expansion: address-taken function pointers,
   `dyn` tables, generic instantiations/witnesses, trait-object defaults, static function
   arrays. Measure whether signature/table filtering is available or the closure is whole-
   program.
3. Compare budgets for direct-only variants vs the real program: per-function `B_cert` and
   root `B_cert` ratio, and count of call sites where one heavy target (e.g. a large
   function reached via a generic witness) inflates every caller.
4. Stress a small set of real trait-object programs; quantify how many fail to fit a
   standard 8 MiB `B_root` only because of worst-case target sets. If possible, isolate
   with a manual refinement: add a tighter target-set annotation and see the budget drop.

**Metrics.** target-set size histogram; static vs realized target mismatch rate;
budget inflation factor distribution; # programs pushed over standard budgets by indirect
sites; # sites that dominate.

**Pass condition.** This is the make-or-break usability question: a collapse in covered
real programs or budgets inflated beyond interactive/standard limits must be reported as
a result, with the worst sites listed and the proposed mitigation evaluated. Do not hide
it behind average ratios.

## 10. E10 — Interface propagation

**Question:** what does the stack contract do to callers, generics, traits, and proof work?

**Procedure.**
1. For every function with a stack contract, count contract tokens/lines added (budget/
   allowance clause, pre/post conditions), broken down by plain function, generic function,
   trait method, `dyn` call site, and `main`.
2. Measure the **ripple**: how many callers change when a callee's contract becomes
   allowance-indexed; how many proof obligations arise from call sites (one per call/
   instantiation); how many are solved automatically (arithmetic/`omega`/canonical
   rewriting) versus interactively.
3. Compare the two contract designs on a small sample of recursive and generic code:
   the allowance-indexed single spec (∀ R) versus explicit input-dependent budgets. Count
   where a closed numeral works and where it cannot; record concrete examples.
4. Generic/trait impact: count extra clause parameters on `trait` methods and impls;
   measure proof-check time delta and annotation delta; inspect whether existing callers
   can accept the new contract at the same budgets without rewriting. Use E1/E6 timings.
5. Report usability observations from the people writing the annotations in M3 (a short
   structured note; not a controlled study unless time allows). Explicitly list the
   contract growth per function kind.

**Metrics.** contract lines/tokens per function by kind; changed callers per contract
change; obligations generated vs auto-discharged vs hand-discharged; verify time and
retry count; qualitative friction log.

**Pass condition.** No unmeasured claim that contracts are cheap; if the ripple is large,
the paper says so and identifies whether allowance-indexed contracts cause it.

## 11. `STACK-BOUNDED` / rulebook manifest (P3.5)

The manifest is a deterministic record checked against the build; it is output, not a
proof. Proposed schema (JSON canonical, sorted keys, integers in hex where byte counts):

```
manifest_version: 1
build: { rattle_commit, antt_commit, target: x86_64-linux, opt_level, features, lto,
         config_hash, runtime_config: { main_stack_budget, stack_size, thread_overhead,
         table_space, uses_avx512 } }
binary: { sha256, size, entry, elf_flags, text_hash, rodata_hash }
claim: { canonical_claim_hash, total, may_panic, detaches, limit_present }
budget: { B_root, E_rt, E_sig, vdso_bound: 4088 }
table: { phi_hash, function_count, phi_values_sorted: [[fn_id, bytes], ...],
         table_agree: true }
certificate: { format_version, sha256, analyzer_sha256, checker_sha256,
               checker_verdict: "valid", per_function_entries, indirect_sites,
               probe_sites, tls_sites, dynamic_stack_sites }
proof: { stack_judgment: "proved", proof_manifest_sha256, axioms: [],
         trusted_base_manifest_sha256 }
calls: { syscall_table_sha256, syscalls_needed: [...], runtime_calls: [...],
         handshake_calls: ["getrlimit", "exit_group"], seccomp_notes }
residual_channels: [
  { kind: "heap_overflow", status: "out_of_scope", note: "P3.2" },
  { kind: "table_overflow", status: "OPEN", note: "..." },
  { kind: "type_overflow", status: "out_of_scope", note: "layout/type depth" },
  { kind: "user_abort", status: "per_claim_may_panic" },
  { kind: "external_fatal_signal", status: "MeetsClaim_only" },
  { kind: "thread_spawn", status: "out_of_scope", note: "P3.4" }
]
assumptions: [ { id: "L11.vdsoStack", source: "CLAIM.md", value: 4088 },
               { id: "L13.stack_limit", ... }, { id: "L18.growth", ... },
               { id: "probe_obligation", source: "RQ1 L2", checked: true }, ... ]
handshake: { mechanism: "claimed_room_check_after_claim_stack_before_main",
             min_limit_expr: "B_root + E_rt (+ E_sig)",
             reserve_bytes: 4112, entry_bytes: 16, bytes_above_path: 9216,
             exit_status: "H_fail", exit_outcome_excluded_from_claim: true }

reproduce: { command_hash, env_allowlist, seeds, outputs_sha256 }
```

Manifest rules:
- two clean rebuilds on the same machine produce byte-identical manifests except a
  designated `timing` section; hashes are computed over final bytes, not intermediate
  terms;
- any change to the syscall table, certificate, checker, runtime preamble, `phi` or
  claim changes the manifest hash chain (binary -> cert -> φ -> proof -> manifest);
- the residual-channel list must be complete w.r.t. the five `AbortKind`s plus spawn and
  external fatal signals; an entry `OPEN` blocks a `total`-non-vacuity claim in the
  abstract if it can still satisfy `ensures`;
- unknown fields reject parsing; schema version is checked by the harness.

The `STACK-BOUNDED` report is generated from the manifest plus the checker verdict; it is
signed by its hash only (no keys). The paper's artifact includes the manifest and the
commands that regenerate it.

## 12. Evaluation matrix (summary)

| ID | Unit | Primary metric | Artifact |
|---|---|---|---|
| E1 | total functions, corpus | budgets & auto/hand split, reject classes | `e1_coverage.csv`, cycle report |
| E2 | vacuous + legit corpus | vacuous lost vs retained; false rejection count | `e2_teeth.csv`, baseline verdicts |
| E3 | generated programs + cert mutants | max observed/φ; mutation kill rate | `e3_fuzz.json`, mutant log |
| E4 | whole build | annotations; verify/analyzer/runtime times | `e4_cost.csv` |
| E5 | failure cases | cycle/budget in message; time-to-localize | `e5_messages/`, `e5_readers.csv` |
| E6 | program × O0–O3/LTO | 100% cert validation; proofs unchanged | `e6_configs.csv`, `phi_hash` per config |
| E7 | adversarial images/certs | unsound accepts = 0; rejection reasons | `e7_adversarial/` |
| E8 | executed programs | certified bound / observed max | `e8_precision.csv` |
| E9 | indirect call sites | |T|, inflation, programs over budget | `e9_dispatch.csv` |
| E10 | contracts/call sites | added lines, ripple, obligations auto/hand | `e10_interface.csv` |
| P3.5 | build | manifest byte-identical rep; residual ledger complete | `STACK-BOUNDED.json` |

## 13. Threats to validity (to state in §7)

- Corpus is small and selected from Rattle tests/examples; results are not a benchmark
  of all Rust-like code. E9/E10 are the most exposure-sensitive.
- Baseline verdicts for `C-vacuous` require the pre-`⊢_res` verifier at the same commit;
  later commits may change syntax. Pin the commit and ship the baseline binary hashes.
- Empirical stack depth (E8) can only observe chosen inputs; it is a lower bound on real
  maxima, so `observed ≤ φ` is a consistency check, not a proof that `φ` is achieved.
- E5 reader timings are a small uncontrolled sample; label them as such.
- `W-heap`, `R-table`, `R-type` are residual, not RQ1 successes; a reader who suppresses
  the residual ledger must not read E2's headline as "all vacuity removed".
