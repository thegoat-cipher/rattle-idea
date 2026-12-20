# Rattle runtime startup — grounded notes

Tree: `anthropics/rattle` @ `3237c14` (git store, no checkout). Repo-relative paths; line numbers from `git show HEAD:<path>`.
Nothing here is a proof. Items `[check]` are unsettled.

## 1. Startup sequence before verified `main`

### 1.1 Runnable startup (Linux starter)

- `rattle/compiler/backend/runtime/src/lib.rt:66-92` `object(...)`: reads `stack = defaults.stack_size()`, `tables = table_bytes(defaults.table_space())`, calls `thread::start(has_clock, main.symbol(), stack, tables, reserve, fills)`. `with_start` (`lib.rt:135-175`) emits `_start` (`:159`), `_overflow = breakpoint` (`:160`), `_panic = ud2` (`:167`), `_settings` zeroed `slots::END + tables` (`:169`; `END=128`, `specs/TheConstants.antt:68-69`), `_input_bounds` (`:170`), report + requested syscall stubs (`:172-173`).
- `runtime/src/thread.rt:49-70` `start`: `Mov rbx, rsp` (`:65`, Linux initial stack), `launch::find_top` (`:66`), `inputs::record_bounds` (`:67`), `run_program` (`:68`).
- `launch.rt:48-72` `find_top`: scans argv/env strings (read-only, no calls), adds `BYTES_ABOVE_PATH = 9216` (`:40, :69`), rounds down to pages (`:70`); `rbp` = top rounding point; bounds in `rdx/rcx/r8/r9/r10/rdi` (`:46-47, 52-71`) stored by `inputs.rt:32-43`.
- `thread.rt:95-128` `run_program`, in order:
  1. `launch::ask_for_memory` (`:115`) -> `sysinfo` (`launch.rt:101-107`; `SYS_SYSINFO=99`, `linux.rt:35`) into `_settings` (112 bytes, `thread.rt:46`).
  2. if clock: `vdso::record_clock` (`:116-118`; `vdso.rt:99-116`) walks auxv, stores vDSO clock address; no syscall; temporary `rsp` adjust/restore (`vdso.rt:88-90`).
  3. `launch::pick_most(stack)` (`:119`, `launch.rt:111-124`): `r13 = min(default, MAX_STACK_BYTES)` (`:115`), `r14 = min(mem+swap, MAX_STACK_BYTES)` floored at default (`:116-123`).
  4. `launch::ask_for_limit` (`:120`, `launch.rt:127-134`): `getrlimit(RLIMIT_STACK=3, settings)` (`SYS_GETRLIMIT=97`, `linux.rt:33`; result `[rsi+0]`, `launch.rt:142`).
  5. `launch::pick_sizes` (`:121`, `launch.rt:138-149`): `r12 = limit`; if `getrlimit` failed (`rax<0`) `r12 = r13`; cap `r12` at `r14`; `r14 = min(r12, r13)` (other-thread default).
  6. `launch::claim_stack(reserve, failed)` (`:122`, `launch.rt:154-176`): loop `probe` (`:180-201`): `rbx = round_down(r12)`, `rbx = rbp - rbx`, `rbx += 4096` (`:185-190`); checks `rbx + reserve + 16 <= rsp` else -> `failed` (`:192-195`); calls `rt_sigprocmask(3, rbx, 0, 8)` (`:197-200`; `SYS_RT_SIGPROCMASK=14`, `linux.rt:21`) to grow the page; `-EINVAL` (`-22`) -> claimed (`:164-165`), else halve `r12` (`:167-170`). On claim `r13 = rbx` (`:172-173`).
  7. `record_settings(tables)` (`:123`, `thread.rt:130-140`): tables ptr/size at settings `0/8`, `r12` at `STACK_SIZE=16` (`:137-139`).
  8. `run_main` (`:124`, `thread.rt:143-165`): `fill_in_pointers` (`:151`, no syscalls), `rbx = r13`, `r15 = rbx + reserve` (`:153-154`, compiler-visible limit), `rbp=0`, `r14=0` (`:155-156`), `fills.make_tables` (`:157`), `ignore_broken_pipes` (`:160`; `rt_sigaction(SIGPIPE, SIG_IGN, 0, 8)`, `:167-177`), `Call main` (`:162`).
  9. After return: `Mov rdi, rax` (`:163`), `exit_group` (`:164`; `SYS_EXIT_GROUP=231`, `linux.rt:41`).
- `failed` (`thread.rt:126-127`) jumps to `Runtime::Overflow`, `breakpoint` bytes `0xcc 0x0f 0x0b` (`lib.rt:224-230`) -> SIGTRAP/SIGILL, not an exit status.

### 1.2 `main` symbol = compiler thunk, then verified `main`

- `rattle/compiler/backend/codegen/baseline/src/statics/main_thunk.rt:21-45`: `Sub rsp,8`; `Cmp rsp,r15`; `JumpIf Less -> Runtime::Overflow` (`:37-39`); `start_all` calls `Runtime::Table(routine::START)` per startup item (`:41, 56-63`); `Add rsp,8`; `Jump Function(main)` (`:43-44`).
- Spec `.../codegen/baseline/refinement/specs/Internal/Startup.antt:33-39`: `StartupCode = Sub Rsp 8 ▹ CheckStack ▹ StartAll items ▹ Add Rsp 8 ▹ Jump main`; `IsLikeMain` (`:41-47`: no generics/params, result `u8`); `IsStartup`/`StartupThunk` (`:55-68`). This is main's pre-main descriptor setup, separate from runtime `_start`.
- Prologue `codegen/baseline/src/prologue.rt:84-92`: `store rbp,[rsp-8]`, `lea rbp,[rsp-8]`, `lea rax,[rbp-size]`, `lower_stack rax`. Specs `.../refinement/specs/Internal/Prologue.antt:150-162, 190-195`; checks in `.../specs/Internal/Codegen.antt:57-67` (`CheckStack = Cmp rsp,r15; JumpIf Less -> Overflow`; `LowerStack = Cmp r,r15; JumpIf Less -> Overflow; Mov rsp,r`).
- Stack-limit claim: `r15 = claimed_bottom + reserve` (`thread.rt:153-154`). `reserve = tables::stack_reserve() = 4112` (`rattle/compiler/backend/abi/tables/assembly/src/Reserve.antt:21-22`; `tables/src/reserve.rt:9-10`), passed from `codegen/src/program.rt:37, 97, 211` and `lib.rt:82`. Runtime routines called below `r15` use at most 16 bytes, or a page more for a clock (`lib.rt:7-8`). `ENTRY_BYTES=16` (`thread.rt:33-34`) holds `Call main`'s return address; `config.rt:48` sets `thread_overhead = reserve + ENTRY_BYTES`.

### 1.3 `stack_size` / `thread_overhead` usage vs main

- `Budget.antt:24-31`: `stack_size` = "default for a thread", `thread_overhead` = "what a thread takes besides its stack", `table_space` loaded with file / unused by theorems. `thread_size` (`:42-44`), `asks` (`:47-56`, spawn `:54`) use them only for spawn accounting; `Settings.antt:37-42` `config_at` rewrites both (`:24-27`; `+ bytes_for locals_size`) for launched model, still spawn budget.
- Runtime reads `RuntimeConfig::stack_size()` at link (`lib.rt:82`, `program.rt:50`) into `thread::start`; used as `pick_most` default (`launch.rt:111-124`) and spawn default (`thread.rt:139, 226-229`). `thread_overhead` is never read by start code, only `CountsReserve` (`config.rt:44,55`; `runtime/specs/Object.antt:92-94`: `thread_overhead ≡ reserve + 16`) and the model.
- Main's room = claim from `RLIMIT_STACK` (capped by memory/swap/default) minus `reserve`. `DETAILS.md:11`: "`ulimit -s` sets `stack_size`... `main` runs on Linux's own stack. Ours claims the limit, or the machine's memory and swap if that is less. Then its other threads get the default." `DETAILS.md:59`: ours grows main's stack only by syscall and tries smaller on refusal.

## 2. Where a `getrlimit` + pre-main `exit_group(H_fail)` preamble goes

- Insertion point: `rattle/compiler/backend/runtime/src/thread.rt` `run_program`, **after** `launch::ask_for_limit` (`:120`), before `pick_sizes` (`:121`) / `claim_stack` (`:122`), while `rsi` points at `_settings` and `[rsi+0]` is raw `RLIMIT_STACK` (`launch.rt:127-142`). Compare `[rsi]` to `main_stack_budget + main_runtime_reserve`; on fail `Mov rdi, Imm(H_fail); SYS_EXIT_GROUP`. Alternative: retarget `failed` (`thread.rt:126-127`) from `Runtime::Overflow` to an exit; note `failed` is also taken when `probe` lacks room for `reserve + 16` (`launch.rt:192-195`) and is inside the retry loop, so checking raw limit first is cleaner.
- Both syscalls already emitted/permitted: `getrlimit(RLIMIT_STACK)` (`launch.rt:131-133`), `exit_group` (`thread.rt:162-164`; `linux.rt:41`). `NeedsCall` always includes `sysinfo`, `getrlimit`, `rt_sigaction`, `exit_group`, and `rt_sigprocmask` arg0=3: `refinement/linux/specs/Executable.antt:116-127` (`IsAlwaysNeeded` `:118-121`; `is_usual_use getrlimit` `:139`). `DETAILS.md:66,97` same; `:117` calls `sysinfo`/`getrlimit` untraced. `exit_group` also in `runtime/src/calls.rt:309`; runtime calls are not covered by `main`'s limit (`DETAILS.md:115`). **No new syscall needed.**
- Handshake code stack use: none beyond registers (`linux::call` emits `Mov rax, imm; Syscall`, `linux.rt:49-55`; clobbers `rcx/r11`). Existing main-side `E_rt`: `reserve=4112` below `r15` (`lib.rt:7-8`, `Reserve.antt:21-22`), `ENTRY_BYTES=16` (`thread.rt:33-34, 162`), thunk `Sub rsp,8/Add rsp,8` (`main_thunk.rt:37,43`), initial strings/auxv + `BYTES_ABOVE_PATH=9216` + rounding (`launch.rt:40,69-71`); vDSO clock uses at most 4088 caller bytes (`DETAILS.md:46`). Signal-handler frames are not in `reserve`/`thread_overhead` (`CLAIM.md` L12; `DETAILS.md:49-57`), so `E_sig` is new `[check]`. `probe` checks room for `reserve + 16` (`launch.rt:192-195`).
- Proof wiring if emitted: `StartCode`/`RunsProgram`/`RunsMain` take `stack,tables,reserve`, not a budget (`specs/Launch.antt:141-168`; `specs/Routines.antt:377-386`); `IsRuntime` (`specs/Object.antt:96-122`) and `runtime::object`/`thread::start`/`run_program` signatures (`lib.rt:66-92`, `thread.rt:49-70, 95-128`) need new immediates `[check]`.

## 3. Exit statuses and `main`'s contract on a pre-main exit

- Normal exit: `main` returns `u8` (`Guarantee.antt:112-114` `main_call` = `u8`; `Startup.antt:44`). Runtime does `Mov rdi, rax; exit_group` (`thread.rt:163-164`), no masking; Linux keeps `code % 256` (`Behavior.antt:98-103`).
- Other endings: panic `ud2` -> SIGILL (`lib.rt:215-222`; `DETAILS.md:99`); overflow breakpoint `[0xcc,0x0b]` -> SIGTRAP/SIGILL (`lib.rt:226-230`; `specs/Object.antt:84-85`; `DETAILS.md:98-99`); child threads `exit(0)` (`SYS_EXIT=60`, `linux.rt:31`; `thread.rt:336-337`; `specs/Routines.antt:388-401`). Runtime tests use exit 42 (`runtime/tests/run.sh:13`; `runtime/tests/src/main.rt:5`).
- **No reserved status constants (0/1/101/125/etc.) in runtime, codegen, or refinement.** Grep hits for `101`/`125` are syscall numbers/arg bits (`calls.rt:150, 307-308`); `0` only child `exit(0)`. A new `H_fail` constant would be added (e.g. `linux.rt`/`thread.rt`).
- Feasibility: immediate `exit_group(H_fail)` is observable as wait status, but verified `main` can return any `u8` (`0..255`), so no number is distinct unless reserved by contract. Current `MayEndAs` makes any exit satisfy `ensures` at that status:
  - `Guarantee.antt:42-43`: "`ensures` ... holds if the program returns from `main` or exits."
  - `Guarantee.antt:64-67`: `stopped` + final `IsExit last status` requires `claim.ensures (status % 256) (calls_in earlier)`; `:68-71` only exempts `user_abort` (per `may_panic`) and non-panic aborts; `:72` faults `⊥`.
  - `DETAILS.md:115`: "An exit looks like a return"; `Claim.antt:43,56`; `Behavior.antt:85-103`; `linux/specs/Executable.antt:283-286` `IsStart` has no handshake precondition.
  So a pre-main `exit_group(H_fail)` is currently a run whose `exited H_fail` must satisfy `claim.ensures H_fail`. Distinct status needs (a) `ensures` rejects `H_fail`, or (b) `handshake_ok` premise / new status, or (c) `H_fail` reserved and excluded from valid returns. L3 design point; nothing implements it `[check]`.

## 4. Adding `main_stack_budget` and `main_runtime_reserve` to `RuntimeConfig`

### 4.1 Current definitions and mapping

- Model `rattle/compiler/backend/refinement/behavior/src/Budget.antt:26-31`: `stack_size`, `thread_overhead`, `table_space`, `uses_avx512`, `inputs`; used by `thread_size` (`:42-44`), `asks` (`:47-56`), `usage_after` (`:62-64`), `Behavior.antt`, `Claim.antt`, `Settings.antt`.
- Struct `rattle/compiler/backend/runtime/src/config.rt:16-24` (five fields + ghost `⊤`); `Model` `:26-38` (`λ stack_size thread_overhead table_space uses_avx512 -> record {...; inputs=none}`); `new(reserve)` `:42-52`; `is_for` `:54-58` (checks `thread_overhead`); builders `with_stack_size` `:61-68`, `with_table_space` `:71-78`, `with_avx512` `:80-87`; getters `:89-93, 95-99`. `CountsReserve = thread_overhead ≡ reserve + 16` (`specs/Object.antt:93-94`).
- Recommendation: add `pub main_stack_budget : ℕ` (root budget `B` for verified `main`) and `pub main_runtime_reserve : ℕ` (`E_rt` on main's stack) to `Budget.antt:26-31`; mirror `u64` fields in `config.rt:16-24`, two lambda args/fields in `Model` `:29-37`, builders `with_main_stack_budget`/`with_main_runtime_reserve` + getters mirroring `:61-68`. Keep `new(reserve)` arity (`:42-52`) so callers compile; conservative defaults in `new` (`main_stack_budget=0` = no check; `main_runtime_reserve = reserve + ENTRY_BYTES`; policy `[check]`), real values via builders/CLI. Leave `CountsReserve`/`is_for` on `thread_overhead`; if `main_runtime_reserve` must equal `reserve + ENTRY_BYTES` (or `+8`/`+BYTES_ABOVE_PATH`), add a separate invariant/lemma — `thread_overhead`'s launched model value includes `bytes_for locals_size` (`Settings.antt:40`), which main lacks.

### 4.2 Construction, passing, printing

- `codegen/src/program.rt:47-51` `runtime_config() = RuntimeConfig::new(tables::stack_reserve() as u64)`; `start_object` `:55-74` rejects `!config.is_for(reserve)` with `BuildError::OtherReserve` (`:69-70`; `codegen/src/error.rt:30-31`; msg `cli/src/messages.rt:223-224`); `link_program`/`link_calling` `:78-107`.
- CLI `rattle/compiler/cli/src/arguments.rt:534-538` `runtime() = codegen::runtime_config().with_stack_size(self.stack_size).with_table_space(self.table_space)`; fields/defaults `:225,281`; parse `--stack-size`/`--table-space` `:614-615`, bound `:818-821`; help `:136-138`, main-stack text `:145-149`. Also `cli/rattle/src/proved.rt:128` adds `with_avx512`; `cli/verified/src/back.rt:49` `runtime_config().with_stack_size(DEFAULT_STACK_BYTES)`.
- Printed: `cli/rattle/src/proofs.rt:645-655` `note_space` prints `--stack-size {config.stack_size()} --table-space {config.table_space()}` (`DEFAULT_STACK_BYTES`/`DEFAULT_TABLE_SPACE_BYTES`); add main-budget note. Specs: `cli/verified/specs/Compiling.antt:37-38` (`stack_size ≡ 8 MiB`, `thread_overhead ≡ stack_reserve + 16`); `Budget.antt:42-44,54`; `Settings.antt:19-27,36-42`; `Behavior.antt:68-70`; `Claim.antt:17,99-116`.

### 4.3 Explicit literals and tests to update

- Explicit five-field records: `refinement/behavior/tests/src/OneCall.antt:50-56`; `passes/common/theory/tests/src/Returning.antt:64-68`; `rattle/bootstrap/backend/src/Program.antt:34-38` (bootstrap mirror; also `bootstrap/backend/src/Runtime.antt:44,75,128`). `Returning.antt:298,311,322` and `OneCall.antt:57` use `record ...` updates and inherit new fields.
- Live record updates: `passes/common/theory/tests/src/Settling.antt:141,161`; `passes/recursion/tests/src/Safety.antt:212,218`; `refinement/linux/tests/lemmas/WrongFiles.antt:233` (`record roomy { thread_overhead = 4096 }`); `refinement/linux/tests/lemmas/Tiny.antt:406`.
- `RuntimeConfig::new` callers: `codegen/src/program.rt:50`; `codegen/baseline/tests/fuzz/src/build.rt:22-28`; `codegen/baseline/tests/programs/src/build.rt:102-108`; `runtime/tests/src/main.rt:48` (`new(4096)`); `runtime/tests/src/stacks.rt:17` (`new(0)`).
- `runtime_config()` users (fine with unchanged `new` + builders): `build/objects/tests/{hooks/src/main.rt:75, retries/src/main.rt:228, threads/src/proved.rt:42, unreached/src/main.rt:107}`; `build/specializing/tests/src/main.rt:61`; `build/tests/executables/copies/src/pointers.rt:65,118,158` (also `.with_table_space(SMALL_TABLE_SPACE)` `:65`); `.../corpus/src/lib.rt:42,79`; `.../floor/src/main.rt:200`; `.../lower/src/main.rt:54`; `.../reached/src/misses.rt:65`; `.../sizes/src/steps.rt:116`; `build/tests/src/main.rt:56`; `codegen/tests/src/errors.rt:298-299`; `codegen/tests/src/steps.rt:23`; `passes/optimize/README.md:44`.

### 4.4 Not found / `[check]`

- No existing handshake, main-budget, or reserved failure-status field/constant/spec.
- No `E_rt` constant spanning thunk + initial-stack slack + signal envelope; only `reserve=4112` (`Reserve.antt:21-22`), `ENTRY_BYTES=16` (`thread.rt:33-34`), `BYTES_ABOVE_PATH=9216` (`launch.rt:40`), `reserve+16` probe room (`launch.rt:192-195`).
- No `RuntimeConfig` `Display`/`Debug`; user-facing reflection only `arguments.rt:136-149` and `proofs.rt:645-655`. CLI flag vs link-time analyzer value for `main_stack_budget` undecided `[check]`.
- Whether `Settings.antt:39` `config_at` should carry new fields unchanged `[check]` (likely yes: main rlimit is read at runtime, not from `Launch` model config).
