# RQ1 design decisions to close before M1

Status: [proposed] resolutions for the four open points in `first-actions.md §7`, plus two
that fell out while drafting the evaluation plan. Each decision has a recommendation, the
rejected alternatives, and what it forces in the paper/M1. No repo code was changed.

---

## D1. What happens to `table_overflow`, `type_overflow`, `heap_overflow`, and `user_abort`?

**Facts.** `AbortKind` has five constructors (`semantics/language/src/Syntax.antt`):
`user_abort`, `stack_overflow`, `heap_overflow`, `type_overflow`, `table_overflow`. In
`Guarantee.antt:71` (comments `:69–70`), `MayEndAs _ (aborted _) _ = Unit` for every non-panic constructor.
`Machine.antt:61` maps `reserve for_tables` to `table_overflow`, and
`semantics/README.md:77` says `reserve for_tables` is emitted as a function starts if it has
a generic parameter or term, at every `with_witness`, and at `dyn` generic methods.
`Fold.antt:83–87` imposes no condition on `table_overflow`/`type_overflow`.
`heap_overflow` is `aborted _` too (a limit may ban it via `DoesOnly.runs_out_of_heap`,
`Limit.antt:45–54`) and `user_abort` is accepted when `may_panic = true`. So after RQ1 a
generic program's `total` can still be discharged by a table abort, an allocation abort, a
too-deep type, or a permitted panic; all count as halting and satisfy `ensures` vacuously.
Also note `semantics/README.md:77` allows a backend to count a full table cache as a stack
overflow on entry; `Runtime::Overflow` is the shared overflow trap, so L3 must not classify
that trap as `stack_overflow` without the MIR cause.

**Options.**

- **A (stack-only, explicit residual).** Theorem 1 and Corollary 1 are scoped to
  `stack_overflow` (both `StackFault` and explicit `aborted stack_overflow`). The theorem's
  "there exists a completed run / ends `exited`" conclusion gets the side condition
  `NoResidualAbort(K,p)`: no reachable `heap_overflow` (e.g. no heap calls or a limit that
  bans it), no reachable `reserve for_tables`, no `type_overflow` (monomorphic,
  statically-laid-out code), and `K.may_panic = false`/no reachable `abort user_abort`. Generic
  or allocating code is covered for stack safety only, and the paper says its `total` may
  still be vacuous via the other channels until a later phase.
- **B (add a table budget to RQ1).** Extend the certificate/logic with a second weight
  `ψ` and a room bound for `reserve for_tables`. `RuntimeConfig.table_space` is
  *"loaded with the file, so no theorem uses it"* (`Budget.antt:29`), and no machine-code
  table-allocation cost exists in the docs; this is a second resource with its own
  runtime/layout model. It would double the M1 surface and is not needed to close the
  stack escape hatch.
- **C (fold tables into a later paper; record as `OPEN` in the manifest).** Same theorem
  as A; the residual ledger (P3.5) lists `heap_overflow`, `table_overflow`, `type_overflow`
  as `OPEN` (they can still satisfy `ensures`) and permitted `user_abort` where
  `may_panic = true`, with pointers to P3.2/bounded-tables fixes.

**Recommendation: A + C.** Keep P3.1/M1 monomorphic and allocation-free (no `for_tables`,
no heap calls, no panic). State in the abstract and theorem: *stack escape removed; total
progress holds for programs in the residual-abort-free fragment (`NoResidualAbort(K,p)`),
and residual channels are listed.* Do not phrase Corollary 1 as "all vacuity removed" or
"every `total` now makes progress". In E2, `R-heap`/`R-table`/`R-type`/`R-panic` cases are
reported as expected residuals, not failures. A bounded-tables/heap extension is a natural
P3.2/P3.5 follow-up; note it in §8.

**Forces in M1:** toy subset excludes generics/witnesses/heap/panic so none of those
residual aborts occur; the instrumented machine leaves `for_tables → table_overflow` intact
and `Keep^B` forbids both `StackFault` and explicit `aborted stack_overflow`, not every abort.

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

- **H1 (outcome excluded from the claim).** `Claim`/`MeetsClaim` convention: a handshake
  refusal is a launch-failure outcome, not a `MayEndAs` case. The top-level statement says
  "for every launch whose resource limits satisfy the ledger, every fair run ...; **if the
  preamble's claimed-room check fails**, the executable exits before `main` with `H_fail`
  and no correctness is claimed." Other ledger failures (no memory, debugger, signals,
  foreign code, unloadable file) promise **no** terminal outcome; only "no correctness is
  claimed". The `H_fail` outcome is documented; the verifier/artifact prints it.
- **H2 (make `ensures` reject `H_fail`).** Add a compiler-generated conjunct
  `status ≠ H_fail` to every claim. This means `IsBuiltFrom` no longer proves the user's
  claim as written, only a strengthened one; and preamble refusal still fails `meets`,
  so H2 alone does not save the unconditional theorem. Reject.
- **H3 (map preamble refusal to `aborted stack_overflow`).** That is exactly the vacuity
  being removed; reject.

**Recommendation: H1.** Make the launch precondition explicit in the ledger and theorem:
`Handshake_code(E, B)` = the code relation (preamble performs the effective claimed-room
check after `claim_stack`); `Handshake_ok launch host world B` = the run/world premise that
at that point the **actual effective claimed room** (not raw `RLIMIT_STACK` alone) is
`≥ B + E_rt + E_sig` (2026-12-23 corrected algebra, source verification D1: with `S0` =
`rsp` at the handshake point, `C` = claimed bottom page (`r13`), `r15 = C + reserve`, the
inequality is `S0 − r15 ≥ B_root + ENTRY_BYTES + E_sig`, equivalently
`S0 − C ≥ B_root + reserve + ENTRY_BYTES + E_sig`; `ENTRY_BYTES = 16` already includes the
thunk's `Sub rsp,8`, and `reserve` sits below `r15` and is counted once). On failure, exit with `exit_group(H_fail)` before `main`,
print a one-line diagnostic naming the required and actual room, and make no claim. The
theorem's non-vacuity corollary quantifies over inputs *and* feasible environments, not
inputs alone. The paper's `IsBuiltFrom_φ` composition (L3) must account for this pre-main
outcome: state a `MeetsClaim_φ`/top-level guarantee conditioned on `Handshake_ok launch
host world B` (not a launch-only predicate) and prove
the refusal branch is observable and distinguishable. The manifest records the symbolic state
`handshake.outcome_on_failure: "H_fail_exit_excluded_from_claim"` and
`handshake_refusal_excluded_from_claim: true` (under H1 the claim never sees the refusal; it
is not a syntactic rejection by `ensures` and not a numeric reserved status).

**Forces in M1:** the toy theorem takes `Handshake_ok launch host world B` as an abstract parameter; no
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
default. `DETAILS.md:98` says nothing bounds the stack or the space for tables — the executable may overflow at any call, storage, first use of a thread local, or request for tables; line 99 says hitting a guard page is a crash, so a backend has to check the stack; line 105 notes `ulimit -v`/strict
overcommit can take claimed memory from the heap. `CLAIM.md` L13: stack within limit at
start (sentence at line 264; header at 262); L18: growth and `pagingError`. (2026-12-23
correction, F-11: the `DETAILS.md:98`/`:99` attribution was swapped.)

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
  `pick_most` (r13 = min(default/`stack_size`, `MAX_STACK_BYTES`), r14 = min(mem+swap,
  `MAX_STACK_BYTES`) floored at default) →
  `getrlimit(RLIMIT_STACK)` → `pick_sizes` (cap at r14, fallback to default) →
  `claim_stack(reserve, failed)` (probes `rt_sigprocmask(3, rbx, 0, 8)`, halves r12 on
  refusal) → `run_main` (sets `r15 = claimed_bottom + reserve`, rbx = r13, `make_tables`,
  ignores SIGPIPE, `Call main` thunk) → post-return `exit_group(rax)`. `reserve = 4112`
  (`tables/src/reserve.rt:9–13`, literal `:12`, `Reserve.antt:21–22`; verified `Starter::Linux` build — `hosted_reserve` can be larger with `--foreign-stack`, `program.rt:30–43`); `ENTRY_BYTES = 16`;
  thunk is
  `Sub rsp,8; Cmp rsp,r15; JumpIf Less -> Runtime::Overflow; ...; Add rsp,8; Jump main`;
  initial slack `BYTES_ABOVE_PATH = 9216`; runtime routines below `r15` use ≤16 bytes, or a
  page for a clock (`lib.rt:7–8`).
- **Preamble placement and check.** Do **not** rely on a raw `[rsi]`/`RLIMIT_STACK` compare
  alone: `pick_sizes` caps by memory/swap and `claim_stack` halves `r12` on refusal, so the
  effective claimed room can be smaller than `RLIMIT_STACK`. Check the effective room
  **after `claim_stack` succeeds and before `run_main`/`call main`** (before `run_main`
  overwrites `r13`/`r15` and consumes the entry bytes) using checked `ℕ`/unsigned
  arithmetic — with `S0` = `rsp` at the handshake point, `C` = claimed bottom page (`r13`),
  `r15 = C + reserve`: compare `S0 − r15` against `B_root + ENTRY_BYTES + E_sig`
  (equivalently `S0 − C` against `B_root + reserve + ENTRY_BYTES + E_sig`; `E_sig = 0` when
  no handlers are subscribed) — and on failure
  `Mov rdi, Imm(H_fail); exit_group`. Redirect `claim_stack`'s `failed` path
  (`Runtime::Overflow` breakpoint today) to `H_fail` exit, not SIGTRAP. Both `getrlimit` and
  `exit_group` are already emitted and in `IsAlwaysNeeded` (`Executable.antt:118–121`,
  `DETAILS.md:66`); the handshake adds no syscall permission and no stack use. No `mmap`
  stack switch for main.
- **`E_rt` components known today (2026-12-23 corrected, source verification D1):**
  `ENTRY_BYTES = 16` is the whole entry overhead — `Call main` pushes 8 and the thunk's
  `Sub rsp,8` subtracts 8 — so do **not** list "thunk 8 bytes" separately alongside
  `ENTRY_BYTES = 16` (the earlier wording summed to 24). `reserve = 4112` (verified
  `Starter::Linux`; hosted may be larger) already covers `stack_bytes`+return address, or
  two words + the vDSO clock page per `Reserve.antt:18–22`, so do **not** add vDSO 4088 on
  top of `reserve`; it sits below `r15`. Count it once: in form (A), room = `S0 − r15`,
  `E_rt = ENTRY_BYTES`; in form (B), room = `S0 − C`, `E_rt = reserve + ENTRY_BYTES`.
  Initial-stack slack `BYTES_ABOVE_PATH` 9216 sits above the verified `main` entry `rsp`;
  runtime helpers below `r15` use ≤16 bytes (`report.rt:27–31`, `futex.rt:71–73`; or a
  clock page) and fit `reserve`. The model's `Settings.usual.vdsoStack` is 256 while the
  compiler assumes 4088 for the real vDSO (`DETAILS.md:46`), covered by `reserve`. `B_root`
  is defined against the `rsp` at verified `main` entry; `E_sig` (handler frames) remains
  new and is added once as `B_root + E_rt + E_sig`. The exact `rsp`-combination is still a
  runtime-spec lemma (`runtime-notes.md` §2, §4.4 `[check]`).
- **Config wiring:** add `main_stack_budget` and `main_runtime_reserve` to
  `Budget.antt:26–31` and mirror as `u64` in `runtime/src/config.rt` (`Model`, builders,
  getters) — `runtime-notes.md` §4 lists all `RuntimeConfig` literals/tests that break if
  the record changes, plus `runtime_config()` in `codegen/src/program.rt:47–51`,
  `cli/src/arguments.rt:534–538`, `proofs.rt:645–655`. Keep `RuntimeConfig::new(reserve)`
  arity so callers compile; proposed CLI flag `--main-stack-budget` (default 8 MiB, `0` =
  no check/legacy; **policy proposal**, implement alongside the field `[check]`), recorded
  in the config hash/manifest; E1/E8 rebuild with explicit `RuntimeConfig.main_stack_budget`
  values rather than assuming an existing flag. **2026-12-23 wording (D13/D17):** `stack_size`
  is the thread default and the main path's requested/default size: after `config_at` it is
  `stack_size_at launch defaults.stack_size`; `pick_most` puts it in `r13`; `pick_sizes`
  uses it as the `getrlimit`-failure fallback and as the floor for the memory cap
  (`launch.rt:136–149`), so it is not spawn-only and not the root budget `B`. Only
  `thread_overhead` is read only by spawn/model accounting in runtime (`CountsReserve`;
  model `Budget.thread_size`/`asks`). `CountsReserve` stays on `thread_overhead`.

**Forces in E6:** available optimization levels in the CLI are dev (default), `-O3`,
`--baseline` (`arguments.rt:175–179,781–785`; plus `--whole-program` where relevant), not
O0–O2/LTO; tables change across those levels, so the budget check must use the `B_root`
chosen for that image/config and record it with the config hash.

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

Treat the allowance as a single-owner per-thread ghost cell (linear in the sense that it
is never duplicated, but its value is updated and reused across sequential calls and
restored on return by the call rule):

```
Allow(m)         -- single-owner ghost cell: this thread has m bytes of stack budget left
call g at node:  from Allow(m), require w(g) ≤ m; continuation gets Allow(m)
                 callee's body gets Allow(m − w(g))
return:          pop the callee frame; the call rule's conclusion restores the caller's
                 saved Allow(m) (no standalone entailment Allow(k) ⊩ Allow(l) for l > k)
reserve for_scope / allocate_stack: no ghost change (covered by w)
find_thread_local: no per-call ghost change in this backend — `main` reads the static
                 copy with `r14 = 0` (`thread.rt:155–156`); a spawned thread's TLS copy is
                 charged through `locals_size`/`thread_overhead` at thread start, not `w`
                 (2026-12-23 correction, source verification D2)
entry main:      Allow(B_root − w(main)) at verified main body (caller pays w(main))
```

A function's verified contract is a family of triples parameterized by the body allowance
`n` (the `Ghost` value can include `n`, or the triple can be quantified over `given n`):

```
∀ n. n ≥ need_f(args) → { Allow(n) } body_f { Allow(n) }   (no StackFault / no stack abort)
```

where `need_f(args)` is the additional body allowance after `f`'s own frame is paid (M1's
`ResRow` convention), and at each call node to `g` the proof requires `w(g) ≤ n_current` and
instantiates the callee body at `n_current − w(g)`. A caller of `f` needs
`w(f) + need_f(args) ≤ m` before the call. Because `w(g)` may be 0, recursion is still
closed by the `Measure` decreasing; when `w(g) > 0`, the arithmetic also decreases.

The **contract language** should let a function expose (1) when closed expressions over
named parameters suffice (non-recursive/generic code, many simple recursions with a bound
parameter), and otherwise (2) the allowance-indexed clause. Both must be canonical, closed
arithmetic (P0). Generic code passes its own `n`/bound parameters through (E10).

**Rejected alternatives.**

- *Using linear futex `credit`/separation split directly*: the issue is not that `Allow` is
  linear (M1 uses a linear single-owner cell updated by the call rule); it is that
  `Milestones.credit` is a futex-milestone permission with no byte arithmetic, and
  `sep.Cost` is a `Measure → Measure` termination function. A new guarded `Allow` algebra and
  call rule are required; a free split/restore entailment is unsound (budget inflation).

  **M1 refinement (`m1-killgate.md` §3):** `Allow n := variable T_allow 0 whole n` is a
  single-owner linear ghost cell (`Ghost.exclusive`; never `halve`); only the call rule
  changes the allowance (guarded `m → m − w(g)`), never raw `Ghost.change`, and there is no
  free `Allow (n−φ) ⊢ Allow n` law. The toy `Resources` must carry `T_allow : Table ℕ`, and
  if that plumbing requires touching trusted `triples`/`Machine` records, M1's stop trigger
  (b) fires. `Rule.calls` has no numeric premise, so the call rule is a new composite rule
  with explicit `le : w(g) ≤ m` and `enough : need(args) ≤ m − w(g)` arguments;
  `Leading.by_ghost` is not used (it requires futex `mint`).
- *Ordinal/credit ledger indexed by the recursion measure*: unnecessary if `Allow(n)` is
  threaded per activation; `Measure` already handles termination and `n` handles budget.
- *Reusing `sep.Cost`*: wrong codomain (ordinal measure), not bytes.

**Forces in M1:** the `Allow` algebra and call rule are the main new proof engineering.
The subagent draft in `m1-killgate.md` carries the skeleton; M1's kill criterion is whether
this algebra typechecks in the available time box without new axioms.

---

## D5. Symbolic weights vs literals: make `⊢_res` parametric in `w`

**Issue.** The plan says `φ(f)` is the only number shared with the logic and that the
analyzer runs on the final image (`φ` depends on optimization level, inlining, spills). If
the logic proof contains literal `φ(f)` constants from one build, the proof must be
re-checked (or rewritten) for every build, contradicting the "identical programs at
Dev/-O3/--baseline" robustness goal. Also the table is only known after codegen, while user
contracts are written before.

**Recommendation.** Two levels:

- **`⊢_res^w p : K@B` is symbolic in a weight symbol table `w : FunctionId → ℕ`.** The logic
  proof derives a finite set of closed arithmetic side conditions `Side(w, B, params)` —
  e.g. `w(f) ≥ 0`, `B ≥ w(main) + (n+1)·w(rec)` (one parameter times one weight symbol),
  `w(g) ≤ m_current` at each call. It proves `Keep` for any `w` satisfying `Side`,
  independent of codegen.
- **At artifact assembly, instantiate:** the untrusted analyzer emits `φ` and a
  certificate; the small checker verifies the certificate for the exact image; the build
  proves/checks `Side(φ, B, params)` in closed `ℕ` arithmetic under `requires` — the
  obligation is **`∀ x ⊨ requires. Side(φ, B, params(x))`**, an AnTT proof obligation, not
  mere substitution of constants unless `params` are closed; and `TableAgree(φ, w, p)`
  records that `φ` is the table used.

Then the same symbolic logic proof serves Dev, `-O3`, `--baseline`, `-O3 --whole-program` builds;
only the certificate and the side-condition check change. E6 states this ("symbolic proof
unchanged; side conditions rechecked per build", not "nothing rechecks"). The function's
contract clause uses `w(f)` as a named symbol in the proof, resolved at instantiation;
user-facing budget expressions use source parameters and closed arithmetic, not `φ` names,
unless the build tool exposes them.

**Risk.** If P0 canonical syntax does not allow a distinguished weight symbol table, the
symbolic side conditions may be inexpressible. Fallback: prove with the table abstracted
in AnTT as a parameter (function variable) and instantiate at link; this is essentially
the same and should be checked against AnTT's module/variable mechanism in M1.

**Forces:** `IsBuiltFrom_φ` must carry `TableAgree(φ, w, p)` (one signature everywhere:
concrete `φ` from the certificate, symbolic `w`, program `p`); the manifest stores
`phi_hash`, `side_condition_hash`/`side_conditions_ok` (with the `∀ x ⊨ requires`
obligation or its checked result), the symbolic logic proof hash (`⊢_res^w`), and the
checker verdict/`certificate_hash`. The theorem statement uses `⊢_res^w` with `w := φ`
under `TableAgree` + `Side(φ,B,params)`.

---

## D6. P0 boundary: canonical budget syntax (dependency, not owned by RQ1)

RQ1 relies on P0's canonicalization for the budget clause and allowance expressions.
Minimal interface RQ1 needs (to be reconciled with P0's output format):

- a `stack` clause on function contracts and on `main`'s claim: closed arithmetic over
  *named parameters only* (no tactics, implicits, unqualified names), with `+`, `*` by
  numerals (and a single parameter times one weight symbol — or one parameter times a
  numeral — in symbolic side conditions; no parameter×parameter products), `≤`, and
  explicit `ℕ`; no subtraction except under a syntactic `a ≥ b` guard;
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
| D1 | Stack-only escape closure; heap/table/type/permitted-panic are `OPEN` residual; monomorphic, allocation-free, panic-free M1 fragment for progress (`NoResidualAbort`) | [proposed] |
| D2 | Handshake refusal is an explicit pre-main launch-failure outcome; theorem/`MeetsClaim_φ` conditioned on `Handshake_ok launch host world B`; no vacuous success; only claimed-room refusal promises `H_fail` | [proposed] |
| D3 | Separate `main_stack_budget` (`B_root`) + `main_runtime_reserve` (`E_rt`) in `RuntimeConfig`; `stack_size` is thread default and main path's requested/default size (fallback/floor in `pick_sizes`), not spawn-only and not the root budget; preamble checks effective claimed room after `claim_stack` (not just `getrlimit`) with corrected algebra `S0 − r15 ≥ B + 16 + E_sig` or `S0 − C ≥ B + reserve + 16 + E_sig`; `reserve` already covers vDSO page and is counted once; `ENTRY_BYTES = 16` includes the thunk `Sub rsp,8` | [proposed] |
| D4 | Allowance-indexed contract via single-owner per-thread ghost cell `Allow(n)`; call rule spends `m → m − w(g)` and restores caller's `m` by rule conclusion (no free restore entailment); recursion closed by `Measure` | [proposed] |
| D5 | `⊢_res^w` symbolic in `w`; `Side(w,B,params)` instantiated at `φ` with a checked `∀ x ⊨ requires` obligation; `TableAgree(φ,w,p)` | [proposed] |
| D6 | Closed budget syntax + weight symbols interface to P0 | [check] |
