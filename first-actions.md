# RQ1 first actions — working memo

Status: post-review plan executed against the public `anthropics/rattle` tree at commit
`3237c1496bb7566637d2bacf51c67d8c984d4e56` (`3237c14`; committed 2026-12-17, read/checked
2026-12-20). Paths below are relative to that tree; line numbers are from the files read.
Checkout note: the working tree is the `rattle/` subtree of commit `3237c14` with the prefix
stripped; drop `rattle/` for local paths. `x86-model/` is a sibling in the commit and is not in
the working tree; CLAIM.md and `X86User/Linux/Settings.antt` were verified from the git store at
the same commit.
Nothing here is a proof. Items marked **[proposed]** are for the paper/M1; **[check]** are
things I could not settle from the documents alone.

---

## 0. What was actually read

| File | Why |
|---|---|
| `rattle/docs/THREAT_MODEL.md` | public statement of the escape hatch (line 15) |
| `rattle/docs/THREAT_MODEL_DETAILS.md` | lines 21–27, 56–57, 252, 385 |
| `rattle/logic/guarantees/README.md` | limits; `Limit` covers heap only (line 34) |
| `rattle/logic/guarantees/src/Guarantee.antt` | `Claim`, `MayEndAs`, `IsCorrect` |
| `rattle/logic/guarantees/src/Limit.antt` | `DoesOnly`, `KeepsWithin` |
| `rattle/compiler/backend/refinement/DETAILS.md` | stack/RLIMIT/runtime assumptions, lines 11, 38–66, 98–107 |
| `rattle/logic/semantics/README.md` | abort kinds, stack/tables (lines 76–79), stack-bounds future work (109) |
| `rattle/logic/semantics/machine/src/Machine.antt` | `runs_out` (declaration 58, equations 59–64), `exhausts` (125–127), `MayEnd` |
| `rattle/logic/semantics/machine/src/Thread.antt` | call/return step structure |
| `rattle/logic/semantics/language/src/Syntax.antt` | `AbortKind` (five kinds) |
| `rattle/logic/semantics/denotation/src/Operations.antt` | `reserve : Room → Builtin` |
| `rattle/logic/triples/src/Fold.antt` | `Fold`, `Allows`, `MayAbort`, `IsTotal` |
| `rattle/logic/triples/src/Measure.antt` | termination measure tree |
| `rattle/logic/triples/src/Rule.antt`, `Leading.antt` | `Logic` ghost contracts, loop/recursion rules |
| `rattle/logic/triples/src/Measure.antt`; `sep/src/Cost.antt` imports it | `Cost = Measure → Measure` (termination measure, not bytes; `Measure.antt:61–62`) |
| `rattle/logic/triples/src/Milestones.antt`, `Obligations.antt` | futex "credits" (linear permissions) |
| `rattle/compiler/backend/refinement/function/src/Frames.antt` | existing abstract frame list per thread |
| `rattle/compiler/backend/codegen/specs/Program.antt` | `IsBuiltFrom` record (line 78) |
| `x86-model/x86-user/docs/CLAIM.md` | L11 vDSO (`Settings.vdsoStack`), L13 stack within limit, L18 growth, L20, U7, fairness |
| `rattle/logic/ownership/**`, `sep/**`, `triples/**` (source listings) | feasibility scan |

---

## 1. Ground truth (and where it forces changes to the brief)

### 1.1 The hole is exactly where the plan says, but wider

- `Guarantee.antt:59–72`:

  ```
  MayEndAs claim returned trace = ... × claim.ensures status (calls_in trace)
  MayEndAs claim stopped trace  = ... × claim.ensures (status % 256) (calls_in earlier)
  MayEndAs claim (aborted user_abort) _ = Lift (claim.may_panic ≡ true)
  MayEndAs _ (aborted _) _ = Unit
  MayEndAs _ faulted _ = Lift ⊥
  ```

  Every non-panic abort — `stack_overflow`, `heap_overflow`, `table_overflow`, `type_overflow`
  — is `Unit`: the contract is met regardless of `ensures`.

- `Machine.antt:58–64` `runs_out` (declaration `:58`; equations `:59–63`; catch-all `:64`; comment `:57`):

  ```
  reserve for_frame        → some stack_overflow
  reserve (for_scope _)    → some stack_overflow
  reserve for_tables       → some table_overflow
  allocate_stack _ _       → some stack_overflow
  find_thread_local _ _ _  → some stack_overflow
  ```

  `exhausts` (`Machine.antt:125–127`) turns any of them into `halted (aborted kind)`. Note
  **four** stack sites, not just function entry: `for_scope` and `allocate_stack` are
  per-invocation dynamic-stack obligations in scope of `φ(f)`/the certificate.
  **2026-12-23 correction (D2, TLS):** `find_thread_local` is a stack-abort site in
  `Machine.antt`, but this backend does not allocate at first use: `main` reads the
  executable's static copy with `r14 = 0` (`thread.rt:155–156`), and a spawned thread's copy
  is part of its region's `locals_size` at thread start (`thread.rt:349–369, 405–418`).
  Charge TLS to startup/`locals_size`, not to `φ(f)`.

- `Limit.antt:44–54`: `DoesOnly` checks requests, panics, and `runs_out_of_heap` only. The
  comment says verbatim: *"It may still run out of stack or of room for tables, or use a type
  with no layout."* A `limit` cannot ban a stack abort.

- `Fold.antt:68,83–87`: `Allows _ _ = Unit {0}` (reserve ops cannot be banned by `only`), and
  `MayAbort _ _ = Unit` for anything but `user_abort`/`heap_overflow`. So the triple `Fold`
  has no way to say "must not run out of stack" — a new judgment or field is required; the
  existing `limit` machinery cannot be extended by just adding a row.

- `THREAT_MODEL_DETAILS.md:21–27`: *"The compiler's theorem also allows a stack overflow at
  any call, even when the stack has room. So an executable that reports one at once satisfies
  it. There is no way to state or prove a program's stack requirements."* And line 23 gives
  the concrete scale: *"At O3, some short programs overflow at a recursion depth of about 100
  ... and one local array of 5 MB can overflow. In a dev build, a frame grows with its
  function's length."* This is the empirical seed for E2 and for the cost-model motivation.

### 1.2 Changes the brief needs before writing the paper

1. **`table_overflow` is the same escape hatch; `total` is still vacuous without a table
   budget.** `AbortKind` has five constructors (`Syntax.antt`); `MayEndAs` accepts all four
   non-panic aborts. `reserve for_tables` is emitted at every generic entry and before
   `with_witness`/generic `dyn` methods (`semantics/README.md:77`). A total claim of a generic
   program can be discharged vacuously by `table_overflow` alone even after RQ1 closes the
   stack path. `type_overflow` likewise. **Therefore:**
   - Corollary 1 must be phrased *"no program can discharge `total`/`never_panics` via a
     permitted **stack** overflow"*, not as removal of all vacuity.
   - Theorem 1 must either (a) take budgets for tables/heap and rule out panic, or (b) explicitly
     list `heap_overflow`, `table_overflow`, `type_overflow`, and permitted `user_abort`
     (`may_panic = true`) as residual channels in the precondition ledger and in §8, and state
     that total non-vacuity / "exists a completed run" holds only when none of them is reachable.
     `MayEndAs` at `Guarantee.antt:68–71` gives all of these `Unit`/may_panic.
   - `E2`'s "all lose verdict" must be scoped the same way, or generic witnesses will keep a
     vacuous verdict via tables and look like a failure of the scheme.
   - `RuntimeConfig.table_space` is *"loaded with the file, so no theorem uses it"*
     (`Budget.antt:29`) — the table room is not modelled by any current theorem; don't imply
     P3.1 closes it.

2. **`never_panics` is orthogonal to stack, keep them separate.** `may_panic=false` only
   removes `user_abort` (`MayEndAs` line 68); stack/table/type aborts still satisfy
   `ensures`. The "no free abort" framing should say `total` and any abort-dependent
   `ensures`, including `never_panics` programs whose only proof path is an abort.

### 1.3 `total` = every fair run halts; an abort is halting

3. **`total` = every fair run halts; an abort is halting.** `Guarantee.antt:127–128`
   (`terminates`) and `IsFair`/`Terminates` treat `halted` as an ending. The current logic
   cannot express "there exists a run that returns" (`IsCorrect.starts` only gives a start).
   That is why the new corollary "at least one completed run exists" is genuinely new, and
   why it needs an extra premise: a fair run must exist from the start state (fairness is a
   property of runs; it is not automatic). Put "the environment supplies at least one fair
   run" in the ledger or derive it from the CLAIM.md fairness premises. Resolved (no):
   `Fairness.antt:90–100` defines `NeverHalts` as all states `running` and `Terminates` as
   `(run) → Starts ... → Assumed run → ¬ (NeverHalts run)` — universal over runs, no existence.
   §9 and `proof-obligations.md:23` state this as fact.

### 1.4 The theorem must be consistent with `MeetsClaim`'s treatment of external kills

4. **The theorem must be consistent with `MeetsClaim`'s treatment of external kills.**
   `DETAILS.md:111–113`: a killed process keeps `always` and the limit, but `ensures` says
   nothing of it. The brief's "every fair run of E on x ... ends with `ensures`" is too
   strong if "fair run" includes externally `SIGKILL`ed runs. Restate: every fair run that
   is not killed by an external fatal signal has the same outcome as a MIR run and satisfies
   `ensures`; killed runs satisfy only what `MeetsClaim` already gives them.

### 1.5 Handshake-failure path

5. **Handshake-failure path.** The plan says a failed `RLIMIT_STACK` check *"exits with a
   distinct status before verified `main`"*. Then it is a run of `E` that does not go through
   `main` and does not satisfy an arbitrary `ensures` (unless the user's `ensures` happens to
   accept that status). The theorem as written is conditional on "handshake succeeded"
   (ledger iii), which is right; but then:
   - the non-vacuity statement must quantify over inputs *and environments* satisfying the
     resource premise (RLIMIT, memory, no overcommit refusal), not just `x ⊨ requires`;
   - the verified build's `IsBuiltFrom`-style theorem must still list the handshake-failure
     run as a legitimate executable run, and the contract system must say what it claims on
     it. The paper position (design-decisions D2, option H1): the root claim `K` is *not
     claimed* for runs whose preamble refuses; the theorem/`MeetsClaim_φ` is conditioned on
     `Handshake_ok`, and the refusal is an explicit pre-main launch-failure outcome `H_fail`
     (not a reserved numeric code; `main` may return any `u8`). Relying only on `ensures`
     rejecting `H_fail` is not enough (it would still falsify unconditional `meets` and every
     `u8` is a legal return). L3 owns the composition detail.

### 1.6 The claimed room, not just `RLIMIT_STACK`, is the resource premise

6. **The claimed room, not just `RLIMIT_STACK`, is the resource premise.** `DETAILS.md:105`:
   *"Under `ulimit -v` or strict overcommit, what ours claims is lost to the heap."* `CLAIM.md` L13
   says "at the start the stack is within its limit" (sentence at `CLAIM.md:264`; `:262` is the
   L13 header); L18 handles growth and `pagingError`
   when the stack cannot grow other than for `RLIMIT_STACK` or a mapping below it. The runtime
   caps `RLIMIT_STACK` by memory/swap and halves on refusal (`runtime-notes.md` §1–§2), so the
   ledger needs: **effective claimed room after `claim_stack` ≥ `B + E_rt + E_sig`**
   (2026-12-23 corrected algebra in item 8 below: `S0 − r15 ≥ B + 16 + E_sig`, equivalently
   `S0 − C ≥ B + reserve + 16 + E_sig`),
   `RLIMIT_AS`/commit/overcommit/RAM+swap covering `B` bytes (plus statics/tables, or accept
   only runs where Linux can bring in pages / is not killed externally), and no other process
   lowering the limit (`CLAIM.md` U7 at line 200 lists changing the stack limit as an outside act).

### 1.7 Stack-clash probes and the signal window

7. **Stack-clash probes were proposed as a program duty; the real residual is the signal
   window.** Searching CLAIM.md for guard/probe finds: L13 guard pages below `mmap_base`, L18
   `probeReadable` for syscalls, and L20's `uses no ENTER with nesting` — none is a
   stack-clash probe rule for large `sub rsp`. The 2026-12-20 wording asked for any
   straight-line `rsp` decrease `≥ 4096` to be decomposed into page-checked touches, or the
   checker rejects. **2026-12-23 correction (D3, source verification):** `claim_stack`'s probe
   grows the stack VMA to the lowest claimed page (`Mapping/Claim.antt:4`;
   `X86User/Linux/Mm/Stack.antt:108–113` gains the whole gap), so every access in
   `[r15, entry_rsp]` is mapped once the handshake succeeds; the page-touch rule applied
   literally would reject the current backend's normal prologue (`prologue.rt:87–90`) and
   dynamic allocations. `L2.probe` therefore has two parts: (i) every compiled access is
   within `[r15, entry_rsp]` (from `L2.rsp`/`L2.abi` and the frame bound); (ii) any `rsp`
   decrease executed before its `r15` check is at most `reserve`, or is test-first. The
   move-first sites — the real residual — are `MakeRoom` (`call.rt:198–206`, `Call.antt:42–48`)
   and thunk `OpenFrame` (`thunks.rt:226–253`, `Prologue.antt:149–155`), which belong in
   `L2.sig`/`E_sig`. Newly listed stack sites for the certificate/`H_dynstack` ledger: dynamic
   `with_storage` (`statement/storage.rt:169–192`), open-type local (`prologue.rt:282–292`),
   witness pool (`generic/pools.rt:271–291`), `trap_for` (`statement.rt:654–662`), child
   unmap/no-handler window (`thread.rt:314–338`), 16-byte helpers (`report.rt:27–31`,
   `futex.rt:71–73`), and the existing per-thread frame carrier
   `function/src/Frames.antt:15–29` (reusable for `H_dynstack`).

### 1.8 `RuntimeConfig.stack_size` is the thread default, not the root budget

8. **`RuntimeConfig.stack_size` is the thread default, not the root budget.**
   `Budget.antt:26–31`: `stack_size` is *"the default for a thread"*; `DETAILS.md:11`:
   "`ulimit -s` sets `stack_size`. The compiler's default applies only if the limit is above
   about 21 TiB ... `main` runs on Linux's own stack. Ours claims the limit ... Then its
   other threads get the default." **2026-12-23 wording refinement (D13):** `stack_size` is
   the thread default and the main path's requested/default size: after `config_at` it is
   `stack_size_at launch defaults.stack_size`; `pick_most` puts it in `r13`; `pick_sizes` uses
   it as the `getrlimit`-failure fallback and as the floor for the memory cap. It is not
   spawn-only and still not the root budget: add `main_stack_budget` to the build/runtime
   metadata; `E_rt` is the extra runtime reserve/room, not `config.stack_size`.

   **Grounded startup (replaces earlier [check]):** `runtime-notes.md` §1–§2; the runtime
   already emits `sysinfo`, `getrlimit(RLIMIT_STACK)`, and probes its stack with
   `rt_sigprocmask(3, rbx, 0, 8)` in `launch::claim_stack`, halving on refusal, before
   setting `r15 = claimed_bottom + reserve` (`reserve = 4112` for the verified `Starter::Linux` build) and calling `main` through
   `main_thunk.rt` (`Sub rsp,8; Cmp rsp,r15; JumpIf Less -> Runtime::Overflow; ...; Jump
   main`). `exit_group` is already emitted after `main`. So the handshake is **not new
   syscall plumbing**: it extends the existing `claim_stack` protocol with an explicit
   `B_root + E_rt + E_sig` comparison. Caveats: (a) the raw `RLIMIT_STACK` is capped by memory/swap
   (`pick_most`) and halved by `claim_stack` on refusal, so the check must use the
   *effective claimed room* (after `claim_stack`, before `run_main`), not only the raw
   `[rsi]` limit; (b) `claim_stack` failure currently jumps to `Runtime::Overflow`
   (`0xcc 0x0f 0x0b` → SIGTRAP/SIGILL), so a distinct `H_fail` exit must be added; (c) `E_rt`
   accounting: `reserve = 4112` for the verified `Starter::Linux` build (`hosted_reserve` can
   return larger with `--foreign-stack`, `program.rt:30–43`) already has room for `stack_bytes`
   and a return address, or for two words and the vDSO clock page (`Reserve.antt:18–22`), so do
   not add vDSO 4088 on top of it; runtime helper room below `r15` (≤16 bytes, or a page
   for a clock, `lib.rt:7–8`) is also covered by this `reserve`. **2026-12-23 correction (D1,
   double count):** `ENTRY_BYTES = 16` is the whole entry overhead — `Call main` pushes 8 and
   the thunk's `Sub rsp,8` subtracts 8 — so do not list "thunk 8" and `ENTRY_BYTES 16`
   separately (that sums to 24). `reserve` is below `r15`: with `S0` = `rsp` at the handshake
   point, `C` = claimed bottom page (`r13`), `r15 = C + reserve`, the corrected algebra is
   `S0 − r15 ≥ B_root + 16 + E_sig` (room `S0 − r15`, `E_rt = ENTRY_BYTES`) or equivalently
   `S0 − C ≥ B_root + reserve + 16 + E_sig` (room `S0 − C`, `E_rt = reserve + ENTRY_BYTES`).
   Initial slack `BYTES_ABOVE_PATH = 9216` sits above the verified `main` entry `rsp`. All calls are
   already in `IsAlwaysNeeded` (`Executable.antt:118–121`, `DETAILS.md:66`), so no new syscall
   permission is needed. The existing `r15` checks at prologue/routine calls are a second
   line of defence but are **not** a substitute for the L2 certificate (runtime checks, not
   the theorem).

### 1.9 Signal envelope

9. **Signal envelope.** The model's `Settings.usual.vdsoStack` is **256** (valid only requires
   `vdsoStack + 8 ≤ pageBytes`; `X86User/Linux/Settings.antt:54,65`), distinct from the
   compiler's assumption that the real vDSO `__vdso_clock_gettime` uses at most **4088** caller
   bytes (`DETAILS.md:46`: "uses at most 4088 bytes of its caller's stack"; `CLAIM.md` L11 at
   line 258 names `Settings.vdsoStack` without fixing 4088). Runtime `reserve = 4112` (verified `Starter::Linux`) already
   covers the vDSO page (`Reserve.antt:18–22`), so count it once through `reserve` rather than
   adding 4088 separately. L12 says *"the size of stacks for handlers is not checked strictly"*;
   `DETAILS.md:49–57` enumerates the inherited signal restrictions. `E_sig` is a new
   quantity the model has no current bound for. Define it as the worst-case kernel-written
   signal frame + handler frame for subscribed signals, include it in `B_root + E_rt + E_sig`,
   and require handlers to be certified too (or excluded from the subset for M1/paper 1). The
   plan already puts SIGALTSTACK and unbounded nesting out; consistent. **2026-12-23 addition
   (D3/d.7):** `thread.rt:314–338` makes a child unmap its own stack before exit and assumes no
   signal has a handler; `E_sig` must exclude user handlers entirely or include that window.

### 1.10 Residual aborts remain

10. **`alloc`/heap/type aborts remain; the ledger's "residual abort channels" is the place
    for all of them.** `semantics/README.md:79`: five kinds. RQ1 closes one. Say so plainly
    in the abstract; reviewers will look for it.

### 1.11 No constant numeral budget for recursion

11. **A function contract cannot in general carry a single numeral budget for recursive
    functions.** A fixed `b_f` satisfies `b_f ≥ φ(f) + b_f` only if `φ(f)=0`; unbounded-depth
    recursion has no constant bound independent of input. Budgets on ordinary functions are
    either input-dependent or allowance-indexed. The plan's "canonical stack budget component
    on a function's contract" should be specified as an allowance-indexed (dependent) clause
    or a predicate `needs_f : ℕ → Prop` (see §4.2). This is the main E10 design issue.

### 1.12 AnTT wrap history

12. **AnTT wrap history.** `THREAT_MODEL_DETAILS.md:385`: two soundness failures were 32-bit
    overflows in AnTT. All budget arithmetic in `⊢_res` must be checked `ℕ` arithmetic with
    explicit `w ≤ n` side conditions before `n − w`; no unguarded truncated subtraction in
    statements. The small checker's integer arithmetic should be proof-carrying or range-
    bounded for the same reason.

---

## 2. Formal counterexample (vacuous `total`)

### 2.1 The general witness

Let compilation produce `E`, and let the compiled frame cost of `main` be `F` (what the
certificate would call `φ(main)`), with an execution environment whose usable main stack is
`L < F + E_rt` (standard `RLIMIT_STACK`, say 8 MiB, against a 1 GiB frame).

Take the MIR program `p` whose `main` body is just `ret 0` (no calls) and is compiled with a
local of a huge static type so that `reserve for_frame` asks for `F > L`. Claim:

```
K = { always = λ _. ⊤
    ; ensures = λ s _. s = 0
    ; may_panic = false
    ; total = some usual_assumptions
    ; detaches = false
    ; limit = none }
```

The claim is **not** `ensures false` — it is an ordinary `ensures status = 0; #[total]`.
(Surface mirror: `let _big = [0u8; 16_777_216]; 0` in a `#[total] fn main() -> u8
ensures { result ≡ 0 }`; `THREAT_MODEL_DETAILS.md:23` reports a 5 MB local overflows in
practice while the largest local in `tests/programs` is 8 KiB; `witness-notes.md` has exact
syntax anchors and a recursion variant. The array witness is marked `[check]` until
compiled — whether the unused local survives DCE must be tested, hence keep it live.)

### 2.2 Why the current guarantee is met

MIR semantics (as in `Guarantee.antt`/`Machine.antt`):

- `IsCorrect.starts` holds if the input fits memory (`guarantees/README.md:36`).
- `ends_well`: every `MayEnd` outcome is either `returned 0` (so `MayEndAs` runs `ensures 0`
  and it holds) or `aborted stack_overflow` (so `MayEndAs = Unit` — it holds for any
  `ensures`). No other outcome is reachable from `ret 0` after entry.
- `terminates`: every fair run takes at most the entry `reserve for_frame` step (either
  `exhausts` or `reserves`) and then `ret`, so all fair runs halt; `Terminates` holds.
- `always`, `keeps_limit` (`none`), `threads_return` are trivial/absent.

So `IsVerified` can hold. In the compiled executable, the first prologue check compares the
lowered `rsp` against `r15` before any touch (`Codegen.antt:57–67`, `prologue.rt:87–90`);
it jumps to `Runtime::Overflow` (`0xcc 0x0f 0x0b` → `SIGTRAP` → `overflowed`,
`Observe.antt:301–307`). The executable-level statement is `MeetsClaim`/`KeepsClaim`
(`Claim.antt:52–57` `KeepsClaim`, `:59–97` `RunsWell`, `:102–116` `MeetsClaim`), not the
MIR-level `MayEndAs` equation: `KeepsClaim` forbids `crashed`
(`has_not_crashed`) and demands `ensures` only of `exited code` (`Claim.antt:56`). So the
overflow run is `overflowed`, not `exited`, and the contract has no `ensures` demand on it —
that is how an executable that reports an overflow at once satisfies the claim. That matches
`THREAT_MODEL_DETAILS.md:21`: an executable that reports an overflow at once satisfies it.
(Do not call a stack-growth fault "Unit/unclaimed": a `crashed` status is forbidden, and the
MIR `MayEndAs _ (aborted _) _ = Unit` is a different layer from `MeetsClaim`.)

This witness is stronger than "endless recursion": the MIR program genuinely terminates
and returns `0` on its non-aborting runs; the compiled artifact makes no progress at all.

### 2.3 What `⊢_res` does to it

Instrumented MIR (`Runs_B` below) sees `used = φ(main) = F` at entry. If `B < F` the step is
`StackFault`; `Keep^B_K` fails and there is no derivation. If `B ≥ F` a genuine proof exists,
but then the handshake requires an environment whose **effective claimed room after
`claim_stack`** is at least `B + E_rt + E_sig` (`runtime-notes.md` §2; 2026-12-23 corrected
algebra: `S0 − r15 ≥ B + 16 + E_sig`, or `S0 − C ≥ B + reserve + 16 + E_sig`, §1.8 item 8), and in the original 8 MiB
environment the preamble exits via `exit_group(H_fail)` instead of
running `main`. Under the H1 convention of §1.5 the old vacuous verdict is gone. The program is not rejected for all budgets: it is rejected for
every budget that is actually smaller than its frame, and for larger budgets the runtime
refuses to pretend the stack exists. That is the intended behaviour; say it that way.

### 2.4 Smallest possible statement (for the paper)

If the paper wants a syntax-free witness at the model level, state it over the *abstract*
machine: there is a MIR program `p₀` with a single `reserve for_frame` step before `ret`,
and a compilation `E` with `φ_E(main) > L`; then `IsBuiltFrom(p₀,E)` holds and
`MeetsClaim(E,K)` holds for every `K` with `K.ensures` arbitrary, while no compiled run
returns. This avoids any syntax dispute while preserving the point.

---

## 3. Instrumented MIR stack semantics (sketch)

Keep the trusted `Machine.antt` untouched. Define a new layer (name for M1:
`StackMachine`; no trusted-definition edits) parameterized by a weight table
`w : FunctionId → ℕ`, where `w(f)` is the logic-side table later forced to agree with the
certificate's `φ(f)` by `IsBuiltFrom_φ`.

### 3.1 Instrumented state

A `StackThread` is `(thread : Thread, frames : List ActiveFrame, used : ℕ)` where
`ActiveFrame = (id : FunctionId) × (weight : ℕ)`; head is the currently executing
invocation. Define `used = Σ weight` over `frames` (or keep it as a ghost field with an
invariant `used ≡ sum frames`; keeping it separate makes the fault condition explicit).

Rules, mirroring `Thread.antt:29–47` and `Machine.antt:79–150`:

- **call step** (`calls`, entering `g`): requires `used + w(g) ≤ B`; next state pushes
  `(g, w(g))` with `used' = used + w(g)`. If `used + w(g) > B`, the step is
  `StackFault` instead of a MIR step.
- **return step** (`returns`): pops head; `used' = used − w(head)`. (Arithmetic is `ℕ`
  with `w(head) ≤ used` from the invariant.)
- **reserves/`allocate_stack`/`find_thread_local` steps**: no change to `used`; the MIR
  stack-exhaust `exhausts` rule is *disabled* at `reserve for_frame`, `reserve (for_scope _)`,
  `allocate_stack`, `find_thread_local`. For `for_scope`/`allocate_stack` the room is covered
  by the invocation's weight (cumulative obligation). **2026-12-23 correction (D2):**
  `find_thread_local` is not a per-call frame charge in this backend — `main` uses the static
  copy with `r14 = 0`, and a spawned thread's copy is charged through `locals_size`/
  `thread_overhead` at thread start, not through `φ(f)`.
  `reserve for_tables` keeps `table_overflow` (residual, out of L1 claim).
- **ordinary steps** (`chooses`, `reserves`, calls onto the world, atomics, faults): unchanged;
  `used` and `frames` unchanged.
- **spawn**: no rule in the subset. Define `Runs_B(p,x)` over MIR programs that never reach a
  `spawn` node (sequential subset side condition). If a program spawns, the statement does
  not apply (P3.4).
- **initial state**: thread 0 starts at `new_thread (main_call main)`; the first `calls` step
  pushes `w(main)`, so `StackFault` is possible before `main` executes.

`Runs_B(p,x)` is the set of fair runs of this decorated machine starting from input `x`
(`x ⊨ requires`), with downward-closed steps carrying a tag; a `StackFault` is a terminal
decorated outcome, distinct from all `Outcome` constructors.

*Simulation obligation (part of L1's setup):* erasing `frames/used` and deleting
`StackFault` from a decorated run gives a run of the original MIR machine that takes no
stack-exhaust step (`exhausts` with `stack_overflow`). This ties the new semantics to the
trusted one without changing it. Probe: `runs_out` at the four stack sites is static, not
capacity-based (`Machine.antt:58–64`), so "erasing StackFault" must drop those exhaust steps,
not map them to MIR `exhausts`.

### 3.2 `Keep^B_K`

Paper-ready:

```
Keep^B_K(p)  ≡  ∀ x. x ⊨ requires(p) → ∀ r ∈ Runs_B(p,x).
    NoStackFault(r)
  ∧ NoStackAbort(r)                       -- no halted (aborted stack_overflow) outcome
  ∧ Effects(r) ⊆ Allowed(K)               -- (defined in M1/outline; calls, aborts per K)
  ∧ (∀ o tr. Ends(r,o,tr) → MayEndAs K o tr)
  ∧ (K.total = some A  →  NonKilledFairHalts(r))
  ∧ (K.total = none    →  Returns(r) → Ends(r) ⊨ ensures(K))
```

`NoStackAbort` is essential: a program with an explicit `abort stack_overflow` statement
(`Syntax.antt`/`Denotation.antt:240`) reaches `ending → halted (aborted stack_overflow)`
(`Machine.antt:53`), passes `NoStackFault`, and `MayEndAs _ (aborted _) _ = Unit` would accept
it. `Keep^B` forbids that outcome outright; Corollary 1 covers it. `NonKilledFairHalts` drops
only external-fatal-signal runs per §1.4. `StackFault`/`aborted stack_overflow` are not
`⊨ ensures` cases. `K.total = some A` only says halting for fair non-killed runs; a residual
abort still counts as halted, so "completed run" needs `NoResidualAbort(K,p)` (§4.3).

`Runs_B` is over the sequential subset; for `K.total = some _` the fairness premise is the
one in `Claim.total` (`Meets`). Only `total` + `NoStackFault` + `NoStackAbort` + absence of
residual aborts + existence of a fair run gives a completed run.

### 3.3 `⊢_res p : K@B`

A judgment of a new resource-extended triple logic, symbolic in `w` with side conditions
`Side(w, B, params)`. Its rules only need to be fixed for M1 (§5); the shape proposed for
the paper is in §4.2. Semantics: L1 proves `⊢_res^w p : K@B → Keep^B_K(p)`; instantiation
at `φ` under `TableAgree(φ,w,p)` and `Side(φ,B,params)` is L1.instantiate.

---

## 4. Paper-ready notation

### 4.1 `IsBuiltFrom_φ`

Let `E` be the final ELF image (`file_of bytes` in `Program.antt:84,88`; the `IsBuiltFrom`
record is `:78–88`), `w : FunctionId → ℕ` the logic's symbolic weight table, and
`φ : FunctionId → ℕ` the concrete table decoded by the untrusted analyzer from `E`'s
certificate (canonical serialization from P0). A stack certificate is a pair `(π, ρ)` where:

- `π` gives per-PC/range invariants: for each function `f` and each program point `pc` in
  `f`, an entry-relative stack-offset interval `[lo(pc), hi(pc)]` (bytes below entry
  `rsp`; a singleton where exact `rsp` is required) decoded from the x86 subset and checked
  flow-sensitively over successor edges; `φ(f)` bounds the frame's offsets and all
  `[rsp±disp]`/red-zone accesses/touches, not merely `max hi` of an interval.
- `ρ` is the call-site target map: for each indirect call site, a finite superset of
  admissible targets, closed over address-taken functions, `dyn`/vtable tables and function
  pointers; the set must cover everything the MIR program can put there (proved by the
  existing `IsBuiltFrom` relation's table/code correspondence, not by the untrusted
  analyzer).
- probe obligations (2026-12-23 corrected, §1.7): (i) in-span — every compiled access
  in `[r15, entry_rsp]`; (ii) pre-check window — any `rsp` decrease before its `r15` check is
  ≤ `reserve` or test-first (`MakeRoom`, `OpenFrame`). A page-touch decomposition for any
  straight-line `rsp` delta `≥ 4096` is a toy/defence-in-depth rule, not the current backend
  requirement; malformed or absent proof rejects.
- a final function-boundary condition: `∀ g`, `g`'s use within its body ≤ `φ(g)` and no
  path enters `g` without `rsp` at the canonical entry offset (ABI).
- `ρ` gives the worst-case callee weight at each call; the logic's `φ` is shared, and
  `φ(g)` for a `dyn` call site is the max over its possible targets.

With `V(φ, E, π, ρ)` the decoded relation computed by the small checker:

```
IsBuiltFrom_φ(p, E, w, B)  ≡  IsBuiltFrom(...)(p, E)
                             ∧  ∃ φ π ρ.  V(φ, E, π, ρ)  ∧  TableAgree(φ, w, p)
                             ∧  Handshake_code(E, B)
```

`V` is a decidable check on the final bytes; the analyzer that proposes `(π,ρ)` is untrusted.
`TableAgree(φ, w, p)` is the single bridge relation: `w` is the logic's symbolic table,
`φ` is the concrete table decoded from the certificate, and the relation says they agree on
every reachable function/entry of `p` and that the domains cover `p`. The logic proof is
symbolic in `w` (side conditions `Side(w, B, params)`, first-actions §4.3 / design D5); at
build time `Side(φ, B, params)` is checked in closed arithmetic under `requires`, not assumed
from `w`. (See `proof-obligations.md` for the domain/entry conventions.)

*Paper delta to state explicitly:* the existing `IsBuiltFrom` is a `Type 1` record with
`meets : ...` and `is_compiled : ...` (`Program.antt:78–88`; `meets` 82–84, `is_compiled`
86–88); we add `StackCert` as a new
relation/theorem, not by editing that record, so the existing theorem and its trusted
statement stay valid. The prover/checker executable is part of the trusted base in the
same sense as the compiler binary (`THREAT_MODEL.md:25–26`); "proved" refers to its source
theorem. Say so in §8.

### 4.2 Budget-indexed contracts (the E10 point)

A per-function *numeral* `b_f` cannot type unbounded recursion (§1.11). Use a ghost
allowance:

```
Allow(n)        -- linear single-owner ghost cell holding n unused stack bytes on the thread
call g rule:    { Allow(m) } call g { Allow(m) }   side condition  w(g) ≤ m
                callee body is verified at Allow(m − w(g)) after entry
return:         the caller's saved Allow(m) is restored by the call rule's conclusion
                (machine rsp unwinds); there is NO standalone Allow(k) ⊩ Allow(l) law for l > k
```

The call rule takes `m` and `g` from the call expression and ties spend and restoration to
the same `m, w(g)`; exposing a free entailment `Allow (n − φ) ⊩ Allow n` would let any
`Allow k` become `Allow(k + φ)` (budget inflation). Spend is `m → m − w(g)`; restoration
is only the call rule's conclusion after the callee returns, never a re-usable entailment.
The contract of `f` in `Logic` (`Rule.antt:65–74`: `Ghost`, `fold`, `pre`, `post`) carries
the allowance variable; the algebra is `ℕ` with `m − w(g)` guarded by `w(g) ≤ m`. For
recursion, the callee ghost is instantiated at `m − w(g)` (and the measure in `Fold.measure`
still proves termination; a `w(g) = 0` recursive call needs the measure alone). For a
concrete contract a function may expose the minimal safe allowance when it is a closed
expression of its parameters; otherwise it exposes the allowance-indexed clause. Call sites
then receive obligations in closed arithmetic (P0 canonical syntax; see D5/D6 for weight
symbols).

*Why not `sep.Cost` or futex `credit`:* `Cost = Measure → Measure`
(`triples/src/Measure.antt:61`, `sep/src/Cost.antt`) is the termination measure passed to
generic callees, not a byte count; `Milestones.credit : ℕ → Assertion` is a linear
permission spent on a futex milestone, not an arithmetic account. A new `Allow` algebra is
therefore part of M1; this is not a reuse of existing credits. Good news: the `Leading`
least-fold (`Leading.antt:46–71`) and `Rule`'s ghost contracts give a place to hang it
without changing the machine semantics.

### 4.3 Theorem 1 (restated, consistent with §1.3–1.6)

> **Theorem 1 (Stack-Bounded Totality).** Let `p` be a sequential MIR program (no reachable
> `spawn`), `K` a claim with `total = some A`, `B` a root budget, `E` the final executable,
> `w` the logic's symbolic weight table, and `φ` the concrete table decoded from the
> certificate. Assume:
> (i) `⊢_res^w p : K@B` with side conditions `Side(w, B, params)` proved symbolically;
> (ii) `IsBuiltFrom_φ(p, E, w, B)` (valid certificate for `E`, `TableAgree(φ, w, p)`,
>      `Handshake_code(E, B)`);
> (iii) **build condition:** `Side(φ, B, params)` holds for every input `x ⊨ requires`;
> (iv) **Precondition ledger** (environment and model): the x86-64-v3 / Linux 6.18 model
>     `CLAIM.md` holds; `main` runs on Linux's stack; the **effective claimed room after
>     `claim_stack`** is `≥ B + E_rt + E_sig` (2026-12-23 corrected algebra: `S0 − r15 ≥ B + 16 + E_sig`, equivalently `S0 − C ≥ B + reserve + 16 + E_sig`); `RLIMIT_AS`/commit/RAM+swap covers `B` bytes
>     and the statics/tables; no other process changes the limit; Linux grows the stack on
>     touch within the limit; the probe obligations of (ii) hold (§1.7: in-span +
>     pre-check window); the vDSO is bounded by
>     `DETAILS.md:46` (4088, covered by `reserve`) and `E_sig` bounds delivered handler
>     frames; the inherited signal regime of `DETAILS.md:49–65` holds (no `sigaltstack`, no
>     unbounded nesting); no debugger/tracer/special files; no foreign code; a fair
>     non-killed run exists; the preamble handshake succeeds.
>
> Then for every `x ⊨ requires` whose environment satisfies (iv), every fair run of `E` on
> `x` that is not killed by an external fatal signal:
> 1. makes the same system calls as a matching run in `Runs_B(p,x)`;
> 2. never takes a `StackFault` and never ends `aborted stack_overflow`;
> 3. if `K` is total (and after the stack is safe), the run ends with `ensures`; if `K` is
>    partial, every returning/exiting run satisfies `ensures`. A `total` run may still end
>    in a residual non-stack abort (`heap_overflow`, `table_overflow`, `type_overflow`, or a
>    permitted `user_abort` when `may_panic = true`) and satisfy `ensures` vacuously; this is
>    not a completed run.
> Consequently, if in addition `NoResidualAbort(K,p)` holds (no reachable `heap_overflow`,
> `table_overflow`, `type_overflow`, and `may_panic = false`/no permitted `user_abort`) and
> (iv) supplies a fair non-killed run, every such run ends `exited` with `ensures`, so at
> least one completed run exists.

> **Corollary 1 (escape hatch removed, stack-scoped).** No `total` / non-panic `ensures`
> proof whose only discharge on some run is a stack abort — including an explicit MIR
> `abort stack_overflow` — has a `⊢_res` derivation for any `B`: `Keep^B_K` forbids both
> `StackFault` and `halted (aborted stack_overflow)`. `heap_overflow`, `table_overflow`,
> `type_overflow`, and permitted `user_abort` are not covered.
> Monotonicity: `⊢_res^w p : K@B` ⇒ `B' ≥ B`... **[check]** direction and rules
> (`Allow(n)` weakening needs an explicit rule; do not assert until an entailment is stated).

> **Corollary 2 (scope).** Non-vacuity of *progress* requires: satisfiable `requires`, a
> resource-feasible environment (iv) with a fair non-killed run, **`K.total = some A`**, and
> **`NoResidualAbort(K,p)`** (no heap/table/type abort, `may_panic = false`/no permitted
> `user_abort`). Without `NoResidualAbort`, `total` still allows a vacuous residual abort.
> Specification consistency (`requires { ⊥ }`) is out of scope.

**L1/L2/L3 split:**

- L1: instrumented machine soundness (`⊢_res ⇒ Keep^B`) by induction on decorated runs with
  the `Allow` ghost invariant; simulation to MIR steps.
- L2: certificate soundness (`V` + `TableAgree` ⇒ any machine run of an invocation of `g`
  uses at most `φ(g)`; probes; indirect targets cover all reachable ones; vDSO/signal
  envelope; includes the proof of the checker source). This is where the x86/Linux model
  work lands (`compiler/backend/refinement/x86`, `linux` lemmas).
- L3: compose with `IsBuiltFrom.meets`/`is_compiled` (`Program.antt:78–88`), including the
  handshake's pre-`main` exit and the killed-run convention (§1.4–1.5).

---

## 5. M1 kill-gate: tiny-subset specification

Purpose: prove the *shape* of L1+L2+L3 in AnTT for a toy before any analyzer exists. Time box
4–6 months; 2–3 people fluent in Rattle/AnTT.

### 5.1 Subset (syntax, claim, certificate)

> **2026-12-23 correction (F-12):** this §5.1 is a superseded pre-M1 sketch; see
> `m1-killgate.md` §1/§4 for the delivered design. P0–P3 use six ids `0..5` (`main`, `f`,
> `loop`, `rec`, `g1`, `g2`), and `Instr` has 11 constructors (`nop`, `push`, `pop`, `sub`,
> `add`, `touch`, `call_direct`, `call_indirect`, `jmp`, `jcc`, `ret`) with no `mov` /
> `[rsp+off]` instruction; assembly is given as `List Instr`. The text below is kept as the
> original sketch.

- **Programs:** one `main() -> u8`; monomorphic functions only (no `for_tables`, no
  `with_witness`, no `dyn`; one indirect call via a two-entry static fn-ptr table is the
  only indirect construct). No heap, syscalls, threads, `asm`, foreign code, panics.
  Static, statically-sized frames; no dynamic `for_scope`/`allocate_stack` (or one with a
  fixed literal size only).
- **Abstract MIR tree:** `Node (Op ⊕ Call) Value` exactly as `Thread.antt:14–24`
  (`choose`, `op`, `ret`, `call`), `reserve` room variants, and the arithmetic/conditions
  needed to make a loop and a decreasing recursion.
- **Claim:** `K = { always = ⊤; ensures = λ s tsp. s = 0; may_panic = false; total = some
  usual_assumptions; detaches = false; limit = none }`; root budget `B : ℕ` arbitrary /
  universally quantified.
- **Weight table:** `φ : FunctionId → ℕ` with **three** concrete functions, e.g.
  `φ(main)=64, φ(loop)=48, φ(rec)=32` bytes; the M1 fixed-weight special case where
  `TableAgree(φ, w, p)` holds with `w := φ` (symbolic `w` is L3).
- **Certificate/machine (L2 toy):** a 15–25 instruction mini-assembly (push/pop, `sub rsp
  imm`, `add rsp imm`, `mov [rsp+off]`, `call`, `ret`, one indirect `call rax`, a `cmp/jcc`),
  a per-PC `rsp` offset invariant, a probe rule for `imm ≥ 4096`, and a `Valid` predicate.
  No decoder/ELF; assembly is given as bytes/instructions. (Full x86 comes in post-gate M2.)

### 5.2 Cases (all checked, plus negatives)

| Case | Shape | What it exercises | Expected |
|---|---|---|---|
| P0 | `main` calls `f` once | call pushes `φ(f)`; `Allow` spend/restore | derived if `B ≥ 64+32`; rejected if `B=32` |
| P1 | loop with constant frame | no weight lost across iterations; `Leading`/measure | derived, allowance unchanged |
| P2 | `rec(x: u8)` decreasing on `x`: symbolic `x` | recursion with `Allow(n)` and measure; multiply `(x+1)·φ(rec)` in closed `ℕ` arithmetic | `B ≥ 64 + (x+1)·32` derived for stored `p.args = [int u8 (pos x)]`; below-threshold rejected; conditional only (2026-12-23 correction F-05: `P2_threshold_args`; no unconditional threshold over arbitrary `ResProof.args` in the pre-round-1 library; current universal threshold is in `m1-status.md`) |
| P3 | indirect call through 2-target table | target set closure; worst-case weight `max(φ(g1),φ(g2))` | derived; removing one target from the cert that is reachable rejects |
| N1 | negative certificate | `sub rsp 8192` without a probe; wrong per-PC offset; missing return offset | checker rejects |
| N2 | negative proof | missing `n ≥ φ(g)` side condition; underflow `n − φ(g)` unproven | typechecker rejects |

### 5.3 M1 deliverables (exit criteria)

1. `StackMachine` library: types, `Runs_B`, decorated steps, `StackFault`, projection lemma
   to `Machine.Step`. No new `axiom`. Checked by AnTT.
2. `Allow` ghost algebra + `⊢_res` rules: call, return, ordinary step, loop (least fold /
   measure), all four cases P0–P3 typecheck; N2 fails; closed arithmetic only.
3. `Keep^B` definition and L1 theorem `⊢_res p : K@B → Keep^B_K(p)` for the toy subset. (A
   precise mechanized proof, not a paper lemma.)
4. Toy `Valid` certificate + checker soundness `Valid φ cert → machine_uses(cert) ≤ φ`; N1
   rejects. This is L2's proof-shape on a machine small enough to finish.
5. Theorem 1 statement restricted to the toy (with handshake/ledger abstracted as named
   parameters), and a proof or an explicit list of the model lemmas L2/L3 will need.
6. A `docs/STACK-BOUNDED`-style machine-checked manifest of what is checked vs assumed
   (anticipating P3.5). In this repository the delivered artifact is the root `STACK-BOUNDED.md`
   (design target was `rattle/docs/STACK-BOUNDED.md`; F-22).

### 5.4 Kill/stop criterion

- If (1)–(4) cannot be completed in AnTT in the time box — especially if the least-fold /
  `Allow` algebra needs changes to trusted `semantics` definitions, or the arithmetic side
  conditions blow up in the fixed-point rules — **stop and rescope before building the
  analyzer**. The brief's M1 gate says this; make it mechanical: M1 is green only with
  items 1–4 checked and no `axiom` additions. Item 5 may be a detailed plan, per the brief;
  items 5–6 are reviewed artifacts, not part of green (2026-12-23 gate clarification matching
  `m1-killgate.md` §6).

---

## 6. AnTT feasibility read (before writing code)

| Need | Existing machinery | Gap to build in M1 |
|---|---|---|
| termination of recursive total fns | `Triples.Measure` tree; `Fold.measure`; `sep.Cost` | reuse as-is |
| call contracts with ghost params | `Rule.Logic.Ghost/pre/post` (`Rule.antt:65–74`); `Leading` | new ghost value/sort for `Allow n`; rule for spend at call |
| numeric stack credit | none: futex `credit` is a linear milestone permission (`Milestones.antt:44`), `Cost` is `Measure → Measure` | new `Allow : ℕ → Assertion`-like algebra with guarded subtraction and no duplication |
| "must not stack-abort" | `Fold.MayAbort` returns `Unit` for stack/table/type (`Fold.antt:83–87`); `Allows _ _ = Unit` (`:68`); `Limit.DoesOnly` lacks stack (`Limit.antt:44–54`) | new judgment / fold field; cannot piggyback on `limit` |
| MIR stack-exhaust model | `Machine.runs_out` static per node (no capacity) | separate `StackMachine`; projection lemma; do not edit trusted `Machine` |
| abstract frames | `function/src/Frames.antt` tracks a `List Frame` per thread for cache; not in MIR logic | structural carrier: `frames_after` (`:15–29`) is the exact step relation for call/ret/`allocate_stack`/`free_stack`/`for_scope`/`end_of_scope`, with no byte limit or `r15` check; reuse for `H_dynstack` rather than reinventing (2026-12-23) |
| machine-code stack checker | none in the extracted tree; `x86`/`assembly` lemmas exist for instruction subsets | toy in M1, real checker in post-gate M2 |
| arithmetic safety | `ℕ`/`omega`; AnTT had 32-bit wrap soundness bugs (`THREAT_MODEL_DETAILS.md:385`) | guarded subtraction; explicit overflow-free encodings; checker arithmetic bounded |
| manifest/findings | `THREAT_MODEL.md` known-holes style | P3.5 report; M1 starts the `STACK-BOUNDED` claim list |

Open decision: whether the toy's L2 checker soundness is proved inside Rattle/AnTT (source
verified like the backend) or is a trusted statement. The plan says proved; M1 should show
at least one nontrivial `Valid → uses ≤ φ` theorem so the induction is not hand-waved.
A second open decision: where the `StackMachine` lives (new `rattle/logic/stack/` project
versus a `tests`-only development library) so trusted definitions stay untouched.

---

## 7. Immediate next steps (ordered)

1. Resolve the four open design points before any code: table/type abort treatment (§1.1),
   handshake exit status and killed-run wording (§1.4–1.5), `RuntimeConfig` root-budget field
   (§1.8), allowance-indexed contracts vs numeral budgets (§1.11/§4.2).
2. Write P0–P3 + N1/N2 in the toy MIR tree and try to state `Allow` + the call rule in
   `Rule`-style AnTT lemmas; this is the fastest way to find out if M1 item 2 is
   mechanizable in the available time box.
3. Write the `StackMachine` decorator + projection lemma; keep it free of any change to
   `Machine.antt`.
4. Only after M1 items 1–4: certificate format details, analyzer on final image, preamble
   handshake, E1–E10 harness. The handshake insertion is grounded in `runtime-notes.md` §1–§2:
   the runtime already does `getrlimit`, `sysinfo`, and `claim_stack`/`rt_sigprocmask(3,…)`
   and `exit_group`; add the effective-claimed-room check after `claim_stack` before
   `run_main` and redirect the failure path to `exit_group(H_fail)` (no new syscalls;
   `NeedsCall` already lists them, `DETAILS.md:66`).

---

## 8. Status of the revised plan after this pass

- Scope, split accounting (`φ(f)` per-invocation from per-PC invariants; logic sums along
  the chain; no textbook `S(f)`), kill-gate, E6–E10, precondition ledger, no-main-mmap,
  probe obligation (2026-12-23 corrected: in-span access + pre-check signal window, not a
  page-touch rule per D3): sound and consistent with the tree.
- Must-fix wording: "escape hatch removed" is stack-scoped; `heap_overflow`,
  `table_overflow`, `type_overflow`, and permitted `user_abort` still satisfy `ensures`;
  "at least one completed run" needs `K.total = some A`, `NoResidualAbort(K,p)`, existence
  of a fair non-killed run, and a feasible environment; killed runs follow `MeetsClaim`
  (they keep `always`, `limit`, `has_not_crashed`, and an `Explanation`, not `ensures`);
  handshake failure is outside `main`'s contract (explicit pre-main outcome, conditioned on
  `Handshake_ok`).
- Must-decide before L1: contracts are allowance-indexed, not a constant numeral per
  function, for recursive code; the root budget is `main_stack_budget` (the root limit)
  checked against the effective claimed room after `claim_stack`, not `stack_size`
  (which is still the thread default and main path's requested/default size, not the root
  budget; 2026-12-23 wording).
- Must-build in M1: a new numeric `Allow` ghost cell and call rule with **no free restore
  entailment**, no stack-abort outcome in `Keep^B`, and a new stack-abort judgment; none of
  these are in `sep`, `triples`, or `guarantees` today.

---

*Commit identity for this project: `cipher`.*

---

## 9. Note: `total` progress is the open issue right now

**Current state.** `total` in Rattle means *every fair run halts*: `IsCorrect.terminates`
quantifies `Terminates` over fair runs (`Guarantee.antt:127–128`), and `Terminates` accepts
a run that ends in *any* `halted` outcome, including `halted (aborted stack_overflow)`.
`MayEndAs _ (aborted _) _ = Unit` (`Guarantee.antt:71`; comments `:69–70`), so an aborting run also satisfies
`ensures`. Nothing in `IsCorrect` asserts that even one run reaches `returned`.
`IsCorrect.starts` (`:119`) only says there is a starting state.

So today:

```
total        =   every fair run halts  (aborting counts as halting)
even total   ≠   some fair run returns
even total   ≠   every fair run meets ensures on the return path (aborts skip ensures)
```

and the only thing that rules out an immediate stack abort is running the executable.

**What RQ1 changes.** `Keep^B_K` (`Runs_B` with the new `Keep^B` definition) adds
`NoStackFault(r)` and `NoStackAbort(r)` and keeps `MayEndAs`/`ensures` on returning/exiting
runs. With the handshake/ledger supplying stack and a fair run existing, Corollary 2 gives
**progress: `∃ completed run`** — but only for a `total = some A` claim in a
**residual-abort-free** fragment (`NoResidualAbort(K,p)`: no heap/table/type abort, no
permitted `user_abort`/panic) with a fair non-killed run and feasible environment. Without
that guard, `heap_overflow`/`table_overflow`/`type_overflow`/permitted panic still count as
halting and satisfy `ensures` vacuously (`MayEndAs _ (aborted _) _ = Unit`). The old
statement does not imply this; it is a new consequence, not a restatement. This is why all
residual aborts matter (generic `total` can abort before returning), why the corollary
needs `Handshake_ok`, `K.total = some A`, `NoResidualAbort`, and a feasible environment, and
why the paper should use the word **progress** on its own line in the abstract and theorem,
not tuck it inside "termination".

**Wording to use.**

- old guarantee: *partial correctness of returns + halting (abort-tolerant)*;
- new guarantee: *stack-bounded total correctness: safety on returns/exits, no `stack_fault`
  or `aborted stack_overflow` on any fair non-killed run, and, for a `total` claim in the
  residual-abort-free fragment with a feasible environment and fair run, a completed run
  exists (ends `exited` with `ensures`).*
