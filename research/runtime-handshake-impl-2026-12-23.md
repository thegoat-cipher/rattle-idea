# Runtime stack-claim handshake — source implementation report (2026-12-23)

## Verdict

Implemented at source level in the private copy `D:\rq1-work\runtime-handshake`; the shared
checkout `D:\rq1-work\rattle-src\rattle` was **not** modified and no main-repo files were changed
except this report.

**Not built and not typechecked/proved.** The full Bazel/AnTT build was deliberately not attempted
per the mission. The runtime source, config, CLI and specification fragments are updated, but
generated proof terms and the runtime theory proof scripts still refer to the pre-handshake code
and old fragment arities (listed below). Treat the code as an unbuilt source-level patch.

The private copy already contained unrelated pre-existing changes under `logic/stack/`; they were
left untouched. All files listed below are the only files this task changed.

## Per-file changes

### 1. `compiler/backend/refinement/behavior/src/Budget.antt`

- Added two fields to `RuntimeConfig` (after `inputs`):
  - `main_stack_budget : ℕ` — `B_root`, 0 = handshake check disabled.
  - `main_runtime_reserve : ℕ` — `E_rt` under form (B), default `reserve + ENTRY_BYTES`.
- Expanded the record and top-of-file comments to distinguish `stack_size` (thread default and main
  claim/default-size seed) from `main_stack_budget` (root budget `B`) and to spell out the form-(A)
  / form-(B) relationship. `thread_size` and `asks` still use `stack_size`/`thread_overhead`
  only; `main_stack_budget` is not used by existing spawn/model theorems.

### 2. `compiler/backend/runtime/src/config.rt`

- Added `main_stack_budget: u64` and `main_runtime_reserve: u64` to the `RuntimeConfig` struct.
- Extended `Model` with two lambda arguments and record fields:
  `λ stack_size thread_overhead table_space uses_avx512 main_stack_budget main_runtime_reserve`.
- `RuntimeConfig::new(reserve)` arity is preserved. Defaults now are:
  - `main_stack_budget: 0` (no check; conservative/legacy default),
  - `main_runtime_reserve: reserve + ENTRY_BYTES as u64` (form (B) `reserve + 16`, default
    4112 + 16 = 4128 for `Starter::Linux`).
- Strengthened `new`'s ensures with `result.main_stack_budget ≡ 0` and
  `CountsMainReserve result reserve`.
- Added builders/getters mirroring existing style:
  - `with_main_stack_budget(budget: u64)`,
  - `with_main_runtime_reserve(bytes: u64)` (replaces, does not add to, `reserve`),
  - `main_stack_budget()`, `main_runtime_reserve()`.

### 3. `compiler/backend/runtime/src/thread.rt`

- Added constants:
  - `pub const H_FAIL: i32 = 125;` — exit status of the pre-main handshake refusal. Comment states
    that no numeric status is reserved against `main` (which may return any `u8`), and that under
    decision H1 the refusal is distinguished by occurring before `main` as a launch-failure
    outcome, not by a magic number. 125 was chosen as the shell's "command could not be executed"
    convention and does not occur elsewhere in the runtime/codegen.
  - `pub const E_SIG: u64 = 0;` — signal-handler envelope hook. Comment defines what it must be
    when handlers are subscribed (worst-case kernel-written signal frame including FPU/XSAVE state,
    alignment, no `SA_ONSTACK`, plus the handler body's certified frame depth), notes it is 0 when
    no handlers can be subscribed, and notes `end_child`'s unmap-before-exit window requires that
    no handler can run there.
- Updated `thread::start`, `thread::start_hosted`, and `run_program` signatures to carry
  `budget: u64` and `runtime_reserve: u64`; their `StartCode`/`RunsProgram` /`RunsMain` ghost
  contracts pass the new arguments through.
- Inserted the check in `run_program`:
  ```rust
  launch::claim_stack(asm, reserve, to_failed);
  check_room(asm, budget, runtime_reserve, to_failed);
  record_settings(asm, tables);
  run_main(asm, main, reserve, fills);
  ```
  so it runs after `claim_stack` has succeeded and before `record_settings`/`run_main` (and before
  `run_main` overwrites `r13`/`r15`).
- Redirected the shared `failed` label (reached from `claim_stack`'s probe refusal and from the new
  room check) to `exit_group(H_FAIL)` before `main`:
  ```rust
  asm.bind(failed);
  asm.emit(Mov(Rdi, Imm(H_FAIL)));
  linux::call(asm, SYS_EXIT_GROUP);
  ```
  replacing the former jump to `Runtime::Overflow`.
- Added `check_room`:
  ```rust
  pub fn check_room(asm: &mut Assembler, budget: u64, runtime_reserve: u64, failed: Label)
    requires { IsMade asm.old failed }
    ensures appends { Appends asm.old asm.new (ChecksRoom budget runtime_reserve failed) }
    ensures settles { SettlesWithin asm.old asm.new 512 }
  {
      if 0 < budget {
          let needed = budget.saturating_add(runtime_reserve).saturating_add(E_SIG);
          asm.emit(Mov(Rax, Reg(Rsp)));
          asm.emit(Alu(Sub, Rax, Reg(R13)));
          asm.emit(MovAbs(Rcx, needed));
          asm.emit(Alu(Cmp, Rax, Reg(Rcx)));
          asm.jump(JumpIf(Condition::Below), failed);
      }
  }
  ```
  The comparison is unsigned (`Condition::Below` means `room < needed` and jumps to `failed`).
  `saturating_add` clamps to `u64::MAX`, so a huge `main_stack_budget`/reserve cannot wrap and
  accidentally pass. `budget == 0` emits no check. Only `rax`/`rcx` are clobbered.
- Updated comments in `thread.rt` to state the form-(B) check and the form-(A) equivalence.

### 4. `compiler/backend/runtime/src/lib.rt`

- `object` and `unproved_object` read `defaults.main_stack_budget()` and
  `defaults.main_runtime_reserve()` and pass them to `thread::start` / `thread::start_hosted`.
- `with_start`'s ensures now passes `defaults.main_stack_budget` and
  `defaults.main_runtime_reserve` to `StartCode`.

### 5. `compiler/backend/runtime/specs/Launch.antt`

- Added `signal_envelope : ℕ = 0`, `handshake_room budget runtime_reserve` (ℕ saturation at
  `2 ^ 64 - 1`), `ChecksRoom budget runtime_reserve failed`, and the new exit fragment:
  ```antt
  ChecksRoom budget runtime_reserve failed =
      When (ltb 0 budget) (
        Is (Mov Rax (Reg Rsp))
        ▹ Is (Alu Sub Rax (Reg R13))
        ▹ Is (MovAbs Rcx (handshake_room budget runtime_reserve))
        ▹ Is (Alu Cmp Rax (Reg Rcx))
        ▹ RefersToLabel (JumpIf Below) failed)

  GivesUp = Is (Mov Rdi (Imm (pos 125))) ▹ Calls 231
  ```
- Threaded `budget runtime_reserve` through `UsesStack`, `UsesLimit`, `UsesMemory`, `RunsProgram`
  and `StartCode`. `ChecksRoom` sits before `RecordsSettings`/`RunsMain`, matching source order.
- Added the room-algebra comment tying `S0 - C` to form (A) via `r15 = C + reserve`.

### 6. `compiler/backend/runtime/specs/Object.antt`

- Added `CountsMainReserve config reserve = config.main_runtime_reserve ≡ reserve + 16` beside
  `CountsReserve`; documented that `CountsReserve` remains the spawned-thread overhead and
  `CountsMainReserve` is not a universal invariant because the builder may replace `E_rt`.
- `IsRuntime.start` now supplies `defaults.main_stack_budget` and
  `defaults.main_runtime_reserve` to `StartCode`.

### 7. `compiler/backend/runtime/specs/TheConstants.antt`

- Mirrored the new public constants as `thread-E_SIG = 0` and `thread-H_FAIL = 125`.

### 8. `compiler/backend/codegen/src/program.rt`

- Imported `CountsMainReserve`.
- `runtime_config()`'s ensures now records `result.main_stack_budget ≡ 0` and
  `CountsMainReserve result spec.stack_reserve` (so `IsUsual` in the verified CLI can state them).

### 9. CLI / defaults

- `compiler/limits/src/lib.rt`: added `DEFAULT_MAIN_STACK_BUDGET: u64 = 8 << 20`.
- `compiler/limits/specs/TheConstants.antt`: added `DEFAULT_MAIN_STACK_BUDGET` to the imported
  constants list.
- `compiler/cli/src/arguments.rt`:
  - `--main-stack-budget BYTES` in the help text, with default 8 MiB and `0 = no check`.
  - documented that failure exits with status 125 before `main`.
  - added `main_stack_budget: u64` field, initialised to `limits::DEFAULT_MAIN_STACK_BUDGET`.
  - `runtime()` now calls `.with_main_stack_budget(self.main_stack_budget)`.
  - `set` parses `--main-stack-budget`; `parse_main_stack_budget` bounds it by
    `runtime::MAX_STACK_BYTES` like `parse_stack_size`.
- `compiler/cli/rattle/src/proofs.rt`: `note_space` now compares `main_stack_budget()` with
  `DEFAULT_MAIN_STACK_BUDGET` and prints `--main-stack-budget N` in its note when it differs.

### 10. Specification/literal updates

- `compiler/backend/refinement/linux/specs/Settings.antt`: comment noting `config_at` carries the
  two new fields unchanged (main room is measured at the runtime handshake, not from `Launch`).
- `compiler/cli/verified/specs/Compiling.antt`: `IsUsual` now includes
  `main_stack_budget ≡ 0` and `main_runtime_reserve ≡ stack_reserve + 16` (the verified
  `back.rt` path uses `codegen::runtime_config()` with the no-check budget).
- Explicit record literals updated:
  - `compiler/backend/refinement/behavior/tests/src/OneCall.antt` (`roomy`),
  - `compiler/backend/passes/common/theory/tests/src/Returning.antt` (`some_config`),
  - `bootstrap/backend/src/Program.antt` (`usual_config`: `main_stack_budget = 0`,
    `main_runtime_reserve = reserve + 16`).
- `bootstrap/backend/src/Runtime.antt`: `listings` now passes `0 0` for budget/runtime reserve to
  the mirrored `StartCode` (so the bootstrap listing remains the old no-check fragment, matching
  `usual_config`'s `main_stack_budget = 0`).
- `compiler/backend/runtime/tests/src/stacks.rt`: added unit test
  `the_handshake_budget_defaults_off_and_counts_the_reserve_once` asserting
  `new(4096)` defaults (`budget = 0`, `E_rt = 4096 + 16`) and builder/getter round-trips.

## Effective-room algebra

Let, at the point immediately after `claim_stack` returns successfully (and before
`record_settings`/`run_main`):

- `S0 = rsp` at that point. It is unchanged since `_start`/`start_hosted` entered `run_program`
  (the handshake code uses no stack; `linux::call` clobbers only `rcx`/`r11` and `asm` helpers
  do not push).
- `C = r13` after `claim_stack` = `rbx` on success = claimed bottom page + 4096.
- `r15 = C + reserve`, set later in `run_main` (`Lea R15, at(Rbx, reserve)`).
- `ENTRY_BYTES = 16`: `Call main` pushes 8 and the thunk's `Sub rsp,8` subtracts 8.
- `B_root = main_stack_budget`, `E_rt = main_runtime_reserve`, `E_sig = E_SIG`.

Implemented check (form (B), in `check_room`):

```text
if B_root != 0:
    needed = saturating_u64(B_root + E_rt + E_sig)
    if S0 - C < needed:  exit_group(H_FAIL)   // unsigned comparison
```

With the default `E_rt = reserve + ENTRY_BYTES = reserve + 16`:

```text
S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig
```

Since `S0 - r15 = S0 - (C + reserve) = S0 - C - reserve`, this is exactly form (A):

```text
S0 - r15 >= B_root + ENTRY_BYTES + E_sig
```

`reserve` is below `r15` and is counted once (as `reserve` in form (B), omitted from the room in
form (A)). `ENTRY_BYTES = 16` already includes the thunk's `Sub rsp,8`; thunk 8 bytes are not added
again. The probe's own guarantee (`C + reserve + 16 <= S0`) is the weaker case `B_root = 0` with
default `E_rt`; the new check is strictly stronger when `B_root > 0`. `saturating_add` prevents
wrap on very large configured budgets. The check runs before `run_main`, so `r13` still holds `C`
and `r15` has not yet been written.

## Runtime-spec lemma (exact inequality)

**Lemma (handshake room).** Let

```text
top            = rbp = floor_4K(path_end + BYTES_ABOVE_PATH)
D              = floor_4K(r12)
claimed_bottom = C   = rbx on claim success = top - D + 4096
r15            = C + reserve
entry_rsp      = S0  = rsp at the handshake point (after start/start_hosted prologue and find_top,
                       unchanged through pick_sizes/claim_stack; before Call main)
ENTRY_BYTES    = 16  = 8 (Call main return address) + 8 (main thunk Sub rsp,8)
```

with `BYTES_ABOVE_PATH = 9216`, `reserve` the `reserve` argument (4112 for the verified
`Starter::Linux` build; hosted may be larger), and `B_root = main_stack_budget`,
`E_rt = main_runtime_reserve` (default `reserve + ENTRY_BYTES`), `E_sig = E_SIG`. Then the
runtime-spec handshake inequality is

```text
S0 - C >= B_root + E_rt + E_sig                    (form B, as emitted)
```

and with the default `E_rt = reserve + ENTRY_BYTES`:

```text
S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig
<=> S0 - r15 >= B_root + ENTRY_BYTES + E_sig        (form A)
<=> floor_4K(r12) - 4096 - reserve - (rbp - entry_rsp)
        >= B_root + ENTRY_BYTES + E_sig.
```

Equivalently, at the main thunk's `Cmp rsp, r15` after `Call main` and the thunk's `Sub rsp,8`,
`rsp_thunk = entry_rsp - ENTRY_BYTES`, and the check guarantees

```text
rsp_thunk - r15 = entry_rsp - ENTRY_BYTES - r15 >= B_root + E_sig,
```

so the verified `main` body (and its budget `B_root`, plus the signal envelope) remains above
`r15` by construction. `rbp - entry_rsp` contains the initial stack strings/auxv and the
`BYTES_ABOVE_PATH +` page-rounding slack; the usable room above `r15` is consequently about
`floor_4K(r12) - 4096 - reserve - (rbp - entry_rsp)`, not `claimed_size - reserve`.

## Unverified / unbuilt / stale items

1. **No build, no typecheck, no AnTT proof.** In particular these were not compiled:
   `RuntimeConfig` getter/builder contracts, `check_room`'s `Appends` proof obligation,
   `When (ltb 0 budget)` matching source `if 0 < budget`, `saturating_add` in the verified
   `.rt` dialect, the regenerated `Rattle.runtime.types` constants `thread-H_FAIL`/`thread-E_SIG`
   (their names in `TheConstants.antt` assume the generator's usual prefix convention), and the
   `IsUsual`/`runtime_config` ensures.
2. **Runtime proof scripts are stale.** Changing `StartCode`/`RunsProgram`/`UsesMemory`/
   `UsesLimit`/`UsesStack` arity and replacing `GivesUp` (jump to `Runtime::Overflow`) with
   `Mov Rdi, 125; Calls 231` invalidates:
   - `compiler/backend/runtime/theory/lemmas/Claiming.antt` (old `StartCode`/`Uses*` arities,
     `overflows`/`IsOverflow` for `GivesUp`, and no `ChecksRoom` case),
   - `compiler/backend/runtime/theory/lemmas/Prepare.antt` (old `StartCode`/`UsesMemory` arity),
   - `compiler/backend/runtime/theory/lemmas/Start.antt` (`UsesStack` arity and new `ChecksRoom`
     segment before `RecordsSettings`),
   - `compiler/backend/runtime/theory/lemmas/{Starting,Routines/Regions,Theorem/Core,Theorem/Early,Linux}.antt`
     where the runtime start proof relied on the overflow trap on claim failure (the compile-time
     outcome is now `exited 125`),
   - `compiler/backend/runtime/proofs/Answers/Thread.antt` (line ~106 `StartCode` arguments; line
     ~97 append chain needs `check_room.ensures.appends`), and the other generated
     `proofs/Answers/*.antt` / `proofs/Invariants/*.antt` terms,
   - `compiler/backend/runtime/tests/proofs/**` for the newly added test.
3. **Object proof downstream.** `Object.antt`'s `IsRuntime.start` references the new `StartCode`
   arguments; proofs in `compiler/backend/codegen` and `compiler/backend/build` that unfold
   `IsRuntime`/`StartCode` may need regeneration (not attempted).
4. **`DETAILS.md` not updated.** Its prose still says main's start failure is an overflow trap /
   silent `SIGTRAP`, and does not describe the new handshake/exit-125 outcome.
5. **No integration test of the refusal branch.** Only the config unit test was added. There is no
   test that runs an executable with `--main-stack-budget` (or a configured
   `RuntimeConfig.with_main_stack_budget`) under a small `ulimit -s` and observes exit 125 and no
   `main` side effects. Such a test needs a program built with a nonzero budget; the existing
   `runtime/tests/src/main.rt` links `RuntimeConfig::new(4096)` (budget 0) so its behavior is
   unchanged.
6. **Policy default vs typical `ulimit -s`.** The CLI default `--main-stack-budget` is 8 MiB, and
   the threshold adds `E_rt = reserve + 16` (4128) plus the entry room. On a typical
   `ulimit -s 8192` (8 MiB) the effective room is less than 8 MiB + 4128, so the default check
   would refuse by design; this is the requested policy default but should be checked against
   evaluation environment expectations before enabling it globally.
7. **`cli/verified/src/back.rt`** still uses `runtime_config()` with `main_stack_budget = 0`
   (the `IsUsual` updated to match). If the verified MIR path should also default to the 8 MiB
   budget, `usual()` and `IsUsual` need to be changed together; not done here.
8. **Bootstrap mirror** uses `StartCode ... 0 0`, i.e. the old no-check fragment. If the bootstrap
   should mirror a nonzero default budget, `bootstrap/backend/src/Runtime.antt` (and its mirrored
   listing spec) would need the threshold constant too; left no-check to preserve old behavior.
9. **`E_sig` is a placeholder `0`.** No signal-handler subscription analysis or `sigaltstack`/
   handler frame certification exists in source; any future handler support must update both
   `thread.rt::E_SIG` and `Launch.antt::signal_envelope` (and regenerate constants/specs).
10. **`H_FAIL = 125` is not numerically reserved from `main`.** As required by H1, a verified
    `main` can still return 125; the refusal outcome is distinguished by the pre-main handshake
    and must be documented/printed by the verifier/manifest outside this source tree. No manifest
    or diagnostic printer was added for it.
11. **`main_runtime_reserve` has no invariant tying it to `reserve`.** `new(reserve)` sets it to
    `reserve + 16` and `with_main_runtime_reserve` replaces it; callers overriding it are
    responsible for keeping the form-(B) meaning. `CountsMainReserve` is only a `new` postcondition,
    not part of `is_for`/`IsRuntime`.

## Follow-up spots

- Update/regenerate the runtime theory lemmas and `proofs/Answers` listed above; add the
  `ChecksRoom` proof case (including `When (ltb 0 budget)` and `handshake_room` saturation) and
  re-derive `GivesUp` as exit-125.
- Run the full AnTT/Bazel build and the runtime/tests proof generator; fix any elaboration
  mismatches (`saturating_add`, `ltb` vs `<`, `Label` argument, generated constant names).
- Add a refusal-path integration test (nonzero budget, low `ulimit -s`, assert status 125,
  `main` not entered, no side effect) and, if desired, a success-path test at a budget below the
  default room.
- Reconcile the policy default (8 MiB + E_rt) with the default Linux `RLIMIT_STACK` and with test
  harness `ulimit -s` settings; decide whether `cli/verified/back.rt` and bootstrap should also
  use the default.
- Set `E_SIG`/`signal_envelope` when handler support exists; keep `end_child`'s no-handler
  assumption documented.
- Update `DETAILS.md` / `runtime-notes.md` (external docs) for the new outcome and config fields.
