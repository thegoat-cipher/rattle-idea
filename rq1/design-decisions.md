# RQ1 design decisions to close before M1

Status: [proposed] resolutions for the four open points in `first-actions.md §7`, plus two
that fell out while drafting the evaluation plan. Each decision has a recommendation, the
rejected alternatives, and what it forces in the paper/M1. No repo code was changed.

---

## D1. What happens to `table_overflow` and `type_overflow`?

**Facts.** `AbortKind` has five constructors (`semantics/language/src/Syntax.antt`):
`user_abort`, `stack_overflow`, `heap_overflow`, `type_overflow`, `table_overflow`. In
`Guarantee.antt:69–71`, `MayEndAs _ (aborted _) _ = Unit` for every non-panic constructor.
`Machine.antt:61` maps `reserve for_tables` to `table_overflow`, and
`semantics/README.md:77` says `reserve for_tables` is emitted as a function starts if it has
a generic parameter or term, at every `with_witness`, and at `dyn` generic methods.
`Fold.antt:83–87` imposes no condition on `table_overflow`/`type_overflow`. So after RQ1,
a generic program's `total` can still be discharged by a table abort, and any program with
a too-deep type by `type_overflow`.

**Options.**

- **A (stack-only, explicit residual).** Theorem 1 and Corollary 1 are scoped to
  `stack_overflow`. The theorem's "there exists a completed run" conclusion gets a side
  condition: no reachable `reserve for_tables` and no `type_overflow` (e.g. monomorphic,
  statically-laid-out code). Generic code is covered for stack safety only, and the paper
  says its `total` may still be vacuous via tables until a later phase.
- **B (add a table budget to RQ1).** Extend the certificate/logic with a second weight
  `ψ` and a room bound for `reserve for_tables`. `RuntimeConfig.table_space` is
  *"loaded with the file, so no theorem uses it"* (`Budget.antt:29`), and no machine-code
  table-allocation cost exists in the docs; this is a second resource with its own
  runtime/layout model. It would double the M1 surface and is not needed to close the
  stack escape hatch.
- **C (fold tables into a later paper; record as `OPEN` in the manifest).** Same theorem
  as A; the residual ledger (P3.5) lists `table_overflow` and `type_overflow` as `OPEN`
  with a pointer to a future bounded-tables paper.

**Recommendation: A + C.** Keep P3.1/M1 monomorphic (no `for_tables` emissions). State in
the abstract and theorem: *stack escape removed; total non-vacuity holds for programs in
the table-free fragment, and residual channels are listed.* Do not phrase Corollary 1 as
"all vacuity removed" or "every `total` now makes progress". In E2, `R-table`/`R-type`
cases are reported as expected residuals, not failures. A bounded-tables extension is a
natural P3.2/P3.5 follow-up; note it in §8.

**Forces in M1:** toy subset excludes generics/witnesses so `reserve for_tables` never
occurs; the instrumented machine leaves the `for_tables → table_overflow` rule intact (it
is not a `StackFault`). `Keep^B` says "no `StackFault`", not "no abort".

---

## D2. Handshake failure vs `main`'s claim

**Facts.** A run of the executable that exits in the preamble before `main` never reaches
`ret`/`exit` of `main`. If the claim `K.ensures` accepts that exit status (e.g.
`ensures true`), the preamble exit would vacuously satisfy it — a new escape hatch if the
handshake is counted as a normal `main` ending. If `ensures` rejects it, then the
unconditional `IsBuiltFrom.meets` statement (every run satisfies `ensures`) is false for
environments where the preamble refuses. `THREAT_MODEL.md:38` already assumes "Resource
limits leave enough room to start" at launch; `CLAIM.md` L13 assumes "At the start the
stack is within its limit". `DETAILS.md:66` says `getrlimit` and `exit_group` are already
in `NeedsCall`, and the runtime already executes both (`runtime-notes.md`: `run_program`
does `getrlimit(RLIMIT_STACK)` then `claim_stack`, `main_thunk` checks `rsp` against `r15`,
and `exit_group(rax)` runs after `main`). There are **no reserved exit statuses** in the
runtime/codegen/refinement, and `main` may return any `u8`, so no numeric status is
inherently distinct without a contract convention (§3 of `runtime-notes.md`).

**Options.**

- **H1 (outcome excluded from the claim).** `Claim`/`MeetsClaim` convention: a preamble
  refusal is a launch-failure outcome, not a `MayEndAs` case. The top-level statement says
  "for every launch whose resource limits satisfy the ledger, every fair run ...; otherwise
  the executable exits before `main` with status `H_fail` and no correctness is claimed."
  The status `H_fail` is reserved and documented; the verifier/artifact prints it.
- **H2 (make `ensures` reject `H_fail`).** Add a compiler-generated conjunct
  `status ≠ H_fail` to every claim. This means `IsBuiltFrom` no longer proves the user's
  claim as written, only a strengthened one; and preamble refusal still fails `meets`,
  so H2 alone does not save the unconditional theorem. Reject.
- **H3 (map preamble refusal to `aborted stack_overflow`).** That is exactly the vacuity
  being removed; reject.

**Recommendation: H1.** Make the launch precondition explicit in the ledger and theorem
(`HandshakeOk`/`RLIMIT_STACK ≥ B + E_rt`). On failure, exit with a reserved `H_fail` before
`main`, print a one-line diagnostic naming the required and actual limits, and make no
claim. The theorem's non-vacuity corollary quantifies over inputs *and* feasible
environments, not inputs alone. The paper's `IsBuiltFrom_φ` composition (L3) must account
for this pre-main outcome: either add a `PreambleRefused` case to the executable-level
`MeetsClaim` statement's antecedent (an explicit "or") or state the top-level guarantee as
a conditional theorem and prove the refusal branch is observable and distinguishable.
The manifest records `handshake.exit_status` and `exit_status_rejected_by_ensures: true`
(meaning the claim does not count refusal as success, not that `ensures` syntactically
mentions it).

**Forces in M1:** the toy theorem takes `HandshakeOk` as an abstract parameter; no preamble
code in M1. L3 owns the composition detail. E5 diagnostic must be distinct from panic/abort
statuses. **[check]** exact `H_fail` value: none exists today and every `u8` is a legal
`main` return, so H1 must state refusal as its own outcome, not rely on a magic status
(`runtime-notes.md` §3).

---

## D3. Root budget and `RuntimeConfig`

**Facts.** `Budget.antt:26–31`: `RuntimeConfig.stack_size` is *"the default for a thread"*;
`thread_size` = `bytes_for(asked or stack_size) + thread_overhead`. `DETAILS.md:11`:
`ulimit -s` sets `stack_size`, the compiler default applies only above ~21 TiB, `main`
runs on Linux's own stack, the compiler "claims the limit", and other threads get the
default. `DETAILS.md:98` notes nothing bounds stack yet; line 99 says an overflow at first
use of a thread local or table request is allowed; line 105 notes `ulimit -v`/strict
overcommit can take claimed memory from the heap. `CLAIM.md` L13: stack within limit at
start; L18: growth and `pagingError`.

**Recommendation.**

Add a separate root-budget field, e.g.:

```
pub record RuntimeConfig where
  ...
  pub main_stack_budget : ℕ     -- B_root: bytes proved for main and its callees, incl. φ(main)
  pub main_runtime_reserve : ℕ  -- E_rt: startup/teardown/preamble sample on main's stack
  ...
```

- **Grounded startup facts** (`runtime-notes.md` §1–§2, git anchors there):
  `runtime/src/thread.rt` `run_program` already does `sysinfo` → optional vDSO record →
  `pick_most` (r13 = default/`stack_size`, r14 = min(mem+swap, `MAX_STACK_BYTES`)) →
  `getrlimit(RLIMIT_STACK)` → `pick_sizes` (cap at r14, fallback to default) →
  `claim_stack(reserve, failed)` (probes `rt_sigprocmask(3, rbx, 0, 8)`, halves r12 on
  refusal) → `run_main` (sets `r15 = claimed_bottom + reserve`, rbx = r13, `make_tables`,
  ignores SIGPIPE, `Call main` thunk) → post-return `exit_group(rax)`. `reserve = 4112`
  (`tables/src/reserve.rt:9–10`, `Reserve.antt:21–22`); `ENTRY_BYTES = 16`; thunk is
  `Sub rsp,8; Cmp rsp,r15; JumpIf Less -> Runtime::Overflow; ...; Add rsp,8; Jump main`;
  initial slack `BYTES_ABOVE_PATH = 9216`; runtime routines below `r15` use ≤16 bytes, or a
  page for a clock (`lib.rt:7–8`).
- **Preamble placement and check.** Do **not** rely on a raw `[rsi]`/`RLIMIT_STACK` compare
  alone: `pick_sizes` caps by memory/swap and `claim_stack` halves `r12` on refusal, so the
  effective claimed room can be smaller than `RLIMIT_STACK`. Check the effective room
  **after `claim_stack` succeeds and before `run_main`/`call main`** — e.g. compare the
  distance from the entry `rsp` to `r15` (or `rbx`/claimed span minus top slack) against
  `B_root + E_rt (+ E_sig)` using checked `ℕ`/unsigned arithmetic — and on failure
  `Mov rdi, Imm(H_fail); exit_group`. Redirect `claim_stack`'s `failed` path
  (`Runtime::Overflow` breakpoint today) to `H_fail` exit, not SIGTRAP. Both `getrlimit` and
  `exit_group` are already emitted and in `IsAlwaysNeeded` (`Executable.antt:118–121`,
  `DETAILS.md:66`); the handshake adds no syscall permission and no stack use. No `mmap`
  stack switch for main.
- **`E_rt` components known today:** thunk 8 bytes, `reserve` 4112, `ENTRY_BYTES` 16,
  initial-stack slack `BYTES_ABOVE_PATH` 9216, runtime helper frames below `r15` (≤16
  bytes; clock page), vDSO `Settings.vdsoStack` = 4088 (`DETAILS.md:46`). Which of these
  sit above vs below verified `main`'s entry `rsp` and how they combine with `r15` is a
  [check] algebra for L3/runtime-proof wiring (`runtime-notes.md` §4.4); `B_root` must be
  defined against the `rsp` at verified `main` entry. `E_sig` (handler frames) remains new.
- **Config wiring:** add `main_stack_budget` and `main_runtime_reserve` to
  `Budget.antt:26–31` and mirror as `u64` in `runtime/src/config.rt` (`Model`, builders,
  getters) — `runtime-notes.md` §4 lists all `RuntimeConfig` literals/tests that break if
  the record changes, plus `runtime_config()` in `codegen/src/program.rt:47–51`,
  `cli/src/arguments.rt:534–538`, `proofs.rt:645–655`. Keep `RuntimeConfig::new(reserve)`
  arity so callers compile; define policy defaults explicitly (`0` = no check? policy
  [check]). `stack_size`/`thread_overhead` stay spawn-only; `CountsReserve` stays on
  `thread_overhead`.

**Forces in E6:** tables for O0–O3 differ, so the budget check in the preamble must use the
`B_root` chosen for that image/config; don't hard-code one global default in the artifact
without tying it to the config hash.

---

## D4. Contracts: allowance-indexed, not constant numerals

**Facts.** `Rule.Logic` (`Rule.antt:65–74`) gives each invocation a ghost
`Ghost invocation`, a `Fold`, and `pre`/`post : Assertion`. `Leading` is a least fold with
ghost steps (`Leading.antt:32–34`, `46–71`). `Triples.Measure` supplies the termination
measure; `sep.Cost` is `Measure → Measure`, not bytes. Futex `credit` is a linear
permission (`Milestones.antt:44`), not arithmetic. So a numeric stack allowance is a new
ghost algebra.

**Why a constant numeral per function fails.** If `b_f` means "an entry of `f` plus all its
callees uses at most `b_f` bytes", then recursion requires `b_f ≥ φ(f) + b_f`, so `φ(f)=0`
or no derivation. Real recursive functions with input-dependent depth have no constant
budget. The contract clause for `f` must be one of:

1. a **closed input-dependent expression** `need_f(params)` (e.g. `(n + 1) * 32`), when
   the bound is a function of the function's parameters; or
2. an **allowance-indexed triple**: for every allowance `n`, if `n ≥ need` then the body
   runs without a `StackFault` and preserves the allowance on return.

**Recommended rule shape (ghost allowance).**

Treat the allowance as per-thread ghost state (not a consumable linear resource, because
the same stack credit is reused by every sequential callee):

```
Allow(n)         -- ghost predicate: this thread has n bytes of stack budget left
call g at node:  from Allow(n), derive n ≥ w(g); continuation gets Allow(n)
                 callee's body gets Allow(n − w(g))
return:          pop the callee frame; restore Allow(n)
reserve for_scope / allocate_stack / find_thread_local: no ghost change (covered by φ)
entry main:      Allow(B_root) at new_thread; first call charges w(main)
```

A function's verified contract is a family of triples parameterized by `n` (the
`Ghost` value can include `n`, or the triple can be quantified over `given n`), with the
obligation:

```
∀ n. n ≥ w(f) → { Allow(n − w(f)) } body_f { Allow(n − w(f)) }   (no StackFault)
```

where at each call node to `g` the proof requires `n_current ≥ w(g)` and the callee is
instantiated at `n_current − w(g)`. Because `w(g)` may be 0, recursion is still closed by
the `Measure` decreasing; when `w(g) > 0`, the arithmetic also decreases. A caller of `f`
gets the obligation `n_parent ≥ w(f) + need_f(args)` or, if the contract exposes only the
allowance-indexed family, checks the callee instantiated at `n_parent − w(f)`.

The **contract language** should let a function expose (1) when closed expressions over
named parameters suffice (non-recursive/generic code, many simple recursions with a bound
parameter), and otherwise (2) the allowance-indexed clause. Both must be canonical, closed
arithmetic (P0). Generic code passes its own `n`/bound parameters through (E10).

**Rejected alternatives.**

- *Linear `credit`/separation split*: spending `w(g)` from `Allow(n)` would consume it and
  prevent a second sequential call; a split `Allow(n) ⇔ Allow(n−w) ∗ Allow(w)` could work
  only if the `Allow(w)` half is never spent, which is just ghost-state bookkeeping.

  **M1 refinement (`m1-killgate.md` §3):** `Allow n := variable T_allow 0 whole n` is a
  single-owner linear ghost cell (`Ghost.exclusive`; never `halve`); the guarded `Allow n ⊢
  upd (Allow (n − φ))` / restore laws are the only ways to change it, never raw
  `Ghost.change`; the toy `Resources` must carry `T_allow : Table ℕ`, and if that plumbing
  requires touching trusted `triples`/`Machine` records, M1's stop trigger (b) fires.
  `Rule.calls` has no numeric premise, so the call rule is a new composite rule with
  explicit `le : φ ≤ m` and `enough : need(args) ≤ m − φ` arguments; `Leading.by_ghost` is
  not used (it requires futex `mint`).
- *Ordinal/credit ledger indexed by the recursion measure*: unnecessary if `Allow(n)` is
  threaded per activation; `Measure` already handles termination and `n` handles budget.
- *Reusing `sep.Cost`*: wrong codomain (ordinal measure), not bytes.

**Forces in M1:** the `Allow` algebra and call rule are the main new proof engineering.
The subagent draft in `m1-killgate.md` carries the skeleton; M1's kill criterion is whether
this algebra typechecks in the available time box without new axioms.

---

## D5. Symbolic weights vs literals: make `⊢_res` parametric in `w`

**Issue.** The plan says `φ(f)` is the only number shared with the logic and that the
analyzer runs on the final image (`φ` depends on O-level, inlining, spills). If the logic
proof contains literal `φ(f)` constants from one build, the proof must be re-checked (or
rewritten) for every O-level, contradicting the "identical programs at O0–O3" robustness
goal. Also the table is only known after codegen, while user contracts are written before.

**Recommendation.** Two levels:

- **`⊢_res^w p : K@B` is symbolic in a weight symbol table `w : FunctionId → ℕ`.** The logic
  proof derives a finite set of closed arithmetic side conditions `Side(w, B, params)` —
  e.g. `B ≥ w(main)`, `w(f) ≥ 0`, `B ≥ w(main) + (n+1)·w(rec)`, `n_current ≥ w(g)` at
  each call. It proves `Keep` for any `w` satisfying `Side`, independent of codegen.
- **At artifact assembly, instantiate:** the untrusted analyzer emits `φ` and a
  certificate; the small checker verifies the certificate for the exact image; the build
  evaluates `Side(φ, B, params)` in checked `ℕ` arithmetic (AnTT does the arithmetic, not
  the untrusted analyzer); `TableAgree` records that `φ` is the table used.

Then the same logic proof serves O0–O3/LTO builds; only the certificate and the arithmetic
instantiation change. E6 should say "logic proof symbolic; side-condition recheck per
build", not "nothing rechecks". The function's contract clause uses `w(f)` as a named
symbol in the proof, resolved at instantiation; user-facing budget expressions use source
parameters and closed arithmetic, not `φ` names, unless the build tool exposes them.

**Risk.** If P0 canonical syntax does not allow a distinguished weight symbol table, the
symbolic side conditions may be inexpressible. Fallback: prove with the table abstracted
in AnTT as a parameter (function variable) and instantiate at link; this is essentially
the same and should be checked against AnTT's module/variable mechanism in M1.

**Forces:** `IsBuiltFrom_φ` must carry `TableAgree(φ, w)`; manifest stores `phi_hash`,
side-condition hash, and both logic proof hash and checker verdict. The theorem statement
uses `⊢_res` instantiated at `φ`.

---

## D6. P0 boundary: canonical budget syntax (dependency, not owned by RQ1)

RQ1 relies on P0's canonicalization for the budget clause and allowance expressions.
Minimal interface RQ1 needs (to be reconciled with P0's output format):

- a `stack` clause on function contracts and on `main`'s claim: closed arithmetic over
  *named parameters only* (no tactics, implicits, unqualified names), with `+`, `*` by
  numerals, `≤`, and explicit `ℕ`; no subtraction except under a syntactic `a ≥ b` guard;
- a distinguished set of **weight symbols** `w(f)` (resolved at link to `φ(f)`) for
  allowance-indexed obligations; if P0 does not permit them, the contract clause is
  supplied as an abstract predicate parameter instead;
- stable canonical serialization so `phi_hash`, budget terms and side conditions are
  hashable in `STACK-BOUNDED` and reproducible across builds.

If P0 cannot represent weight symbols, keep them implicit in the proof judgment (a table
parameter to the stack logic) and let P0 handle only user-side numerals. Record this as a
[check] against P0's status; do not re-open trusted frontend/elaboration inside RQ1.

---

## Summary table

| ID | Decision | Status |
|---|---|---|
| D1 | Stack-only escape closure; tables/type are `OPEN` residual; monomorphic M1 fragment | [proposed] |
| D2 | Handshake refusal is an explicit pre-main launch-failure outcome; theorem conditioned on `HandshakeOk`; no vacuous success | [proposed] |
| D3 | Separate `main_stack_budget` (`B_root`) + `main_runtime_reserve` (`E_rt`) in `RuntimeConfig`; `stack_size` stays spawns-only; preamble checks `getrlimit` | [proposed] |
| D4 | Allowance-indexed contract via per-thread ghost `Allow(n)`; call spends into callee allowance, returns restore; recursion closed by `Measure` | [proposed] |
| D5 | `⊢_res^w` symbolic in `w`; arithmetic side conditions instantiated at `φ` with checked arithmetic | [proposed] |
| D6 | Closed budget syntax + weight symbols interface to P0 | [check] |
