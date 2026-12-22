# Rattle source verification — 2026-12-22

Verification of the load-bearing source claims in `first-actions.md`, `proof-obligations.md`, `runtime-notes.md`, `witness-notes.md`, and `README.md` ("Facts that drive the design") against the Rattle checkout and the git store at commit `3237c14`.

Nothing here is a proof. This is a source-reading ledger: paths, line numbers, exact text, and a judgement of each claim. No build and no AnTT check was run.

---

## (a) Checkout identity and HEAD

### a.1 The commit

The working checkout `D:\rq1-work\rattle-src\rattle` has **no `.git` directory**. HEAD was resolved from the git store that `witness-notes.md` names:

- `C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git` (a git directory with no working tree).
- `git -C <store> rev-parse HEAD` →
  `3237c1496bb7566637d2bacf51c67d8c984d4e56`
- `git -C <store> log -1 --format="%H%n%an <%ae>%n%ad%n%s"` →

  ```
  3237c1496bb7566637d2bacf51c67d8c984d4e56
  Sujay Jayakar <270798872+antsujay@users.noreply.github.com>
  Thu Dec 17 10:59:25 2026 -0800
  Initial release
  ```

So `3237c14` in the docs is exact, and there is no later commit in this store: it is a one-commit history ("Initial release"). The docs' date `2026-12-20` in `first-actions.md:3` is not the commit date (see §c, D11).

### a.2 The checkout is the `rattle/` subtree

The commit's top level is:

```
AGENTS.md
CLAUDE.md
LICENSE
NOTICE
README.md
antt
rattle
skills
x86-model
```

The working checkout is the **contents of the `rattle/` subtree**, with the `rattle/` prefix removed. Consequences:

- Doc paths beginning `rattle/...` are correct relative to the commit, but in this checkout the local path is the same path **without** `rattle/`.
- `x86-model/` is a **sibling** of `rattle/` in the commit. It is **not present** in the working checkout. Therefore `x86-model/x86-user/docs/CLAIM.md` and `X86User/Linux/Settings.antt` cannot be read from the checkout; they were verified from the git store (`git show HEAD:x86-model/...`). They are marked "external" in the ledger.
- `proof-obligations.md` cites `passes/common/...` and `passes/recursion/...`; those resolve under `compiler/backend/passes/...` in this checkout.

### a.3 Blob identity check

The following working-tree files were hashed with `git hash-object` and compared with `git rev-parse HEAD:rattle/<path>`. All matched:

```
logic/guarantees/src/Guarantee.antt
logic/semantics/machine/src/Machine.antt
logic/semantics/machine/src/Thread.antt
logic/guarantees/src/Limit.antt
logic/triples/src/Fold.antt
logic/triples/src/Rule.antt
compiler/backend/runtime/src/thread.rt
compiler/backend/runtime/src/launch.rt
compiler/backend/runtime/src/lib.rt
compiler/backend/runtime/src/config.rt
compiler/backend/codegen/baseline/src/statement/storage.rt
compiler/backend/codegen/baseline/src/call.rt
compiler/backend/codegen/baseline/src/thunks.rt
compiler/backend/codegen/specs/Program.antt
compiler/backend/refinement/DETAILS.md
docs/THREAT_MODEL.md
docs/THREAT_MODEL_DETAILS.md
logic/semantics/README.md
```

Conclusion: for the sampled files the checkout is **byte-identical to HEAD at 3237c14**. No claim in the five documents is false because of commit drift. The remaining discrepancies are citation ranges, path conventions, and design-algebra wording (§c).

A second copy at `D:\rq1-work\rattle-tree` has a different `Guarantee.antt` hash (`DABEB3E9...` vs `55DC9BA4...`); it is **not** the checkout under test and was not used.

---

## (b) Verification ledger

Status meaning:

- **verified exact** — source line contains the claim (or the definitions are exactly as described).
- **verified with moved lines** — content is correct but the doc's line/range is off by comments, a header, or a short span; the correction is given.
- **wording inaccurate** — source supports a corrected statement; the doc's wording can mislead.
- **NOT FOUND** — the path or symbol does not exist as cited in this checkout.

For external `x86-model` rows, "verified exact" means verified against the same commit in the git store, not against a working-tree file.

### b.1 `Guarantee.antt` (contracts, `total`, aborts)

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| G1 | `MayEndAs claim (returned value) trace` requires `status < 256`, `int u8 (pos status) ≡ value`, and `ensures` — `first-actions.md:41–49`; `README.md:123–124` | `Guarantee.antt:60–63` — `MayEndAs claim (returned value) trace =` | verified exact |
| G2 | `MayEndAs claim stopped trace` uses `IsExit last status` and `ensures (status % 256)` — `first-actions.md:45`; `runtime-notes.md:52` | `Guarantee.antt:64–67` — `MayEndAs claim stopped trace =` | verified exact |
| G3 | `MayEndAs claim (aborted user_abort) _ = Lift (claim.may_panic ≡ true)` — `first-actions.md:46`; `runtime-notes.md:52` | `Guarantee.antt:68` | verified exact; source carries the universe argument `Lift {0, μ}` |
| G4 | `MayEndAs _ (aborted _) _ = Unit` accepts every non-panic abort — `first-actions.md:47,51–52,98`; `proof-obligations.md:29,208`; `README.md:123` | `Guarantee.antt:71` — `MayEndAs _ (aborted _) _ = Unit {μ}` | verified exact; the equation is line 71, the range `69–71` includes its two comment lines. Doc omits `{μ}`. |
| G5 | `MayEndAs _ faulted _ = Lift ⊥` — `first-actions.md:48`; `runtime-notes.md:52` | `Guarantee.antt:72` | verified exact; source `Lift {0, μ} ⊥` |
| G6 | `Claim` record fields `always`, `ensures`, `may_panic`, `total`, `detaches`, `limit` — `first-actions.md:17`; `runtime-notes.md:51–53` | `Guarantee.antt:39–49` | verified exact |
| G7 | `Assumptions.returns`/`finitely_many` — `first-actions.md:17`; `runtime-notes.md:51` | `Guarantee.antt:32–36` | verified exact |
| G8 | `total` quantifies `Terminates` over fair runs (`Meets`) and has no existence claim — `first-actions.md:110–112,657–662`; `README.md:124` | `Guarantee.antt:45`, `:127–128`; `Fairness.antt:95–100` | verified exact |
| G9 | `usual_assumptions` assumes no call returns and only finitely many pass — `first-actions.md:138–139`; `runtime-notes.md:35` | `Guarantee.antt:138–139` — `usual_assumptions = record { returns = λ _ _. false; finitely_many = λ _. false }` | verified exact |
| G10 | `main_call` is `fn main() -> u8` — `runtime-notes.md:47` | `Guarantee.antt:112–114` — `main_call main = call (record { id = main; generic_args = [] }) [] (scalar (Ty.int u8))` | verified exact |
| G11 | `Meets` = `is_fair` + `since`/`settles` — `first-actions.md:17`; `proof-obligations.md:44` | `Guarantee.antt:88–92` | verified exact |
| G12 | `IsCorrect` fields `starts`, `always`, `ends_well`, `terminates`, `threads_return`, `keeps_limit` — `proof-obligations.md:44,60,70` | `Guarantee.antt:116–133` | verified exact |
| G13 | `guarantees/README.md:36` — a start exists only if the input fits memory beside statics; `:34` — always out of heap/stack meets any `ensures`; `:13` — a claim can rule out a panic, not running out of stack | `logic/guarantees/README.md:13,34,36` | verified exact |

### b.2 `Machine.antt`, `Thread.antt`, `Syntax.antt`

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| M1 | `Outcome` has `returned`, `stopped`, `aborted`, `faulted` — `first-actions.md:21`; `proof-obligations.md:47` | `Machine.antt:39–43` | verified exact |
| M2 | `runs_out` has four stack sites (`for_frame`, `for_scope`, `allocate_stack`, `find_thread_local`) and `for_tables → table_overflow` — `first-actions.md:54–66`; `README.md:125–128`; `proof-obligations.md:47,208` | `Machine.antt:59–63` (the five equations); declaration at `:58`, comment at `:57` | verified exact; doc range `57–64` includes the comment and the catch-all. The "four stack sites" count is correct. |
| M3 | `runs_out` is static per node, not capacity-based — `first-actions.md:343–345`; `proof-obligations.md:596` | `Machine.antt:58–64` — `runs_out ... = some stack_overflow`, `runs_out _ = none` | verified exact; no room argument |
| M4 | `exhausts` turns any `runs_out` into `halted (aborted kind)` — `first-actions.md:64`; `proof-obligations.md:47` | `Machine.antt:125–127` | verified exact |
| M5 | `StepBy` constructors `moves`, `halts`, `performs`, `violates`, `calls_platform`, `misuses_platform`, `exhausts`, `cleans_up`, `spawns`, `spawn_fails` — `proof-obligations.md:47` | `Machine.antt:79–150` | verified exact |
| M6 | `MayEnd` = there is a start and a `Steps` derivation to `halted outcome trace` — `first-actions.md:257`; `proof-obligations.md:47` | `Machine.antt:187–189` | verified exact |
| M7 | `Deadlocked`/`MayDeadlock`; a running thread means no deadlock — `first-actions.md:21`; `proof-obligations.md:47` | `Machine.antt:211–222` | verified exact |
| M8 | `ending` maps `abort kind` to `some (aborted kind)` — `first-actions.md:362–363`; `proof-obligations.md:59` | `Machine.antt:53` | verified exact |
| M9 | `ThreadStep` constructors `chooses`, `reserves`, `calls`, `returns` — `first-actions.md:317`; `proof-obligations.md:48` | `Thread.antt:29–47` | verified exact |
| M10 | `Computation`, `Caller`, `Thread.callers` — `first-actions.md:22`; `proof-obligations.md:48` | `Thread.antt:15–24` | verified exact |
| M11 | `AbortKind` has five constructors — `first-actions.md:23,86–87`; `witness-notes.md:210` | `Syntax.antt:259–264` | verified exact |

### b.3 `Limit.antt`, `Fold.antt`, `Measure.antt`, `Rule.antt`, `Leading.antt`, `Milestones.antt`, `Obligations.antt`, semantics README

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| L1 | `DoesOnly` checks only `requests`, `panics`, `runs_out_of_heap`; it cannot ban a stack abort — `first-actions.md:68–70`; `proof-obligations.md:45,208`; `README.md:126–127` | `Limit.antt:45–54`; comment at `:44` | verified exact |
| L2 | Verbatim comment: "It may still run out of stack or of room for tables, or use a type with no layout." — `first-actions.md:69–70` | `Limit.antt:44` | verified exact |
| L3 | `RequestsOnly` and `KeepsWithin` — `first-actions.md:18`; `proof-obligations.md:45` | `Limit.antt:38–41`, `:56–62` | verified exact; `KeepsWithin none = Unit {0}` |
| L4 | `Fold` record `may_abort`, `only`, `measure`, `runs_on` — `first-actions.md:72`; `proof-obligations.md:29` | `Fold.antt:19–27` | verified exact |
| L5 | `Allows _ _ = Unit {0}` is the catch-all; only panics, heap abort, spawns, calls, mapping, waits/wakes can be banned — `first-actions.md:72`; `proof-obligations.md:29,60` | `Fold.antt:55–68`; catch-all at `:68`; comment at `:53–54` | verified exact |
| L6 | `MayAbort _ _ = Unit {0}` for stack/table/type; "Every fold allows running out of stack or of room for tables, and a type with no layout." — `first-actions.md:73–75`; `proof-obligations.md:29,60`; `README.md:127–128` | `Fold.antt:83–87`; comment at `:83`; catch-all at `:87` | verified exact |
| L7 | `IsTotal` — `first-actions.md:25` | `Fold.antt:89–90` | verified exact |
| L8 | `Cost = Measure → Measure` is the termination measure, not a byte count — `first-actions.md:28,457–460`; `proof-obligations.md:79` | `Measure.antt:61–62` | verified exact |
| L9 | `Rule.Logic` has `Ghost`, `fold`, `pre`, `post` — `first-actions.md:27,448–449`; `proof-obligations.md:60` | `Rule.antt:65–74` | verified exact |
| L10 | `Leading.Leads` is the least-fold with `by_ghost`, `by_step`, `by_way_of`, `by_cases`, `by_waiting`, `by_repeating`, `by_jumping` — `first-actions.md:461–463`; `proof-obligations.md:60` | `Leading.antt:46–71` | verified exact |
| L11 | Futex `credit` is a linear milestone permission, not an arithmetic account — `first-actions.md:29,594` | `Milestones.antt:44–45` — `unfoldable pub credit : ℕ → Assertion`; `credit i = variable M.credits i whole none` | verified exact |
| L12 | `Obligations.Futex` has `credits`; `Patience = Milestone × ℕ` — `first-actions.md:29` | `Obligations.antt:15–23`, `:103` | verified exact |
| L13 | `semantics/README.md:76` — only `reserve`/stack allocation/TLS can run out of stack; each may always abort; the theorem does not say when there is room | `logic/semantics/README.md:76` | verified exact |
| L14 | `semantics/README.md:77` — `for_tables` at generic entry, `with_witness`, and `dyn` methods; a full cache may be counted as stack overflow | `logic/semantics/README.md:77` | verified exact |
| L15 | `semantics/README.md:78` — a type too large/deep aborts with `type_overflow` | `logic/semantics/README.md:78` | verified exact |
| L16 | `semantics/README.md:79` — five abort kinds | `logic/semantics/README.md:79` | verified exact |
| L17 | `semantics/README.md:109` — stack bounds are not modeled; future work needs a size on each reservation and a per-thread free-stack count | `logic/semantics/README.md:109` | verified exact |

### b.4 Codegen, refinement, and in-tree documentation

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| C1 | `IsBuiltFrom` is a `Type 1` record with `meets` and `is_compiled`; `file_of bytes` at lines 84 and 88 - `first-actions.md:386-388,424-427,521`; `proof-obligations.md:121` | `Program.antt:78-88`; `meets` 82-84; `is_compiled` 86-88; `file_of bytes` 84, 88 | verified with moved lines; docs' `78-86` is short by two lines (`is_compiled` body is 86-88) |
| C2 | `RuntimeConfig` fields `stack_size`, `thread_overhead`, `table_space`, `uses_avx512`, `inputs`; `table_space` "loaded with the file, so no theorem uses it" — `first-actions.md:101–102,162–170`; `runtime-notes.md:34,60–62`; `README.md:129–132` | `Budget.antt:26–31`; comment at `:29` | verified exact |
| C3 | `thread_size`/`asks` use `stack_size`/`thread_overhead` only for spawn accounting — `runtime-notes.md:34`; `proof-obligations.md:207` | `Budget.antt:42–44`, `:47–56` (`spawn` at `:54`) | verified exact |
| C4 | Exit code is `code % 256`; `status_for` maps `user_abort` to `panicked`, others to `overflowed` — `runtime-notes.md:47–48`; `first-actions.md:270–273` | `Behavior.antt:85–103`; `has_exited` at 98–103; `code % 256` at 102 | verified exact |
| C5 | `KeepsClaim` has `has_not_crashed`, `may_panic`, `always`, `ensures` only for `exited code`, `limit` — `first-actions.md:270–273`; `proof-obligations.md:21,26,123` | `Claim.antt:52–57` | verified exact |
| C6 | `RunsWell` has `is_defined`, `keeps_to_subset`, `has_rights`, `waits_for_return`, `follows_table`, `keeps`, `is_explained`, `has_cause`, `ends` — `proof-obligations.md:123` | `Claim.antt:59–97` | verified exact |
| C7 | `MeetsClaim` quantifies `host`, `launch`, `may_hang`, `start`, `allocator` under `IsHost`/`IsStart` — `proof-obligations.md:123` | `Claim.antt:102–116` | verified with moved lines; the doc's range `52–97` for "`MeetsClaim`/`KeepsClaim`" is wrong (see §c, D4) |
| C8 | `stack_size_at launch default = cond (leb limit largest_stack) limit (min default largest_stack)`; `config_at` rewrites `stack_size` and `thread_overhead` — `runtime-notes.md:34`; `proof-obligations.md:133,191` | `Settings.antt:24–27`, `:37–42` | verified exact |
| C9 | `largest_stack` is about 21 TiB — `runtime-notes.md:36`; `proof-obligations.md:191` | `Settings.antt:19–21` | verified exact |
| C10 | `IsAlwaysNeeded` includes `sysinfo`, `getrlimit`, `rt_sigaction`, `exit_group`, and `rt_sigprocmask` with `arg0 = 3`; `is_usual_use getrlimit = RLIMIT_STACK` — `runtime-notes.md:41`; `proof-obligations.md:198`; `first-actions.md:191` | `Executable.antt:116–127`; `IsAlwaysNeeded` 118–121; `getrlimit` 139 | verified exact |
| C11 | `IsStart` has no handshake precondition — `runtime-notes.md:53` | `Executable.antt:283–286` | verified exact |
| C12 | `IsHost` fields `evidence`, `is_modeled`, `has_features`, `enables_avx`, `has_avx512`, `lets_sigpipe_in`, `is_loose`, `is_unfiltered`, `lists_clock` — `proof-obligations.md:123` | `Executable.antt:152–170` | verified exact |
| C13 | `Subscription`, `is_fatal`, `may_dump`, `MayGrant`, `was_killed`, `IsNeverKilled` — `proof-obligations.md:26,201,204` | `Executable.antt:187–302`; `is_fatal` 217–220; `MayGrant` 228–230; `was_killed` 294–295; `IsNeverKilled` 301–302 | verified exact |
| C14 | "No instruction needs a page for data that isn't promised to its thread" — `proof-obligations.md:98,111` | `Rights.antt:30–39` | verified exact |
| C15 | Threads use new memory only after the mapping call returns — `proof-obligations.md:98,111` | `NewMemory.antt:99–100` | verified exact |
| C16 | `ListsClock` lets `Vdso.entries` omit functions — `proof-obligations.md:100` | `Vdso.antt:15–19` | verified exact |
| C17 | `KeepsToSubset` allows the vDSO clock — `proof-obligations.md:111` | `Subset.antt:42–57` | verified exact |
| C18 | `sizes_stack` hides `sysinfo`/`getrlimit(RLIMIT_STACK)`; `status_of` maps `SIGILL` to `panicked` and `SIGTRAP` to `overflowed` — `proof-obligations.md:59,100`; `first-actions.md:269` | `Observe.antt:119–123`, `:301–307` | verified with moved lines; doc range `302-307` is one line late |
| C19 | `linked_is_executable` turns `IsCompiledFrom` into `IsExecutableOf`; `IsLinkedAt` has `is_loaded`, `layouts`, `is_linked`, `starts` — `proof-obligations.md:122,134` | `Linked.antt:48–55`, `:62–77` | verified exact |
| C20 | `request_keeps_claim` carries a claim to an in-flight call with a reply — `proof-obligations.md:111`; `DETAILS.md:111` | `InFlight.antt:231–239` | verified exact |
| C21 | `Limit` consequences `IsLimited`, `MayDo`, `needs_only` — `DETAILS.md:115,125`; `proof-obligations.md:134` | `Limit.antt:49–51`, `:127`, `:213` | verified exact |
| C22 | `Follows/Mapping/Stack` has `floor` and `size_fits`; the initial stack is below the limit — `proof-obligations.md:98,111,190` | `Mapping/Stack.antt:73–89` | verified exact |
| C23 | `Follows/Mapping/Claim` — `rt_sigprocmask` probes an address, to which Linux's stack grows or is refused — `proof-obligations.md:98`; `runtime-notes.md:19` | `Mapping/Claim.antt:4`; `grows` at 137–142 | verified exact |
| C24 | Frames "may have any size. The code checks the stack, and may abort wherever MIR asks for some"; the witness-table cache is outside MIR memory and its loops must be bounded — `proof-obligations.md:94` | `function/README.md:18`, `:22` | verified exact |
| C25 | `Abi` has `Tables`, `Passes`, `Returns`, `frame_top`, `is_lent`, `cache` but no entry-alignment/offset field — `proof-obligations.md:94` | `x86/specs/Processor.antt:19–33` | verified exact |
| C26 | `IsLinked.implements : (region) → IsRegion → (f) → Implements processor (setting_of build region) f` — `proof-obligations.md:96` | `threads/src/Theorem.antt:25–29` | verified exact |
| C27 | Specialized functions may stand for generic ones; `with_no_instances` — `proof-obligations.md:96` | `instances/src/Program.antt:4`; `linux/lemmas/Instances.antt:131–134` | verified exact |
| C28 | `program_of limits crates` identifies functions by `ℕ` (`code_of`, `with_id`) — `proof-obligations.md:102` | `Program.antt:64` has `code_of`; **`with_id` is not in `Program.antt`** (it is in `codegen/lemmas/Theorem.antt:58,131–140`) | wording inaccurate (`with_id` is not in `Program.antt`) |
| C29 | `THREAT_MODEL.md:15` — a verified program may abort for stack/heap/threads; the backend allows a stack overflow at any call; an immediate overflow satisfies any contract — `first-actions.md:14`; `README.md` facts | `docs/THREAT_MODEL.md:15` | verified exact |
| C30 | `THREAT_MODEL_DETAILS.md:21` — overflow at any call even with room; no way to state/prove stack requirements; `:23` — O3 depth ~100, 5 MB local; `:27` — `from_elem`/`out_of_memory` meets any `ensures`; `:56–57` — an immediate overflow meets `IsBuiltFrom`, any function may run out of stack; `:252` — always out of stack/memory meets any contract; `:385` — two 32-bit overflow soundness failures — `first-actions.md:15,77–82,220,250`; `witness-notes.md:56,70,115`; `proof-obligations.md:90,209`; `README.md` facts | `docs/THREAT_MODEL_DETAILS.md:21,23,27,56–57,252,385` | verified exact |
| C31 | `DETAILS.md:11` — `ulimit -s` sets `stack_size`, `main` runs on Linux's stack, ours claims the limit or memory+swap, other threads get the default; `:46` — vDSO uses at most 4088 caller bytes; `:59` — ours grows main's stack only by syscall and tries smaller on refusal; `:66` — `NeedsCall` list; `:98–99` — nothing bounds the stack/tables, overflow trap, guard page crash; `:105` — `ulimit -v` loses the claim to the heap; `:107` — growing main's stack isn't counted; `:113` — killed process keeps `always`/`limit`, not `ensures`; `:115` — an exit looks like a return; runtime calls are not covered; `:117` — untraced `sysinfo`/`getrlimit` — `first-actions.md:19,122,144,163,191,199,203`; `proof-obligations.md:26,98,100,131,135,167,174,179–209`; `runtime-notes.md:36,41–42,53`; `README.md` facts | `DETAILS.md:11,46,59,66,98–99,105,107,113,115,117` | verified exact |
| C32 | `CLAIM.md` L11 (line 258) vDSO `Settings.vdsoStack`; L12 (line 261) handler stacks not strictly checked; L18 (line 280) page touch/growth and `pagingError`; L20 (lines 282-290; ENTER at 285) no ENTER nesting; U7 (line 200) outside process changes the stack limit; `pagingError` row line 127; `growStack` lines 104–107 — `first-actions.md:145–147,152,155–156,196–205`; `proof-obligations.md:190–196,214–216` | `x86-model/x86-user/docs/CLAIM.md:104–107,127,200,258,261,280,282-290` | verified exact (external file, git store) |
| C33 | `CLAIM.md` L13 "at the start the stack is within its limit" at line 262 — `first-actions.md:145–146`; `proof-obligations.md:190` | `CLAIM.md:262` is the L13 header; the sentence is `:264` | verified with moved lines (content at 264) |
| C34 | `X86User/Linux/Settings.antt:54` — `vdsoStack + 8 ≤ pageBytes`; `:65` — `vdsoStack = 256` — `first-actions.md:196–198`; `proof-obligations.md:100,195` | `x86-model/x86-user/antt/X86User/Linux/Settings.antt:54,65` | verified exact (external file, git store) |
| C35 | `REFERENCE.md:133–149` `total`; `:147` no contract rules out running out of stack; `:288–295` ghost field; `:320–328` `prove!`; `:330–334` invariants/recursive size; `:408` cast; `:421` recursive drop size; `:448` max type depth; `:527` O3 tail call — `witness-notes.md:7–13,95,117` | `docs/REFERENCE.md:133–149,147,288–295,320–334,408,421,448,527` | verified exact |
| C36 | `GUIDE.md:208` — `n as u8` fits; a `usize` may have 32 bits — `witness-notes.md:10` | `docs/GUIDE.md:208` | verified exact |

### b.5 Runtime (`runtime/src/*.rt`, `Reserve.antt`, CLI)

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| R1 | A runtime routine uses at most 16 bytes of stack, or a page more to read a clock; that much is reserved below the limit — `runtime-notes.md:42`; `first-actions.md:186–187` | `lib.rt:7–8` | verified exact |
| R2 | `object()` reads `stack = defaults.stack_size()`, `tables = table_bytes(defaults.table_space())`, calls `thread::start` — `runtime-notes.md:10` | `lib.rt:66–92`; reads at 82; call 83–90 | verified exact |
| R3 | `with_start` emits `_start` (159), `_overflow` (160), `_panic` (167), `_settings` (169), `_input_bounds` (170), report/requested syscall stubs (172–173) — `runtime-notes.md:10` | `lib.rt:135–175` | verified exact |
| R4 | `_settings` is zeroed `slots::END + tables`; `slots-END = 128` — `runtime-notes.md:10` | `lib.rt:206–212`; `runtime/specs/TheConstants.antt:68–69` | verified exact |
| R5 | `_overflow` is `[0xcc, 0x0f, 0x0b]`; `_panic` is `ud2` — `runtime-notes.md:23,48` | `lib.rt:215–230`; breakpoint literal at 229 | verified exact |
| R6 | `start`: `Mov rbx,rsp` (65), `find_top` (66), `record_bounds` (67), `run_program` (68) — `runtime-notes.md:11` | `thread.rt:49–70` | verified exact |
| R7 | `run_program` order: `sysinfo`, optional vDSO, `pick_most`, `getrlimit`, `pick_sizes`, `claim_stack`, `record_settings`, `run_main` — `runtime-notes.md:13–22`; `proof-obligations.md:289–293` | `thread.rt:95–128`; calls at 115–124 | verified exact |
| R8 | `find_top` scans argv/env, adds `BYTES_ABOVE_PATH = 9216`, rounds down to pages, sets `rbp`; bounds in `rdx/rcx/r8/r9/r10/rdi` — `runtime-notes.md:12` | `launch.rt:48–72`; constant 40; add 69; round 70; `rbp` 71; `inputs.rt:32–43` | verified exact |
| R9 | `ask_for_memory` calls `sysinfo` into `_settings` (112 bytes) — `runtime-notes.md:14` | `launch.rt:101–107`; `thread.rt:46` (`SETTINGS_BYTES = 112`) | verified exact |
| R10 | `record_clock` walks auxv and stores the vDSO clock address; no syscall; the `Lea rsp -8`/`CallIndirect`/`Lea rsp +8` at 88–90 belongs to `try_clock`, not `record_clock` — `runtime-notes.md:15` | `vdso.rt:99–116` (`record_clock`); `:74–95` (`try_clock`); rsp adjust 88–90 | verified exact — the doc's correction is correct |
| R11 | `pick_most`: `r13 = min(default, MAX_STACK_BYTES)` (115); `r14 = min(mem+swap, MAX)` floored at default (116–123) — `runtime-notes.md:16` | `launch.rt:109–124` | verified exact |
| R12 | `ask_for_limit` calls `getrlimit(RLIMIT_STACK=3, settings)`; result at `[rsi+0]` — `runtime-notes.md:17` | `launch.rt:126–134`, `:142`; `RLIMIT_STACK = 3` at 32 | verified exact |
| R13 | `pick_sizes`: `r12 = limit`; if `getrlimit` failed (`rax<0`) `r12 = r13`; cap `r12` at `r14`; `r14 = min(r12, r13)` — `runtime-notes.md:18` | `launch.rt:136–149` | verified exact |
| R14 | `claim_stack`: `probe`; `-EINVAL` → claimed; else halve; on claim `r13 = rbx` — `runtime-notes.md:19`; `proof-obligations.md:292` | `launch.rt:151–176` | verified exact |
| R15 | `probe` checks `rbx + reserve + 16 <= rsp`; calls `rt_sigprocmask(3, rbx, 0, 8)` — `runtime-notes.md:19,42`; `first-actions.md:174–175`; `proof-obligations.md:292` | `launch.rt:178–201` | verified exact; the doc's `rbx = round_down(r12)` shorthand is imprecise (see §c, D15) |
| R16 | `record_settings` stores tables pointer/size at 0/8 and `r12` at `STACK_SIZE = 16` — `runtime-notes.md:20` | `thread.rt:130–140`; constants 37–41 | verified exact |
| R17 | `run_main`: `rbx = r13`; `r15 = rbx + reserve`; `rbp = 0`; `r14 = 0`; `make_tables`; `ignore_broken_pipes`; `Call main`; `rdi = rax`; `exit_group` — `runtime-notes.md:21–22`; `proof-obligations.md:293–295` | `thread.rt:143–165` | verified exact |
| R18 | `ignore_broken_pipes` emits `rt_sigaction(SIGPIPE, SIG_IGN, 0, 8)` — `runtime-notes.md:21` | `thread.rt:167–177` | verified exact |
| R19 | A failed `claim_stack` jumps to `Runtime::Overflow`, not an exit — `runtime-notes.md:23,40`; `proof-obligations.md:300–302` | `thread.rt:126–127` | verified exact |
| R20 | `reserve = stack_reserve() = 4112`, and 4112 is `frames_bytes + scratch_bytes`-compatible (stack_bytes) or two words + the vDSO page — `runtime-notes.md:30,42`; `first-actions.md:184–187`; `README.md:131–132` | `abi/tables/assembly/src/Reserve.antt:12–22`; `abi/tables/src/reserve.rt:9–12` | verified exact; the literal 4112 is `reserve.rt:12` |
| R21 | `stack_bytes` = `8 + frame_bytes*(max_calls+1) + scratch_bytes`; `max_calls = 21`, `max_variables = 13`, `scratch_words = 178` → 3896; plus return address 8 = 3904 ≤ 4112 — used to support the reserve claim | `Compile.antt:32–40`; `Procedures.antt:206–207`; `Scratch.antt:84–85` | verified exact; arithmetic checked by hand |
| R22 | `RuntimeConfig` struct 16–24 (five fields + ghost `⊤`), `Model` 26–38, `new` 42–52, `is_for` 54–58, builders 61–87, getters 89–99 — `runtime-notes.md:61` | `config.rt:16–99` | verified exact |
| R23 | `runtime_config()` = `RuntimeConfig::new(tables::stack_reserve())`; `start_object` rejects `!config.is_for(reserve)` with `OtherReserve`; link functions 78–107; `reserve` at 37, 97, 211 — `runtime-notes.md:66` | `codegen/src/program.rt:30–43,47–51,55–74,78–107,211`; `error.rt:30–31`; `messages.rt:223–224` | verified exact |
| R24 | CLI `runtime()` = `codegen::runtime_config().with_stack_size(...).with_table_space(...)`; fields/defaults 225–226, 281–282; parse 614–615; bound 818–821; help 137–138; main-stack text 145–149 — `runtime-notes.md:67,81` | `cli/src/arguments.rt:137–138,145–149,225–226,281–282,534–538,614–615,818–821` | verified exact; doc's `136–138` starts one line early |
| R25 | `proved.rt:128` adds `with_avx512`; `proofs.rt:645–655` prints `--stack-size`/`--table-space`; `back.rt:49` uses `DEFAULT_STACK_BYTES`; `Compiling.antt:37–38` says `stack_size ≡ 8 MiB` and `thread_overhead ≡ stack_reserve + 16` — `runtime-notes.md:67–68` | `cli/rattle/src/proved.rt:128`; `cli/rattle/src/proofs.rt:645–655`; `cli/verified/src/back.rt:49`; `cli/verified/specs/Compiling.antt:35–39` | verified exact |
| R26 | Optimization levels at the commit are `Dev`, `-O3`, `--baseline`, and `-O3 --whole-program`; no O0–O2 or LTO — `README.md:133–135` | `cli/src/arguments.rt:173–179` (`enum Level { Dev, O3, Baseline }`); `:780–787`; `cli/rattle/src/config.rt:16–23` maps to `Config::baseline`, `Config::dev`, `Config::o3(WholeProgram)`, `Config::o3(EachCrate)` | verified exact |
| R27 | Runtime tests exit 42 — `runtime-notes.md:48` | `runtime/tests/run.sh:13`; `runtime/tests/src/main.rt:5` | verified exact |
| R28 | `exit_group = 231` in `calls.rt:309`; `101`/`125` hits are syscall numbers/arg bits at `calls.rt:150,307–308` — `runtime-notes.md:41,49` | `calls.rt:150,307–309`; `linux.rt:31,33,35,41` | verified exact |
| R29 | `main_thunk.rt` does `Sub rsp,8; Cmp rsp,r15; JumpIf Less → Overflow; StartAll; Add rsp,8; Jump main` — `runtime-notes.md:27`; `first-actions.md:176–177`; `proof-obligations.md:293–295` | `statics/main_thunk.rt:33–45`; sequence 37–44 | verified exact |
| R30 | Prologue stores `rbp` at `[rsp-8]`, sets `rbp = rsp-8`, computes `rax = rbp-size`, `lower_stack rax` — `runtime-notes.md:29` | `prologue.rt:79–92`; sequence 87–90 | verified exact |
| R31 | `StartupCode = Sub Rsp 8 ▹ CheckStack ▹ StartAll ▹ Add Rsp 8 ▹ Jump main`; `IsLikeMain`; `IsStartup`/`StartupThunk` — `runtime-notes.md:28` | `Startup.antt:33–39,41–47,55–68` | verified exact |
| R32 | `CheckStack = Cmp rsp,r15; JumpIf Less → Overflow`; `LowerStack = Cmp r,r15; JumpIf Less → Overflow; Mov rsp,r` — `runtime-notes.md:29` | `Codegen.antt:57–67` | verified exact |
| R33 | `CountsReserve = thread_overhead ≡ reserve + 16`; `IsRuntime` fields; `breakpoint` bytes — `runtime-notes.md:35,43,48` | `Object.antt:84–85,92–94,96–122` | verified exact |
| R34 | `StartCode`/`RunsProgram`/`RunsMain` take `stack,tables,reserve`, not a budget — `runtime-notes.md:43` | `Launch.antt:141–169`; `Routines.antt:377–386` | verified exact |
| R35 | A spawned thread gets `stack_size` or the named size as its default; thread locals and reserve are added — `runtime-notes.md:35`; `proof-obligations.md:98` | `thread.rt:226–229`; `thread.rt:405–418`; `Settings.antt:37–42` | verified exact |

### b.6 Witness anchors and quantitative claims

| ID | Claim and doc location | Source and exact anchor | Status / notes |
|---|---|---|---|
| W1 | `quadratic/src/main.rt:6–21` is the `#[total]`/`ensures { result ≡ 3 }` example — `witness-notes.md:15–33` | `tests/programs/quadratic/src/main.rt:6–21` | verified exact |
| W2 | `allowing/machine_code/src/main.rt:6–12,27–31` — `#[total] asm fn` and `main` with `ensures { result ≡ 0 }` — `witness-notes.md:36–52` | `tests/programs/allowing/machine_code/src/main.rt:6–12,27–31` | verified exact |
| W3 | `cat/src/main.rt:31` `[0; 4096]`; `:41–49` `#[never_panics] fn main` — `witness-notes.md:108,119` | `tests/programs/cat/src/main.rt:31,41–49` | verified exact |
| W4 | The heap witness `from_elem(0u8, !0)` is installed at `variants.sh:198–232`, code at `:204` — `witness-notes.md:12,56,116` | `tests/programs/variants.sh:198–232`; `:204` | verified exact |
| W5 | `out_of_memory` is `#[inline(never)] pub fn out_of_memory() -> ! ensures { ⊥ }`, body `intrinsics::heap_overflow()`; `from_elem` at `vec.rt:783–790` — `witness-notes.md:12` | `library/third_party/rust/alloc/src/alloc.rt:51–57`; `.../vec.rt:783–790` | verified exact |
| W6 | The largest committed local literal in `tests/programs` is 8 KiB (`cat/vectored:70` `[0; 8192]`) — `witness-notes.md:56,110` | scan of `tests/programs/**/*.rt` finds 4096/8192 only; 8192 is the largest | verified exact |
| W7 | No array length in `tests/programs` uses `_`; `assembly/avx512_instructions:23` is a numeric literal in an `ensures`, not an array length — `witness-notes.md:11` | scan finds no `[T; N_N]` array length; `avx512_instructions/src/main.rt:23` is `ensures { result ≡ 0x5377_9467_3df2_5bf3 }` | verified exact |
| W8 | `REFERENCE.md:527` — at O3 a call just before a return may become a jump, losing the caller's frame; endless recursion may spin — `witness-notes.md:95` | `docs/REFERENCE.md:527` | verified exact |
| W9 | `witness-notes.md`'s git source `C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git` is at HEAD, and HEAD is `3237c14` — `witness-notes.md:3` | `git -C <store> rev-parse HEAD` = `3237c1496...` | verified exact |
| W10 | Clause/attribute anchors (`cat:14–17,26–29`; `triples/marks`; `quadratic/solve:41–48`; `noting:64`; `orders/scalars:45`; `linux/sockets:28,47`) — `witness-notes.md:8–11` | sampled a representative subset of the listed anchors; the sampled ones match the forms claimed | verified exact (sampled; the full anchor index was not re-read line-by-line) |

---

## (c) Discrepancies, severity, and exact corrections

### D1 — HIGH — `E_rt` and "effective room" double-count `reserve` (and the entry bytes)

**Docs.** `runtime-notes.md:40` says:

> Compare the effective room (`entry_rsp − r15`, or the claimed span less `4096 + reserve`, as proven by the runtime-spec lemma) against `main_stack_budget + main_runtime_reserve + E_sig` (= `B_root + E_rt + E_sig`).

`runtime-notes.md:42` and `proof-obligations.md:305–311` then roll `E_rt` from "thunk 8, `reserve` 4112, `ENTRY_BYTES` 16, ...". `README.md:131–132` says "`reserve = 4112` ... so `E_rt` counts it once."

**Source.**

```rattle
153:     asm.emit(Mov(Rbx, Reg(R13)));
154:     asm.emit(Lea(R15, at(Rbx, reserve)));
```

```rattle
192:     asm.emit(Lea(Rcx, at(Rbx, reserve)));
193:     asm.emit(Alu(Add, Rcx, Imm(16)));
194:     asm.emit(Alu(Cmp, Rcx, Reg(Rsp)));
195:     asm.jump(JumpIf(Condition::Above), failed);
```

```rattle
37:     asm.emit(Alu(AluOp::Sub, Rsp, Imm(8)));
38:     asm.emit(Alu(AluOp::Cmp, Rsp, Reg(R15)));
39:     asm.refer(JumpIf(Condition::Less), Symbol::Runtime(Runtime::Overflow));
...
43:     asm.emit(Alu(AluOp::Add, Rsp, Imm(8)));
44:     asm.refer(Jump, Symbol::Function(main));
```

**Why it is a double count.** Let:

- `S0` = `rsp` at the handshake point (before `Call main`; unchanged through `claim_stack`);
- `C` = `rbx` after `claim_stack` (the claimed bottom page + 4096);
- `r15 = C + reserve`;
- `S_main = S0 − 16` = `rsp` at verified `main` entry (`Call main` pushes 8; the thunk's `Sub rsp,8` subtracts 8).

Then:

```text
probe:                     C + reserve + 16 <= S0
room above r15:            S0 - r15 = S0 - C - reserve
room at main entry:        S_main - r15 = S0 - C - reserve - 16
```

The docs' `room = entry_rsp - r15` is either the `S0 - r15` quantity (if `entry_rsp` means the handshake rsp) or `S0 - 16 - r15` (if it means verified main entry). Either way, `r15` already includes `reserve`, so the room **already excludes** it. Adding `reserve` again through `E_rt` subtracts 4112 twice. In addition, `ENTRY_BYTES = 16` already includes the thunk's `Sub rsp,8` plus the `Call main` return address; listing "thunk 8" and "ENTRY_BYTES 16" as separate pieces sums to 24, but the actual entry overhead is 16.

**Correct forms (pick one):**

```text
(A) room := S0 - r15;   E_rt := ENTRY_BYTES (16) [+ E_sig]
    condition: S0 - r15 >= B_root + 16 + E_sig

(B) room := S0 - C;     E_rt := reserve + ENTRY_BYTES (4112 + 16) [+ E_sig]
    condition: S0 - C >= B_root + reserve + 16 + E_sig
```

These are equivalent, since `S0 − r15 = S0 − C − reserve`. The current text uses `S0 − r15` **and** `E_rt = reserve + 16`, which is form (A) with `reserve` added twice. `reserve` is a separate runtime-safety reserve below `r15`; it is not part of `B_root`'s usable room. The handshake must also run **before** `run_main` (as the docs say), because `run_main` overwrites `r13`/`r15` and consumes the entry bytes.

### D2 — HIGH — `find_thread_local` is not a per-call frame charge in this backend

**Docs.** `first-actions.md:65–66`:

> `for_scope`, `allocate_stack`, `find_thread_local` (first TLS use) are also in scope of `φ(f)`/the certificate.

`proof-obligations.md:56` says the cumulative frame obligation must cover "sum of all dynamic scopes/allocations/TLS ≤ frame weight"; `:263` says "`MeetsClaim.locals_size` exists for spawned threads; root-thread TLS allocation is new".

**Source.** The MIR site exists:

```rattle
63: runs_out (at_node (op (inl (on_world (find_thread_local _ _ _))) _) _) = some stack_overflow
```

But the compiled code does not allocate on first use:

```rattle
189:             Rvalue::ThreadLocalPointer(id) => {
190:                 self.asm.refer(LoadAddress(Rax), Symbol::ThreadLocal(id));
191:                 self.emit(Alu(AluOp::Add, Rax, Reg(R14)));
```

```rattle
155:     asm.emit(Mov(Rbp, Imm(0)));
156:     asm.emit(Mov(R14, Imm(0)));
```

`R14 = 0` for `main`, so a thread-local access is the static symbol's address. A spawned thread gets its copy in the region's locals area at thread start:

```rattle
349: /// Puts in `r14` the distance from a thread local's symbol to this thread's copy. The room for the
350: /// copy starts at the page in `rsi`. This also changes `rax`, `rcx` and `rdx`.
351: pub fn find_thread_pointer(asm: &mut Assembler)
```

```rattle
413:     load_locals_size(asm);
414:     asm.emit(Alu(Add, Rsi, Reg(Rcx)));
415:     asm.emit(Alu(Add, Rsi, Imm(reserve)));
416:     asm.emit(Alu(Add, Rsi, Imm(ENTRY_BYTES)));
417:     pages::round_up_to_pages(asm);
```

`lib.rt` also says main uses "the executable's own copy of the thread locals" (`thread.rt:7–8`). So `find_thread_local` is **not** a per-call stack lowering for `main` (it is a static address with `r14 = 0`), and for a child it is a **thread-start** cost charged through `locals_size`/`thread_overhead`, not through the invoking function's `φ(f)`.

**Correction.** Either (i) keep the MIR site disabled in `Runs_B` and say its compiled room is zero for `main` and part of `locals_size` for a spawned thread; or (ii) charge it to the spawn/thread budget, not to `φ(f)`. Do not state that `find_thread_local` is a per-call certificate obligation in this backend. The other three sites (`for_frame`, `for_scope`, `allocate_stack`) do have compiled stack-lowering sites (§d).

### D3 — HIGH (design) — `L2.probe` as stated rejects safe code; the actual gap is the move-first signal window

**Docs.** `proof-obligations.md:98`:

> Since the model grants pages per access, a jump over a guard page is outside what the current proof says about frame growth. ... `claim_stack` eager probe and `r15` checks are practical defences but L2.probe must still be proved.

The proposed `L2.probe` requires any straight-line `rsp` decrease `≥ 4096` to be decomposed into page-probes before any other stack access. Applied literally, this rejects the current backend's normal prologue (`prologue.rt:87–90` lowers by the whole frame after one check), `storage.rt:181–188`, `prologue.rt:288–291`, and `pools.rt:287–289`. But those are **safe within the claimed span**, because `claim_stack` touches the lowest page and Linux expands the stack VMA to that page; every page in `[r15, entry_rsp]` is therefore mapped. The runtime's probe, not a codegen probe, discharges the guard-page concern.

**Source.** `claim_stack`'s probe and the model's growth:

```rattle
185:     asm.emit(Mov(Rsi, Reg(R12)));
186:     pages::round_down_to_pages(asm);
187:     asm.emit(Mov(Rbx, Reg(Rbp)));
188:     asm.emit(Alu(Sub, Rbx, Reg(Rsi)));
189:     asm.emit(Mov(Rsi, Reg(Rbx)));
190:     asm.emit(Alu(Add, Rbx, Imm(4096)));
```

```rattle
192:     asm.emit(Lea(Rcx, at(Rbx, reserve)));
193:     asm.emit(Alu(Add, Rcx, Imm(16)));
194:     asm.emit(Alu(Cmp, Rcx, Reg(Rsp)));
195:     asm.jump(JumpIf(Condition::Above), failed);
...
197:     asm.emit(Mov(Rdi, Imm(NO_SUCH_OPERATION)));
...
200:     linux::call(asm, SYS_RT_SIGPROCMASK);
```

`Mapping/Claim.antt:4` states the intent: "`rt_sigprocmask` probes an address, to which Linux's own stack then grows, or is refused." The kernel model has the matching stack-grant machinery (`claims_stack` at `Mapping/Claim.antt:38,158,161`; `grants_stack`/`refuses_stack` in the same kernel interface at `:40`, with `refuses_stack` used at `:197`), and its `extendStack` gains the **whole gap** from the faulting page to the old low page, not one page (`x86-model/x86-user/antt/X86User/Linux/Mm/Stack.antt:108–113`, `let gained = PageRange.span page low`; external file). `Mapping/Stack.antt:73–89` has `floor` and `size_fits` for the initial stack. The runtime's probe at the lowest claimed page therefore maps every page above it, and the whole claimed span above `r15` is mapped before `main`.

**What remains.** The codegen has **no stack page-probe sequence** at all: a recursive `Select-String` for `probe|touch|4096` over `codegen/baseline/src/**/*.rt` finds only one hit, a length compare in `memory/routines.rt:382` (`Cmp Rdx, Imm(4096)` for an alignment copy), not a stack touch. The real residual is not a guard-page skip inside the claimed span; it is a signal delivered in the window where `rsp` has already moved below the check:

- `call.rt:202–204` / `Call.antt:42–48` (`MakeRoom`) does `Lea rsp, ...` and **then** `check_stack`;
- `thunks.rt:250–252` / `Prologue.antt:149–155` (`OpenFrame`) does `Lea rsp, bottom` and **then** `CheckStack`, justified only by the comment "A thunk's frame is small, so it may test afterwards."

`Codegen.antt:61–62` explicitly acknowledges the split: "Here `rsp` moves only after the test, so a signal's handler doesn't run off the stack. Room for a call's arguments is taken first, and then tested by `CheckStack`."

**Correction.** Replace `L2.probe`'s "page-touch decomposition" with two obligations:

1. **In-span:** every compiled access lies in `[r15, entry_rsp]` (this is already `L2.rsp`/`L2.abi` plus the frame bound), and the handshake proves the claimed span is at least `B + reserve + 16` — so the access is in a mapped VMA.
2. **Pre-check window:** any `rsp` decrease executed before its `r15` check is at most `reserve` (or is moved after the check), so a signal frame delivered in that window still lands in the mapped reserve. The two move-first sites above need either reordering (test-first like `LowerStack`) or a bound/window argument in `L2.sig`/`E_sig`.

If the paper keeps `L2.probe` as a page-touch rule, it must also require all frames > 4096 to emit probes; that is a backend change, not a description of the current code.

### D4 — MEDIUM — `Claim.antt:52–97` does not cover `MeetsClaim`

**Docs.** `first-actions.md:271–272`:

> the executable-level statement is `MeetsClaim`/`KeepsClaim` (`Claim.antt:52–97`)

**Source.** `KeepsClaim` is `52–57`; `RunsWell` is `59–97`; `MeetsClaim` is `102–116`. The cited range covers `KeepsClaim` + `RunsWell`, not `MeetsClaim`.

**Correction.** Use `Claim.antt:52–57` (`KeepsClaim`) and `:102–116` (`MeetsClaim`); `RunsWell` is `:59–97`.

### D5 — LOW — `Program.antt:78–86` is short by two lines

**Docs.** `first-actions.md:425` and `:521` cite `Program.antt:78–86` for `meets` and `is_compiled`.

**Source.** The record is `78–88`; `meets` is `82–84`; `is_compiled` is `86–88`. The cited range stops at the start of `is_compiled`'s body.

**Correction.** `Program.antt:78–88` (`meets` 82–84; `is_compiled` 86–88).

### D6 — LOW — `CLAIM.md` L13 line 262 vs 264

**Docs.** `first-actions.md:145–146`: "`CLAIM.md` L13 says 'at the start the stack is within its limit'"; `proof-obligations.md:190` cites "L13 (line 262)".

**Source.** `CLAIM.md:262` is the L13 header ("If the process is the first of a PID namespace..."). The sentence is `:264`:

```
264:   - At the start the stack is within its limit and, unless `vm.legacy_va_layout` or `ADDR_COMPAT_LAYOUT` is set, `mmap_base` is no higher than `guard` pages below the lowest page that the limit lets it reach, or the room for the stack is capped (`highestBase`).
```

**Correction.** Cite `CLAIM.md:264` (L13); `:262` is the L13 header. The rest of the L13 citation range `262–268` is correct.

### D7 — LOW — `DETAILS.md:47-48` is not the real-time/deadline-policy row

**Docs.** `proof-obligations.md:202` (E17) cites `DETAILS.md:47-48` for "real-time/deadline policy starves only safety ('only safety holds')".

**Source.** The policy sentence is `DETAILS.md:44`:

```
44: - A thread may have a real-time or deadline policy, inherited or set from outside. A thread that never sleeps can then starve another, and only safety holds. ...
```

Lines 47–48 are RDTSC and `execve`.

**Correction.** `DETAILS.md:44` (policy); optionally `:60` (timed waits).

### D8 — LOW — `with_id` is not in `Program.antt`

**Docs.** `proof-obligations.md:102`:

> Since `program_of limits crates` (`Program.antt`) identifies functions by `ℕ` (`code_of`, `with_id`)

**Source.** `Program.antt:64` has `code_of`. `with_id` appears in `codegen/lemmas/Theorem.antt:58,131–140`, not in `Program.antt`.

**Correction.** Cite `Program.antt:64` for `code_of`; cite `codegen/lemmas/Theorem.antt:58,131–140` for `with_id`.

### D9 — LOW — the "program can break these" sentence is line 68, not 60–64

**Docs.** `proof-obligations.md:197` (E12) cites `DETAILS.md:60-64` for the parenthetical "A program can break these by its own calls, no proof checks".

**Source.** Lines 60–64 are the assumptions themselves (timed wait, first stack, `/proc/self/mem`, descriptors 0–2, special files). The sentence is `DETAILS.md:68`:

```
68: A program can break these by its own calls, and no proof sees that:
```

**Correction.** Keep `:60-64` for the assumptions; quote `:68` for the "program can break these" sentence.

### D10 — LOW (range hygiene) — several doc ranges include comments/headers or miss a literal

These are not factual errors, but a precise ledger should use the exact lines:

- `Guarantee.antt:69–71` → the equation is `:71`; `69–70` are comments.
- `Machine.antt:57–64` → the declaration is `:58`; `57` is the comment; the equations are `59–63`, catch-all `64`.
- `Observe.antt:302–307` → `status_of` is `:301–307`.
- `Program.antt:78–86` → `:78–88` (D5).
- `reserve.rt:9–10` → the literal 4112 is `:12`; the function is `:9–13`.
- `arguments.rt:136–138` → the option lines are `:137–138`; `136` is a header.
- `Prologue.antt:150–162` → `OpenFrame` is `150–155`; `OpenAnyFrame` is `157–162`; the cited range covers both.
- `Returning.antt:64–68` → the record literal is `62–69`; fields are `64–68`.
- `RuntimeConfig` `Budget.antt:24–31` → the record is `26–31`; `24–25` is the comment.

### D11 — INFO — `first-actions.md:3` date is not the commit date

`first-actions.md` says "at `3237c14` (2026-12-20)". The commit is dated `Thu Dec 17 10:59:25 2026 -0800`. If `2026-12-20` is the memo's reading date, label it as such; otherwise correct it to 2026-12-17.

### D12 — INFO — path conventions

- All doc paths beginning `rattle/...` are correct relative to the commit, but this checkout is the `rattle/` subtree; drop the prefix locally.
- `x86-model/...` is a sibling in the commit and absent from the checkout; CLAIM.md/Settings claims are verified from the git store, not from a working file.
- `passes/common/...` and `passes/recursion/...` resolve under `compiler/backend/passes/...` in this checkout.

### D13 — MEDIUM (wording) — `stack_size` is more than a "fallback/floor" in the main path

**Docs.** `README.md:129–130` and `first-actions.md:162–170` say `RuntimeConfig.stack_size` is "the thread default (and a fallback/floor in the main claim path), not the root budget".

**Source.** `Settings.config_at` rewrites the launched config's `stack_size` to `stack_size_at launch defaults.stack_size`:

```rattle
37: abbrev pub config_at : Launch → (locals_size : ℕ) (defaults : RuntimeConfig) → RuntimeConfig
38: config_at launch locals_size defaults = record defaults {
39:   stack_size = stack_size_at launch defaults.stack_size;
40:   thread_overhead = bytes_for defaults.thread_overhead + bytes_for locals_size;
41:   inputs = some (inputs_of launch);
42: }
```

So on the main path the runtime's `stack` argument is the **RLIMIT-derived default** (or the compiler default when the limit is above `largest_stack`), not merely a fallback. `pick_most` puts it in `r13`; `pick_sizes` uses `r13` as the fallback only when `getrlimit` fails and as the floor for the memory cap `r14`. The eventual claim `r12` is `limit` capped by `r14`, so it can be smaller than `stack_size` when the RLIMIT is smaller.

**Correction.** State: "`stack_size` is the thread default and the main path's requested/default size: after `config_at` it is `stack_size_at launch defaults.stack_size`; `pick_most` puts it in `r13`, `pick_sizes` uses it as the `getrlimit`-failure fallback and as the floor for the memory cap. It is still not the root budget `B`."

### D14 — LOW — `MeetsClaim.locals_size` is per-thread, not spawn-only

**Docs.** `proof-obligations.md:263`: "`MeetsClaim.locals_size` exists for spawned threads".

**Source.** `LocalsNeed` is a per-thread locals room (`behavior/src/Locals.antt:37–38`); `Settings.config_at` adds it to `thread_overhead` for spawn accounting; `main` uses the static copy (`thread.rt:7–8,155–156`). It is not only a spawn quantity, and for `main` it is not a stack allocation.

**Correction.** "`MeetsClaim.locals_size` is the per-thread locals room; `config_at` folds it into `thread_overhead` for spawned threads, while `main` uses the executable's static copy."

### D15 — LOW — `claim_stack` arithmetic shorthand

**Docs.** `runtime-notes.md:19`: "`rbx = round_down(r12)`, `rbx = rbp - rbx`, `rbx += 4096`".

**Source.** The actual sequence is:

```rattle
185:     asm.emit(Mov(Rsi, Reg(R12)));
186:     pages::round_down_to_pages(asm);
187:     asm.emit(Mov(Rbx, Reg(Rbp)));
188:     asm.emit(Alu(Sub, Rbx, Reg(Rsi)));
189:     asm.emit(Mov(Rsi, Reg(Rbx)));
190:     asm.emit(Alu(Add, Rbx, Imm(4096)));
```

`Rsi`, not `Rbx`, is rounded first; `Rbx = Rbp − Rsi`; then `+4096`.

**Correction.** "`rsi = round_down(r12)`; `rbx = rbp − rsi`; `rbx += 4096`; on success `r13 = rbx`."

### D16 — INFO — `reserve = 4112` is the verified/`Starter::Linux` build

`hosted_reserve` (`program.rt:30–43`) can return a larger reserve when `--foreign-stack` is used for a libc-hosted build:

```rattle
37:     let reserve = tables::stack_reserve();
38:     if (reserve as u64) < foreign_stack {
39:         Ok(foreign_stack as u32)
```

That path is outside the verified `main` theorem (`link_hosted`/`link_with_libc`, `program.rt:121–158`). Qualify "reserve = 4112" as "for the verified `Starter::Linux` build"; the hosted/foreign path may be larger.

### D17 — INFO — `thread_overhead` is also read by `Budget.thread_size`

`runtime-notes.md:35` says `thread_overhead` is read only by `CountsReserve` and the model. It is also read by `Budget.thread_size` and `asks` for spawn accounting (`Budget.antt:42–44,54`), which is part of the model but worth naming. No source change; just a wording clarification.

---

## (d) Newly discovered stack-relevant sites

These are sites the five documents do **not** cite. Each is relevant to the residual-channel analysis; the last column says whether it belongs there.

### d.1 Dynamic `with_storage` allocation — `statement/storage.rt:169–192`

```rattle
169:     fn allocate_storage(&mut self, term: TermIndex) -> Result<Address, Refusal>
...
181:         let saved = self.spill(Rsp)?;
182:         self.load_extent(term)?;
183: 
184:         self.emit(Mov(Rcx, Reg(Rsp)));
185:         self.emit(Alu(AluOp::Sub, Rcx, Reg(Rax)));
186:         self.emit(Alu(AluOp::And, Rcx, Reg(Rdx)));
187:         self.emit(Alu(AluOp::And, Rcx, Imm(-16)));
188:         self.lower_stack(Rcx);
189: 
190:         self.emit(Mov(Rax, Reg(Rsp)));
```

MIR `Statement::with_storage` maps to `on_memory (allocate_stack size align)`/`free_stack` (`Expressions.antt:323–332`). The size comes from a table (`load_extent`), not a literal. `lower_stack` checks `r15` **before** `Mov rsp` (test-first), so the signal-window issue is not here; but there is **no page probe**, and the size is not bounded by `MAX_FIXED_STORAGE_BYTES` because `Placing::BelowRsp` is chosen when `align > 16` or `size > MAX_FIXED_STORAGE_BYTES`. The certificate must bound this per-call dynamic size; the docs' `H_dynstack` covers it abstractly but does not name this site.

**Belongs in residual analysis:** yes — `H_dynstack`/L2 certificate, and the "storage" half of the `for_scope`/`allocate_stack` budget. The docs' `Runs_B` disables `exhausts` at `allocate_stack`; this is the code that makes that sound only if the room is charged.

### d.2 Open-type local allocation — `prologue.rt:282–292`

```rattle
282:     fn allocate(&mut self, term: TermIndex) -> Result<(), Refusal>
283:         ensures { OnOk result (Emits self.old self.new (I� plan. spec.Allocate plan term)) }
284:     {
285:         self.load_table(Rcx, term)?;
286: 
287:         // Even an empty buffer has room for a word, which a call through a descriptor may store.
288:         self.emit(Lea(Rax, at(Rsp, -1)));
289:         self.emit(Alu(AluOp::Sub, Rax, Mem(at(Rcx, SIZE))));
290:         self.emit(Alu(AluOp::And, Rax, Imm(-16)));
291:         self.lower_stack(Rax);
```

This is the prologue path for a local whose layout is open (generic size), distinct from `with_storage`. It lowers `rsp` by a table-driven size (a 64-bit `SIZE` word), test-first, no probe. It can be a large frame; the claimed span must cover it.

**Belongs in residual analysis:** yes — same `H_dynstack` bucket as d.1; do not treat "prologue" as one fixed `for_frame` weight only.

### d.3 Witness-pool allocation — `generic/pools.rt:271–291`

```rattle
271:     fn allocate_pool(&mut self, local: Local, member: Member) -> Result<(), Refusal>
...
278:         let size = member.pool.size;
279:         self.emit(Mov(Rax, Mem(self.local_home(member.pool.first)?.address)));
280: 
281:         // No stack has room for more, and the product can't wrap.
282:         self.load_word(Rdx, (1 << 62) / size as u64);
283:         self.emit(Alu(AluOp::Cmp, Rax, Reg(Rdx)));
284:         self.asm.refer(JumpIf(Condition::Above), Symbol::Runtime(Runtime::Overflow));
285: 
286:         self.emit(Imul(Rax, Imm(size as i32)));
287:         self.emit(Mov(Rdx, Reg(Rsp)));
288:         self.emit(Alu(AluOp::Sub, Rdx, Reg(Rax)));
289:         self.lower_stack(Rdx);
```

This is the `with_witness` pool allocation (the `for_scope` region). Note the **product guard** at 282–284: it aborts with `Runtime::Overflow` if `count > (1<<62)/size`, before multiplying. That is a *type/table-sized* overflow guard, not a stack check; the actual stack check is `lower_stack` at 289. The product guard can fire even when the stack has room, and it uses the **same** `Runtime::Overflow` trap as a stack overflow (see d.6). The docs' `for_scope` row should cite this site; `H_dynstack` must bound `pool.size * count`, not just `pool.size`.

**Belongs in residual analysis:** yes — dynamic `for_scope` room and the "all overflows look alike" classification.

### d.4 `MakeRoom` moves `rsp` before the check — `call.rt:198–206`, spec `Call.antt:42–48`

```rattle
198:     pub fn make_room(&mut self, count: usize)
199:         requires { 16 * count ≤ MAX_OFFSET }
200:         ensures { Adds self.old self.new (spec.MakeRoom count) }
201:     {
202:         if count > ALWAYS_IN_REGISTERS {
203:             self.emit(Lea(Rsp, at(Rsp, at_depth(stack_room(count)).offset)));
204:             self.check_stack();
205:         }
```

```rattle
42: abbrev pub MakeRoom : (count : ℕ) → Fragment
43: MakeRoom count =
44:     Given (count ≤ 2 ^ 31)
45:       (When (ltb 3 count) (Is (Lea Rsp (below Rsp (stack_room count))) ▹ CheckStack))
```

`stack_room count = 16 * (count - 3)` (`Call.antt:38–40`). The window between `Lea rsp` and `CheckStack` is `16*(count−3)`, which can exceed a page and even `reserve`. A signal delivered there writes its frame at an `rsp` that may be below the claimed bottom. `Codegen.antt:61–62` explicitly says room for arguments is taken first and tested second.

**Belongs in residual analysis:** yes — `L2.sig`/`E_sig`. Not a guard-page skip inside the claimed span; a delivery-window problem. Fix: use `LowerStack` (test-first) or bound `count` so the window is ≤ `reserve`.

### d.5 Thunk `OpenFrame` moves `rsp` before the check — `thunks.rt:226–253`, spec `Prologue.antt:149–155`

```rattle
250:     asm.emit(Lea(Rsp, bottom));
251:     asm.emit(Alu(AluOp::Cmp, Rsp, Reg(R15)));
252:     asm.refer(JumpIf(Condition::Less), Symbol::Runtime(Runtime::Overflow));
```

```rattle
149:   -- A thunk's frame is small, so it may test afterwards.
150:   abbrev pub OpenFrame : Fragment
151:   OpenFrame = Given ((locals_depth plan �%≤ plan.greatest_depth) ∧ (fixed_size ≤ 2 ^ 31)) (
152:       StoreWord (below Rsp 8) Rbp
153:       ▹ Is (Lea Rbp (below Rsp 8))
154:       ▹ Is (Lea Rsp (below Rbp fixed_size))
155:       ▹ CheckStack)
```

The spec's justification is only "a thunk's frame is small". But `has_few_parameters` permits `function.parameters.len() < MAX_OFFSET/32 − 1` (`thunks.rt:134–138`), so `fixed_size = 80 + 32*nparams` can be arbitrarily large in principle (up to ~2 GiB); it is not bounded by a page or by `reserve`. The same signal-window issue as d.4 applies.

**Belongs in residual analysis:** yes — `L2.sig`/`E_sig`; the comment's "small" should be a proved bound (`fixed_size ≤ reserve` or a test-first sequence), not an assumption.

### d.6 Every non-user MIR abort compiles to the same overflow trap — `statement.rt:654–662`

```rattle
654: #[total]
655: fn trap_for(kind: AbortKind) -> Runtime
656:     ensures { result ≡ spec.trap_for (abort_kind_of kind) }
657: {
658:     match kind {
659:         AbortKind::UserAbort => Runtime::Panic,
660:         _ => Runtime::Overflow,
661:     }
662: }
```

`Statement.antt:71–73` states the same. Thus explicit `abort stack_overflow`, `abort heap_overflow`, `abort table_overflow`, and `abort type_overflow` all reach `_overflow` (`[0xcc,0x0f,0x0b]`) and surface as `overflowed`. `has_cause`/`Explanation` is the *only* way to tell which MIR abort it was. The docs say this ("all overflows look alike"), but the concrete lowering site is not cited; it belongs in the residual-channel discussion because a program can discharge `ensures` via an explicit `abort heap_overflow`/`type_overflow` that is indistinguishable from a stack abort at the trap.

**Belongs in residual analysis:** yes — `NoResidualAbort`/`has_cause` classification; also supports D3's "do not infer the abort kind from the trap".

### d.7 A child thread unmaps its stack and assumes no signal handlers — `thread.rt:314–338`

```rattle
314: /// The thread gives up its own stack, and doesn't touch it again before it exits. No signal has a
315: /// handler, so Linux doesn't use the stack either. Handlers would have to be blocked first.
316: fn end_child(asm: &mut Assembler, reserve: i32)
...
332:     asm.bind(not_left);
333:     asm.emit(Mov(Rsi, Reg(Rsp)));
334:     unmap(asm, Rbx);
335:     asm.bind(gone);
336:     asm.emit(Mov(Rdi, Imm(0)));
337:     linux::call(asm, SYS_EXIT);
```

After `unmap`, the thread's region is gone; if a subscribed signal with a handler arrives, Linux writes the signal frame at the (now unmapped) `rsp` or uses a handler stack. The runtime explicitly relies on "No signal has a handler". `DETAILS.md:49–57` already restricts the signal regime; `E_sig` must either exclude user handlers entirely (as the plan proposes for M1) or include this window. The docs mention `E_sig` and handler exclusion but not this concrete unmapped-stack window.

**Belongs in residual analysis:** yes — `E_sig`/handler exclusion; a handler installed by the program invalidates this runtime assumption.

### d.8 TLS and child-region arithmetic — `thread.rt:349–369`, `:372–379`, `:405–418`

```rattle
349: /// Puts in `r14` the distance from a thread local's symbol to this thread's copy. The room for the
350: /// copy starts at the page in `rsi`. This also changes `rax`, `rcx` and `rdx`.
351: pub fn find_thread_pointer(asm: &mut Assembler)
...
376:     asm.emit(Lea(R15, at(Rbx, reserve)));
377:     asm.emit(Mov(Rsp, Reg(Rsi)));
378:     asm.emit(Mov(Rbp, Imm(0)));
```

```rattle
409:     asm.emit(MovAbs(Rcx, pages::ADDRESS_SPACE_BYTES));
410:     asm.emit(Alu(Cmp, Rsi, Reg(Rcx)));
411:     asm.emit(Cmov(Condition::Above, Rsi, Rcx));
412: 
413:     load_locals_size(asm);
414:     asm.emit(Alu(Add, Rsi, Reg(Rcx)));
415:     asm.emit(Alu(Add, Rsi, Imm(reserve)));
416:     asm.emit(Alu(Add, Rsi, Imm(ENTRY_BYTES)));
417:     pages::round_up_to_pages(asm);
```

The child region is `stack_size + locals_size + reserve + ENTRY_BYTES`, rounded up. `enter_stack` sets `r15 = region + reserve` and `rsp = stack end`; the locals area sits above the stack end. This is the exact spawn accounting. `Budget.thread_size` computes `bytes_for(stack) + bytes_for(reserve+16) + bytes_for(locals)`; separate page rounding can differ from the runtime's single rounding, so the agreement (including the `bytes_for` huge-size zero case) is a lemma to check, not an assumption. This supports the docs' `thread_overhead`/`locals_size` accounting, and explains why `find_thread_local` is not a per-call cost (D2).

**Belongs in residual analysis:** yes — TLS/thread-start accounting; confirms D2.

### d.9 Runtime helpers use 16 bytes below `rsp` — `report.rt:27–31`, `futex.rt:71–73`

```rattle
27:     asm.emit(Store(Width::Bits64, at(Rsp, -16), Rdi));
28:     asm.emit(Store(Width::Bits64, at(Rsp, -8), Rsi));
...
31:     asm.emit(Lea(Rsi, at(Rsp, -16)));
```

```rattle
71:     asm.emit(Lea(R10, at(Rsp, -16)));
72:     asm.emit(Store(Width::Bits64, at(R10, 0), Rax));
73:     asm.emit(Store(Width::Bits64, at(R10, 8), Rdx));
```

The docs say runtime routines use at most 16 bytes (`lib.rt:7–8`) and that `reserve` covers them, but do not name the panic-report and futex-timeout sites. They are within `reserve` as long as compiled `rsp >= r15`; if `rsp` is in a move-first window (d.4/d.5), a helper is not called there, so this is only an `E_rt` breakdown item.

**Belongs in residual analysis:** yes, as explicit `E_rt` evidence; not a new channel.

### d.10 Remap clamps the mapping end below `rsp` — `pages.rt:140–149`

```rattle
140:     asm.emit(MovAbs(Rax, USABLE_BYTES));
141:     asm.emit(Alu(AluOp::Cmp, Rdx, Reg(Rax)));
142:     asm.jump(RelativeOp::JumpIf(Condition::Above), to_failed);
143: 
144:     // The pages have to end below 2^47.
145:     asm.emit(Alu(AluOp::Sub, Rax, Reg(Rdx)));
146:     asm.emit(Alu(AluOp::Cmp, Rax, Reg(Rsp)));
147:     asm.emit(Cmov(Condition::Below, Rax, Rsp));
148:     asm.emit(Alu(AluOp::Cmp, Rdi, Reg(Rax)));
149:     asm.jump(RelativeOp::JumpIf(Condition::Above), to_failed);
```

This is a **mapping-placement** use of `rsp` as an upper bound, not a stack access. It matters to E8/placement only if `rsp` is below the true stack top during a move-first window; with the current code, `remap` is a runtime routine called from compiled code at `rsp = caller_rsp − 8` with `caller_rsp >= r15`, so the clamp is conservative. Mention as a cross-check, not a residual channel.

### d.11 The existing per-thread frame model already tracks dynamic storage — `function/src/Frames.antt:15–29`

```rattle
15: pub data Frame : Type 0 where
16:   call_frame : Frame
17:   storage_frame : (size align : ℕ) → Frame
...
20: abbrev pub frames_after : Thread → List Frame → List Frame
21: frames_after (at_node (op (inr _) _) _) frames = call_frame ∷ frames
22: frames_after (at_node (ret _) _) frames = drop 1 frames
23: frames_after (at_node (op (inl (on_world (plain (allocate_stack size align)))) _) _) frames =
24:     storage_frame size align ∷ frames
25: frames_after (at_node (op (inl (on_world (plain (free_stack _ _)))) _) _) frames = drop 1 frames
26: frames_after (at_node (op (inl (reserve (for_scope size))) _) _) frames =
27:     storage_frame size 0 ∷ frames
28: frames_after (at_node (op (inl (reserve end_of_scope)) _) _) frames = drop 1 frames
29: frames_after _ frames = frames
```

The docs call this "existing abstract frame list per thread" and "structural hint ... not reusable directly" (`first-actions.md:30,597`). That is too pessimistic: `frames_after` is the exact step relation for the four dynamic constructs, including `storage_frame` sizes. The proposed `StackThread.frames`/`used` can mirror it and the `H_dynstack` obligation can be stated over it. It has no byte limit or `r15` comparison, so it is a carrier, not a proof.

**Belongs in residual analysis:** yes — as the carrier for `H_dynstack`/`L1.credit`; recommend reusing rather than reinventing.

### d.12 Quantitative reserve check (supporting, not a new channel)

`Reserve.antt` says 4112 is "room for `stack_bytes` and a return address, or for two words and the page that the vDSO's clock may use." The actual constants:

```rattle
32: abbrev pub max_variables : ℕ
33: max_variables = 13
...
36: abbrev pub frame_bytes : ℕ
37: frame_bytes = 8 * (max_variables + 1)
...
39: abbrev pub scratch_bytes : ℕ
40: scratch_bytes = 8 * scratch_words
```

```rattle
206: abbrev pub max_calls : ℕ
207: max_calls = 21
```

```rattle
84: abbrev pub scratch_words : ℕ
85: scratch_words = 178
```

`frame_bytes = 112`; `frames_bytes = 8 + 112*22 = 2472`; `scratch_bytes = 1424`; `stack_bytes = 3896`; with the extra return address the doc mentions, 3904 ≤ 4112 (without it, 3896). The vDSO path is `8 (call try_clock) + 8 (alignment) + 8 (call vDSO) + 4088 = 4112`. Both fit, confirming the doc's "count 4088 through reserve once". This is a **verified supporting fact**, not a new channel. It also shows the reserve is tight: any new runtime helper outside the table routines that uses more than 16 bytes (or a second vDSO page) invalidates the 4112 claim.

---

## (e) Claims safe to keep as-is

The following can remain verbatim (or with only the range fixes in §c):

1. **The hole.** `MayEndAs _ (aborted _) _ = Unit {μ}` accepts every non-panic `AbortKind`; `user_abort` is `Lift (may_panic ≡ true)`; `faulted` is `Lift ⊥` (G3–G5).
2. **`total` is halting, not progress.** `IsCorrect.terminates` quantifies `Terminates` over fair `Meets` runs and has no existence claim; an abort is a halt (G8, G12).
3. **Four stack sites plus table.** `runs_out` is static for `for_frame`, `for_scope`, `allocate_stack`, `find_thread_local` (stack) and `for_tables` (table); `exhausts` turns each into `halted (aborted kind)` (M2–M4).
4. **`Limit` cannot ban stack.** `DoesOnly` has only `requests`, `panics`, `runs_out_of_heap`; the comment says it may still run out of stack/tables or need a layout (L1–L2).
5. **`Fold` cannot ban stack/table/type.** `Allows _ _ = Unit {0}` and `MayAbort _ _ = Unit {0}` are catch-alls; the comment says every fold allows them (L5–L6).
6. **Five abort kinds.** `user_abort`, `stack_overflow`, `heap_overflow`, `type_overflow`, `table_overflow` (M11).
7. **`RuntimeConfig` shape.** `stack_size` is the thread default; `thread_overhead` is `reserve + 16`; `table_space` is loaded with the file and no theorem uses it; `uses_avx512`; `inputs` (C2, R22).
8. **`stack_size` is not the root budget.** The main path's `stack` is the launched `stack_size` (RLIMIT-derived/default), `pick_most`/`pick_sizes` cap/fallback it; `B` is separate (C8, R11–R13; with the D13 wording refinement).
9. **The runtime already does the handshake plumbing.** `sysinfo`, `getrlimit(RLIMIT_STACK)`, `rt_sigprocmask(3, rbx, 0, 8)` probe, halving, `r15 = claimed_bottom + reserve`, `exit_group` after `main` (R7, R14–R17, R29).
10. **`reserve = 4112` covers the vDSO page and helpers.** `stack_bytes = 3896` + return address 8 fits; the vDSO path is 4112 (R20–R21, d.12).
11. **`main`'s thunk is 16 bytes of entry overhead.** `Call main` 8 + `Sub rsp,8` 8 = `ENTRY_BYTES = 16` (R29, D1).
12. **`main_thunk` checks `r15` and jumps to `Runtime::Overflow` on failure; the prologue `LowerStack` checks before moving `rsp`; `CheckStack` is the shared check** (R29–R32).
13. **The runtime helper stack use is at most 16 bytes, or a page for the clock** (R1, d.9).
14. **`overflow` is `SIGTRAP`/`overflowed`; `ud2` is `SIGILL`/`panicked`; `KeepsClaim.ensures` applies only to `exited code`; `has_not_crashed` forbids `crashed`** (C4–C5, R5, C18).
15. **A killed process keeps `always`, `limit`, `has_not_crashed`, and an `Explanation`; `ensures` says nothing of it; `ends` is about every fair run** (C5–C6, C13; `DETAILS.md:113`).
16. **`IsBuiltFrom` has `meets` and `is_compiled` over `file_of bytes`; `MeetsClaim` quantifies host/launch/may_hang/start/allocator under `IsHost`/`IsStart`** (C1, C7).
17. **`IsAlwaysNeeded` already permits `sysinfo`, `getrlimit`, `rt_sigaction`, `exit_group`, and `rt_sigprocmask` arg0=3; no new syscall permission is needed for the handshake** (C10, R31).
18. **`stack_size_at` and `config_at` are as described; `largest_stack` is ~21 TiB** (C8–C9).
19. **`DETAILS.md:11/46/59/66/98–99/105/107/113/115/117` and `THREAT_MODEL.md:15`, `THREAT_MODEL_DETAILS.md:21/23/27/56–57/252/385`, `semantics/README.md:76–79/109`, `CLAIM.md` L11/L12/L18/L20/U7/pagingError, `X86User/Linux/Settings.antt:54,65`** are exact as quoted (C29–C34; with the L13 line fix).
20. **The witness programs and quantitative claims:** `quadratic`, `allowing/machine_code`, `cat`, the `variants.sh` heap witness, `alloc.rt`/`vec.rt`, the 8 KiB largest local, and the O3 tail-call note (W1–W8).
21. **Optimization levels** are exactly `Dev`, `-O3`, `--baseline`, `-O3 --whole-program`; no O0–O2 or LTO flag (R26).
22. **The `IsBuiltFrom`/`MeetsClaim`/`KeepsClaim` field names and the `RunsWell` fields** are exact; only the `MeetsClaim` citation range needs fixing (C5–C7, D4).
23. **The codegen refinement's vDSO/signal carriers exist and say what the docs say:** `ListsClock`, `KeepsToSubset`, `sizes_stack`, `HasRights`, `WaitsForReturn`, `is_fatal`/`MayGrant`/`IsNeverKilled` (C13–C18).
24. **`follows_table` is the descriptor table, not the function table** — `proof-obligations.md:96` states this and it is consistent with `RunsAs.follows_table` (`Executable.antt:334–336`).
25. **`reserve`'s 4112 arithmetic is not arbitrary:** `stack_bytes` 3896 and the vDSO 4088 path both fit, with 208 bytes spare for the table path (R20–R21).

---

## (f) Recommended text edits

These are the edits that change a load-bearing statement. Range-only fixes are in §c.

### f.1 Fix the handshake inequality (D1)

**Where:** `runtime-notes.md:40`, `:62`; `proof-obligations.md:305–311`; `README.md:131–132`.

Replace the "room against `B + E_rt + E_sig`" sentence with one of:

```text
S0 = rsp at the handshake point; C = claimed bottom page (r13); r15 = C + reserve.
Option A (B measured at verified main entry):
    S0 - r15 >= B_root + ENTRY_BYTES + E_sig
Option B (B measured from the claimed span):
    S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig
```

and add:

> `ENTRY_BYTES = 16` is the whole entry overhead: `Call main` pushes 8 and the thunk's `Sub rsp,8` subtracts 8. Do not add the thunk's 8 separately. `reserve` is below `r15`; it is counted once, in the claimed-span form, not again in the `S0 − r15` form.

This resolves both the 4112 double count and the 24-vs-16 entry-byte count.

### f.2 Reclassify `find_thread_local` (D2)

**Where:** `first-actions.md:65–66`; `proof-obligations.md:56`, `:263`; `README.md:125–128`.

Replace "`for_scope`, `allocate_stack`, `find_thread_local` (first TLS use) are also in scope of `φ(f)`/the certificate" with:

> `for_scope` and `allocate_stack` are per-invocation dynamic-stack obligations. `find_thread_local` is a stack-abort site in `Machine.antt`, but this backend does not allocate at first use: `main` reads the static copy with `r14 = 0` (`thread.rt:155–156`), and a spawned thread's copy is part of its region's `locals_size` at thread start (`thread.rt:349–369,405–418`). Charge TLS to `locals_size`/thread startup, not to `φ(f)`.

And in `proof-obligations.md:56`, change "sum of all dynamic scopes/allocations/TLS ≤ frame weight" to "sum of all dynamic `for_scope`/`allocate_stack` room ≤ the frame weight, plus the thread's `locals_size` at startup".

### f.3 Reframe `L2.probe` and add the move-first window (D3)

**Where:** `proof-obligations.md:98` (and the L2.probe lemma at `:249`).

Replace "claim_stack's eager probe and r15 checks are practical defences but L2.probe must still be proved" with:

> `claim_stack`'s probe grows the stack VMA to the lowest claimed page, so every access in `[r15, entry_rsp]` is mapped once the handshake succeeds. `L2.probe` therefore has two parts: (i) every compiled access is within `[r15, entry_rsp]` (from L2.rsp/L2.abi and the frame bound); (ii) any `rsp` decrease before its `r15` check is at most `reserve`, or is test-first. The move-first sites are `MakeRoom` (`call.rt:202–204`, `Call.antt:42–48`) and thunk `OpenFrame` (`thunks.rt:250–252`, `Prologue.antt:149–155`); they belong in L2.sig/E_sig. A page-touch decomposition is not needed for the claimed span and, if required literally, would reject the current backend's normal prologue and dynamic allocations.

If the paper wants to keep the page-touch rule as a *defence in depth*, say so explicitly and add the cost: every frame > 4096 must emit probes.

### f.4 Fix the `Claim.antt` range (D4)

**Where:** `first-actions.md:271–272`; `proof-obligations.md:123`.

`Claim.antt:52–97` → `Claim.antt:52–57` (`KeepsClaim`) and `:102–116` (`MeetsClaim`); `RunsWell` is `:59–97`.

### f.5 Fix the `Program.antt` range (D5)

**Where:** `first-actions.md:425`, `:521`.

`Program.antt:78–86` → `Program.antt:78–88` (`meets` 82–84; `is_compiled` 86–88).

### f.6 Fix the `CLAIM.md` L13 citation (D6)

**Where:** `first-actions.md:145–146`; `proof-obligations.md:190`.

`CLAIM.md` L13 "at the start the stack is within its limit" → `CLAIM.md:264` (L13; `:262` is the header). Keep `L13 (lines 262–268)` for the whole L13 range.

### f.7 Fix the `DETAILS.md:47-48` citation (D7)

**Where:** `proof-obligations.md:202` (E17).

`DETAILS.md:47-48` → `DETAILS.md:44` (real-time/deadline policy); optionally add `:60` (timed waits).

### f.8 Fix the `with_id` attribution (D8)

**Where:** `proof-obligations.md:102`.

Replace "`Program.antt` ... (`code_of`, `with_id`)" with "`Program.antt:64` (`code_of`); `with_id` is in `codegen/lemmas/Theorem.antt:58,131–140`".

### f.9 Fix the "program can break these" citation (D9)

**Where:** `proof-obligations.md:197` (E12).

Keep `DETAILS.md:60-64` for the assumptions; quote `DETAILS.md:68` for "A program can break these by its own calls, and no proof sees that".

### f.10 Fix the `claim_stack` arithmetic shorthand (D15)

**Where:** `runtime-notes.md:19`.

Replace "`rbx = round_down(r12)`, `rbx = rbp - rbx`, `rbx += 4096`" with "`rsi = round_down(r12)`; `rbx = rbp − rsi`; `rbx += 4096`; on success `r13 = rbx`".

### f.11 Fix `reserve.rt` line and date (D10, D11)

**Where:** `runtime-notes.md:30`; `first-actions.md:3`.

- `tables/src/reserve.rt:9-10` → `:9-12` (the literal 4112 is line 12).
- `3237c14 (2026-12-20)` → `3237c14` (commit 2026-12-17; memo read 2026-12-20).

### f.12 Clarify `locals_size` and `thread_overhead` (D14, D17)

**Where:** `proof-obligations.md:263`; `runtime-notes.md:35`.

- "`MeetsClaim.locals_size` exists for spawned threads" → "`MeetsClaim.locals_size` is the per-thread locals room; `config_at` folds it into `thread_overhead` for spawned threads, while `main` uses the executable's static copy."
- "thread_overhead is never read by start code, only CountsReserve and the model" → add "`Budget.thread_size`/`asks` read it for spawn accounting".

### f.13 Add the new sites to the L2 carrier lists

**Where:** `proof-obligations.md` §3(d)/(e), §5.2 E9/E14; `first-actions.md` §1.7.

Add, with the exact lines from §d:

- `statement/storage.rt:169–192` (dynamic `with_storage`);
- `prologue.rt:282–292` (open-type local);
- `generic/pools.rt:271–291` (witness pool);
- `call.rt:198–206` / `Call.antt:42–48` (`MakeRoom`);
- `thunks.rt:226–253` / `Prologue.antt:149–155` (`OpenFrame`);
- `statement.rt:654–662` (`trap_for`);
- `thread.rt:314–338` (child unmap/no-handler);
- `report.rt:27–31`, `futex.rt:71–73` (16-byte helpers);
- `function/src/Frames.antt:15–29` (reuse for `H_dynstack`).

### f.14 Add a checkout note to the memos

**Where:** top of `runtime-notes.md`, `first-actions.md`, `witness-notes.md`.

> Checkout note: the working tree is the `rattle/` subtree of commit `3237c14` with the prefix stripped; drop `rattle/` for local paths. `x86-model/` is a sibling in the commit and is not in the working tree; CLAIM.md and `X86User/Linux/Settings.antt` were verified from the git store at the same commit.

---

## Appendix: exact excerpts used above

### A.1 `Guarantee.antt:59–72`

```rattle
abbrev pub MayEndAs {κ μ} : Claim {κ, μ} → Outcome → List Event → Type μ
MayEndAs claim (returned value) trace =
    (status : ℕ) ∧ status < 256
    ∧ (int u8 (pos status) ≡ value)
    ∧ claim.ensures status (calls_in trace)
MayEndAs claim stopped trace =
    (earlier : List Event) ∧ (last : Event) ∧ (status : ℕ) ∧ (earlier ++ [ last ] ≡ trace)
    ∧ IsExit last status
    ∧ claim.ensures (status % 256) (calls_in earlier)
MayEndAs claim (aborted user_abort) _ = Lift {0, μ} (claim.may_panic ≡ true)
-- It ran out of heap, stack or room for tables, or it used a type that is too large or too deeply
-- nested to lay out.
MayEndAs _ (aborted _) _ = Unit {μ}
MayEndAs _ faulted _ = Lift {0, μ} ⊥
```

### A.2 `Machine.antt:57–64`

```rattle
-- Only these operations can run out of room. When there is enough is for a backend to promise.
abbrev pub runs_out : Thread → Option AbortKind
runs_out (at_node (op (inl (reserve for_frame)) _) _) = some stack_overflow
runs_out (at_node (op (inl (reserve (for_scope _))) _) _) = some stack_overflow
runs_out (at_node (op (inl (reserve for_tables)) _) _) = some table_overflow
runs_out (at_node (op (inl (on_world (plain (allocate_stack _ _)))) _) _) = some stack_overflow
runs_out (at_node (op (inl (on_world (find_thread_local _ _ _))) _) _) = some stack_overflow
runs_out _ = none
```

### A.3 `Machine.antt:125–127`

```rattle
  exhausts : {kind : AbortKind} (thread : Thread)
      → runs_out thread ≡ some kind
      → StepBy program threads world me thread (halted (aborted kind) world.trace)
```

### A.4 `Limit.antt:44–54`

```rattle
  -- It may still run out of stack or of room for tables, or use a type with no layout.
  pub record DoesOnly (Allowed : Builtin → Type 0) : Type 0 where
    pub requests : (trace : List Event)
        → MayHaveTrace program main trace
        → ∥ RequestsOnly program.system_calls Allowed trace ∥₁
    pub panics : (trace : List Event)
        → MayEnd program main (aborted user_abort) trace
        → ∥ Allowed (abort user_abort) ∥₁
    pub runs_out_of_heap : (trace : List Event)
        → MayEnd program main (aborted heap_overflow) trace
        → ∥ Allowed (abort heap_overflow) ∥₁
```

### A.5 `Fold.antt:68` and `83–87`

```rattle
Allows _ _ = Unit {0}
```

```rattle
-- Every fold allows running out of stack or of room for tables, and a type with no layout.
abbrev pub MayAbort : Fold → AbortKind → Type 0
MayAbort fold user_abort = fold.may_abort ≡ true
MayAbort fold heap_overflow = IsAmong fold.only (abort heap_overflow)
MayAbort _ _ = Unit {0}
```

### A.6 `Program.antt:78–88`

```rattle
pub record IsBuiltFrom (limits : CompilationConfig) (config : RuntimeConfig)
    (crates : List CrateCode) (main : ℕ) (bytes : List ℕ) : Type 1 where
  -- What is proved of the MIR holds of the executable. No field can range over universes, so
  -- `meets_any_claim` in `Lemmas/AnyClaim.antt` gives this for larger claims, from the next field.
  pub meets : (claim : Inputs → Claim {0, 0})
      → IsVerified x86_64 limits linux_calls linux_loader crates main claim
      → MeetsClaim config (program_of limits crates) main claim (file_of bytes)
  -- If the MIR never faults, the executable does only what it allows.
  pub is_compiled :
      Closed.IsClosed (program_of limits crates)
      → IsCompiledFrom config (program_of limits crates) main (file_of bytes)
```

### A.7 `thread.rt:143–165` (`run_main`)

```rattle
fn run_main(asm: &mut Assembler, main: Symbol, reserve: i32, fills: &Fills)
...
{
    fill_in_pointers(asm);

    asm.emit(Mov(Rbx, Reg(R13)));
    asm.emit(Lea(R15, at(Rbx, reserve)));
    asm.emit(Mov(Rbp, Imm(0)));
    asm.emit(Mov(R14, Imm(0)));
    fills.make_tables(asm);

    // This comes last, since it also empties the store buffer, which the proof needs before `main`.
    ignore_broken_pipes(asm);

    asm.refer(Call, main);
    asm.emit(Mov(Rdi, Reg(Rax)));
    linux::call(asm, SYS_EXIT_GROUP);
}
```

### A.8 `launch.rt:180–201` (`probe`)

```rattle
fn probe(asm: &mut Assembler, reserve: i32, failed: Label)
...
{
    asm.emit(Mov(Rsi, Reg(R12)));
    pages::round_down_to_pages(asm);
    asm.emit(Mov(Rbx, Reg(Rbp)));
    asm.emit(Alu(Sub, Rbx, Reg(Rsi)));
    asm.emit(Mov(Rsi, Reg(Rbx)));
    asm.emit(Alu(Add, Rbx, Imm(4096)));

    asm.emit(Lea(Rcx, at(Rbx, reserve)));
    asm.emit(Alu(Add, Rcx, Imm(16)));
    asm.emit(Alu(Cmp, Rcx, Reg(Rsp)));
    asm.jump(JumpIf(Condition::Above), failed);

    asm.emit(Mov(Rdi, Imm(NO_SUCH_OPERATION)));
    asm.emit(Mov(Rdx, Imm(0)));
    asm.emit(Mov(R10, Imm(linux::SIGNAL_SET_BYTES)));
    linux::call(asm, SYS_RT_SIGPROCMASK);
}
```

### A.9 `main_thunk.rt:33–45`

```rattle
fn start_and_jump(asm: &mut Assembler, main: ItemId, items: &[ItemId])
...
{
    asm.emit(Alu(AluOp::Sub, Rsp, Imm(8)));
    asm.emit(Alu(AluOp::Cmp, Rsp, Reg(R15)));
    asm.refer(JumpIf(Condition::Less), Symbol::Runtime(Runtime::Overflow));

    start_all(asm, items);

    asm.emit(Alu(AluOp::Add, Rsp, Imm(8)));
    asm.refer(Jump, Symbol::Function(main));
}
```

### A.10 `statement/storage.rt:181–190`

```rattle
        let saved = self.spill(Rsp)?;
        self.load_extent(term)?;

        self.emit(Mov(Rcx, Reg(Rsp)));
        self.emit(Alu(AluOp::Sub, Rcx, Reg(Rax)));
        self.emit(Alu(AluOp::And, Rcx, Reg(Rdx)));
        self.emit(Alu(AluOp::And, Rcx, Imm(-16)));
        self.lower_stack(Rcx);

        self.emit(Mov(Rax, Reg(Rsp)));
```

### A.11 `prologue.rt:288–291`

```rattle
        self.emit(Lea(Rax, at(Rsp, -1)));
        self.emit(Alu(AluOp::Sub, Rax, Mem(at(Rcx, SIZE))));
        self.emit(Alu(AluOp::And, Rax, Imm(-16)));
        self.lower_stack(Rax);
```

### A.12 `generic/pools.rt:282–289`

```rattle
        self.load_word(Rdx, (1 << 62) / size as u64);
        self.emit(Alu(AluOp::Cmp, Rax, Reg(Rdx)));
        self.asm.refer(JumpIf(Condition::Above), Symbol::Runtime(Runtime::Overflow));

        self.emit(Imul(Rax, Imm(size as i32)));
        self.emit(Mov(Rdx, Reg(Rsp)));
        self.emit(Alu(AluOp::Sub, Rdx, Reg(Rax)));
        self.lower_stack(Rdx);
```

### A.13 `call.rt:202–204`

```rattle
        if count > ALWAYS_IN_REGISTERS {
            self.emit(Lea(Rsp, at(Rsp, at_depth(stack_room(count)).offset)));
            self.check_stack();
        }
```

### A.14 `thunks.rt:250–252`

```rattle
    asm.emit(Lea(Rsp, bottom));
    asm.emit(Alu(AluOp::Cmp, Rsp, Reg(R15)));
    asm.refer(JumpIf(Condition::Less), Symbol::Runtime(Runtime::Overflow));
```

### A.15 `statement.rt:658–661`

```rattle
    match kind {
        AbortKind::UserAbort => Runtime::Panic,
        _ => Runtime::Overflow,
    }
```

### A.16 `thread.rt:314–315` and `336–337`

```rattle
/// The thread gives up its own stack, and doesn't touch it again before it exits. No signal has a
/// handler, so Linux doesn't use the stack either. Handlers would have to be blocked first.
```

```rattle
    asm.emit(Mov(Rdi, Imm(0)));
    linux::call(asm, SYS_EXIT);
```

### A.17 `thread.rt:405–418`

```rattle
pub fn find_region_size(asm: &mut Assembler, reserve: i32)
...
{
    asm.emit(MovAbs(Rcx, pages::ADDRESS_SPACE_BYTES));
    asm.emit(Alu(Cmp, Rsi, Reg(Rcx)));
    asm.emit(Cmov(Condition::Above, Rsi, Rcx));

    load_locals_size(asm);
    asm.emit(Alu(Add, Rsi, Reg(Rcx)));
    asm.emit(Alu(Add, Rsi, Imm(reserve)));
    asm.emit(Alu(Add, Rsi, Imm(ENTRY_BYTES)));
    pages::round_up_to_pages(asm);
}
```

### A.18 `report.rt:27–31` and `futex.rt:71–73`

```rattle
    asm.emit(Store(Width::Bits64, at(Rsp, -16), Rdi));
    asm.emit(Store(Width::Bits64, at(Rsp, -8), Rsi));

    asm.emit(Mov(Rdi, Imm(STANDARD_ERROR)));
    asm.emit(Lea(Rsi, at(Rsp, -16)));
```

```rattle
    asm.emit(Lea(R10, at(Rsp, -16)));
    asm.emit(Store(Width::Bits64, at(R10, 0), Rax));
    asm.emit(Store(Width::Bits64, at(R10, 8), Rdx));
```

### A.19 `function/src/Frames.antt:15–29`

```rattle
pub data Frame : Type 0 where
  call_frame : Frame
  storage_frame : (size align : ℕ) → Frame

-- What a thread has on its stack after its next step.
abbrev pub frames_after : Thread → List Frame → List Frame
frames_after (at_node (op (inr _) _) _) frames = call_frame ∷ frames
frames_after (at_node (ret _) _) frames = drop 1 frames
frames_after (at_node (op (inl (on_world (plain (allocate_stack size align)))) _) _) frames =
    storage_frame size align ∷ frames
frames_after (at_node (op (inl (on_world (plain (free_stack _ _)))) _) _) frames = drop 1 frames
frames_after (at_node (op (inl (reserve (for_scope size))) _) _) frames =
    storage_frame size 0 ∷ frames
frames_after (at_node (op (inl (reserve end_of_scope)) _) _) frames = drop 1 frames
frames_after _ frames = frames
```

---

## Appendix: verification commands

For reproducibility, the checks used were:

```powershell
git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git rev-parse HEAD
git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git log -1 --format="%H%n%an <%ae>%n%ad%n%s"
git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git ls-tree --name-only HEAD
git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git hash-object -- <local-file>
git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git rev-parse HEAD:rattle/<path>
```

Targeted reads used `Get-Content <file> -TotalCount N | Select-Object -Skip M`, and targeted searches used `Select-String` with explicit paths/globs. No recursive build or test was run.

The `x86-model` excerpts came from:

```powershell
git -C <store> show HEAD:x86-model/x86-user/docs/CLAIM.md
git -C <store> show HEAD:x86-model/x86-user/antt/X86User/Linux/Settings.antt
```
