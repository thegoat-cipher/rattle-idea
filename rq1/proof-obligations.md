# RQ1 — Proof-obligation decomposition and precondition ledger for Theorem 1

Status: working decomposition against `anthropics/rattle` @ `3237c14`. Paths are relative to that tree unless prefixed `x86-model/`. **[proposed]** = new definition/lemma not in the tree; **[check]** = not settled from the extracted documents. Nothing here is a proof. Companion memo: `rq1/first-actions.md` (§1 and §4.3 assumed; deltas argued here and marked).

Sources read at this commit: `logic/guarantees/src/{Guarantee,Limit,Verified,Calls}.antt`; `logic/semantics/machine/src/{Machine,Thread,Fairness}.antt`; `logic/semantics/language/src/Syntax.antt` (`AbortKind`); `logic/triples/src/{Fold,Measure,Rule,Leading}.antt`; `compiler/backend/refinement/behavior/src/{Behavior,Budget}.antt`; `.../refinement/linux/specs/{Claim,Executable,Settings,Rights,NewMemory,Vdso,Subset,Observe}.antt`; `.../linux/lemmas/{Linked,AnyWorld,InFlight,Limit}.antt`; `.../linux/lemmas/Follows/Mapping/{Stack,Claim}.antt`; `.../refinement/codegen/specs/Program.antt`, `.../codegen/lemmas/Theorem.antt`; `.../refinement/threads/src/Theorem.antt`; `.../refinement/{DETAILS.md,function/README.md,x86/README.md,model/README.md}`; `docs/THREAT_MODEL_DETAILS.md`; `x86-model/x86-user/docs/CLAIM.md` (cited by L-number and line of the extracted copy).

---

## 1. Theorem 1 and corollaries (paper-ready restatement)

Fix a MIR program `p` (`RattleDenotation.Program.Program`, linked by `Guarantees.Crates.link`), a `Guarantee.Claim` `K`, a root budget `B : ℕ`, the final ELF `E` (`file_of bytes`, `link/specs/Loading.file_of`), and a shared table `φ : FunctionId → ℕ`.

**Theorem 1 (Stack-Bounded Totality, `[proposed]`).** Assume (i) `⊢_res p : K@B` (L1, §2); (ii) `IsBuiltFrom_φ(p, E, φ)` (§4): existing `IsBuiltFrom` holds and a certificate `(π, ρ)` decodes from `E`'s bytes and passes the checker `V(φ, E, π, ρ)`, with `TableAgree(φ, p)`; (iii) the environment/resource ledger of §5 holds for the launch and world of the run. Then for every input `x ⊨ requires(p)` whose launch/world satisfies (iii), **every fair run of `E` on `x` that is not killed by an external fatal signal** (`IsNeverKilled`, `linux/specs/Executable.antt`; `Run-Fair`) satisfies:
1. its calls and replies are those of a fair run `r ∈ Runs_B(p, x)` of the instrumented MIR machine, in the same order, and it ends the same way (`Behavior.Explanation`, `Behavior.Shows`);
2. `r` takes no `StackFault`, and the executable never aborts `stack_overflow` at the four `Machine.runs_out` stack sites;
3. if `K.total = some A`, the run ends `exited` and `K.ensures` holds of the trace it showed (subject to `apart_from_reports`/`is_report`); if `K.total = none`, every `exited` code meets `K.ensures` (`Claim.KeepsClaim.ensures`).

Consequently, **given that a fair non-killed run exists** (ledger E16), at least one completed run exists and satisfies `K.ensures`.

Accounting required in the statement (refines first-actions §4.3):
- **Externally killed runs.** `MeetsClaim.keeps` holds "under any scheduler, fair or not, and through a kill"; a process counts as killed only if it dies of a signal the world sent as fatal (`Executable.was_killed`, `has_sent`, `Subscription.kills`). `DETAILS.md:113`: a killed process keeps `always` and `main`'s limit, "`ensures` says nothing of it", `is_explained` still gives a MIR run with its whole trace. Clauses (1)–(3) are therefore conditioned on non-killed runs only; killed runs get `KeepsClaim.always`/`limit`/`has_not_crashed` and an `Explanation` from `RunsWell.is_explained`, nothing about `ensures` or stack. `[check]` the exact `Status` that `observe (was_killed)` produces for a killed process (must not be `crashed`; read `X86User/Linux/Observe` on the model side).
- **Handshake failure.** If the preamble's `getrlimit(RLIMIT_STACK)` check fails, the executable exits via `exit_group` (already in `Executable.IsAlwaysNeeded`) with a reserved status before `main`; that run does not satisfy arbitrary `ensures`. Paper position `[proposed]`: `K` is asserted only on runs with `Handshake_ok`; failing runs yield the reserved exit code, and `K.ensures` may be required to reject it. Alternative: condition `MeetsClaim` on `Handshake_ok`. Pick one before L3 (first-actions §1.5).
- **Fair-run existence.** `IsFair` (`Fairness.antt`) is a property of a `Run`; `Terminates` is `∀ run → Starts → Assumed → ¬NeverHalts`, and `Claim.ends` is likewise `∀ run → Run-Fair`. Both are vacuous if no fair run exists. `IsCorrect.starts` supplies only a start state (`Verified.StartsWith.starts`). Existence is new: E16.
- **Table/type residuals.** `MayEndAs _ (aborted _) _ = Unit` covers all non-panic `AbortKind`s (`Syntax.antt`: `stack_overflow`, `heap_overflow`, `table_overflow`, `type_overflow`, `user_abort`); Theorem 1 removes only the stack channel for non-killed runs. `table_overflow` (`reserve for_tables`, also at `with_witness`/generic `dyn`, `semantics/README.md:77`) and `type_overflow` remain; `Limit.DoesOnly` covers only requests, panics, heap; `Fold.Allows`/`MayAbort` have no stack/table row. State residuals in §8 of the paper.
- **Environment preconditions** are `IsHost`/`IsStart`/`Launch-valid` plus §5; they are not packaged in today's `MeetsClaim`, which quantifies `host, launch, may_hang, start, allocator` satisfying `IsHost`/`IsStart`.

**Corollary 1 (escape hatch closed, stack-scoped).** No `total`/non-panic proof whose only discharge on some run is a stack abort has a `⊢_res p : K@B` derivation: `Keep^B_K` has no `StackFault`/`aborted stack_overflow` case `[proposed]`. Monotonicity (`⊢_res p:K@B` ⇒ `B' ≥ B`): **[check]** direction and rules (`Allow(n)` weakening). `table_overflow`/`type_overflow` not covered.

**Corollary 2 (non-vacuity, scoped).** Given satisfiable `requires`, an environment satisfying (iii), and a fair non-killed run, the run completes and `ensures` holds. Not specification consistency (`requires { ⊥ }`); not other abort channels.

---

## 2. L1 — MIR resource soundness

### 2.1 Actual definitions (unchanged, trusted)

| Definition | File | Use in L1 |
|---|---|---|
| `Claim`, `Assumptions`, `MayEndAs`, `IsCorrect`, `Meets`, `main_call`, `usual_assumptions`, `apart_from_reports` | `logic/guarantees/src/Guarantee.antt` | contract shape; `MayEndAs _ (aborted _) _ = Unit` is the hole; `Meets` = `is_fair` + `since`/`settles` |
| `DoesOnly`, `KeepsWithin`, `RequestsOnly` | `logic/guarantees/src/Limit.antt` | `KeepsWithin none = Unit`; `DoesOnly` omits stack/table/type |
| `IsVerified`, `IsCorrectForAllInputs`, `StartsWith`, `Loader` | `logic/guarantees/src/Verified.antt` | what the existing build theorem consumes |
| `Outcome`, `State`, `ending`, `runs_out`, `StepBy` (`moves halts performs violates calls_platform misuses_platform exhausts cleans_up spawns spawn_fails`), `Step`, `Steps`, `Starts`, `MayEnd`, `MayHaveTrace`, `Deadlocked` | `logic/semantics/machine/src/Machine.antt` | `runs_out` (lines 57–64): `for_frame`, `for_scope _`, `for_tables`, `allocate_stack _ _`, `find_thread_local _ _ _`; `exhausts` halts `aborted kind` |
| `Thread`, `Computation`, `Caller`, `new_thread`, `ThreadStep` (`chooses`, `reserves`, `calls`, `returns`) | `logic/semantics/machine/src/Thread.antt` | call/return structure; `callers : List Caller` mirrors the call chain |
| `Run`, `IsFair` (`to_threads`, `to_writes`), `MayHang`, `in_calls`, `is_runnable`, `NeverHalts`, `Terminates` | `logic/semantics/machine/src/Fairness.antt` | fair-run quantifier; `MayHang` from `Assumptions.returns` via `may_block` |
| `Status`, `Snapshot`, `Shows`, `Explains`, `Explanation`, `Allows`, `Source`, `StartsIn`, `IsSafe` | `compiler/backend/refinement/behavior/src/Behavior.antt` | bridge to executable snapshots; `Explanation` holds a `Run source.program`, clock, `is_fair`, `explains` |

### 2.2 New layer `[proposed]` (no trusted-definition edits)

`StackMachine` (M1 name; lives in a new `rattle/logic/stack/` project, `[check]` placement):
- `ActiveFrame = (FunctionId × ℕ)`, `StackThread = (Thread × List ActiveFrame × ℕ used)`, invariant `used = Σ_{(f,w)∈frames} w`.
- Decorated steps mirror `ThreadStep`/`StepBy`: `calls` to `g` requires `used + w(g) ≤ B` (else terminal `StackFault`); `returns` pops head, `used' = used − w(head)` guarded by `w(head) ≤ used`; `reserves`, `allocate_stack`, `find_thread_local` leave `used` unchanged and disable the MIR `exhausts` rules (covered by the frame weight); `reserve for_tables` keeps `table_overflow` (residual). Ordinary steps, world calls, atomics, faults, spawn-refusals take the MIR rule unchanged. **No `spawn` rule** (sequential subset: `Runs_B` only over programs never reaching `spawn`).
- `Runs_B(p, x)` = fair decorated runs from `new_thread (main_call main)` with the initial `calls` step pushing `(main, w(main))`; `StackFault` is a terminal decorated outcome distinct from `Outcome`. `w` is the logic-side image of `φ` (§4).
- `Keep^B_K(p) ≡ ∀ x. x ⊨ requires(p) → ∀ r ∈ Runs_B(p,x). NoStackFault(r) ∧ Effects(r) ⊆ Allowed(K) ∧ (K.total = some A → NonKilledFairHalts(r) ∧ Ends(r) ⊨ K.ensures) ∧ (K.total = none → Returns(r) → Ends(r) ⊨ K.ensures)`.
- `⊢_res p : K@B` is a judgment of a resource-extended triple logic whose semantics is `Keep^B_K`; its call rule carries an `Allow(n)` ghost with side condition `n ≥ w(g)` and callee verified at `Allow(n − w(g))` (guarded `ℕ` subtraction, no unguarded `−`). It **extends** the existing `Logic` triples (`Rule.antt` `Ghost/fold/pre/post`, `Leading` least-fold, `Measure`/`sep.Cost` for termination): `⊢_res` = old `⊢ p : K` component **and** stack component, so L3 reuses `IsBuiltFrom.meets` unchanged (§4). **[check]** mechanizability of `Allow` and of a "must-not-stack-abort" fold field (`Fold.MayAbort` has `Unit` for stack; `Limit` has no row).

### 2.3 Induction / credit invariant and split of labour

Per decorated run step maintain `Inv(r, t)`: each thread's `frames` flatten to its `Thread`'s `callers` chain; `used_i = Σ w` over thread `i`'s active chain; for the sequential subset only thread 0, `Allow(B − used)` is held at the current program point; every `w(f)` in the chain was charged by a `calls` step and is restored by the matching `returns`. Induction is over the derivation of `⊢_res`, with an inner induction over the decorated run for `Keep^B`.

Prove (new):
- **L1.sim** (projection): erasing `frames`, `used`, and deleting `StackFault` steps from a decorated run yields a `Steps` derivation in `Machine` that takes no `exhausts` at a stack site; `reserve for_tables`/`type_overflow` `exhausts` survive. `[check]` interaction with `pauses` and `wakes_up` (stuttering steps preserved).
- **L1.credit**: invariant above; arithmetic in `ℕ` with explicit `w ≤ n` guards.
- **L1.sound**: `⊢_res p : K@B → Keep^B_K(p)` for the sequential subset, by induction on rules (`call`, `return`, ordinary, `choose`, loop/least-fold, abort cases; `StackFault` excluded).
- **L1.toLogic** (bridge): the old component of `⊢_res` gives `IsCorrect` fields (`ends_well`, `always`, `terminates`, `threads_return`, `keeps_limit`) for the original `Machine` via existing soundness lemmas (`Guarantees.Proofs.Endings/Termination/Threads`); the stack statement is separate, so no existing theorem is weakened.
- **L1.fair-exists** `[proposed]`: from any reachable `Starts` state of the sequential subset there is a fair `Run` (`pauses` gives a run; fairness needs a scheduler lemma choosing runnable threads round-robin; `IsFair.to_threads/to_writes`). **[check]** whether a meta-lemma over `Run` suffices (dependent choice over `Step`) or an existence axiom is needed; the executable side also needs a fair world (E16).

Assumed unchanged: the trusted `Machine`/`Thread`/`Fairness`/`Guarantee`/`Limit`/`Behavior` definitions; `Guarantees.Proofs.*`; `Fold`/`Limit` soundness for the old component. New trusted surface: none if `StackMachine` and `Allow` are proved in the new project; `⊢_res` is new syntax only if the prover emits stack certificates `[check]`.

| L1 item | Proved where | Status |
|---|---|---|
| `StackMachine` types, decorated steps, `Runs_B`, `StackFault` | new `rattle/logic/stack/` | to build (M1 item 1); no `axiom` |
| `Allow : ℕ →` ghost algebra, call/return/loop rules | new `logic/stack/` on `Rule`/`Leading`/`Measure` | to build (M1 item 2); `Fold.MayAbort`/`Limit` cannot express stack |
| projection to `Machine.Step` (`L1.sim`) | new; reads trusted `StepBy`/`ThreadStep` | to prove |
| `L1.sound` for toy P0–P3, N2 rejection | new | M1 item 3 |
| `L1.toLogic` bridge for the old component | reuse `Guarantees.Proofs` | assumed unchanged |
| `L1.fair-exists` | new | `[check]` existence axiom or meta-lemma |
| `Machine`, `Thread`, `Fairness`, `Guarantee`, `Limit`, `Behavior` | existing trusted files | edit none |

---

## 3. L2 — Certificate soundness

`V(φ, E, π, ρ)` is the checker's decidable relation on the final bytes; `(π,ρ)` is proposed by an untrusted analyzer; the checker arithmetic is range-bounded (AnTT 32-bit wrap history, `THREAT_MODEL_DETAILS.md:385`; use `ℕ` with guards, `[check]` encoding). Clusters:

**(a) Decoding and per-PC rsp invariant.** `π` assigns each `FunctionId f` and each PC in its body a local offset `d(pc)` from `f`'s entry `rsp` (at the first instruction, after the `call` push), decoded from `E`'s bytes. Checker soundness needs: bytes decode to what the model decodes (model `decoding/` `Decoding`, `Encoded`, `Readers`, `Proofs/*`; trusted `x86/specs/Subset.antt`; `x86/specs/Instruction.antt` `MayRun`/`Step`; `x86/lemmas/Execute.antt`); `file_of bytes` corresponds to the loaded image at the function entry (`link/specs/Loading`, `linux/lemmas/Follows/Mapping/Loaded.antt` `IsLoadedAs`, `linux/lemmas/Linked.antt` `IsLinkedAt`); the invariant is checked flow-insensitively through direct jumps, calls, returns, and branches (join = max). Carriers: trusted `x86` `Subset`; untrusted `model/decoding`, `model/execution`, `assembly/lemmas/Encodes.antt` (proof-shape precedent). New: the checker, its `Valid` predicate, **L2.decode**, **L2.rsp**. The certificate is an independent check on the same final bytes as the compiler's `IsBuiltFrom`; it does not inherit a decoder from it.

**(b) Call/return ABI and `φ(f)` bound.** `x86/specs/Processor.antt` (`Abi`), `x86/specs/Instruction.antt`, `function/src/{Simulation,Frames}.antt`, and `function/README.md` ("Frames: They may have any size. The code checks the stack, and may abort wherever MIR asks for some" — the existing function proof carries **no** frame bound). `φ(f)` is the local maximum excursion of `f`'s own frame, including the 8-byte return-address slot at call sites: `φ(f) = max_{pc∈f} d(pc)` (d clipped at the call instruction's post-push offset). The whole-run bound is the sum along the active chain `Σ_i φ(f_i)` (recursion handled by `Allow`, §2), not a recursive equation. Obligations: **L2.abi** (entry rsp canonical: alignment and offset per `Abi`; every `call`/indirect `call`/tail-`jmp` site leaves and restores rsp exactly; `ret` restores to pre-call rsp; no path enters `g` except at its entry PC with the invariant; `φ(g)` charged at each call site); **L2.argv/retval** (argument/return registers do not touch the stack outside `φ`). `x86/specs/Internal/{Permissions,Showing,Atomics}` and `x86/lemmas/User/{Step,Keep,Thread,Memory,Control}` carry per-instruction rights facts. New: no existing theorem bounds frames; `Implements` (function) is over MIR-vs-code with ordinary memory and does not see Linux or callees (`function/README.md`).

**(c) Indirect-target closure incl. `dyn` tables / fn pointers.** `ρ` maps each indirect site to a finite set of `FunctionId`s closed over address-taken functions, `dyn`/vtable tables, fn pointers, witness caches; `φ` at the site is `max_{g∈ρ(site)} φ(g)`. Existing machinery: `instances/src/Program.antt` ("MIR's machine, where a call may also run a specialized function"; `with_no_instances` in `linux/specs/Lemmas/Instances.antt`), `instances/src/{Declaring,Proofs/Calls}`, `function/src/Cache.antt` ("cache of witness tables is outside MIR's memory, written only by locked updates; loops bounded"), `codegen/baseline/refinement` (`Internal/Uses` `function_constants`, `in_constants`), `threads/src/Theorem.antt` (`IsLinked.implements : (region) → (f) → Implements processor (setting_of build region) f` — per-region settings). Obligation **L2.dyn**: every runtime indirect target lies in `ρ` and its entry matches `g`'s canonical entry; table bytes agree with MIR table contents (via the existing code/table correspondence in `IsBuiltFrom`, not the untrusted analyzer). **[check]** mapping from specialized instances/regions to `FunctionId`s and whether `ρ` must distinguish instance entry points; `Program.code_of` maps `(id, function)` only. Note: `linux/lemmas/Follows/Table.antt` and `logic/linux/descriptors/Table.antt` concern the **descriptor** table (`follows_table`), not function tables.

**(d) Stack-clash probes and guard-page growth.** Model facts in `x86-model/x86-user/docs/CLAIM.md`: L13 (line 262) start stack within limit, `mmap_base` no higher than `guard` pages below the floor the limit allows; lines 104–107 `WorldAction.growStack` on "an access that the model makes", optional before the first needed; L18 (line 280) a page Linux touches can be brought in unless `mustFault`/`pastEof` (else killed externally, `pagingError`). `DETAILS.md:98`: "Hitting a guard page counts as a crash, so a backend has to check the stack." Carriers: `X86User/Linux/Mm/Stack` (`extendStack`), `Mm/Touch` (`askToGrow`, `faultIn`, `probeBelowStack`, `probeReadable`), `model/execution` (`Accesses`), `linux/specs/Rights.antt` (`HasRights`), `linux/specs/NewMemory.antt` (`WaitsForReturn`), `linux/lemmas/Follows/Mapping/{Stack,Claim}.antt` (init stack `floor`, `size_fits`; `rt_sigprocmask`'s probe that grows the stack), `x86/lemmas/User/Memory.antt`. `probeReadable` in CLAIM.md is for **syscalls** (and `rt_sigprocmask`'s address read), not a user-code stack-clash rule. New program duty **L2.probe** `[proposed]`: any straight-line `rsp` decrease `≥ 4096` (including `sub rsp, imm`, `enter`, `lea`+`mov`, dynamic `for_scope`/alloca sizes, and the prologue of any frame larger than a page) must be decomposed by the checker into page-spaced touches before any other stack access, or the checker rejects; `enter` nesting is excluded by L20. Each spawned thread's stack is mapped by `clone`/`mmap` with `stack_size` and `thread_overhead` (`Budget.thread_size`, `Settings.stack_size_at`), covered by normal access; the root stack is Linux's (`DETAILS.md:11`). Gap: CLAIM.md has no statement that a touch of a non-adjacent page triggers growth — the model grows only at the faulting access, so a skipped guard page is a `pagingError`/crash (`[check]` exact CLAIM line for the jump case; L18 + the `pagingError` row, lines 180–190).

**(e) vDSO 4088 + signal envelope + handler frames.** CLAIM.md L11 (line 258): `Host.vdsoFile`, `Settings.vdsoStack` bytes of caller stack (`DETAILS.md:46`: at most 4088), `keepCalleeSaved`, `Vdso.entries` may omit functions; `linux/specs/Vdso.antt` (`ListsClock`), `linux/specs/Observe.antt` (`sizes_stack`), `x86/lemmas/User/Step.antt` (vDSO exceptions noted in `x86/README.md`), `linux/lemmas/Follows/Vdso.antt`. Obligation: 4088 counted in `E_rt` at every runtime `clock_gettime` call; the vDSO call is an ordinary call whose code is unproved (the model assumes its stack use). Signals: CLAIM.md L11/L12 (line 261: "The size of stacks for handlers is not checked strictly"), "Signals and interruptions" rows (signals from outside, delivered frames, `sigprocmask`, `signalfd` `take`, `queueFull`, `pagingError`), `DETAILS.md:49–57` (subscribed-set restrictions, exceptions for faults, core-dumping signals, late blocking, `signalfd`), `linux/specs/Executable.antt` (`Subscription`, `is_fatal`, `may_dump`, `MayGrant`, `outside`, `terminates`, `dumps_core`), `linux/lemmas/Follows/Signals/*` (`Actions`, `Arrival`, `Seat`, `Seating`, `Signals`, `Taking`, `Trap`, `Return`, `Steps`, `Subscribed`, `Clone`, `Exit`, ...), `model/process/src/Proofs/Handlers.antt`, `linux/lemmas/InFlight.antt`. New envelope **E_sig** `[proposed]`: worst-case kernel-written signal frame (FPU/XSAVE state, alignment, no `SA_ONSTACK`) plus the handler body's certified frame depth (or exclude subscriptions that reach user handlers) plus `E_rt`. `sigaltstack` excluded (first-actions §1.9); unbounded nesting excluded (`DETAILS.md:52`).

**(f) Table agreement with the logic table.** `TableAgree(φ, p)` `[proposed]`: `φ` is the same finite map in the checker's `V`, in the logic's `⊢_res` weights `w`, and in `IsBuiltFrom_φ`; canonical serialization (P0) and coverage of every reachable `FunctionId` (including `dyn` instances/regions). Bridge **L2.agree**: `TableAgree(φ,p) ∧ IsBuiltFrom(...) ⇒ ∀ f, φ(f) = w(f)`, and `V`'s per-function bound is stated against the same `φ`. Since `program_of limits crates` (`Program.antt`) identifies functions by `ℕ` (`code_of`, `with_id`), the table domain is the MIR function id; the executable-side entry is `entry_of by_thunk sides.main` (`Theorem.antt`) for `main` and the link table for others; **[check]** how `entry_of` maps ids to loaded addresses for all functions (theorem uses only `main`'s signature) — new linking lemma needed.

Carrier summary for L2:

| Cluster | Existing library that carries it | Existing library that needs new work |
|---|---|---|
| (a) decode/rsp | `x86/specs/{Subset,Instruction}`, `model/decoding`, `linux/.../Follows/Mapping/Loaded` | checker + `L2.decode`, `L2.rsp`; mapping `file_of` ↔ loaded instr addresses |
| (b) ABI/`φ(f)` | `x86/specs/Processor`, `function/src/{Simulation,Frames}`, `x86/lemmas/User/*` | `L2.abi`; frame bound absent from `Implements` |
| (c) dyn closure | `instances/src/Program`, `function/src/Cache`, `threads/src/Theorem` | `L2.dyn`; region/instance ↔ `FunctionId`, table-source cover |
| (d) probes/growth | `X86User/Linux/Mm/{Stack,Touch}`, `Follows/Mapping/{Stack,Claim}`, `Rights`, `NewMemory` | `L2.probe`; CLAIM.md lacks user-code probe rule |
| (e) vDSO/signals | `Vdso`(`ListsClock`), `Follows/Vdso`, `Follows/Signals/*`, `model/process/Proofs/Handlers` | `L2.vdso`, `L2.sig`, `E_sig`; handler stack unchecked (L12) |
| (f) table agreement | `Program.code_of/with_id`, `Theorem.entry_of`, `IsBuiltFrom` | `L2.agree`; explicit `TableAgree` relation and canonical serialization |

---

## 4. L3 — Composition

### 4.1 How `IsBuiltFrom` and `MeetsClaim` connect today

- `Program.IsBuiltFrom limits config crates main bytes` (`codegen/specs/Program.antt`, record `Type 1`): `meets : (claim : Inputs → Claim {0,0}) → IsVerified x86_64 limits linux_calls linux_loader crates main claim → MeetsClaim config (program_of limits crates) main claim (file_of bytes)`; `is_compiled : Closed.IsClosed (program_of limits crates) → IsCompiledFrom config (program_of limits crates) main (file_of bytes)`.
  `Theorem.is_built` builds it from `is_compiled`; `Theorem.is_linked` instantiates; `linked_is_executable` (`linux/lemmas/Linked.antt`) turns `IsCompiledFrom` into `IsExecutableOf` (`RunsAs`: `is_defined`, `keeps_to_subset`, `has_rights`, `waits_for_return`, `follows_table`, `is_explained`, `is_allowed`).
- `MeetsClaim.run` (`linux/specs/Claim.antt`) quantifies `host launch may_hang start` with `IsHost ... host launch` and `IsStart host may_hang file launch start`, over every `allocator`, returning `RunsWell` (`is_defined`, `keeps_to_subset`, `has_rights`, `waits_for_return`, `follows_table`, `keeps`, `is_explained`, `has_cause`, `ends`). `IsHost` (`Executable.antt`) carries the environment hooks: `evidence`, `is_modeled` (`Host.Valid`), `has_features`, `enables_avx`, `has_avx512`, `lets_sigpipe_in`, `is_loose` (`Launch-loose`), `is_unfiltered` (`NeedsCall` + `is_usual_use`), `lists_clock`. `MeetsClaim` also has `loads`, `no_writable_code`, `locals_size`, `locals_need_it`.
- `RunsWell.has_cause` yields `∥ Explanation source may_hang ... ∥₁` only for `Run-Fair` + `IsNeverKilled`; `ends` is `∀ run → Run-Fair → ... → ¬(status = none)` without `IsNeverKilled`.

### 4.2 What `IsBuiltFrom_φ` must add `[proposed]`

`IsBuiltFrom_φ(p, E, φ) ≡ ∃ crates main bytes. IsBuiltFrom limits config crates main bytes ∧ program_of limits crates = p ∧ TableAgree(φ, p) ∧ ∃ π ρ. V(φ, E, π, ρ) ∧ Handshake(E, B) ∧ Cover(ρ, crates)`.

- New relation, **not** an edit to `IsBuiltFrom` (`meets`/`is_compiled` stay trusted and unchanged; first-actions §4.1). `TableAgree`, `Cover` (all `ρ` targets are functions/instances of `p`), `Handshake(E, B)` (preamble's `getrlimit` check of `B + E_rt + E_sig + 4088` exists and exits with the reserved code on failure; `sysinfo` for memory; all calls already in `IsAlwaysNeeded`: `sysinfo`, `getrlimit`, `rt_sigaction`, `exit_group`, read-only `rt_sigprocmask`, `DETAILS.md:66`).
- New composition **L3.cert** `[proposed]`: `IsBuiltFrom_φ(p,E,φ) ∧ ⊢_res p:K@B` ⇒ for every `IsHost`/`IsStart`/`allocator` and every fair non-killed `Run` of `E`, the `Explanation` run in `RunsWell.has_cause` (a `Run source.program`, a MIR run) can be replayed as a `Runs_B` run with `used ≤ B` throughout, with no `StackFault`. Concretely: (1) `KeepsClaim`/`ends` from `MeetsClaim` for `always`/`limit`/`ensures` via the old `⊢` component of `⊢_res` giving `IsCorrect` and `IsBuiltFrom.meets`; (2) a **no-stack-abort refinement** over `Explanation`: at every snapshot time the MIR step in the explanation is `reserve for_frame`/`for_scope`/`allocate_stack`/`find_thread_local` or a call/return; the executable instruction sequence implementing it never touches below `entry_rsp − (Σ φ(f_i) + E_rt + E_sig + 4088)`; L2.abi + L2.probe + L2.dyn + L2.vdso give the executable side, L1.credit gives `Σ φ ≤ B`, the ledger gives `RLIMIT_STACK ≥ B + E_rt + E_sig + 4088`, hence no guard-page hit/`pagingError`/`stack_overflow` on non-killed runs. `[check]` `has_cause`/`Explanation` gives `Shows`/`MayAsk`/`refusals_in` at snapshot times, not instruction-by-instruction correspondence; CLAIM.md case 1 gives per-instruction comparison through the model, while `RunsWell.has_cause` states only `Explanation` of snapshots. L3.cert must use the model's case-1 correspondence via `is_defined`/`RunsAs` or prove a new link from `Explanation` to the instruction stream — the main L3 gap.
- **Handshake in the trace / claim conditioning.** `Handshake_ok` is decidable from `launch.stackLimit` (`Settings.stack_size_at`, `largest_stack`, `Launch-stackLimit`) and `B`: `toNat launch.stackLimit ≤ largest_stack → toNat launch.stackLimit ≥ B + E_rt + …` (or default above `largest_stack`). On `¬Handshake_ok` the preamble calls `exit_group(reserved)` before entering `main`; `is_explained` still gives an `Explanation`; the claim's exit mapping (`Shows.has_exited` requires the exit call in the trace; `IsExit`, `MayEndAs stopped`; `[check]` the `stopped`-vs-`exited` mapping) must be stated: **option A** `K.ensures` rejects `reserved` — but `MeetsClaim.keeps : ∀ now → Reachable → KeepsClaim` would then fail on handshake-failure runs unless `MeetsClaim` is conditioned; **option B** (recommended): Theorem 1 is stated for launches with `Handshake_ok`; failing runs exit `reserved` and meet only `always`/`limit`/`has_not_crashed`. `keeps` quantifies all reachable states regardless of handshake, so `IsBuiltFrom_φ`'s claim statement must be a *new* `MeetsClaim_φ` with `Handshake_ok` a hypothesis on `runs`, or a separate field — not a change to `Claim` `[check]`. Runtime calls outside the trace (`sysinfo`, `getrlimit`, `rt_sigprocmask` read) are already in `IsAlwaysNeeded`; their stack frames are in `E_rt`, uncertified — L2 leaves `E_rt` parametric or certifies runtime frames (new).
- **Existing `IsBuiltFrom` fields kept trusted/unchanged:** `meets` (claims proved by the old logic; `L1.toLogic` supplies its `IsCorrect` input); `is_compiled` (gives `IsCompiledFrom` → `IsExecutableOf` → `RunsAs` for the non-claim facts: `is_defined`, `keeps_to_subset`, `has_rights`, `waits_for_return`, `follows_table`, `is_explained`, `is_allowed`); `Theorem.is_built`, `is_linked`, `linked_is_executable`; `MeetsClaim` fields as they stand. `MeetsClaim.keeps`/`ends`/`has_cause` are reused for clauses (1)/(3) and killed runs; `RunsWell.is_defined` etc. are reused for (iii).
- **Killed-run behaviour preserved:** `RunsWell.keeps` (all reachable states), `is_explained` (any run incl. killed), `MeetsClaim.no_writable_code` are untouched; `is_fatal`/`was_killed`/`IsNeverKilled` and `MayGrant` (no core-dumping second thread) remain the only kill notion; a killed run may be killed before/after any instruction, and the `Handshake_ok` hypothesis claims nothing about it. `Subscription` handling for handshake-failure exits: an unsubscribed fatal signal during the preamble is still `is_fatal` and killed; if the exit wins the race it is `exited reserved` (`DETAILS.md:113`: "An exit, panic or crash that wins the race counts as itself").

### 4.3 Target statement shape (paper form, `[proposed]`)

```
MeetsClaim_φ defaults p main claim φ E  :=
  ∃ crates main' bytes. IsBuiltFrom ... crates main' bytes
  ∧ program_of ... crates = p
  ∧ ∃ π ρ. V(φ, E, π, ρ) ∧ TableAgree(φ, p) ∧ Cover(ρ, crates)
  ∧ ∀ launch. Handshake_ok launch B →
      ∀ host may_hang start allocator.
        IsHost ... → IsStart ... →
        ∀ run. Run-Fair run → IsNeverKilled run.state →
          ∃ rexp ∈ Runs_B(p, inputs_of launch).  NoStackFault(rexp)
          ∧ Explanation rexp (source_of defaults p main) run
          ∧ (claim.total = some A → Ends rexp ⊨ ensures)
          ∧ (claim.total = none → Returns rexp → Ends rexp ⊨ ensures)
```

where `Explanation rexp ... run` is the `Behavior.Explanation` relation with the underlying `Run` replaced by the `Runs_B` run; `L3.cert` is the implication `MeetsClaim_φ` from `IsBuiltFrom_φ` and `⊢_res`; `L3.handshake` supplies the `Handshake_ok` guard on `IsHost`/`Launch-valid` (E6, E15); `L3.strip` is the killed-run clause. `MeetsClaim_φ` is a new record (or a new field in a new `IsBuiltFrom_φ`), not an edit to `MeetsClaim`/`IsBuiltFrom`; the existing `meets` remains the trusted route for all claims that do not mention stack budgets.

---

## 5. Trusted statement / proved lemma / assumption, and ledger

### 5.1 Inventory

| Kind | Statement (name) | Exact path |
|---|---|---|
| Trusted definition | `Machine`, `Thread`, `Fairness`, `Guarantee`, `Limit` | `logic/semantics/machine/src/*.antt`, `logic/guarantees/src/*.antt` |
| Trusted definition | `x86` `Subset` (instructions executable may run; AVX-512 host needs) | `compiler/backend/refinement/x86/specs/Subset.antt` (`DETAILS.md:21,38-39`) |
| Trusted definition | `Behavior`, `Budget`, `Source`, `Snapshot`; `MeetsClaim`, `RunsWell`, `KeepsClaim`, `IsCompiledFrom`, `IsExecutableOf`, `IsHost`, `IsStart` | `behavior/src/*.antt`; `linux/specs/{Claim,Executable,Settings,...}.antt` |
| Trusted theorem | `IsBuiltFrom` fields `meets`, `is_compiled`; `Theorem.is_built`, `is_linked` | `codegen/specs/Program.antt`; `codegen/lemmas/Theorem.antt` |
| Trusted theorem | `IsLinked`, `ThreadsAreCorrect` | `threads/src/Theorem.antt`; `threads/src/Proofs/Theorem.antt` |
| Trusted theorem | `linked_is_executable`, `executable_meets_claim` | `linux/lemmas/Linked.antt`; `linux/specs/Lemmas/Claim.antt` |
| Trusted theorem | `AnyWorld`, `InFlight`, `Limit` (consequences) | `linux/lemmas/{AnyWorld,InFlight,Limit}.antt` |
| Trusted theorem | `Logic` soundness (triples → `IsCorrect`), `IsVerified` consumers | `logic/triples/**`, `logic/sep/**`, `logic/guarantees/src/Proofs*` |
| Untrusted/proved libs | `x86/*`, `model/*`, `function/*`, `threads/*`, `linux/**` proofs | `compiler/backend/refinement/*` (`DETAILS.md:109-118`) |
| New proved lemma | `L2.decode`, `L2.rsp`, `L2.abi`, `L2.dyn`, `L2.probe`, `L2.vdso`, `L2.sig`, `L2.agree` | new `rattle/compiler/backend/refinement/stack/` `[proposed]` |
| New proved lemma | `L1.sim`, `L1.credit`, `L1.sound`, `L1.toLogic`, `L1.fair-exists` | new `rattle/logic/stack/` `[proposed]` |
| New proved lemma | `L3.cert`, `L3.handshake`, `L3.strip` | new `rattle/compiler/backend/refinement/stack/` `[proposed]` |
| New trusted relation | `IsBuiltFrom_φ`, `V`, `TableAgree`, `Handshake_ok`, `E_rt`, `E_sig` | `[proposed]`; `IsBuiltFrom_φ` must not edit `Program.antt` |
| Assumption (model) | x86-64-v3 model + Linux 6.18 intent; `CLAIM.md` L1–L21, U1–U13, Fairness | `x86-model/x86-user/docs/CLAIM.md`; `DETAILS.md:38-48` |
| Assumption (compiler) | "That it writes anything is tested, and not proved"; `HasNoWritableCode`, static-pie, loadable | `DETAILS.md:98-104` ("Limits"), `DETAILS.md:38-41` |

### 5.2 Precondition ledger (every premise, E1–E24)

| # | Premise | Where it appears / why new |
|---|---|---|
| E1 | CPU x86-64-v3 (+ AVX; + `HasAvx512` iff `uses_avx512`), chip/hypervisor/kernel per `CLAIM.md` L1–L10, L19, L21 | `CLAIM.md` L1–L10/L19/L21; `Executable.IsHost.has_features/has_avx512`; `DETAILS.md:38` |
| E2 | Linux 6.18 acts as intended; no kernel/chip defect in the run; model's Lean twin = model | `CLAIM.md` "Linux itself"; `DETAILS.md:40-45`; assumption, unproved |
| E3 | L20 program duties (instruction subset, no self-modifying code, no ENTER nesting, no priority locks, non-temporal/lock rules); "meets L20 by an argument that isn't checked" | `CLAIM.md` L20 (line 282); `DETAILS.md:39-41`; `Executable.KeepsToSubset`; trusted `x86/specs/Subset.antt` |
| E4 | File loadable (static-pie, read-only segments, no writable code, no interpreter/`binfmt`/hugetlbfs; unchanged); `meets` gives `loads`, `no_writable_code`; addresses not below `mmap_min_addr`; file size bounds | `MeetsClaim.loads`, `no_writable_code`; `CLAIM.md` L16, L13; `DETAILS.md:62-64,98-100`; `HasNoWritableCode` |
| E5 | `main` runs on Linux's own stack; at start stack within limit; `mmap_base` ≥ `guard` pages below the floor (or capped `highestBase`), `guard` gap | `CLAIM.md` L13 (line 262); `Follows/Mapping/Stack.antt` (`floor`, `size_fits`, `segment_is_below_floor`); `Settings.largest_stack`; `DETAILS.md:11` |
| E6 | **`RLIMIT_STACK ≥ B + E_rt + E_sig + 4088`** at handshake and throughout (no other process changes it; no `prlimit64` lowering) | `Settings.stack_size_at` uses `Launch.stackLimit`; `CLAIM.md` L13/U6/U7 (U7: outside process changes "the limit on its stack"); `DETAILS.md:11,105,107`; numeric inequality vs `B` is **new** |
| E7 | **Memory: `RLIMIT_AS`/`RLIMIT_DATA`, commit/overcommit, RAM+swap allow B pages + statics + tables + runtime**; no `ulimit -v` squeeze; `mustFault`/`pastEof` absent; pages can be brought in (L18) | `CLAIM.md` L17, L18 (lines 279–280); `DETAILS.md:105-107` ("Under `ulimit -v` or strict overcommit, what ours claims is lost to the heap"; "`ulimit -d`, `ulimit -v` and memory and swap have to allow for statics and tables"); `Budget.table_space` unused (`Budget.antt:29`); **new numeric premise** |
| E8 | Linux grows `main`'s stack on each touch within limit; does not refuse `growStack` except for RLIMIT/mapping below (`pagingError`); `growStack` optional acts picked as needed | `CLAIM.md` lines 104–107, L18; `Follows/Mapping/Stack`, `Mapping/Claim`; `DETAILS.md:107`; **new duty on program to touch every page** (E9) |
| E9 | **Probe duty holds**: every frame descent ≥ 4096 is decomposed into page-checked touches; guard-page skips cannot occur; checked by `V`, not by CLAIM | first-actions §1.7; `CLAIM.md` has no program probe rule (only `probeReadable` for syscalls and L20 ENTER); `DETAILS.md:98` says a backend must check; **gap flagged** |
| E10 | **vDSO `clock_gettime` ≤ `Settings.vdsoStack` = 4088 bytes of caller stack**, keeps callee-saved per `interruptVdso`, entries listed in `Vdso.entries`, `ListsClock`; code unproved | `CLAIM.md` L11 (line 258); `DETAILS.md:46`; `linux/specs/Vdso.antt`; `IsHost.lists_clock`; include 4088 in `E_rt` (new accounting) |
| E11 | **Signal envelope `E_sig`**: no handler frames exceed `E_sig`; unsubscribed fatal signals per `DETAILS.md:49-57`; subscribed handlers certified or excluded; no `sigaltstack`; no unbounded nesting; `SIGPIPE` ignored, not blocked at start | `CLAIM.md` L11/L12 (line 261 "size of stacks for handlers is not checked strictly"); `DETAILS.md:49-57,65`; `Subscription`, `is_fatal`, `MayGrant`; **gap: `E_sig` undefined in docs** |
| E12 | No tracer/debugger/uprobe/foreign code; no `process_vm_writev` on own space; no `/proc/self/mem`; no special files; descriptors 0–2 open; no inherited fd/socket/lease special cases | `CLAIM.md` U1–U3, U7, U9, U11; `DETAILS.md:60-64` ("A program can break these by its own calls") |
| E13 | Seccomp filter passes `NeedsCall` usual calls and `restart_syscall`; `Launch-loose`; no security module/BPF changes; no `uprobe`; LSM behaviour per L15 | `IsHost.is_unfiltered`, `is_loose`; `CLAIM.md` L14, L15; `DETAILS.md:66`; `Executable.NeedsCall` |
| E14 | `execve` finishes; runtime makes no untraced call outside `IsAlwaysNeeded`; runtime startup frames fit `E_rt`; `getrlimit`/`sysinfo` untraced calls are in `NeedsCall`/`is_usual_use` | `Executable.IsAlwaysNeeded`, `is_usual_use`; `DETAILS.md:66,117`; **new: `E_rt` numeral** (only `thread_overhead` exists, for spawned threads; `Budget.thread_size`, `Settings.config_at`) |
| E15 | **Handshake succeeds**: `Handshake_ok(launch, B)` holds before `main` and is not raced by E6/E11/time; if it fails the run is excluded, exiting reserved | **new**; preamble design point (first-actions §1.5, §1.8); no current runtime theorem |
| E16 | **A fair non-killed run exists** from the start in the world (`outside may_hang`), under a reply strategy answering assumed-return calls and untraced requests, and scheduler fairness | **new**; `Fairness.IsFair` is a property of runs; `Claim.ends`/`Terminates` are universal; `DETAILS.md:113` "`ends` is about every fair run"; `[check]` whether `Run`-construction lemmas exist (`threads/Proofs/Foresight`, `machine/Proofs/Progress`); no existence witness found |
| E17 | Fairness premises of `CLAIM.md` "Fairness" (lines 299–314): machine `Fair`, devices answer, no starvation/hangs outside own waits, no step held up, `KernelChoice.retries`; real-time/deadline policy starves only safety ("only safety holds") | `CLAIM.md` lines 301–314; `DETAILS.md:47-48`; `Executable.outside` (`may_hang`, `will_reply`) |
| E18 | `main`'s `ensures` excludes the reserved handshake status, or the theorem is conditioned on E15 | design point; `Claim.ensures`, `IsExit`, `MayEndAs stopped`; **new** |
| E19 | No externally fatal signal in the run (or killed-run convention: `always` + `limit` only); `IsNeverKilled`; `was_killed`; `MayGrant` | `Executable.IsNeverKilled`, `was_killed`, `Subscription`; `CLAIM.md` signals; `DETAILS.md:111-114` |
| E20 | Process not PID 1 (or first-of-namespace exceptions), not marked stopped, not born dying; no sticky timeouts; no inherited `vm.legacy_va_layout`/`ADDR_COMPAT_LAYOUT` weirdness; `lowestPage`/`mmap_min_addr` | `CLAIM.md` L13 (lines 262–268), L16; `Executable.launch`/`IsStart` |
| E21 | Does not change its own limit/code/mappings outside MIR's allowed calls; no `mprotect` on code, no mapping below min; runtime's own syscalls are only `IsAlwaysNeeded` + MIR-reachable ones | `DETAILS.md:60-66,98-102`; `Executable.NeedsCall`; `MeetsClaim.no_writable_code`; `RunsWell.keeps_to_subset` |
| E22 | `RuntimeConfig` sanity: `table_space` only loaded from file, unused by any theorem; `stack_size` is the spawned-thread default, not `B`; `thread_overhead` is runtime reserve per spawned thread; root budget is the claimed main-stack limit | `Budget.antt:26-31`; `DETAILS.md:11`; `Settings.stack_size_at`; first-actions §1.8; **root budget `B` is new metadata** |
| E23 | Residual aborts excluded from claim: `heap_overflow`, `table_overflow`, `type_overflow`, `user_abort`; `MayEndAs (aborted _)` is `Unit` for non-panic; `total` proofs can still discharge via these; `Limit.DoesOnly` covers only heap/panic | `Guarantee.antt`; `Limit.antt:44-54`; `Fold.antt`; `Machine.runs_out`; `semantics/README.md:77-79`; first-actions §1.1 |
| E24 | Arithmetic safety: all `⊢_res`/checker arithmetic in `ℕ` with explicit guards; no unguarded truncated subtraction; checker ranges bounded; `bytes_for`/`thread_size`/`largest_stack` bounds | `THREAT_MODEL_DETAILS.md:385`; `Budget.antt` `bytes_for`/`thread_size`; `Settings.largest_stack`; **new design requirement** |

### 5.3 Flags: premises CLAIM.md does not currently state

- **Stack-clash probe rule for user code** is absent from `CLAIM.md`; L13/L18 only describe growth on an access and `pagingError`/guard pages; `DETAILS.md:98` says the backend must check but no definition exists. New (E9).
- **Handler stack sizes** are explicitly unchecked (L12 line 261); no bound for kernel `rt_sigframe` + handler frame. New `E_sig` (E11).
- **Memory overcommit / `RLIMIT_AS`** numeric premises: L17/L18 are qualitative; `DETAILS.md:105` says claims are lost under `ulimit -v`, `DETAILS.md:107` requires statics/tables room; no inequality with `B`. New (E7).
- **Fair-run existence** is nowhere: `CLAIM.md` Fairness is a premise on runs, `Terminates` is universal; no existence theorem found. New (E16).
- **`B`-indexed stack limit and handshake** (E6, E15, E18, E22): `Settings.stack_size_at` only sets the spawned-thread default; no `main_stack_budget`; no `Handshake` theorem; the preamble is runtime code whose theorem is absent.
- **vDSO 4088 in `E_rt`**: L11 gives the bound, but no Rattle accounting adds it to a root budget.
- **`table_space` / table ceiling**: `Budget.antt:29` says no theorem uses it; E23 residual.

### 5.4 Ledger-to-`IsHost`/`IsStart` map (what is already quantified, what is not)

| Ledger items | Already inside `IsHost`/`IsStart`/`MeetsClaim` | Outside; must be new hypothesis or new `IsHost` field |
|---|---|---|
| E1, E2, E4, E13 | `has_features`, `enables_avx`, `has_avx512`, `is_modeled`, `is_loose`, `is_unfiltered`, `loads`, `no_writable_code` | none |
| E3, E21 | `KeepsToSubset` (from `RunsAs`), `has_rights`, `NeedsCall` | new code duties (probe rule, no self-mod) inside `V` |
| E5, E6, E7, E8, E10, E11, E14, E15, E22 | only qualitatively via `Launch-valid`, `lists_clock`, `IsHost.is_modeled` | **all numeric inequalities and `Handshake_ok` are new** (`B`, `E_rt`, `E_sig`, 4088) |
| E9 | nothing | new checker obligation `L2.probe` |
| E12, E20, E16, E17, E18, E19 | `Subscription`, `is_fatal`, `is_fatal`/`MayGrant`, `RunsWell.has_cause` premises | E16/E17 need a fair-world existence assumption; E18 is a claim design choice |
| E23, E24 | `MayEndAs`/`Limit`/`KeepsWithin` | explicit residual list; arithmetic rule is new |

---

## 6. Formal-ish lemma list and falsification risks

### 6.1 Lemmas (dependencies in parentheses; `[proposed]` unless noted)

- **L1.sim** — erasing `frames/used` from decorated steps gives `Machine.Step` with no stack `exhausts`; `Steps` preserved. (none; uses `Machine.StepBy`, `Thread.ThreadStep`).
- **L1.credit** — along `r ∈ Runs_B(p,x)`: `used = Σ_{(f,w)∈frames} w`, `used ≤ B`, `w(head) ≤ used` at returns. (L1.sim).
- **L1.sound** — `⊢_res p : K@B ⇒ Keep^B_K(p)` over the sequential subset by induction on the derivation with `Inv` (L1.credit; `Allow(n)` call/return rules; `Leading`/`Measure` for loops).
- **L1.toLogic** — old component `⊢ p:K` ⇒ `IsCorrect p K` fields (existing `Guarantees.Proofs` soundness; unchanged).
- **L1.fair-exists** — sequential-subset start state ⇒ ∃ fair `Run` (new; `Fairness.IsFair`, `Step.pauses`; `[check]` choice).
- **L2.decode** — `V`'s decoded instructions agree with `model/decoding` (`Decoding`) and loaded bytes (`Follows/Mapping/Loaded.IsLoadedAs`); `x86/specs/Instruction.MayRun` permits them.
- **L2.rsp** — per-PC invariant `d(pc)` correct for all instructions in `f`; branches join at max; direct jumps preserve `d`; no access below entry − `φ(f)`; call site `d+8 ≤ φ(f)`; return restores. (L2.decode; `x86/specs/Processor.Abi`).
- **L2.abi** — entry/exit convention for every function and call site; `φ(f) = max_{pc} d(pc)` includes the return slot; call site to `g` charges 8 in caller and starts `g` at `d=0`; tail `jmp` treated as call site with caller frame already restored. (L2.rsp; `function/README.md` confirms the old proof has no bound).
- **L2.dyn** — every indirect target lies in `ρ` (fn ptrs, `dyn` tables, witness cache, vtables); `g ∈ ρ(site) ⇒ φ(g)` bounded; `ρ` closed over address-taken functions; table bytes agree with MIR's code/table relation in `IsBuiltFrom`. (L2.abi; `instances/Program`, `function/Cache`, `threads/Theorem.IsLinked.implements`, `codegen/baseline/refinement`; `[check]` region ↔ id).
- **L2.probe** — any `rsp` decrement ≥ 4096 decomposed into page-checked touches; a touch of the first new page then each intervening page; `sub rsp, N`/`enter`/dynamic sizes; guard page cannot be skipped. (L2.decode; `Mm/Stack`, `Mm/Touch`, `Follows/Mapping/Stack.floor`, `x86/lemmas/User/Memory`).
- **L2.vdso** — executable/runtime call to `__vdso_clock_gettime` uses ≤ `Settings.vdsoStack` (4088) bytes and keeps callee-saved per `interruptVdso`; counted in `E_rt`. (L11; `Vdso.ListsClock`, `Executable.IsHost.lists_clock`, `x86/lemmas/User/Step`).
- **L2.sig** — a delivered subscribed signal writes at most `sigframe_max` plus handler's certified frame on the current stack, within `E_sig`; no `SA_ONSTACK`; unsubscribed fatal signals excluded by E11/E19; `MayGrant` prevents core-dumping + second thread. (L11/L12; `Follows/Signals/*`, `model/process/Proofs/Handlers`, `Executable.Subscription`).
- **L2.agree** — `TableAgree(φ, p) ∧ IsBuiltFrom(...) ⇒ φ(f) = w(f)` for all reachable functions/entries; `entry_of` address mapping. (L2.abi; `Program.code_of/with_id`, `Theorem.entry_of`).
- **L3.cert** — `IsBuiltFrom_φ(p,E,φ) ∧ ⊢_res p:K@B ∧ Handshake_ok` ⇒ for every fair non-killed run: `Explanation` run lifts to `Runs_B` with `used ≤ B`, no `StackFault`, no executable `stack_overflow`; `ensures` on exit via `MeetsClaim.keeps/ends`. (L2.*, L1.credit, L1.sound, ledger E6–E11, E16; `RunsWell.has_cause`, `is_defined`, `keeps_to_subset`, `keeps`, `ends`).
- **L3.handshake** — `Handshake_ok` decidable; preamble calls only `IsAlwaysNeeded` calls; `¬Handshake_ok ⇒ exit_group reserved` before `main`; on such runs only `always`/`limit`/`has_not_crashed` (and `is_explained`) hold. (new runtime model; `Executable.IsAlwaysNeeded`, `Settings.stack_size_at`, `Budget`).
- **L3.strip** — killed runs: `KeepsClaim.always`/`limit`, `Explanation`, no `ensures`; preserved from `RunsWell.keeps`, `is_explained`. (trusted `MeetsClaim` fields).

### 6.2 What could falsify the theorem

1. **Model gaps**: x86-user model's own admitted rare bugs (races of a call with a freeze or older stores; `CLAIM.md` "Linux itself"); `waits_for_return` is silent on a buffered store, wake lookup, kernel probes, another thread's unmapping, a second address of a frame (`DETAILS.md:39-41`); L20's discharge is an unchecked argument; Lean-twin equality assumed.
2. **Stack-clash**: a validated program compiled with a `sub rsp ≥ 4096` frame whose first touch is below the stack edge, no probe — the model's `growStack` is per access, so a skipped page is a `pagingError`/guard-page crash on a run `⊢_res` admits; falsifies (2) unless L2.probe is in `V`.
3. **Handshake race**: another process lowers `RLIMIT_STACK` (U7) or `RLIMIT_AS`/commit pressure lands between `getrlimit` and `main`, or a signal arrives during the preamble; or `prlimit64` sets the limit inside the trace; or `Launch` above `largest_stack` uses a default `stack_size` still below `B` — falsifies E6/E15 unless the handshake re-reads or the theorem conditions.
4. **Dyn target closure**: a table slot written by a path `ρ` omits (witness-cache spill, `dyn` instance, fn-ptr from data, tail-jump); a target with larger frame invalidates `φ`; also `[check]` region/`setting_of` ↔ `FunctionId` mismatch.
5. **TLS allocation**: first `find_thread_local`/`allocate_stack` (`Machine.runs_out` site 5) occurs inside a frame; if `φ` does not include thread-local cache room or `Budget`'s `locals_size`/`thread_overhead`, the stack abort is not covered (`MeetsClaim.locals_size` exists for spawned threads; root-thread TLS allocation is new); dynamic `for_scope` sizes.
6. **Recursion without finite table**: a recursive function with a claimed constant `φ` where the logic's `Allow(n)` side condition is skipped or underflows (unguarded `n − φ(g)`); AnTT wrap; a derivation for `B < frame` admitted by a malformed rule — falsifies L1.
7. **Handler/TLS/runtime frames**: an uncounted handler frame or runtime startup/panic frame (`pwritev2` `report`) exceeding `E_rt`/`E_sig`; vDSO > 4088 on some kernel (L11 is an assumption, code unproved).
8. **Fair-run existence / totality vacuity**: if no fair run exists (all runs hang in an assumed-returning call), `ends`/`Terminates` hold vacuously and the "at least one completed run" corollary fails without E16; if an environment kills the only run, the theorem says nothing.
9. **Table/type aborts**: a program discharges `ensures` via `table_overflow` or `type_overflow` (generic entry `reserve for_tables`); Theorem 1 does not remove it; a reviewer expecting "all vacuity gone" sees a counterexample.
10. **Handshake status vs `ensures`**: `K.ensures` accepts the reserved code or `IsExit` matches it; or `keeps : ∀ now` forces `ensures` on the failure run — then Theorem 1's conditioning on E15 hides a run that current `MeetsClaim` says must satisfy `ensures`. Needs the explicit decision (first-actions §1.5).

---

## 7. Suggested paper §6 proof-sketch structure (keyed to L1/L2/L3)

1. **Setup and statement.** Definitions `Machine`, `Guarantee`, `Behavior`, `MeetsClaim`, `IsBuiltFrom`; restated Theorem 1 with ledger E1–E24 in a table; state residuals and killed runs up front.
2. **L1: instrumented MIR and stack credit.** `StackMachine`, `Runs_B`, `StackFault`, `Keep^B_K`, `⊢_res`; `Allow(n)` ghost with guarded `ℕ` subtraction; credit invariant; L1.sim/L1.credit/L1.sound; note the old component is unchanged and L1.toLogic bridges to `IsCorrect`; mention projection to `Machine.Step` and why trusted `Machine`/`Fold`/`Limit` were not edited.
3. **L2: certificate soundness.** One paragraph per cluster (a)–(f); state `V` and the local-frame convention for `φ(f)`; the three new proof obligations (probes, handler envelope, dyn closure); which x86/linux library carries each; note the trusted base (`x86` Subset, model, compiler writes something) and checker provenance.
4. **L3: composition and killed runs.** `IsBuiltFrom_φ` with `TableAgree`, `Handshake`, `Cover`; reuse of `IsBuiltFrom.meets`/`is_compiled`, `Linked`, `AnyWorld`, `InFlight`, `Limit`; the `Explanation`-to-instruction-stream gap and how `RunsAs`/`is_defined` closes it; handshake success/failure; killed runs (`is_explained`, `KeepsClaim`); fair-run existence.
5. **Corollaries.** Corollary 1 stack-scoped vacuity removal; Corollary 2 scope; monotonicity check; state `table_overflow`/`type_overflow`/`heap_overflow`/`user_abort` residuals.
6. **Inside the trust boundary / what could fail.** The table of §5.1, then §6.2 items 1–10; explicit "trusted: model, trusted subset, `IsBuiltFrom` theorem, checker source once proved; assumed: ledger".

---

## 8. Addendum after `runtime-notes.md` (runtime startup facts)

`runtime-notes.md` (grounded in `rattle/compiler/backend/runtime/src/{lib,thread,launch,config}.rt`)
changes the handshake picture; apply these deltas wherever the ledger/lemmas above speak of
a "getrlimit check" or `E_rt`:

- **The runtime already reads `RLIMIT_STACK` and claims stack.** `run_program`
  (`thread.rt:95–128`) runs `sysinfo`, optional vDSO record, `pick_most(stack_size/memory)`,
  `getrlimit(RLIMIT_STACK)`, `pick_sizes` (cap by memory/swap, fallback default),
  `claim_stack(reserve, failed)` (eager probe via `rt_sigprocmask(3, rbx, 0, 8)`, halving
  `r12` on refusal), then `run_main` and `exit_group(rax)`. `main_thunk.rt` does
  `Sub rsp,8; Cmp rsp,r15; JumpIf Less -> Runtime::Overflow; StartAll; Add rsp,8; Jump main`,
  with `r15 = claimed_bottom + reserve`, `reserve = 4112`. Prologue/routine lower-stack
  checks use the same `r15`. Update E5/E6/E8/E14/E22: there is no "new preamble" from
  scratch; the new step is an explicit budget comparison on the **effective claimed room
  after `claim_stack`** (raw `[rsi]` alone is not enough because `pick_sizes`/`claim_stack`
  can reduce it), before `run_main`.
- **`H_fail` needs a new exit path.** Today a failed `claim_stack` jumps to
  `Runtime::Overflow` (`0xcc 0x0b`, SIGTRAP/SIGILL), not an exit; no reserved exit status
  exists and `main` returns any `u8` (`thread.rt:163–164`, `Behavior.antt:98–103`). The
  handshake must redirect the failed branch to `exit_group(H_fail)` and E15/E18 must still
  use the explicit pre-main outcome (D2), since no numeric code is inherently reserved.
- **Roll `E_rt` from known pieces:** thunk 8, `reserve` 4112, `ENTRY_BYTES` 16, initial
  stack slack `BYTES_ABOVE_PATH` 9216, runtime helpers below `r15` (≤16, clock page),
  vDSO 4088. `E_rt`/`B` must be stated relative to `rsp` at verified `main` entry; the
  exact combination with `r15` is a new runtime-spec lemma (runtime-notes §4.4 `[check]`).
  `E_sig` remains new (handler frames).
- **All handshake calls already permitted:** `getrlimit`, `sysinfo`, `exit_group`,
  `rt_sigprocmask` arg0=3, `rt_sigaction` are in `IsAlwaysNeeded`
  (`Executable.antt:118–121`, `DETAILS.md:66`). Runtime routines called below `r15` are
  accounted by the existing reserve; the handshake itself uses no stack.
- **New theorem smells:** `Launch.antt`, `Routines.antt`, `Object.antt`, and runtime
  functions' signatures take `stack,tables,reserve` but no budget; they need the budget
  parameters or an invariant that the compiled limit r15 is ≥ `entry_rsp − (B + E_rt)`.
  `Settings.antt:39` `config_at` likely carries new fields unchanged; `CountsReserve`
  stays on `thread_overhead`. `RuntimeConfig` literal updates listed in runtime-notes §4.3.
- **`hash`/manifest:** `handshake` manifest section should record `claim_room >= B+E_rt`,
  `reserve`, `BYTES_ABOVE_PATH`, `E_rt` breakdown, `H_fail`, and the new config fields.

