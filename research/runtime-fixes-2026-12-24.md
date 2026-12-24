# Runtime handshake fixes — 2026-12-24

## Scope and state

Applied source-level fixes in a fresh copy `D:\rq1-work\work-runtime` (copied from
`D:\rq1-work\runtime-handshake`). The source copy, `D:\rq1-work\rattle-src\rattle`, the main
repository, and `cipher-portfolio/` were not modified. No commit or push was made.

**No build, typecheck, proof run, or `antt` invocation was performed.** This is an unbuilt
source patch: the runtime `.rt`/spec changes are source-complete for review, a set of proof
terms was mechanically refreshed, and the remaining stale proof sites are listed below for a
full rebuild/re-proof.

Diff base: `D:\rq1-work\runtime-handshake` (not edited). `git diff --no-index --stat` summary:

```text
 bootstrap/backend/src/Program.antt                              |  2 +
 bootstrap/backend/src/Runtime.antt                              |  5 +-
 bootstrap/proof/src/Link.antt                                   |  2 +
 bootstrap/proof/src/Runtime.antt                                | 10 +++-
 bootstrap/proof/src/Theorem/Backed.antt                        |  2 +-
 compiler/backend/codegen/baseline/refinement/BUILD.bazel       |  1 +
 compiler/backend/codegen/baseline/refinement/specs/Convention.antt | 8 ++-
 compiler/backend/codegen/common/linking/lemmas/Stubs.antt       |  2 +
 compiler/backend/codegen/proofs/Answers/Program.antt            |  3 +-
 compiler/backend/refinement/behavior/src/Budget.antt            | 30 +++++++++---
 compiler/backend/runtime/proofs/Answers/Root/WithStart.antt    |  4 +-
 compiler/backend/runtime/proofs/Answers/Root.antt              |  2 +-
 compiler/backend/runtime/proofs/Answers/Thread.antt            |  4 +-
 compiler/backend/runtime/specs/Launch.antt                     | 57 ++++++++++++++++----
 compiler/backend/runtime/specs/Object.antt                     | 13 +++--
 compiler/backend/runtime/src/config.rt                         | 25 ++++++++--
 compiler/backend/runtime/src/lib.rt                            |  7 ++-
 compiler/backend/runtime/src/thread.rt                         | 17 +++++--
 compiler/backend/runtime/theory/lemmas/Claiming.antt            | 27 +++++++----
 compiler/backend/runtime/theory/lemmas/Prepare.antt             | 21 ++++----
 compiler/backend/runtime/theory/lemmas/Start.antt               |  7 ++-
 compiler/backend/runtime/theory/lemmas/Theorem/Core.antt       | 10 +++-
 22 files changed, 192 insertions(+), 67 deletions(-)
```

## Per-file changes

### 1. `compiler/backend/refinement/behavior/src/Budget.antt`
- Added the form-(A)/form-(B) handshake algebra to the `RuntimeConfig` comment:
  - `S0 = rsp` at the check, `C = r13` (claimed bottom + 4096), `r15 = C + reserve`,
    `S_main = S0 - 8`, `ENTRY_BYTES = 16`.
  - `S0 - r15 = S0 - C - reserve` already excludes the reserve.
  - `E_rt^A = 16 + X_rt`; `E_rt^B = reserve + 16 + X_rt`; `main_runtime_reserve` stores
    `E_rt^B` (default 4128, X_rt = 0).
- Added `MainReserveAtLeast config reserve = reserve + 16 ≤ config.main_runtime_reserve`
  (with `◌≤◌` imported) as the lower-bound invariant for a form-B reserve: it rejects a
  smaller-than-form-A entry reserve and guards against counting the reserve twice.

### 2. `compiler/backend/runtime/specs/Object.antt`
- Imported `MainReserveAtLeast`.
- Clarified `CountsReserve` (spawned-thread overhead) vs `CountsMainReserve` (exact
  form-B default `reserve + 16`).
- Added to `IsRuntime`:
  - `counts_main_reserve : CountsMainReserve defaults reserve`,
  - `main_reserve_at_least : MainReserveAtLeast defaults reserve`.
  The existing `IsRuntime.start` passes `defaults.main_stack_budget` and
  `defaults.main_runtime_reserve` to `StartCode`.

### 3. `compiler/backend/runtime/src/config.rt`
- Expanded `RuntimeConfig` docs with `S_main = S0 - 8`, `X_rt`, and form-A/form-B reserve
  accounting (reserve once, `S0 - C` excludes it only above r15).
- `is_for` now requires both:
  - `thread_overhead == reserve + ENTRY_BYTES`, and
  - `main_runtime_reserve == reserve + ENTRY_BYTES` (X_rt = 0);
  its ensures is `IsTrue result → (CountsReserve self reserve × CountsMainReserve self reserve)`.
- `with_main_runtime_reserve` now has `requires { 16 <= bytes }` and documents that to remain
  a proved config the value must equal `reserve + ENTRY_BYTES` for the build reserve (otherwise
  `is_for` is false and `IsRuntime` is not established).
- `new` already had `CountsMainReserve result reserve`; unchanged.

### 4. `compiler/backend/runtime/src/lib.rt`
- Imported `CountsMainReserve`.
- `object` and `with_start` ensures now carry both premises:
  `CountsReserve defaults reserve → CountsMainReserve defaults reserve → IsRuntimeWith ...`.
- `unproved_object` still forwards `defaults.main_stack_budget()` and
  `defaults.main_runtime_reserve()` to `start`/`start_hosted`.

### 5. `compiler/backend/runtime/src/thread.rt`
- Comments only (no arithmetic change to the sound check_room code):
  - `ENTRY_BYTES = 16` tied to `Call main` return slot + thunk `Sub rsp, 8`, with verified
    main entry `rsp = S0 - 8` and pointers to `TheConstants.thread-ENTRY_BYTES` / `Launch.entry_bytes`.
  - `check_room` comment now states `main_runtime_reserve = reserve + ENTRY_BYTES + X_rt`,
    form (B) `S0 - C >= B_root + main_runtime_reserve + E_sig`, equivalence to form (A)
    `S0 - r15 >= B_root + ENTRY_BYTES + E_sig` when X_rt = 0, and the startup-table reserve
    accounting (`3904 <= reserve 4112`, 208 slack) plus the handler condition.

### 6. `compiler/backend/runtime/specs/Launch.antt`
- Imported `thread-ENTRY_BYTES`, `thread-E_SIG`, `thread-H_FAIL` from
  `Rattle.runtime.specs.TheConstants`.
- Added `entry_bytes = thread-ENTRY_BYTES` and used it in `Probes` instead of the literal `16`.
- Added the runtime-spec startup lemma:
  - `startup_table_bytes = 3896 + 8` (3904),
  - `StartupFitsReserve reserve = startup_table_bytes ≤ reserve`,
  - `startup_fits_default : StartupFitsReserve 4112` proved by `omega`.
  Comments spell out `X_rt = 0` above r15 for the verified Linux default, `E_rt^A = 16`,
  `E_rt^B = 4128`, and the obligation to block handlers during startup or charge them to
  `X_rt` if `E_sig > 0` or `reserve` changes.
- `signal_envelope = thread-E_SIG` (constant tie; still 0).
- `GivesUp = Is (Mov Rdi (Imm (pos thread-H_FAIL))) ▹ Calls 231` (constant tie; still 125).
- Expanded `ChecksRoom`/`handshake_room` comments with the corrected arithmetic:
  room from C is `S0 - C`, room above r15 is `S0 - r15 = S0 - C - reserve` (already excludes
  reserve), form B threshold is `B_root + reserve + entry_bytes + X_rt + E_sig`, form A
  equivalent is `B_root + (16 + X_rt) + E_sig`, verified main entry `S0 - 8`.

### 7. Constant ties — `compiler/backend/codegen/baseline/refinement/specs/Convention.antt` + `BUILD.bazel`
- `reserved_stack _ = stack_reserve` from `RattleTableAssembly.Reserve` instead of a second
  literal, with a comment tying 4112 to table peak 3904 and the vDSO path 4112.
- Added `//compiler/backend/abi/tables/assembly` to the `x64_refinement` Bazel deps because
  of the new import. (Build/test required to confirm dependency layering.)

### 8. Bootstrap reconciliation
- `bootstrap/backend/src/Runtime.antt`: `listings` `StartCode` arguments changed from
  `0 0` to `0 (reserve + 16)`, matching `usual_config.main_stack_budget = 0` and
  `usual_config.main_runtime_reserve = reserve + 16`; `reserve = 4112` comment tied to
  `RattleTableAssembly.Reserve.stack_reserve`.
- `bootstrap/backend/src/Program.antt`: comment tying `usual_config` to `listings`.
- `bootstrap/proof/src/Runtime.antt`: `is_runtime` now takes
  `defaults.main_stack_budget ≡ 0` and `CountsMainReserve defaults reserve`, rewrites the
  provided `Start` fragment with those equalities (`rw (sym no_budget, sym counts_main)`), and
  fills `counts_main_reserve` and `main_reserve_at_least` in the `IsRuntime` record.
- `bootstrap/proof/src/Theorem/Backed.antt`: `is_runtime` call now passes the two extra
  proofs (`refl refl` after `made.is_made refl`).
- `bootstrap/proof/src/Link.antt`: `still_runtime` copies the two new `IsRuntime` fields.

### 9. Mechanical proof-term updates (not typechecked)
- `compiler/backend/runtime/proofs/Answers/Root/WithStart.antt`: added the
  `counts_main_reserve`/`main_reserve_at_least` fields and an extra `counts_main` binder.
- `compiler/backend/runtime/proofs/Answers/Root.antt`: `with_start.ensures.value` call gets
  the extra premise argument.
- `compiler/backend/runtime/proofs/Answers/Thread.antt`: inserted
  `known.check_room.ensures.appends` before `record_settings` and added
  `known.args.budget known.args.runtime_reserve` to `StartCode`.
- `compiler/backend/codegen/common/linking/lemmas/Stubs.antt`: copies the two new fields.
- `compiler/backend/codegen/proofs/Answers/Program.antt`: split the conjunctive `is_for`
  ensures into the two `object.ensures.value` premises.
- `compiler/backend/runtime/theory/lemmas/Claiming.antt`, `Prepare.antt`, `Start.antt`,
  `Theorem/Core.antt`: mechanically threaded `budget runtime_reserve` through the Claiming,
  Prepare and Start section parameters and call sites, updated `StartCode`/`UsesMemory`/
  `UsesLimit`/`UsesStack`/`HasRecorded`/`IsClaimed`/`CanStart`/`CanFinish`/`prepares` types,
  and marked the semantic stale points (`overflows`, `records_settings`) in comments.

## Remaining stale sites (rebuild / re-proof required)

Line numbers are in `D:\rq1-work\work-runtime` after these edits.

1. **`compiler/backend/runtime/theory/lemmas/Claiming.antt`**
   - `169-186`: `IsOverflow`/`overflows` still proves the old `GivesUp` as a jump to
     `Runtime::Overflow`. New `GivesUp` is `Mov Rdi, 125; Calls 231` at the bound `failed`
     label; replace with a pre-main `exit_group(125)` lemma.
   - `490`, `516`: `probes` still uses `IsOverflow`/`overflows` as the failure branch target;
     also no proof case for `ChecksRoom` (`When (ltb 0 budget)`, `Mov Rax Rsp`, `Sub Rax R13`,
     `MovAbs Rcx handshake_room`, `Cmp`, `JumpIf Below failed`) between `claim_stack` and
     `RecordsSettings`.
2. **`compiler/backend/runtime/theory/lemmas/Prepare.antt`**
   - `218-221`: `at_overflow` and the `overflows` use still assume a failed pre-main check
     reaches the overflow breakpoint; under the handshake refusal exits 125 via syscall.
   - `406-416`: `tries` consumes the old `probes` `IsOverflow` disjunct; needs the new
     refusal/`ChecksRoom` segment proof and re-derivation after the arity updates.
   - `128`, `472`: `CanStart.overflow` proof obligation still names `Runtime.Overflow`; audit
     whether this is only for user aborts (still valid) or subsumes handshake refusal.
3. **`compiler/backend/runtime/theory/lemmas/Start.antt`**
   - `288-296`: `records_settings` starts at the settings stores, but `UsesStack` now begins
     with `ChecksRoom`; split/prove a `ChecksRoom` lemma and compose (comment added at 288-290).
     The target was mechanically re-typed but not re-proved.
4. **Runtime start/theorem audit against exit-125 outcome**
   - `compiler/backend/runtime/theory/lemmas/Starting.antt:227` (`reaches_prepares` on
     `aborts` uses `can.overflows`) and `:335` (`IsOverflowing` start assumption): audit for
     the fact claim/room refusal is now `exit_group(125)` before `main`, not a trap/overflow.
   - `compiler/backend/runtime/theory/lemmas/Theorem/Core.antt:477-478`
     (`overflows = ... can_start.is_linux.overflows ...`): same audit.
   - `compiler/backend/runtime/theory/lemmas/Theorem/Early.antt:35-37`,
     `compiler/backend/runtime/theory/lemmas/Linux.antt:296,381-384`,
     `compiler/backend/runtime/theory/lemmas/Routines/Regions.antt:137`: audit the
     `overflows` / `GivesUp` facts; likely generic trap/spawn fragments survive, but the
     start-composition facts need re-derivation.
5. **Generated/answer proofs**
   - `compiler/backend/runtime/proofs/Answers/Thread.antt:98,107`: mechanically updated;
     generated goal terms (`known.check_room`, new args on `run_program`/`start`) must be
     regenerated and the proof re-checked.
   - `compiler/backend/runtime/proofs/Answers/Root/WithStart.antt:42,82-84`: updated by hand;
     regenerate against the new two-premise `with_start` ensures and two new `IsRuntime` fields.
   - `compiler/backend/runtime/proofs/Answers/Root.antt:41-46`: updated call shape; re-prove.
   - `compiler/backend/codegen/proofs/Answers/Program.antt:9-13`: updated call shape; re-prove
     (`is_for` ensures is now a pair; `object` ensures has two premises).
   - `compiler/backend/codegen/common/linking/lemmas/Stubs.antt:356-358` and
     `bootstrap/proof/src/Link.antt:342-344`: field copy mechanically updated; re-elaborate.
6. **Runtime unit-test proof**
   - `compiler/backend/runtime/tests/src/stacks.rt:48-58` adds
     `the_handshake_budget_defaults_off_and_counts_the_reserve_once`, but
     `compiler/backend/runtime/tests/proofs/ForTests/Stacks.antt` and
     `.../Invariants/ForTests/Stacks.antt` have no generated answers for it. Rerun the proof
     generator; the test also calls `with_main_runtime_reserve(8192)`, which now has
     `requires { 16 <= bytes }`.
7. **CLI / verified proofs**
   - `compiler/cli/verified/specs/Compiling.antt:35-41` already had the two extra `IsUsual`
     conjuncts; `compiler/cli/verified/proofs/Lib.antt:25` (`back-run-returns-in-Ok`) and
     generated goals for `back.rt` / `with_stack_size` / `runtime_config` are stale and need
     regeneration/re-proof. `compiler/backend/codegen/src/program.rt:47-53` now also has
     `result.main_stack_budget ≡ 0` and `CountsMainReserve result spec.stack_reserve`.
   - `compiler/cli/rattle/src/proofs.rt:650-658` (`note_space`) uses the new
     `main_stack_budget()`/`DEFAULT_MAIN_STACK_BUDGET` comparison; proofs/assumptions must be
     re-checked even though no answer name references it in the checked-in proof files.
8. **Codegen/build unfolding of `IsRuntime`**
   - Any codegen/build proof that unfolds `IsRuntime`/`IsRuntimeWith`/`StartCode` must be
     regenerated (`compiler/backend/codegen/specs/Internal/Definitions.antt:280` and
     downstream linking/build proofs; `compiler/backend/codegen/common/linking/specs/Program.antt`,
     `lemmas/Runtime.antt` etc.). `IsRuntime` now has two extra fields and `StartCode` two
     extra arguments.
9. **Bootstrap proofs**
   - `bootstrap/proof/src/Runtime.antt`, `Link.antt`, `Theorem/Backed.antt` were updated at
     source level; no build ran. `bootstrap/backend/src/Runtime.antt` now hardcodes the
     `usual_config` values (`0`, `reserve + 16`); if bootstrap is ever parameterized by another
     config, `listings`/`runtime_definitions` need those parameters too.
10. **Elaboration risks**
    - `thread-ENTRY_BYTES` / `thread-E_SIG` / `thread-H_FAIL` import names and whether
      `Launch.antt`'s `TheConstants` import resolves without a cycle.
    - `startup_fits_default = omega` (numeral inequality `3904 ≤ 4112`),
      `grind_qf only counts_main` for the lower-bound field, and `saturating_add` vs
      `handshake_room`'s `min` saturation lemma.
    - New Bazel dep `//compiler/backend/abi/tables/assembly` for `x64_refinement`.

## Integration checklist

**Ready to carry into the real tree (source-level, subject to build):**
- [x] `Budget.MainReserveAtLeast` + `Object.IsRuntime` `counts_main_reserve` /
      `main_reserve_at_least`; `config.rt::is_for` checks both; `with_main_runtime_reserve`
      restricted to `bytes >= 16`. (Fixes review item 6.)
- [x] `lib.rt::object`/`with_start` premises include `CountsMainReserve`; `codegen/runtime_config`
      and `start_object` remain aligned.
- [x] Bootstrap mirror `StartCode` arguments reconciled with `usual_config`
      (`0`, `reserve + 16`); bootstrap proof `is_runtime` and callers updated mechanically.
      (Fixes review item 7 at source level.)
- [x] Constants tied: `entry_bytes`/`signal_envelope`/`GivesUp` to
      `thread-ENTRY_BYTES`/`thread-E_SIG`/`thread-H_FAIL`; `Convention.reserved_stack` to
      `Reserve.stack_reserve`; comments state 125, 0, 16, 4112. (Fixes review item 3/4 docs.)
- [x] Handshake arithmetic documented exactly: room from C (`S0 - C`), room above r15
      (`S0 - r15 = S0 - C - reserve`, excludes reserve), form A `B + 16 + X_rt + E_sig`,
      form B `B + reserve + 16 + X_rt + E_sig`, `S_main = S0 - 8`, startup table peak
      `3904 ≤ reserve 4112` (`X_rt = 0`) and handler caveat. (Fixes review item 4.)
- [x] Mechanical arity/field refresh of `Claiming`, `Prepare`, `Start`, `Theorem/Core`,
      `Thread` answers, `WithStart`, `Root`, `Program` answers, `Stubs`, bootstrap proof
      records, plus new BUILD dep.

**Must rebuild / re-typecheck / re-prove before merging:**
- [ ] Full Bazel/AnTT build of changed `.rt` and specs: `config.rt`, `thread.rt`, `lib.rt`,
      `codegen/src/program.rt`, `Budget.antt`, `Object.antt`, `Launch.antt`,
      `Convention.antt`, `TheConstants.antt` imports, `Compiling.antt`, CLI/limits.
- [ ] Resolve the stale runtime theory proofs: `Claiming`, `Prepare`, `Start` (new
      `ChecksRoom` proof and exit-125 `GivesUp` proof), `Starting`, `Theorem/Core`,
      `Theorem/Early`, `Linux`, `Routines/Regions` audit; regenerate `Answers/Thread.antt`,
      `Answers/Root/WithStart.antt`, `Answers/Root.antt`, codegen `Answers/Program.antt`,
      `Stubs.antt`, runtime tests proofs.
- [ ] Regenerate runtime test proofs for the new `stacks.rt` unit test and verify the
      `with_main_runtime_reserve` precondition.
- [ ] Regenerate/re-prove `cli/verified` (`Compiling.IsUsual`, `back.rt`,
      `proofs/Lib.antt:25`) and `cli/rattle` `note_space` proof obligations.
- [ ] Rebuild bootstrap proof chain (`Runtime.antt`, `Link.antt`, `Backed.antt`) against the
      regenerated `RattleListing.Launch.StartCode`.
- [ ] Add/execute the refusal-path integration test (non-zero `--main-stack-budget`, low
      `ulimit -s`, assert exit 125, `main` not entered/no side effects) and decide the
      default 8 MiB vs `RLIMIT_STACK` margin before enabling globally.
- [ ] Update `DETAILS.md` / `runtime-notes.md` (still describe the old overflow-trap start
      failure and have not been edited here).

**Not changed / out of scope here:**
- `E_SIG` remains the placeholder 0; no signal-handler subscription analysis or integration
  test was added.
- `H_FAIL = 125` is not numerically reserved against `main` (H1 distinction only).
- `cli/verified/src/back.rt` still uses `runtime_config()` with `main_stack_budget = 0`.
