# Runtime handshake integration onto fresh Rattle copy — 2026-12-26

## Verdict

**Do not merge yet.** The fresh tree `D:\rq1-work\work-runtime2` now contains the complete
runtime handshake source patch on top of the current `rattle-src` checkout (33 runtime files;
38 files differ from `rattle-src` including 5 comment-only stale markers). No runtime file,
runtime spec, runtime theory proof, or bootstrap proof was typechecked or built on this host.
The only green AnTT check is the pre-existing `logic/stack` library (29 modules, 1778
declarations, 0 rejected, 0 holes); it is unrelated to the runtime patch. The remaining
re-proof obligations are listed per file below, including two issues not covered by the
22-file delta alone: the missing `Prepares` exit-125 constructor in
`compiler/backend/refinement/threads/src/Start.antt`, and the missing `TheConstants` listing
copy in `bootstrap/mounts/generate.sh`.

No main-repository file was edited except this report. `cipher-portfolio/`, `dec15_17_interesting.txt`,
`D:\rq1-work\rattle-src\rattle` (read-only source), `D:\rq1-work\runtime-handshake`, and
`D:\rq1-work\work-runtime` were not edited by this task. No commit or push was made.
All edits are in `D:\rq1-work\work-runtime2`.

## 1. Fresh-copy verification and inventory

### Copy

```
robocopy D:\rq1-work\rattle-src\rattle D:\rq1-work\work-runtime2 /E /NFL /NDL /NJH /NJS /NP
```

Exit code 1 (files copied; success). Initial SHA-256 comparison of `work-runtime2` against
`rattle-src`: 34278 files each, 0 missing, 0 extra, 0 changed.

During the task, `rattle-src` was changed externally (outside this task): `logic/stack/src/ResK.antt`
was added at 20:44 and `logic/stack/src/Lib.antt` changed at 20:41. To keep the fresh-copy
invariant, those two files were copied from `rattle-src` into `work-runtime2` (no runtime file
touched). Final comparison at 2026-12-26 21:00:15: `work-runtime2` vs `rattle-src` = 38 files
changed, 0 only in `rattle-src`, 0 only in `work-runtime2`.

### Patch inventory

`runtime-handshake` vs `work-runtime` (the 22-file delta in the prior report) was re-verified:

```
git diff --no-index --stat D:\rq1-work\runtime-handshake D:\rq1-work\work-runtime
22 files changed, 192 insertions(+), 67 deletions(-)
```

The 22 paths match the prior report exactly. However, applying **only** those 22 files onto a
fresh copy of `rattle-src` produced an inconsistent tree because `rattle-src` does not contain
the first-round runtime-handshake implementation: `Launch.antt` imported `thread-E_SIG` and
`thread-H_FAIL` from `TheConstants.antt` while `work-runtime2`'s `TheConstants.antt` still
lacked those aliases, and `codegen/src/program.rt`, limits, CLI, tests, and spec updates were
absent. The 11 additional files that differ between `rattle-src` and `work-runtime` and are part
of the same runtime-handshake implementation were therefore also copied from `work-runtime`
(exact same bytes; no edits):

1. `compiler/backend/codegen/src/program.rt`
2. `compiler/backend/passes/common/theory/tests/src/Returning.antt`
3. `compiler/backend/refinement/behavior/tests/src/OneCall.antt`
4. `compiler/backend/refinement/linux/specs/Settings.antt`
5. `compiler/backend/runtime/specs/TheConstants.antt`
6. `compiler/backend/runtime/tests/src/stacks.rt`
7. `compiler/cli/rattle/src/proofs.rt`
8. `compiler/cli/src/arguments.rt`
9. `compiler/cli/verified/specs/Compiling.antt`
10. `compiler/limits/specs/TheConstants.antt`
11. `compiler/limits/src/lib.rt`

So the full runtime patch against fresh `rattle-src` is 33 files (22 + 11). Five further
comment-only stale markers were added in `work-runtime2` (no code change), listed in section 5.
`logic/stack` was not copied from `work-runtime` (that copy is older); `work-runtime2` retains
the current `rattle-src` stack library. No `logic/semantics`, `logic/triples`,
`logic/guarantees`, or `logic/sep` file differs from `rattle-src`.

### Final diff vs `rattle-src` (38 files; 5 marked comment-only)

Diffstat computed with Python `difflib` (line counts; `+`/`-`):

```
bootstrap/backend/src/Program.antt                                      +4   -0
bootstrap/backend/src/Runtime.antt                                      +2   -1
bootstrap/proof/src/Link.antt                                           +2   -0
bootstrap/proof/src/Runtime.antt                                        +8   -2
bootstrap/proof/src/Theorem/Backed.antt                                 +1   -1
compiler/backend/codegen/baseline/refinement/BUILD.bazel                +1   -0
compiler/backend/codegen/baseline/refinement/specs/Convention.antt      +6   -2
compiler/backend/codegen/common/linking/lemmas/Stubs.antt               +2   -0
compiler/backend/codegen/proofs/Answers/Program.antt                    +5   -1
compiler/backend/codegen/src/program.rt                                +7   -2
compiler/backend/passes/common/theory/tests/src/Returning.antt          +2   -0
compiler/backend/refinement/behavior/src/Budget.antt                    +31  -4
compiler/backend/refinement/behavior/tests/src/OneCall.antt             +2   -0
compiler/backend/refinement/linux/specs/Settings.antt                   +2   -0
compiler/backend/refinement/threads/src/Start.antt                      +4   -0   (comment only)
compiler/backend/runtime/proofs/Answers/Root.antt                       +3   -1
compiler/backend/runtime/proofs/Answers/Root/WithStart.antt             +7   -1
compiler/backend/runtime/proofs/Answers/Thread.antt                     +7   -1
compiler/backend/runtime/specs/Launch.antt                              +92  -21
compiler/backend/runtime/specs/Object.antt                              +13  -2
compiler/backend/runtime/specs/TheConstants.antt                        +6   -0
compiler/backend/runtime/src/config.rt                                  +71  -4
compiler/backend/runtime/src/lib.rt                                     +13  -2
compiler/backend/runtime/src/thread.rt                                  +69  -9
compiler/backend/runtime/tests/proofs/ForTests/Stacks.antt              +5   -0   (comment only)
compiler/backend/runtime/tests/proofs/Invariants/ForTests/Stacks.antt   +4   -0   (comment only)
compiler/backend/runtime/tests/src/stacks.rt                            +12  -0
compiler/backend/runtime/theory/lemmas/Claiming.antt                    +17  -10
compiler/backend/runtime/theory/lemmas/Prepare.antt                     +18  -10
compiler/backend/runtime/theory/lemmas/Start.antt                       +5   -2
compiler/backend/runtime/theory/lemmas/Starting.antt                    +4   -0   (comment only)
compiler/backend/runtime/theory/lemmas/Theorem/Core.antt                +8   -2
compiler/cli/rattle/src/proofs.rt                                       +7   -3
compiler/cli/src/arguments.rt                                           +21  -5
compiler/cli/verified/proofs/Lib.antt                                   +3   -0   (comment only)
compiler/cli/verified/specs/Compiling.antt                              +2   -0
compiler/limits/specs/TheConstants.antt                                 +2   -1
compiler/limits/src/lib.rt                                              +4   -0
TOTAL 38 files, +472/-87
```

LF/no-BOM check on all changed `.rt`, `.antt`, and `.bazel` files: no BOM, no CR bytes.
`work-runtime2` vs `work-runtime` differs only in the six pre-existing `logic/stack/src`
library files and the newer `logic/stack` modules, which is expected and was not applied.

## 2. Commands run and outputs

Every `antt` invocation went through `powershell -NoProfile -File D:\rq1-work\check-any.ps1`
or `check-stack.ps1` (global mutex `antt-check-rq1`, Job Object commit cap; no raw `antt.exe`).
Logs are under `D:\rq1-work\scratch\`.

Host tool probe:

```
bash -> C:\WINDOWS\system32\bash.exe (WSL stub; no distro)
sh, bazel, bazelisk, gcc, clang, cargo, rustc, make, awk, sed, grep -> not found on PATH
D:\rq1-work\x86-model, D:\rq1-work\work-runtime2\..\x86-model -> absent
```

(The Git installation at `C:\Software\Git` has Bash and coreutils, but `bootstrap/mounts/generate.sh`
also requires the absent `../x86-model` model and the generated Bazel/call-table inputs, and the
full bootstrap requires x86-64 Linux, Bazel, gcc and 16-32 GiB.)

1. Version check:

```
powershell -NoProfile -File D:\rq1-work\check-any.ps1 -Tree D:\rq1-work\work-runtime2 -CapGb 12 --version
```
`True` (mutex line), `antt 0.0.0 (build src-cf290c8b...-756adb6-... )`, peak 1.9 MB. Exit 1
because `--version` returns through the wrapper's stderr for the cap line; the version was printed.

2. `compiler/backend/refinement/behavior` (the `Budget.antt` change) with its `antt-project.json`:

```
powershell -NoProfile -File D:\rq1-work\check-any.ps1 -Tree D:\rq1-work\work-runtime2 -CapGb 12 check -j 1 --no-cache compiler\backend\refinement\behavior\src
```
Exit `-1073740791` (`memory allocation of 1310720 bytes failed`); `antt-cap: peak process 12287.5 MB, peak job 12287.5 MB, cap 12.0 GB`. Requires more than 12 GiB; stopped per the cap rule.
Log: `scratch\behavior-check.log`.

3. Single module `Budget.antt` (lighter subset attempt):

```
powershell -NoProfile -File D:\rq1-work\check-any.ps1 -Tree D:\rq1-work\work-runtime2 -CapGb 12 check -j 1 --no-cache compiler\backend\refinement\behavior\src\Budget.antt
```
Exit `-1073740791` (`memory allocation of 65536 bytes failed`); peak 12287.9 MB cap 12.0 GB.
Log: `scratch\behavior-budget-check.log`.

4. Runtime specs and proof file have no project file on their own (mounts are generated under
`build/mounts` by `bootstrap/mounts/generate.sh`; that directory does not exist and cannot be
generated here):

```
... check -j 1 --no-cache compiler\backend\runtime\specs\Launch.antt
```
Exit 2: `NoModule: compiler\backend\runtime\specs\Launch.antt has no project file...`; peak 617.7 MB.
Log: `scratch\launch-check.log`.

```
... check -j 1 --no-cache compiler\backend\codegen\baseline\refinement\specs\Convention.antt
```
Exit 2: same `NoModule`. Log: `scratch\convention-check.log`.

```
... check -j 1 --no-cache compiler\backend\runtime\theory\lemmas\Claiming.antt
```
Exit 2: same `NoModule`. Log: `scratch\claiming-check.log`.

5. Bootstrap check:

```
powershell -NoProfile -File D:\rq1-work\check-any.ps1 -Tree D:\rq1-work\work-runtime2 -CapGb 12 check -j 1 --no-cache bootstrap\backend\src\Runtime.antt
```
Exit 2: `NoModule: ... bootstrap\backend\antt-project.json: cannot mount ...\build\mounts\assembler at "Rattle.assembler": cannot read its antt-project.json: The system cannot find the path specified. (os error 3)`. Peak 617.6 MB.
Log: `scratch\bootstrap-runtime-check.log`.

6. Real stack-library check on the fresh copy (only `logic\stack\src`, not the runtime patch):

```
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-runtime2 -CapGb 18
```
Exit 0. Final lines:

```
logic\stack\src\ResK.antt: 43 declaration(s) admitted, 0 rejected, 0 with holes
...
logic\stack\antt-project.json: library `RattleStack`: 29 module(s), 1778 declaration(s) admitted, 0 not, ...
logic\stack\antt-project.json: 1 library checked together: 29 module(s), 1778 declaration(s) admitted, 0 not, in 20.78 s
antt-cap: peak process 18431.2 MB, peak job 18431.2 MB, cap 18.0 GB
```
Only unused-import warnings. Log: `scratch\stack-runtime2.log`.

**What typechecked or built:** only the `logic/stack` library (29 modules, 1778 declarations,
0 rejected, 0 holes) and antt version output. **Nothing in the runtime patch or its specs,
proof scripts, bootstrap files, or CLI/verified chain was typechecked or built.** No build
was attempted beyond the checks above; no memory-heavy or concurrent checks were run.

## 3. Per-file stale-proof: re-prove vs build list

Line numbers are in `D:\rq1-work\work-runtime2` after the comment edits. "Build" means
compile/elaborate only; "Re-prove" means a proof term or lemma must change; "Regenerate"
means the checked-in generated answer/goal terms must be regenerated first.

### 3.1 Source and spec files (build/typecheck only unless noted)

| File | Lines | Obligation |
|---|---|---|
| `compiler/backend/refinement/behavior/src/Budget.antt` | 50-58 (imports line 8) | Build: `MainReserveAtLeast`, new `RuntimeConfig` fields, `◌≤◌` import. |
| `compiler/backend/codegen/baseline/refinement/specs/Convention.antt` | 30, 200-204 | Build: `reserved_stack = stack_reserve` (4112). Verify new Bazel dep `//compiler/backend/abi/tables/assembly` at `compiler/backend/codegen/baseline/refinement/BUILD.bazel:13-16` has no layering/cycle issue. |
| `compiler/backend/runtime/specs/TheConstants.antt` | 80-84 | Build: `thread-E_SIG = 0`, `thread-H_FAIL = 125`. Note: regenerated `Rattle.runtime.types` will also contain `thread-E_SIG` (u64) from `thread.rt`; `H_FAIL` is `i32` and is not extracted by the constants regex. Check for shadowing/duplication. |
| `compiler/backend/runtime/specs/Launch.antt` | 29-30, 44-51, 169-203, 205-240 | Build/elaborate: constant ties, `startup_fits_default = omega` (3904 ≤ 4112), `handshake_room` saturation, `ChecksRoom` (`When (ltb 0 budget)` vs source `if 0 < budget`), `GivesUp` (`Mov Rdi, Imm 125 ▹ Calls 231`), new `UsesStack`/`UsesLimit`/`UsesMemory`/`RunsProgram`/`StartCode` arities. Possible need for `budget < 2^64` / saturation lemma. **Bootstrap listing gap:** `bootstrap/mounts/generate.sh:161-164` copies only `Inputs Launch Routines Vdso` into `build/mounts/listing/src`; rewritten `Launch.antt` now imports `RattleListing.TheConstants`, which is not copied, and `TheConstants.antt` imports `Rattle.runtime.types` (only exists in the runtime mount). Add `TheConstants`/types to the listing generation and rewrite the import. |
| `compiler/backend/runtime/specs/Object.antt` | 100-133 | Build: `CountsMainReserve`, `counts_main_reserve`, `main_reserve_at_least`, new `StartCode` args in `start`. Any other record constructor needs the two fields (three constructors were updated: `WithStart.antt`, `Stubs.antt`, bootstrap `Runtime.antt`; `Link.antt` copies them). |
| `compiler/backend/runtime/src/config.rt` | 6, 58-88, 120-166 | Build/verify proofs: `new` ensures, `is_for` `&&` ensures `IsTrue result → (CountsReserve self reserve × CountsMainReserve self reserve)`, `with_main_runtime_reserve requires { 16 <= bytes }` (line 135), builders/getters, 6-argument `Model` lambda. No checked-in answer exists for these functions; regenerate goals. |
| `compiler/backend/runtime/src/lib.rt` | 75-95, 115-133, 152-166 | Build/verify proofs: `object`/`with_start` two-premise ensures (`CountsReserve` then `CountsMainReserve`), `unproved_object` and `with_start` nested calls now pass `defaults.main_stack_budget()`/`defaults.main_runtime_reserve()`. |
| `compiler/backend/runtime/src/thread.rt` | 38-54, 120-156, 158-193 | Build/verify proofs: `check_room` `Appends` and `SettlesWithin` proofs; `if 0 < budget` branch; `saturating_add` equals `handshake_room` saturation; `IsMade asm.old failed`; `run_program` call chain now `claim_stack ▸ check_room ▸ record_settings ▸ run_main ▸ Bind failed ▸ Mov Rdi,125 ▸ Syscall 231`; `start`/`start_hosted` signatures. |
| `compiler/backend/codegen/src/program.rt` | 7, 47-56 | Build/verify proofs: `runtime_config` four-conjunct ensures (`CountsReserve`, `uses_avx512 ≡ false`, `main_stack_budget ≡ 0`, `CountsMainReserve`). |
| `compiler/limits/src/lib.rt`, `compiler/limits/specs/TheConstants.antt` | `lib.rt:128-131`, `TheConstants:11` | Build: `DEFAULT_MAIN_STACK_BUDGET = 8 << 20` and generated limits constant. |
| `compiler/cli/src/arguments.rt` | 135-155, 229-233, 281-290, 536-545, 616-625, 832-841 | Build: `--main-stack-budget`, field, `runtime()` builder, parser. Check generated goal/auto proof. |
| `compiler/backend/runtime/tests/src/stacks.rt` | 48-60 | Build/test: new `the_handshake_budget_defaults_off_and_counts_the_reserve_once`; `with_main_runtime_reserve(8192)` satisfies `requires { 16 <= bytes }`. Generated test proof goals missing (section 3.2). |
| `compiler/backend/refinement/behavior/tests/src/OneCall.antt` | 57-58 | Build: new `RuntimeConfig` record fields in `roomy`. |
| `compiler/backend/passes/common/theory/tests/src/Returning.antt` | 69-70 | Build: new `RuntimeConfig` record fields in `some_config`. |
| `compiler/backend/refinement/linux/specs/Settings.antt` | 37-38 | Build (comment only). |
| `compiler/cli/verified/specs/Compiling.antt` | 35-41 | Build: `IsUsual` gained `main_stack_budget ≡ 0` and `main_runtime_reserve ≡ stack_reserve + 16`; `back.rt:45-49` `usual()` guarantees must be re-proved with regenerated goal terms. `Lib.antt` in section 3.2. |
| `bootstrap/backend/src/Program.antt`, `Runtime.antt` | `Program:32-43`, `Runtime:74-79` | Build: `usual_config` (`main_stack_budget = 0`, `main_runtime_reserve = reserve + 16`) and `listings` `StartCode ... 0 (reserve + 16)`. Affected by the `generate.sh` listing gap above. |
| `compiler/backend/codegen/specs/Internal/Definitions.antt`, `compiler/backend/codegen/common/linking/specs/Program.antt`, `compiler/backend/codegen/lemmas/Theorem.antt`, `compiler/backend/passes/quick-specialize/executable/lemmas/Items/Holding.antt` | `Definitions:274-282`, `Program:49-55`, `Theorem:176,206`, `Holding:763,792` | Re-elaborate/rebuild: `AreRuntime.start`/`HoldsProgram.has_runtime` unfold `IsRuntimeWith` (shape unchanged) and generated goals; no hand edit made. |

### 3.2 Theory proofs and generated answers (re-prove / regenerate)

1. **`compiler/backend/runtime/theory/lemmas/Claiming.antt`**
   - Lines 169-188: `IsOverflow`/`overflows` are stale. Replace with an **exit-125 `GivesUp` lemma** proving `Performs task GivesUp s` for `Mov Rdi, Imm 125 ▹ Mov Rax, Imm 231 ▹ Syscall` (`Calls 231`), including `Names [231, 125]`, the `ends_process (exited 125)` kernel service, and the continuation `task.Then` at exit. The old premise `IsOverflow site pc → task.Then pc last` must be replaced.
   - Lines 486-541 (specifically 490 and 516): `probes`'s goal disjunction `IsOverflow site pc ⊎ IsProbing pc last` and the `branches_to loop.failed` proof at 516 use the old overflow disjunct. `loop.failed` now points at `GivesUp`; add the new failed/exit disjunct and invoke the new lemma.
   - Lines 569-599 (specifically 579-581 and 597): `accepts` must produce `HasRecorded ...` for a `UsesStack` that now begins with `ChecksRoom`. Supply the `R13 = claimed bottom C` fact, the room comparison against `handshake_room budget runtime_reserve`, the saturation case, and account for `ChecksRoom` clobbering `Rax`/`Rcx` before `records_settings`. `HasRecorded` and `records_settings` now take `budget runtime_reserve` (threaded at 579 and 597).
   - Lines 211-235 (`IsMeasuring`, `finds_top`): `StartCode` arity was threaded; re-elaborate.

2. **`compiler/backend/runtime/theory/lemmas/Prepare.antt`**
   - Lines 218-226: `at_overflow` is stale; replace with a new exit-125 `Prepares`/`At chip (Safe ...)` lemma for `ends_process (exited 125)`; the existing `can.is_linux.overflows` path only proves the `Runtime::Overflow` breakpoint.
   - Lines 404-426 (`tries`, especially 413-421): `probes` must produce the new exit-125 disjunct; replace the `inl is_overflow → at_overflow` branch and compose with the new `ChecksRoom` prefix.
   - Lines 127-128: `CanStart.overflow` audit — still valid for the `Runtime::Overflow` routine/table overflow path; keep if still used by `at_overflow`/other aborts, otherwise remove.
   - Lines 101-105, 475-482, 540-543: module params, `uses_memory` (`UsesMemory` arity), `prepares`; re-prove after `StartCode`/`Prepares`/`ChecksRoom` changes.

3. **`compiler/backend/runtime/theory/lemmas/Start.antt`**
   - Lines 288-316 (`records_settings`, `UsesStack` at 297): proof starts at the settings stores but `UsesStack` now starts with `ChecksRoom`. Split out and prove a `ChecksRoom` lemma for both `budget = 0` (`When false`, no instructions) and `budget > 0` (unsigned comparison of `rsp - r13` with `handshake_room`; taken branch jumps to `failed` → `Binds failed ▹ GivesUp`, not-taken continues to `RecordsSettings`), then compose with `RecordsSettings ▹ RunsMain`. Also re-elaborate `HasRecorded`.

4. **`compiler/backend/refinement/threads/src/Start.antt`** (spec-level gap, not in the 22-file delta)
   - Lines 127-184 (`Prepares`): `gives_up` at 168-174 only accepts `host.kernel.service_at ... ≡ some (ends_process overflowed)`. A failed handshake now performs `exit_group(125)`, giving `ends_process (exited 125)`. Add an exit-125 case (or generalize `gives_up`) and update all case analyses over `Prepares` (e.g. `Proofs/Solo/Booting.antt:168,335,367,379,505`, `Proofs/Solo/Boot.antt`, and the runtime theory callers). Comment marker added at lines 168-171.

5. **`compiler/backend/runtime/theory/lemmas/Starting.antt`**
   - Lines 222-231 (comment added 222-225): `reaches_prepares (aborts ...)` at 231 still uses `can.overflows` for `Runtime::Overflow`; that path remains valid for table-runtime/user aborts, but the new exit-125 path does not go through `aborts`. Re-prove after the `Prepares` addition.
   - Lines 316-339 (`runs_early`, line 339 initial `IsOverflowing`): audit; tied to table runtime abort, not the handshake refusal. No hand edit beyond the comment.

6. **`compiler/backend/runtime/theory/lemmas/Theorem/Core.antt`**
   - Lines 327-333, 392-402, 544-555, 659-663: `main_stack_budget`/`main_runtime_reserve` threaded into `IsClaimed`, `CanStart`, `CanFinish`, `prepares`; re-prove.
   - Lines 369-372 (`has_overhead`, uses `counts_reserve` only) and 468-479 (`can_run_tables.overflows`, line 477): `overflows` here is the unchanged `Runtime::Overflow` breakpoint routine; valid audit result. No `IsRuntime` record construction here, so no new field copy needed.

7. **`compiler/backend/runtime/theory/lemmas/Theorem/Early.antt`** — lines 33-37 (`CanRunTables.overflows`) describe the overflow entry's kernel service; semantics unchanged (`exited`/`overflowed` still distinct). Build/re-prove only if `CanStart`/`Prepares` changes ripple here.

8. **`compiler/backend/runtime/theory/lemmas/Linux.antt`** — lines 288-296 (`plain_is_linux.overflows`) and 367-384 (`model_is_linux.overflows`) prove the `0xCC` `Runtime::Overflow` routine's service; unchanged. The new exit-125 lemma will need the `serves`/`exit_group` fact (`231, some (ends_process (exited (value rdi % 256)))`, cf. `compiler/backend/refinement/linux/specs/Lemmas/Services.antt:134`). Build only for these two lemmas.

9. **`compiler/backend/runtime/theory/lemmas/Routines/Regions.antt`** — lines 23, 136-139, 166: `GivesUp` is imported from `Rattle.runtime_theory.specs.Lemmas.Spawn` (spawn failure), not `Launch.GivesUp`; unrelated to the handshake. Build only.

10. **`compiler/backend/runtime/proofs/Answers/Thread.antt`** — lines 83-115 (comment 83-86; `check_room` append at 102; `StartCode` new args at 111-113): hand-updated chain for `run_program`/`start`. Regenerate goal terms and add the missing generated answer(s) for new `check_room` (its `Appends`/`SettlesWithin` contract, the `if 0 < budget` branch, and `saturating_add` saturation); no checked-in answer for `check_room` exists.

11. **`compiler/backend/runtime/proofs/Answers/Root/WithStart.antt`** — lines 41-88 (comment 41-44; two-premise binder 46; fields 87-88): regenerate for the two-premise `with_start` ensures and two new `IsRuntime` fields; verify `main_reserve_at_least = grind_qf only counts_main` (line 88) elaborates.

12. **`compiler/backend/runtime/proofs/Answers/Root.antt`** — lines 40-46 (comment 40-41; extra premise call 45): re-prove `object-returns` against regenerated goal terms.

13. **`compiler/backend/codegen/proofs/Answers/Program.antt`** — lines 9-16 (comment 9-11; `is_for.ensures.value` pair and `object.ensures.value both.0 both.1` at 14-16): regenerate codegen goal terms (`is_for` ensures is now a pair; `object` has two premises; `runtime_config` ensures is a 4-tuple); re-prove.

14. **`compiler/backend/codegen/common/linking/lemmas/Stubs.antt`** — lines 330-359 (fields 357-358): build/re-elaborate; record construction complete.

15. **Bootstrap proofs**
    - `bootstrap/proof/src/Runtime.antt`: lines 127-194 (`is_runtime` extra args 130-132, binder 136, `rw (sym no_budget, sym counts_main)` 147, fields 191-192). Re-prove against regenerated `RattleListing.Launch.StartCode` and the `usual_config` values; depends on the `generate.sh` listing gap (section 3.1).
    - `bootstrap/proof/src/Link.antt`: lines 315-346 (field copies 343-344). Build/re-elaborate.
    - `bootstrap/proof/src/Theorem/Backed.antt`: lines 145-173 (`is_runtime ... refl refl refl [] []` at 159). Re-prove; `refl refl` must be checked against `defaults.main_stack_budget ≡ 0` and `CountsMainReserve defaults reserve` for `usual_config`.

16. **Runtime tests proofs**
    - `compiler/backend/runtime/tests/proofs/ForTests/Stacks.antt`: lines 38-41 (comment only). Missing generated goal/answer for `the_handshake_budget_defaults_off_and_counts_the_reserve_once`; rerun the proof generator.
    - `compiler/backend/runtime/tests/proofs/Invariants/ForTests/Stacks.antt`: lines 10-12 (comment only). Missing generated `given`/invariant entry for the new test.
    - Obligations: `with_main_runtime_reserve(8192)` precondition `16 <= 8192`; builder/getter equalities; `with_main_stack_budget(8 << 20)`.

17. **CLI / verified proofs**
    - `compiler/cli/verified/specs/Compiling.antt:35-41`: build.
    - `compiler/cli/verified/proofs/Lib.antt`: lines 14-28 (comment 14-16; `is_usual = known.usual.ensures.value` line 28). Regenerate `usual`/`back` goal terms; re-prove `back-run-returns-in-Ok` and the `usual()` ensures in `back.rt:45-49`.
    - `compiler/cli/rattle/src/proofs.rt`: lines 26, 647-658 (`note_space` new `DEFAULT_MAIN_STACK_BUDGET` comparison and extra format argument). No checked-in proof answer references `proofs::note_space` (grep found only `compiler/cli/rattle/specs/Allows.antt:150` listing the `write` call); regenerate/re-check proof goals for `proofs.rt`.

## 4. Merge recommendation

**Do not merge yet.** The tree in `work-runtime2` is the complete, fresh, LF/no-BOM source
patch with the mechanical arity/field threading done and comment-only stale markers, but no
runtime code/spec/proof has been compiled or proved, and the host cannot run the required
Linux/AnTT build (behavior check exceeds 12 GiB; runtime specs and bootstrap require generated
mounts that need the full build/toolchain).

To become mergeable, the following must all be green on an x86-64 Linux host with Bazel, gcc,
and 16-32 GiB:

1. Generate `build/mounts` (`bootstrap/mounts/generate.sh`), fixing the listing copy for
   `RattleListing.TheConstants` and its `Rattle.runtime.types` import; then rebuild/typecheck all
   33 runtime-patch files plus `Starting.antt`, `compiler/backend/refinement/threads/src/Start.antt`,
   the runtime tests proofs, and `cli/verified/proofs/Lib.antt` (38 files vs `rattle-src`).
2. Add/prove the new `RattleThreads.Start.Prepares` exit-125 case (or generalize `gives_up`) and
   update its consumers.
3. Prove the exit-125 `GivesUp` lemma in `Claiming.antt` (replace `IsOverflow`/`overflows`),
   update `probes`/`accepts` there, the `ChecksRoom` segment lemma in `Start.antt`, and
   `at_overflow`/`tries`/`prepares` in `Prepare.antt`.
4. Regenerate goal terms and re-prove `Answers/Thread.antt` (including new `check_room`),
   `Answers/Root.antt`, `Answers/Root/WithStart.antt`, codegen `Answers/Program.antt`,
   runtime tests `ForTests`/`Invariants` Stacks, `Stubs.antt`, bootstrap `Runtime`/`Link`/`Backed`,
   and `cli/verified` `Lib.antt`/`back.rt`.
5. Re-run the refusal-path integration test (non-zero budget, small `ulimit -s`, assert exit 125
   and `main` not entered/no side effects), decide the 8 MiB default `--main-stack-budget` versus
   the default 8 MiB `RLIMIT_STACK` margin, and update `DETAILS.md`/`runtime-notes.md`.
6. Re-run the full stack library check and the full build/proof suite; do not merge any part of
   `work-runtime`'s old `logic/stack` copy.

## 5. Updated files in `work-runtime2`

All 38 paths listed in the diffstat above were changed/added relative to `rattle-src`.
The 33 runtime-patch files (22 delta + 11 first-round files) are the source patch; the 5
comment-only stale markers are:

- `compiler/backend/refinement/threads/src/Start.antt` (lines 168-171)
- `compiler/backend/runtime/tests/proofs/ForTests/Stacks.antt` (lines 38-41)
- `compiler/backend/runtime/tests/proofs/Invariants/ForTests/Stacks.antt` (lines 10-12)
- `compiler/backend/runtime/theory/lemmas/Starting.antt` (lines 222-225)
- `compiler/cli/verified/proofs/Lib.antt` (lines 14-16)

In addition, comment markers already present from the runtime patch remain in
`compiler/backend/runtime/theory/lemmas/Claiming.antt:169-171`,
`Prepare.antt:218-221,404-406`, `Start.antt:288-290`,
`compiler/backend/runtime/proofs/Answers/Thread.antt:83-86`,
`Root.antt:40-41`, `Root/WithStart.antt:41-44`, and codegen
`proofs/Answers/Program.antt:9-11`.

No files in `D:\rq1-work\rattle-src\rattle`, `D:\rq1-work\runtime-handshake`,
`D:\rq1-work\work-runtime`, or the main repository other than this report were modified.
