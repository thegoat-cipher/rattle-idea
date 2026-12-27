# RQ1 artifact package skeleton — stack-bounded totality (M1 toy state)

Status: **artifact skeleton, not the P3.5 build output; the toy library is reported green
at 1887 declarations / 41 modules (manual AnTT check not run by this verifier); full M1 is
not green.** Stage
`M1-toy-partial-1887` (2026-12-27; 1887 declarations / 41 modules with `L2SimBudget` 2 new
module — `callFitsState_brMirCallsStep`, `runB_step_match` — `Lib.antt` adds `pub mod
L2SimBudget` (40 `pub mod` exports + `Lib` = 41 modules), visibility-only `pub` on
`L2SimBridge.brMirCallsStep`; on top of misc2 `Term` 75 P2 root fuel completing P0–P3
`RootFuel`, `L3Closure` 52 general `l3cMeetsClaim_gen` + projections, `H1Link` 34
`AllowSoundSt_used`; unused imports trimmed at `2f972ab` (890 unused names across 29
`logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, 0 warnings;
canonical wrapper check peak process/job 18431.8 MB at the 18.0 GB cap, zero warnings; no
memory headroom recovered, so the cap-blocked L2Sim call-budget route stays blocked; blocked
routes recorded in `research/l2sim3-2026-12-27.md`; l2sim3 work-tree snapshot 41/1878
reconciled to the merged 41/1887), including the new
`LeafK` (25: closed leaf theorem for arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`
via `theorem1_leaf_K_closed`/`leafCoreK`/`leafWitnessRK`/`theorem1_leaf_K_core` and generic
`leafNoResidualK`, `K_unit`/`K_toy` instances, `TableWitness` `twRun` embedded into the
extended machine via `twRunBE`/`twRunsBE`/`twEndsBE` and arbitrary-`K` table-ending
corollaries `twEndClauses_K`/`tw_table_ends_K`/`tw_table_total_K`/`tw_table_overflow_clause`/
`twRun_keep_K`), `TableWitness` (18: concrete `for_tables` reserve thread, actual
`table_exhausts` `StackStep` `twStep2`, concrete `twRun`/`twRuns`/`twEnds` at `leafProgramT`,
`twEndClause` for any `K`; visibility-only `pub` marks `twStarts`/`twRun`/`twFair`/`twRuns`/
`twEnds`), `ResK` (43; visibility-only `pub` marks `may_end_as_tableK`/`ending_clause_tableK`),
`ResKModel` (14: `K_unit`, `has_res_K_model`, `HasResR_unit_model`,
`leaf_keep_tables_R_model`, `pu_keep_R_model`/`puHasRes_model`, four `modelT` threshold
negatives), `ResKReplay` (5: `Keep_BE_R_old`, `has_res_old_BE_K`, `has_res_K_old_BE`,
`replay_has_res_K_R`, `replay_has_res_fair_K_R`), `ResKLeaf` (1: `lcLeafReplay_unit`),
`L2SimBridge` (5: `FlatCallBudget`/`FlatCallBudgetIndirect`, `brMirCallsStep` now
visibility-only `pub` at `ca72f75`, `flat_run_call_fits`/`flat_run_indirect_call_fits`),
`L2SimBudget` (2, new module at `ca72f75`: `callFitsState_brMirCallsStep` — canonical
scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world)` ×
`NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` — single-step
`RunB` `MatchPossible` → `StepBMatchPossible` at `r.step t`, section args `⦃R⦄ (T)`; general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark open), `L2SimValidR` (1:
`valid_sound_to_no_stack_fault_R`), `L2SimValidRLeaf` (1:
`leaf_valid_sound_to_no_stack_fault_R`), `H1StepMatch` (9: `StepMatchPossible` wrapper plus
`StepBMatchPossible` for actual and stutter), `H1StepSound` (2:
`stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt`), `L2SimHalting` (17), `H1Link` (34; adds
`AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.7–18431.9 MB allocation
failure),
`PortR2`, `LeafClose`, `ResourcesInst` (25), `L3Closure` (52; adds general `MeetsClaim_φ`
constructor `l3cMeetsClaim_gen` + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections)
and `P03Concrete` (83);
remaining H1 gaps are the cell-level `iff`/countermodel, the trusted `Model` API gap and
concrete-state `AllowSound` (specific carrier state `g`) threading). The cert-checker
prototype is at **424/424 tests** (`64e5b2a` on `4b4db4f` on `01c2527` on `2f972ab` on
`a1679d9` on `aa661f6` on `ca72f75`: 2026-12-27 round 6 — sound intra-block constant
propagation, 32 new tests in `tests/test_index_constprop.py`: `certcheck/decode.py` adds
additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure
register `Neutral` forms, non-rsp/rbp dest, 32/64-bit, no extra reads/writes: reg-reg mov
`89`/`8B` w=4/8 (`"mov"`, 64-bit `src_reg` provenance unchanged, 32-bit carries
`const_width=4`), same-reg xor/sub zero idiom `28`/`29`/`30`/`31` mod=3 dest==src (`"zero"`),
add/sub imm `81`/`83` and accumulator `05`/`2D` (`"add"`/`"sub"` with signed imm8/imm32;
64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only), `FF /0 /1` inc/dec reg,
`C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/by-CL/sal/sar/rotate kill
only); `certcheck/checker.py` adds the single shared helper `_const_result(ins, consts)`
computing the exact unsigned 64-bit result (mov copy mask; zero 0; add/sub/inc/dec accepted
only if 0 <= result <= mask; shl only if count < 8*width and no shifted-out bits; shr exact;
counts >= width unknown; overflow/underflow/wrap drop to unknown), computed before the
`_written_gprs(ins)` kill loop in `_resolve_lea_accesses`, then `const_imm` or `new_const` sets
the dest; branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged;
`certcheck/analyzer.py` docstring-only; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (`4883e201` and rdx,1 /
`48f7da` neg rdx / `4883ca01` or rdx,1; 43 cases unchanged); no ELF fixture changes (12
certified functions mir 0..11 + probes mir 12..18, TEXT_SPAN 0x800, elf sha256
`48819adf...`, plan `bc978e60...`); `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; limits: straight-line
only, no memory/lea/multi-register (except same-reg zero idiom) propagation, wrap-exact
add/sub and hardware shift-count masking conservatively unknown, no-base SIB never folded
stack-relative, folded spilled-slot restores still `unsupported_dynamic`; earlier `4b4db4f`:
2026-12-27 round 5 — 8 new tests (7 in
`tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in
`tests/test_tooling.py` `test_fixture_const_index_fold_function`): 32-bit `B8+rd` / `C7 /0`
zero-extended and REX.W `C7 /0` sign-extended `Instr.const_imm` were already tracked in
`certcheck/decode.py`, new tests pin 32-bit `mov edx,2` folds, high-bit zero-extension store
rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64 (`frame_bound` 63
rejects), partial-width/copy writes still killing and rejecting `indexed_stack_access`;
no-base SIB `[index*scale+disp]` constant/no-provenance index stays ordinary non-stack with
escape-store/read tracking preserved (provenance index still rejects `indexed_stack_access`;
storing a stack pointer through a constant-index no-base SIB still arms `stack_ptr_escape`),
`certcheck/checker.py` docstring-only; deterministic ELF fixture expanded to 12 certified
functions mir 0..11 (new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18
`killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750), TEXT_SPAN
stays 0x800; earlier `01c2527` on `2f972ab`: 2026-12-27 round 4 constant-index folding — 36 new tests in
`tests/test_index_constfold.py`: `certcheck/decode.py` adds `Instr.const_imm` for full-width
`B8`/`C7` reg-immediate moves; `certcheck/checker.py` adds `_s64` and intra-block `consts`
state in `_resolve_lea_accesses` (kill on any write to the GPR/partial write, clear at
branch targets/calls/jumps/rets/leave) folding constant `c*scale` into exact stack
displacement via `_check_access(depth_shift=...)` and folded Push/Pop bounds (pop post-pop
rsp); `certcheck/analyzer.py` adds folded Push/Pop phase-3 validation with pop post-pop rsp
semantics; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay
green; `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; limits: only full-width
immediate movs tracked per straight-line segment (no copy/arith/xor-zero propagation), no-base
SIB `[index*scale+disp]` not folded, folded spilled-slot restores not recognized
(`unsupported_dynamic`), far offsets >= 2^63 behave like directly encoded far offsets;
earlier `aa661f6` on `ca72f75`: 2026-12-27 round 3 hardening — 13
new tests in `tests/test_hardening_round3.py`: fixed-seed deterministic differential on 160
structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism,
claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative
frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random
large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52
frozen codes with literal raise sites, 0 dead/reserved (`decode`/`unsupported_operand`
DecodeError-only, runtime-asserted; analyzer-only classes `elf`/`interval`/`probe`/`root`/
`unsupported_dynamic`/`unsupported_indirect` pinned); CLI/manifest byte determinism across two
emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/`
untouched, no bugs found; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; earlier `7dedf3f` on
`522bc86` on `6bd11dd`: 2026-12-27 round 2 —
P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked
against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with
call accept, straight-line consecutive calls no longer accumulate, growing loops still reject),
decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no
prefixes/REX) and `0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata
`Neutral`; provenance/indexed/red-zone/rbp rules apply; other `0F AE` forms reject), ELF
fixture expanded to 12 certified functions mir 0..11 (8 `shld_shrd_forms` phi 40, 9
`movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi
32, 11 `const_index_fold` phi 80) + probes mir 12..18 (15 `indexed_stack_access_probe`, 16
`stack_ptr_escape_probe`, 18 `killed_const_index_probe`, text span 0x800), elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` (16384 B), plan
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`; 22 new
tests in `tests/test_forms_round2.py`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; the 2026-12-27
widening/forms round at `6bd11dd` — bounded threshold widening in the analyzer (`WIDEN_AFTER = 64`, ladder
`(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component snapping,
phase-2 post-fixpoint still sound; stable-depth loops accepted, growing loops rejected),
decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32`
(`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata
(`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved), shared-resolver
conservative rejections `indexed_stack_access` and `stack_ptr_escape` (new reject codes in
`errors.py`), `enter`/`ret imm16` still `unsupported_instr` with exact reasons, Rattle
end-to-end fixtures (leave prologue/lea, spilled restore + push/pop r/m, jump table + leave,
matched mov rsp,reg restore), 45 new tests in `tests/test_widen_and_forms.py`;
the earlier 2026-12-27
tooling round — `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3
policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
`rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`;
`certcheck/emit_cli.py` (`python -m certcheck.emit_cli emit|verify|verify-manifest`); 20 new
tests in `tests/test_tooling.py`; deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/rattle_shapes_pie.elf`, sha256 `48819adf...` (plan `bc978e60...`), 16384 B,
12 certified functions mir 0..11 + probes mir 12..18, text span 0x800, with builder
`rattle_pie.py`/`build_fixtures.py`/`rattle_shapes_pie.plan.json`/`README.md` — and the
2026-12-26 hardening rules — explicit `Leave` C9, RIP-relative/absolute non-branch memory
metadata, push/pop r/m64 memory forms — remain; `enter` (`C8`) and `ret imm16` plus
privileged/runtime forms still rejected; 12 remaining real-Rattle-ELF rejection points
documented in `tests/fixtures_elf/README.md`; eval `E7-SUITE` expects `Ran 424 tests, OK
(exit 0)`, `n == 424`; `E7-SUITE` inputs hash
`tests_sha256=1ea045d8b83c`; results sha256
`50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256
`8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`; eval manifest.yaml
sha256 `6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`;
`research/leafk-2026-12-27.md`, `research/checker-widen-forms-2026-12-27.md`,
`research/checker-forms-round2-2026-12-27.md`, `research/misc2-2026-12-27.md`,
`research/l2sim3-2026-12-27.md`, `research/checker-hardening-round3-2026-12-27.md`,
`research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
`research/docs-1887-2026-12-27.md`, `research/docs-384-2026-12-27.md`,
`research/checker-const-index-2026-12-27.md`, `research/docs-392-2026-12-27.md`,
`research/checker-const-prop-2026-12-27.md`, `research/docs-424-2026-12-27.md`,
`research/docs-1885-2026-12-27.md`, `research/checker-tooling-elf-2026-12-27.md`).
The E11' tabletop statement map is documentary-only (`research/e11-tabletop-2026-12-26.md`):
not execution evidence, not a pass row, and `E11-TABLETOP` stays blocked. This
directory verifies the non-AnTT parts of the RQ1 working set and packages a design-stage
`STACK-BOUNDED` manifest skeleton. It never invokes `antt`; the toy-library check is printed
for manual execution.

## What this artifact contains

| File | Role |
|---|---|
| `README.md` | This file: contents, reproduction commands, expected counts, environment, non-claims |
| `verify.py` | Python 3 stdlib verifier: static toy-library scan, prototype tests, dry-run eval harness, manifest generator, file hashes; writes `manifest.json`, `checksums.sha256`, `verify-output.txt`. **Does not run `antt`.** |
| `reproduce.ps1` | Runs `verify.py` (non-AnTT) and prints the exact manual `antt` command and memory-cap reminder; does not invoke `antt` |
| `manifest.json` | Generated by `verify.py`: tool versions, file hashes, all 125 eval row verdicts, and §11-shaped fields (`checked`, `assumed`, `residual_channels`, `open_obligations`, `section11`) |
| `checksums.sha256` | Generated SHA-256 list (repo-relative paths, `sha256sum -c` format) for the toy library, prototypes, eval harness, and key reports |
| `verify-output.txt` | Exact stdout from the recorded `verify.py` run |

The files it hashes and tests live in the working repository, not copied here:

- `m1/rattle/logic/stack/src/*.antt` — 41 modules, **1887 declarations** (byte-identical to
  `D:\rq1-work\rattle-src\rattle\logic\stack\src`; `Lib.antt` re-exports 40 modules and is
  itself module 41; `LeafK.antt` 25, `TableWitness.antt` 18, `ResK.antt` 43, `ResKModel.antt` 14,
  `ResKReplay.antt` 5, `ResKLeaf.antt` 1, `H1StepMatch.antt` 9, `H1StepSound.antt` 2,
  `L2SimBudget.antt` 2, `L2SimBridge.antt` 5, `L2SimValidR.antt` 1, `L2SimValidRLeaf.antt` 1, `L2SimHalting.antt` 17,
  `Term.antt` 75, `L3Closure.antt` 52, `H1Link.antt` 34;
  visibility-only `pub` marks in `ResK` (2), `TableWitness` (5) and `L2SimBridge` (`brMirCallsStep`);
  unused-import trim `2f972ab` (890 names across 29 files, `use` lines only, 0 declaration
  changes, 0 warnings); peak process/job
  18431.8 MB at the 18.0 GB cap manual wrapper check (zero warnings; no headroom recovered);
- `prototype/budget/` — P0 canonical budget prototype (27 tests);
- `prototype/cert-checker/` — `rq1-stack-cert/1` Python reference checker (424 tests; includes the 2026-12-27 tooling layer `certcheck/tooling.py`/`certcheck/emit_cli.py`, deterministic ELF fixture `tests/fixtures_elf/` (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`, TEXT_SPAN 0x800), the bounded-widening/decoder-forms round `tests/test_widen_and_forms.py`, the round-2 `tests/test_forms_round2.py`, the round-3 `tests/test_hardening_round3.py`, the round-4 `tests/test_index_constfold.py` (36 cases), the round-5 additions in `tests/test_index_constfold.py` (7 cases, 43 total) and `tests/test_tooling.py` (1 case), and the round-6 `tests/test_index_constprop.py` (32 cases: decode const_op metadata, copy chains, zero idiom, arithmetic propagation, shifts, kills/partial writes, loops/control flow, Rattle-framed end-to-end; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers));
- `prototype/eval/` — dry-run E1'–E12' harness (125 rows: 69 pass, 0 fail, 56 blocked);
- `prototype/manifest/gen_manifest.py` — toy manifest generator prototype;
- key root/report docs (`README.md`, `STACK-BOUNDED.md`, `evaluation-plan.md`, `m1-status.md`,
  `research/*.md`).

## Exact reproduction commands

Default paths: repository `C:\Users\Avi\Documents\Default Project`; Rattle tree
`D:\rq1-work\rattle-src\rattle`; AnTT binary `D:\rq1-work\target\debug\antt.exe`.

### 1. All non-AnTT checks (recorded run)

```powershell
python D:\rq1-work\work-artifact\artifact\verify.py `
  --repo "C:\Users\Avi\Documents\Default Project" `
  --tree D:\rq1-work\rattle-src\rattle
# or:
powershell -NoProfile -File D:\rq1-work\work-artifact\artifact\reproduce.ps1
```

Expected: exit 0, `RESULT: PASS`, and `manifest.json` / `checksums.sha256` regenerated. The
recorded output is in `verify-output.txt`. It runs, in order:

- static scan: 41 modules, 1887 declarations, `Lib.antt` exports 40 modules, per-module counts
  match the reported AnTT counts, LF-only/no BOM/no CR, zero
  `axiom|postulate|opaque|sorry|admit`, `m1` tree byte-identical to `rattle-src`;
- `python -m unittest discover -s tests` in `prototype\budget` → `Ran 27 tests ... OK`;
- `python -m unittest discover -s tests` in `prototype\cert-checker` → `Ran 424 tests ... OK`;
- `gen_manifest.py --tree m1\rattle --log <nonexistent> --out <tmp>` → exit 0,
  `modules_declared: 40`, `log_used: False`, `residual_channels` present;
- eval harness in a temporary staging tree (`eval/` copied from `prototype/eval/eval/`,
  `prototype/budget/` and `prototype/cert-checker/` copied beside it):
  `python eval/run_eval.py --root .` then
  `python eval/make_manifest.py --verify out/manifest.json`
  → 125 rows (69 pass, 0 fail, 56 blocked) and
  `manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES`.

### 2. Toy library AnTT check — MANUAL, not run by `verify.py`

Expected for the current live tree: **`RattleStack`: 41 modules, 1887 declarations admitted,
0 rejected, 0 holes, 0 warnings** (exit 0, peak process/job 18431.8 MB at the 18.0 GB cap). This count is the
sum of the reported per-module checks merged into `m1/rattle/logic/stack/src` (including
`LeafK` at 25, `TableWitness` at 18, `ResK` at 43, `ResKModel` at 14, `ResKReplay` at 5, `ResKLeaf` at 1, `H1StepMatch` at 9,
`H1StepSound` at 2, `L2SimBudget` at 2, `L2SimBridge` at 5, `L2SimValidR` at 1, `L2SimValidRLeaf` at 1,
`L2SimHalting` at 17, `Term` at 75, `L3Closure` at 52, `H1Link` at 34, `PortR2` at 124, `LeafClose` at 80, `ResourcesInst` at 25
and `P03Concrete` at 83);
`verify.py` only checks the static declaration scan, not AnTT admission.

```powershell
# Safe wrapper: global mutex + 18 GiB Job Object cap (default -CapGb 18) + antt 8GiB limit
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle
```

Underlying command (same flags, **never** the old larger memory-limit value):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

### 3. Individual prototype commands

```powershell
# Budget prototype: 27/27
Set-Location "C:\Users\Avi\Documents\Default Project\prototype\budget"
python -m unittest discover -s tests

# Certificate-checker prototype: 424/424 (synthesized + deterministic byte-built ELF fixtures; reference model)
Set-Location "C:\Users\Avi\Documents\Default Project\prototype\cert-checker"
python -m unittest discover -s tests

# Manifest generator prototype (exit 0; writes YAML; use --out because stdout cp1252 can fail on phi)
Set-Location "C:\Users\Avi\Documents\Default Project"
python prototype\manifest\gen_manifest.py `
  --tree "C:\Users\Avi\Documents\Default Project\m1\rattle" `
  --log D:\rq1-work\work-artifact\nonexistent.log `
  --out D:\rq1-work\work-artifact\sample-generated-manifest.yaml

# Eval harness (stage eval/ + prototype copies into one root first; verify.py does this automatically)
#   <stage>\eval\... , <stage>\prototype\budget\... , <stage>\prototype\cert-checker\...
Set-Location <stage>
python eval\run_eval.py --root .
python eval\make_manifest.py --verify out\manifest.json
```

The generator's `--log` default is `prototype/manifest/sample-check.log`, which is a historical
**507-declaration / 10-module** capture (a `work-l3` log; its last line says
`10 module(s), 507 declaration(s)` and `sample-manifest.yaml` records `admitted_total: 507`);
using it prints `admitted_total: 507` from that log, not from the current tree. Pass a
nonexistent log path (as above) for static source counts, or pass a fresh captured
1887/41 log once the manual AnTT check has been run. (The 753-declaration / 15-module capture
is the separate `prototype/eval/eval/artifacts/toy_check_753.txt` used by the dry-run eval
harness.) The generator's regex undercounts `Allow`/`Check`/`StackMachine`/`ResourcesInst`/`H1Link`/`ResK`/`H1StepMatch`/`H1StepSound`/`L2SimHalting`/`ResKModel`/`ResKReplay`/`ResKLeaf`/`L2SimBridge`/`L2SimValidR`/`L2SimValidRLeaf`/`TableWitness`/`LeafK`
(source scan sum 1844 vs 1887, heuristic; `P03Concrete` is counted exactly); the `verify.py` static
scanner is calibrated to the reported per-module counts.

### 4. Verify checksums

```powershell
Set-Location "C:\Users\Avi\Documents\Default Project"
sha256sum -c D:\rq1-work\work-artifact\artifact\checksums.sha256
```

## Expected outputs / counts

| Check | Expected | Recorded |
|---|---|---|
| Toy library modules | 41 (`Lib.antt` + 40 exports) | PASS |
| Toy library declarations (static scan) | 1887 | PASS |
| Toy AnTT check (manual) | 41 modules, 1887 admitted, 0 rejected, 0 holes | not run by verifier (wrapper check recorded in `m1-status.md`) |
| Budget prototype | 27/27 tests OK | PASS |
| Cert-checker prototype | 424/424 tests OK | PASS |
| Manifest generator | exit 0; `modules_declared: 40` (+ Lib = 41); `log_used: False` | PASS |
| Eval harness | 125 rows: 69 pass, 0 fail, 56 blocked | PASS |
| Eval manifest `--verify` | `manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES` | PASS |
| Eval determinism | staged `results.json` sha256 `50f1b276…`, `manifest.json` sha256 `8e819e1d…` and `manifest.yaml` sha256 `6e66b924…` match repo samples | PASS |
| Checksum entries | 227 files in `checksums.sha256` | PASS |

Per-module expected declarations (all 41 modules):
`Allow 6, Check 111, ConcreteT1 87, H1Link 34, H1StepMatch 9, H1StepSound 2, HasRes 90, InToyFix 62, KeepBE 89,
L2Sim 54, L2SimBridge 5, L2SimBudget 2, L2SimHalting 17, L2SimInhabit 47, L2SimValidR 1, L2SimValidRLeaf 1,
L3 50, L3Closure 52, LeafClose 80, LeafK 25, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85,
ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14, ResKReplay 5, ResourcesInst 25, StackMachine 72,
TableWitness 18, Term 75, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92,
Witness 57` (sum 1887).

## Environment notes

- Windows 11; Python 3.13.14 (CPython), **Python 3 standard library only** — no pip packages.
- `verify.py` never invokes `antt`/`antt.exe`. It hashes `D:\rq1-work\target\debug\antt.exe`
  if present (123,121,078 bytes at the recorded run) and records its SHA-256.
- Manual AnTT check must go through `D:\rq1-work\check-stack.ps1`: global mutex
  `antt-check-rq1`, **18 GiB Job Object memory cap** (`-CapGb 18` default), and antt flags
  `--arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1`.
- **Never use the old larger `--memory-limit` value**: it caused host commit spikes
  and is stale. `check-stack.ps1` sets `ANTT_CAP_STATS=1`.
- The eval staging run copies `prototype/eval/eval` (excluding `out/`) plus the two prototypes
  into a temp dir, runs, and removes it. No files in the main repo or `rattle-src` are modified.
- `rattle-src/rattle` is not a git checkout; `rattle_commit: 3237c14` refers to the upstream
  Rattle baseline noted in the docs, not a commit of the merged live library.
- `gen_manifest.py` writes `φ`; on Windows PowerShell stdout is cp1252, so use `--out` or set
  `PYTHONIOENCODING=utf-8`.

## What is not claimed

- **No AnTT run by this verifier.** 1887 declarations / 41 modules is a static count matching
  the reported per-module AnTT counts. Actual AnTT admission of the merged live tree must be
  confirmed manually; `verify.py` cannot and does not vouch for it.
- **Legacy `InToy` is vacuous.** `ToyProgram.intoy_uninhabited : (p) (code) → InToy p code → ⊥`;
  legacy-`InToy` theorems (`has_res` in `HasRes.antt`, `step_match`/`run_match`, `Witness`,
  `Theorem1.T1Hyp.in_toy`) have no inhabitant. `Vacuity.antt` proves `T1Hyp`/`T1Hyp_toy` (and
  therefore `HypL3`/`HypToyL3`) empty; `theorem1_restricted_closed`, `theorem1_l3`,
  `theorem1_l3_toy` are conditional on these empty records. `HasRes`/`HasResNoFaults` are
  inhabited only vacuously.
- **`InToyR` port is split between `PortR` and `PortR2`.** `PortR.antt` proves the match layer,
  `HasRes` for `K_toy`, and `Keep_BR` over `InToyR` (including concrete leaf
  `leaf_keep_R`/`leaf_keep_tables_R`). `PortR2.antt` (124 declarations) ports the old-only
  replay/`Keep_BR`/fairness/Theorem 1 wiring to `InToyR`: `ToyStateInvR`/`ToyOldStep`,
  `replay_step_R`, `replay_run_res_R`, `replay_has_res_R`, `replay_has_res_fair_R`,
  `Keep_BE_R`/`keep_BE_R_false`, `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`,
  `theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_with_mir_keep_R`,
  `theorem1_l3_R`/`theorem1_l3_toy_R`, and the concrete leaf `leaf_keep_toyw_R` (`64 ≤ B`),
  `leafWitnessR`, `theorem1_leaf_toy_R_core`, `theorem1_leaf_toy_R`, plus
  `witness_fails_keep_BR`/`witness_fails_keep_BR_leaf` (`B < 64`). Table-exhaust steps are
  replayed as the old decorated `table_exhausts`; literal `OldMIRStep` needs
  `¬ TableExhaustStep`. `LeafClose.antt` (80 declarations) closes the concrete leaf:
  `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via the finite reachability
  invariant `LcReach`/`lcStepReach`/`lcStepsReach`/`lcStartEq`; concrete leaf
  `lcMirRun : MIRRun`, `lcFairMIR : FairMIR`, `lcFairRun : IsFair`, `lcStartsB : Starts_B`,
  `lcMirNoStackExhaust`, and `lcLeafReplay` (instantiating `replay_has_res_fair_R`);
  `theorem1_leaf_toy_R_closed` and `theorem1_leaf_toy_R_closed_keep` are fully closed
  (no remaining hypotheses beyond section `R`, `T` and chosen `it`). It also refutes the
  universal fields: `lcNotUniversalBuilt`, `lcNotUniversalHandshake`,
  `lcEmptyPreambleNoHandshake`, and proves `lcIsBuiltToHandshake`
  (`IsBuiltFrom_φ → Handshake_code`). Legacy `Replay.antt`, `KeepBE.antt`, `Theorem1.antt`,
  `Theorem1Closed.antt` and `Theorem1L3.antt` remain intact and still take legacy `InToy`.
  Concrete `InToyR` inhabitants are `leafProgram` (NilArgs) and `puProgram` (OneU8, from
  `P03Concrete`); old `codeP0`–`codeP3` have no `InToyR` inhabitants (`P03Concrete` proves
  `p0_not_intoy_nil` and the handled-call blocker); no concrete `Runs_B`/`FairB` is
  constructed outside the leaf replay package.
- **Concrete `Resources` / `Table ℕ` instance (`ResourcesInst.antt`, 25 declarations).**
  Constructs `modelR : Resources` and `modelT : Table ℕ` as closed terms from the trusted
  `RattleSep.Proofs.Model.build_model` (`modelW = a_table ℕ zero`), an instance
  `modelResources = modelR`, `allowModel`/`allowModel_zero`, the allowance moves
  `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 instances,
  `res_ret_model`, `P0_model : ResProof ⦃R = modelR⦄ modelT toy_w codeP0 K_toy ToyArgs 96`,
  ground `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64`, and
  `has_res_model` (HasRes at `modelT` for every program/weight/code/budget). This closes the
  H1 audit residual "no semantic `Resources`/`Table` model instance is constructed". The
  `modelp` pass (commit `1270a29`; `research/modelp-2026-12-25.md`) adds the P-code model
  instantiations over `modelR`/`modelT`: `P1_model : (B : ℕ) → 112 ≤ B → ResProof ⦃R = modelR⦄
  modelT toy_w codeP1 K_toy ToyArgs B`, `P2_model` (per-`x`: `x < 256 → 64 + (x + 1) * 32 ≤ B →
  ResProof … codeP2 K_toy (P2Args ⦃R = modelR⦄ modelT x) B`), `P3_model : (B : ℕ) → 104 ≤ B →
  ResProof … codeP3 K_toy ToyArgs B`, and the root rows `rowP0_model`–`rowP3_model : (args) →
  ResRow ⦃R = modelR⦄ modelT toy_w codeP0..codeP3 0 args` (rowP2 at `[ Value.int u8 (pos x) ]`).
  All four P-code tables now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`.
  `P2_model` is the per-`x` form; the 1735 batch adds `P2_universal_model` (universal
  `B ≥ 8256`) with `Toy.P2_universal` made `pub`; the earlier 16 GiB OOM was not reproduced at
  the 18 GiB cap (peak 18430.8 MB). See the next bullet for the `H1Link` semantic link and
  its remaining gaps.
- **Arbitrary-K `HasRes` (`ResK.antt`, 43 declarations; commits `90bc832`).** `ResProof` is
  K-agnostic (`resproof_ignore_K`); `KZeroOK K := (trace : List Event) → K.ensures zero
  (calls_in trace)`; `k_toy_KZeroOK : KZeroOK K_toy`; `has_res_K : InToyR p code Admitted → (K)
  → KZeroOK K → ResProof T w code K Admitted B → Keep_BR Admitted p w K B`;
  `HasResR_K`; `has_res_HasRes_K`; concrete zero-weight leaf run `zRun`/`zRuns`/`zEnds` at
  `B = 64`; `hasresR_leaf_K_bad_false : HasResR T PortNilArgs leafProgram port_zero_w
  port_leafBody K_bad 64 → ⊥` refutes unrestricted arbitrary-K `HasResR` at the leaf.
  `KZeroOK` is sufficient, not claimed necessary. `ResKModel.antt` (14) adds `K_unit`
  (`ensures = λ _ _. Unit {0}`), `k_unit_KZeroOK`, `has_res_K_model`,
  `HasResR_unit_model`, `leaf_keep_unit_model`, `leaf_keep_tables_unit_model`,
  `has_resR_toy_model`, `leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`
  and the four `modelT` threshold negatives `no_P0_at_64_model`/`no_P1_at_111_model`/
  `no_P2_at_96_model`/`no_P3_at_103_model`. `ResKReplay.antt` (5) adds the old-step
  arbitrary-K guarantee `Keep_BE_R_old`, `has_res_old_BE_K`, `has_res_K_old_BE`,
  `replay_has_res_K_R` and `replay_has_res_fair_K_R` (old-step `RunBE` only; `Keep_BE_R`
  over arbitrary `RunBE` remains false as in `PortR2`). `ResKLeaf.antt` (1) adds
  `lcLeafReplay_unit`, the concrete leaf replay for `K_unit` via
  `replay_has_res_fair_K_R`. Visibility-only `pub` marks in `ResK`, `P03Concrete`, `Toy`,
  `PortR2` and `LeafClose` (and in the LeafK batch `may_end_as_tableK`/`ending_clause_tableK`
  in `ResK`, `twStarts`/`twRun`/`twFair`/`twRuns`/`twEnds` in `TableWitness`). Reports
  `research/arbk-2026-12-26.md`, `research/reskmodel-2026-12-26.md`,
  `research/reskreplay-2026-12-26.md`, `research/reskleaf-2026-12-26.md`.
- **`LeafK.antt` (25 declarations, new module; commit `07276ef`).** `leafCoreK` builds
  `T1CoreR` for arbitrary `K` from `KZeroOK K`, `K.total ≡ some A`, and
  `NoResidualAbort K leafProgram`; `leafWitnessRK` builds `L3WitnessR ... leafErun` for
  arbitrary `K`, `A`; `theorem1_leaf_K_core` composes both with `theorem1_at_witness_core_R`;
  `leafNoResidualK` proves `NoResidualAbort K leafProgram` for every `K`;
  `theorem1_leaf_K_closed` closes the leaf theorem for arbitrary `K` under `KZeroOK K` and
  `K.total ≡ some A`; instances `theorem1_leaf_unit_R_core` (`K_unit`) and
  `theorem1_leaf_toy_K_core` (`K_toy`). `TableWitness.twRun` is embedded into the extended
  decorated machine (`twToStepBE`, `twOldOf`, `twIsMoveBE`, `twFairBE` private; `twRunBE`,
  `twRunsBE`, `twEndsBE` public; `twOldStepBE` private) and `twEndClauses_K` applies
  `ResKReplay.has_res_K_old_BE` to `twRunBE`/`twRunsBE` for arbitrary `K` under `KZeroOK K`,
  yielding `NoStackFaultBE × NoStackAbortBE × EndsAsK_E K × EndsTotalE K`; projections
  `tw_table_ends_K`, `tw_table_total_K`, `tw_ends_table_K`, generic
  `tw_table_overflow_clause` (all `K`, no `KZeroOK`), instances
  `tw_table_overflow_unit`/`tw_table_overflow_toy`, `twRun_keep_K`, and
  `tw_table_total_unit`/`tw_table_total_toy`. Report `research/leafk-2026-12-27.md`.
- **`step_match_enter` and `StepB` wrappers (`H1StepMatch.antt`, 9 declarations; commits `394d91a`/`fa9c8f9`).**
  Per-constructor lemmas `stepMatch_halts`/`table_exhausts`/`chooses`/`reserves`/`calls`/
  `calls_fault`/`returns` plus the all-constructor `StepMatchPossible` dispatcher preserving
  `MatchPossible` under `step_match_enter`; commit `fa9c8f9` adds `StepBMatchPossible`
  (`actual` dispatches to `StepMatchPossible`; `stutter` returns `hp`, via `Toy.stepB_match_enter`),
  closing the stutter case (file 13,376 bytes / 242 lines, was 12,658 / 229). The single-term
  route hit the 18 GiB cap; the split route is green. Remaining: concrete-state `AllowSound`
  threading and cell-level iff/countermodel, which remains blocked on the trusted `Model` API.
- **Model-level credit soundness through steps (`H1StepSound.antt`, 2 declarations; new module, commit `fa9c8f9`).**
  `pub mod H1StepSound` in `Lib.antt` (30 → 31 exports at that batch; now 40 exports / `Lib`
  module 41 in the 1887/41 tree; file 2,582 bytes /
  52 lines). `stepMatch_AllowSoundSt : StackStep p w B (live st world) (live st' world')
  → MatchState ⦃R = modelR⦄ modelT w code B (live st world) → MatchPossible … ms
  → AllowSoundSt B st'` with proof `model_live_sound (step_match_enter ⦃R = modelR⦄ modelT
  henter step ms) (StepMatchPossible ⦃R = modelR⦄ modelT henter step ms hp)`, and
  `stepBMatch_AllowSoundSt : StepB … → … → AllowSoundSt B st'` (actual →
  `stepMatch_AllowSoundSt`; stutter → `model_live_sound ms hp`). Meaning:
  `AllowSoundSt B st = (n : ℕ) × (st.used + n ≡ B) × AllowPossible n` is now threaded through
  every live-to-live `StepMatchPossible`/`StepBMatchPossible` step. Still open: concrete-state
  `AllowSound g B st` (a specific carrier state `g`) is not threaded (needs a relational
  carrier-state invariant / trusted model state API); cell-level iff/countermodel remains
  blocked on `RattleSep.Proofs.Model` (only `build_model` public). Report
  `research/h1-step-sound-2026-12-26.md`.
- **Non-degenerate halting `L2Sim` (`L2SimHalting.antt`, 17 declarations; commit `394d91a`).**
  `simEqR` ties `ConcreteT1.leafRun` and `L2SimInhabit.callRun` at every time (phase-changing);
  `l2simHalting : L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert leafRun callRun` (all
  eight fields), `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits : Valid
  callCode [] flatCert → PhiAgree toy_w flatCert → CallFitsState ... leafRootCallStep ×
  NotStackExhaustStep leafRootCallStep`, and `haltingClosure` (8-tuple). `L2SimBridge.antt`
  (5) adds `FlatCallBudget`/`FlatCallBudgetIndirect`, canonical `brMirCallsStep`, and the
  generic all-step, all-time `flat_run_call_fits`/`flat_run_indirect_call_fits` under the
  explicit flat call-budget guards (conclusion about canonical `brMirCallsStep` with side
  premises `st.used ≡ used` and `callee.id ≡ g`; deriving the guard from a run hit the 18 GiB
  cap and was reverted). `L2SimBridge.brMirCallsStep` is visibility-only `pub` at `ca72f75`.
  `L2SimBudget.antt` (2, new module at `ca72f75`) adds `callFitsState_brMirCallsStep`
  (`{p : Program} {w : FunctionId → ℕ} {B : ℕ} → (st : StackThread) (world : World) (callee :
  Callee) (args : List Value) (result : Concrete) → (next : Caller) (callers : List Caller)
  (awake : is_asleep world zero ≡ false) → st.used + w callee.id ≤ B → CallFitsState w B (live
  st world) (brMirCallsStep p world callee args result next callers awake) × NotStackExhaustStep
  (...)`; proof `(le, tt)`) and `runB_step_match` (inside `mod _ ⦃R : Resources⦄ (T : Table ℕ)
  where`, section args `⦃R⦄ (T)`: single-step `RunB` `MatchPossible T w code B (r.state t) ms →
  MatchPossible T w code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t)
  ms)`). Blocked/reverted at the cap: 15-clause `cdStepLeLive` (`memory allocation of 1408 bytes
  failed`, peak 18432.0 MB), 14-clause `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset
  (`memory allocation of 45056 bytes failed`, 18431.7 MB), `flatCallBudget_callRun` (`memory
  allocation of 22528 bytes failed`, 18431.6 MB), `flatCallBudget_of_succ` with `Check` pub
  marks (`memory allocation of 22528 bytes failed`, 18431.7 MB). `L2SimValidR.antt` (1) proves `valid_sound_to_no_stack_fault_R`
  (B4 ported to `InToyR`/`RequiresToyR` via `PortR.keep_no_faults`); `L2SimValidRLeaf.antt`
  (1) instantiates it at the concrete leaf (`leaf_valid_sound_to_no_stack_fault_R`).
  Remaining: guard derivation, actual-`RunB` step correspondence, all-time `CallFitsRun`,
  replay discharge, compiled flat/tree correspondence (the flat half of `l2simHalting` still
  loops by `jmp`), and legacy `InToy` B4 vacuity. Reports
  `research/proof-closures-2026-12-26.md`, `research/l2sim-generic-2026-12-26.md`.
- **H1 semantic link (`H1Link.antt`, 33 declarations).** One module and one `pub mod H1Link`
  line in `Lib.antt` (commit `76e1a9f`). It defines `AllowHolds n g` (concrete carrier
  satisfaction of `allowModel n` at `no_accesses`), `AllowPossible n` (truncated existence),
  proves `allow_possible : (n : ℕ) → AllowPossible n` and `model_fresh_possible` from the
  trusted `build_model` initial possibility, with carrier-level moves `AllowHolds_drop`,
  `AllowHolds_rejoin`, `AllowHolds_split_upd`, `AllowHolds_spend_upd` and
  `AllowPossible_drop`/`AllowPossible_drop_model`; the credit link `AllowCredit`/`AllowCredit_calls`,
  `AllowSound`/`AllowSound_zero`, the possibility-level stack predicate
  `AllowSoundSt` with `AllowSoundSt_zero`/`AllowSoundSt_calls` (guard `used + w ≤ B`, via
  `AllowPossible_drop_model`), and `model_live_sound` carrying `used + n ≡ B` from `LiveMatch`;
  and the semantic split/rejoin invariant `Saved ctx`/`CtxPossible ctx` with
  `CtxPossible_nil`, `CtxPossible_call`, `CtxPossible_return`, `CtxPossible_allow`,
  `LivePossible`/`LivePossible_sound`, `MatchPossible` and `model_ctx_nil`. The old single-cell
  free restore is not structurally derivable from the `Allow.antt` pile; the rejoin path uses
  a saved `Top` slice. Remaining open: the cell-level `iff`/semantic countermodel (the trusted
  `RattleSep.Proofs.Model` exports only `pub build_model`; carrier `Both`/`Cells`, `Key`,
  `Index`, `holds`, `from_scale`, `table_at` are private, so `H1Link` cannot name a concrete cell
  or construct the minimal failing state — a public cell-level characterization or a public
  non-entailment `¬ (Allow T (m - w) ⊢ upd (Allow T m))` would need a trusted-model edit); the
  `StepBMatchPossible` wrapper and model-level `AllowSoundSt` threading are now proved in
  `H1StepMatch.antt` 9 / `H1StepSound.antt` 2, while concrete-state `AllowSound` (specific
  carrier state `g`) threading remains open. `research/h1-link-2026-12-25.md` captures the work-tree
  check at 1727/28 (older `ResourcesInst` 17); the merged main tree is 1887/41 with
  `LeafK` 25, `TableWitness` 18, `ResourcesInst` 25, `H1Link` 34, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1,
  `H1StepMatch` 9, `H1StepSound` 2, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
  `L2SimHalting` 17.
- **L3 / Theorem 1R closure at the leaf (`L3Closure.antt`, 49 declarations).** Refutes the
  universal hypotheses at the leaf: `l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`
  (`HypToyL3R` empty), `l3cNotHypL3R` (`HypL3R` empty), `l3cNotL3ModelL3R` (`L3ModelL3R`
  empty via the concrete aborting MIR run `l3cErunAbort`), and `l3cNotUniversalSequential`
  (`(p : Program) → SequentialSubset p` empty via `l3cNoMainProgram`). Inhabits the pointed
  variant `LeafHypPointed`/`l3cLeafHypPointed` (all `T1HypR_toy` fields specialized to
  `leafExec`), `T1CoreR` (`l3cLeafCore`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`
  (`l3cMeetsClaim`), and `SequentialSubset leafProgram` (`l3cSequential`). Inhabits
  `L3ModelL3R` **restricted to returned leaf runs** (`l3cModelR_returned`), legacy
  `L3ModelL3` restricted to returned leaf runs (`l3cLegacyModel_returned`), and the concrete
  legacy witness `l3cLeafWitnessLegacy`. `l3cLeafConcl` re-exports
  `theorem1_leaf_toy_R_closed`; `l3cTheorem1_leaf_from_L3m_only` reduces the leaf conclusion
  to `L3m` alone; `l3cLeafFromL3_empty` shows both premises of
  `theorem1_leaf_toy_R_from_L3` are empty at the leaf. Open: unrestricted legacy
  `L3ModelL3` at the leaf (needs `Runs_B`-uninhabited for singleton `ToyArgs`), and
  `L3ModelL3R` for arbitrary programs/runs (only the returned-run restriction is proved).
- **Concrete P0–P3 / new `InToyR` inhabitant (`P03Concrete.antt`, 83 declarations).** Defines
  a concrete P0 MIR `Program` `p0Program` (main calls function 1 then returns 0; other
  functions leaf) with exact denotation `pc_denotation`/`p0_enter_eq`, handled-continuation
  evaluations `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and
  `pc_Cfinal_ret0 : pc_Cfinal ret0v ≡ ret0`, `p0_no_codeP0`, and the obstruction
  `p0_not_intoy_nil : (code) (Admitted) → Admitted [] → InToyR p0Program code Admitted → ⊥`.
  Old `codeP0`–`codeP3` receive **no** concrete `InToyR` inhabitant and no `Keep_BR`
  instantiation: concrete MIR calls use a handled continuation, while `ToyCodeW.tw_call`/
  `ToyCodeA.ta_call` admit only constant continuations; P3 also needs `choose (fin 1)`,
  which the MIR denotation never emits. A new concrete `InToyR` inhabitant with a
  non-empty admitted-argument family is proved: `puInToy : InToyR puProgram puBody OneU8`
  (`OneU8 args = args ≡ (ret0v ∷ [])`), closed root `puInv = call (callee_of zero)
  (ret0v ∷ []) u8c`, `puRequires : RequiresToyR OneU8 puInv`, `puResProof`,
  `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` (via `PortR.has_res`),
  and `puHasRes : (B : ℕ) → HasResR T OneU8 puProgram pu_zero_w puBody K_toy B`. It is not
  a P0 threshold realization; P0–P3 idealised trees remain blocked and threshold results
  for concrete programs are not achieved.
- **Concrete Theorem 1 is leaf-only.** `ConcreteT1.antt` proves legacy `theorem1_leaf_toy`;
  `PortR2.antt` proves `theorem1_leaf_toy_R_core`; `LeafClose.antt` closes its remaining
  hypothesis `NoResidualAbort K_toy leafProgram` and proves the fully closed
  `theorem1_leaf_toy_R_closed` / `theorem1_leaf_toy_R_closed_keep`. The universal-field route
  `theorem1_leaf_toy_R` / `theorem1_with_mir_keep_R` is not closed and cannot be: universal
  `is_built`/`handshake_code` over `Exec` are refuted (`lcNotUniversalBuilt`,
  `lcNotUniversalHandshake`), and the universal `HypToyL3R`/`HypL3R`/`L3ModelL3R` are refuted
  at the leaf by `L3Closure`. The leaf `no_residual` field is proved (`lcLeafNoResidual`);
  `L3ModelL3R` for arbitrary programs/runs and unrestricted legacy `L3ModelL3` remain open.
- **Vacuity findings.** `Keep_BE leafProgram toy_w K B` is false for all `K,B`; `Keep_B
  leafProgram toy_w K 0` is false; `Keep_BR` for the leaf at `B ≥ 64` is proved
  (`leaf_keep_toyw_R`), while legacy `Keep_B` for the leaf at `B ≥ 64` is open (not inhabited).
  These are separate witness/environment obligations and are not closed here.
- **Open proof obligations.** `HasRes`/`Keep_BR` for arbitrary `Claim K` without a K-side
  `ensures` assumption (`ResK` proves it under `KZeroOK K` and refutes the unrestricted form
  at the leaf via `hasresR_leaf_K_bad_false`; `ResKModel`/`ResKReplay`/`ResKLeaf` add model
  instances and old-step replay only — unrestricted arbitrary-`K` `Keep_BE_R` stays false),
  arbitrary-program `L3ModelL3R`, unrestricted
  legacy `L3ModelL3`, `NotStackExhaustStep`,
  executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`) beyond the leaf instance,
  the flat call-budget guard derivation for `L2SimBridge` (`FlatCallBudget`/
  `FlatCallBudgetIndirect` are premises), actual-`RunB` step correspondence and compiled
  flat/tree simulation (`L2SimHalting` proves the non-degenerate halting `l2simHalting`;
  `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance),
  H1 cell-level `iff`/semantic countermodel and trusted `Model` API gap, concrete-state
  `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible`
  in `H1StepMatch` 9 and model-level `AllowSoundSt` in `H1StepSound` 2 are proved; partial credit
  link `AllowHolds`/`AllowPossible`/`AllowSoundSt`/`CtxPossible` is proved in `H1Link`), universal `P2` at `B ≥ 8256` is exported as
  `P2_universal_model` (`Toy.P2_universal` is now `pub`), `table_exhausts` now has a concrete
  witness in `TableWitness` (18: `twStep2` `table_exhausts` step, `twRun`/`twRuns`/`twEnds` at
  `leafProgramT`, `twEndClause` for any `K`) while generic table-overflow obligations remain open,
  `valid_sound` not linked to `Keep_B`, no concrete `Runs_B`/fair run for `puProgram` or
  P0–P3, no P0–P3 threshold realization for concrete programs (only idealised code tables),
  and no concrete `Keep_B`/`Theorem1` witnesses beyond the leaf instance.
- **Runtime is unbuilt.** `main_stack_budget`/`main_runtime_reserve` and the `claim_stack` room
  check exist only as source-level edits in `D:\rq1-work\runtime-handshake`,
  `D:\rq1-work\work-runtime` and fresh `D:\rq1-work\work-runtime2` (full 33-file patch on
  `rattle-src` plus 5 comment-only markers; missing exit-125 `Prepares` case and
  `TheConstants` listing copy recorded; report `research/runtime-integration-2026-12-26.md`);
  not compiled, not re-proved, not merged (**do not merge yet**). `H_FAIL=125` is proposed.
  `L3.antt` defines the handshake arithmetic records and proves small lemmas; `Handshake_code`
  has no inhabitant.
- **No real ELF / Rattle binary / proved checker.** No compiled Rattle binary, no x86-64 ELF,
  no analyzer/verifier CLI pipeline, no codegen configs; `research/real-elf-2026-12-26.md`
  records the failed attempt (no prebuilt artifact; debug `antt.exe` exceeds 12 GiB cap;
  x86-model extracted and mounts ported to Python in `work-elf`; zero blocked eval rows are
  blocked solely on an ELF; P3.5 blocked). `prototype/cert-checker` is a Python reference
  model (424 tests, synthesized fixtures after the 2026-12-26 hardening plus the 2026-12-27
  round 6: 32 new tests in `tests/test_index_constprop.py` — decode `const_op`/`const_src`/
  `const_width`/`const_arg` metadata on pure register Neutral forms in `certcheck/decode.py`,
  `_const_result` single shared helper before the `_written_gprs` kill loop in
  `certcheck/checker.py` `_resolve_lea_accesses` (copy chains, same-reg xor/sub zero idiom,
  add/sub/inc/dec imm, shl/shr imm8/1; overflow/wrap and out-of-width shifts conservatively
  unknown), kills/partial writes, loops/control flow and Rattle-framed end-to-end; 3 stale
  no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated
  killers `4883e201`/`4883ca01`/`48f7da`; `certcheck/analyzer.py` docstring-only; no fixture
  changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`,
  plan `bc978e60...`, TEXT_SPAN 0x800); limits: straight-line only, no memory/lea/multi-
  register (except same-reg zero idiom) propagation, wrap-exact add/sub and hardware
  shift-count masking conservatively unknown, no-base SIB never folded stack-relative, folded
  spilled-slot restores still `unsupported_dynamic`) and round 5: 8 new tests — 7 in
  `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`,
  1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
  const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W
  `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject
  `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
  with escape-store/read tracking preserved while provenance index still rejects
  `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11
  (new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18
  `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750), TEXT_SPAN
  stays 0x800; round-5 limits (since extended by round 6): constants only from full-width
  immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation,
  no-base SIB never folded stack-relative, far offsets >= 2^63 like directly encoded far
  offsets) and round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm`
  for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` (kill on any write/partial write, clear at branch targets/calls/
  jumps/rets/leave), `_s64`-reduced folding of constant `c*scale` into exact stack
  displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer
  phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects
  `indexed_stack_access`, folded spilled-slot restores stay `unsupported_dynamic`; limits:
  only full-width immediate movs per straight-line segment, no copy/arith/xor-zero
  propagation, no no-base SIB folding, far offsets >= 2^63 behave like directly encoded far
  offsets; round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic
  differential on 160 structured + 100 unstructured programs + 20 single-bit mutants,
  analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs
  re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8
  targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and
  red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0
  dead/reserved; CLI/manifest byte determinism across two emits for both policies and
  single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found;
  round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush,
  12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`; the
  2026-12-27 widening/forms round: bounded threshold widening in the analyzer (`WIDEN_AFTER = 64`,
  ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component
  snapping, phase-2 post-fixpoint still sound; stable-depth loops accepted, growing loops
  rejected), decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`),
  `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata
  (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved), shared-resolver
  conservative rejections `indexed_stack_access` and `stack_ptr_escape` (new reject codes),
  `enter`/`ret imm16` still `unsupported_instr` with exact reasons, Rattle end-to-end
  fixtures, 45 new tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py`
  unchanged; the 2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3
  policy wiring, analyzer
  `emit_certificate`/`emit_job` driver, canonical `rq1-stack-cert-manifest/1` sidecar and
  `verify_manifest_bytes`, `python -m certcheck.emit_cli emit|verify|verify-manifest`, and a
  deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`
  (16384 B, sha256 `48819adf...`; 12 certified functions mir 0..11 covering Rattle prologue/lea
  accesses/leave/matched restore/spilled slot/push-pop r/m64/raw+RELA jump tables/P3 probe
  drop/shld-shrd/movbe-crc32-bswap-popcnt-lzcnt-tzcnt-fences-clflush/call loop/const-index
  fold, plus 7 uncertified probe functions mir 12..18 incl. 15 `indexed_stack_access_probe` /
  16 `stack_ptr_escape_probe` / 18 `killed_const_index_probe`; text span 0x800; 12 remaining
  real-Rattle-ELF rejection points in
  `tests/fixtures_elf/README.md`); Rattle frame shape
  with `LeaStackAddr` and non-VEX `movaps`/`movapd`, above-entry callee-saved frame-save rule
  protecting return slot `[0,8)`, matched `mov rsp,reg` restores without `DynEntry`, analyzer
  rbp intervals, analyzer intra-function jump-table CFG edges for resolved `jmp [rip+slot]`
  read-only slots, explicit probe witnesses for matched restores with drops >= 4096, 64-bit
  `mov GPR,rsp` copy origins and stack-load `dest_reg`, spilled stack-pointer restore
  provenance with exact static rsp drift and strict rejects, targeted rbp fallbacks
  (`mov rsp,rbp` from `mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block `lea rbp`/`mov
  rbp,rsp` when rbp Top, checker+analyzer), cross-base spilled restore slots canonicalized
  via the tracked in-block rbp-rsp gap with exact static rsp drift between store and reload,
  and `LeaStackAddr`-derived stack access resolution (`[reg+k]` accesses mapped to stack
  depth with rsp drift tracking; overwrite/branch/call/rbp-write ends provenance; rbp Top
  rejects `fp_unknown` except via the tracked in-block rbp-rsp gap fallback), 64-bit `mov GPR,rbp`
  copy origins, provenance-preserving pointer arithmetic (exact 64-bit add/sub reg,imm incl.
  accumulator 05/2D, lea reg,[reg+k], inc/dec, pure 64-bit mov reg,reg copies) feeding accesses,
  matched restores and spilled-slot origins, rbp-Top gap fallback for rbp-based accesses/
  restores/spilled slots with P2 window delta `-(gap + disp)` (unmatched rbp Top still
  `fp_unknown`), decoder neutral integer codegen forms (xchg accumulator 90–97, cbw/cwde/
  cdqe, cwd/cdq/cqo, lahf, wait, endbr64, multi-byte nop), explicit
  `Leave` for C9 (transfer `rsp := rbp; pop rbp`, depth `rbp_depth - 8`, rbp Top, saved-rbp
  read bound `rbp_hi + 8`, rbp-Top gap fallback, non-singleton interval bounds, P2 window drop
  accounting, P3 explicit probe requirement/synthesis via `_leave_drop_amount`),
  RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`,
  Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64
  memory / pop r/m64 register-memory forms with stack bounds, red-zone, `fp_unknown` gap
  fallback and spilled-restore matcher abort on memory pop) with known gaps (`enter` (C8) and
  `ret imm16` rejected, privileged/runtime forms rejected, non-constant indexed stack-derived
  accesses rejected `indexed_stack_access` (constant-index folding for full-width immediate
  movs in round 4) and post-escape non-stack reads rejected
  `stack_ptr_escape` (segment-scoped), non-indexed `push qword [reg]` through provenance
  still Neutral, non-exact/unknown pointer arithmetic, drift through unknown writes,
  indexed jump tables outside the subset, no proved x86 checker), not the
  proved executable checker. No external baseline (aiT/StackAnalyzer, QCC,
  `cargo-call-stack`, `-fstack-usage`) was run.
- **Evaluation rows are dry-run only.** 125 rows (69 pass, 0 fail, 56 blocked) are harness
  shape checks, not paper results. The harness parses the captured **753-declaration / 15-module**
  log `prototype/eval/eval/artifacts/toy_check_753.txt`, not the current 1887/41 tree. Blocked rows cover E1', E2', E3', E5', E7' real ELF, E8',
  E9', E10', E11' H-1..H-10 and E12' full replication. `prototype/manifest` output is a sample
  only (`manifest_version: 0`), not P3.5.
- **Documentation notes.** Status docs (`README.md`, `STACK-BOUNDED.md`, `evaluation-plan.md`,
  `m1-status.md`, `m1/README.md`, `paper-outline.md`, `research/README.md`) are reconciled to
  the 1887 declarations / 41 modules state (zero warnings, peak 18431.8 MB) and cert-checker
  424 in the 2026-12-27 sixteenth pass (`research/docs-424-2026-12-27.md`,
  `research/checker-const-prop-2026-12-27.md`, `research/docs-392-2026-12-27.md`,
  `research/checker-const-index-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
  `research/trim-imports-2026-12-27.md`; earlier passes `research/docs-384-2026-12-27.md`,
  `research/docs-1887-2026-12-27.md`, `research/docs-1885-2026-12-27.md`, `research/docs-1876-2026-12-27.md`,
  `research/docs-268-2026-12-27.md`,
  `research/docs-248-2026-12-26.md`,
  `research/docs-218-2026-12-26.md`,
  `research/docs-195-2026-12-26.md`,
  `research/docs-1851-2026-12-26.md`,
  `research/docs-145-2026-12-26.md`,
  `research/docs-1833-2026-12-26.md`, `research/docs-1806-2026-12-26.md` and
  `research/docs-1803-2026-12-26.md`).
  `table-witness-2026-12-26.md`, `checker-crossbase-lea-2026-12-26.md`,
  `checker-rbpfallback-ops-2026-12-26.md`, `docs-218-2026-12-26.md`,
  `checker-leave-ripmem-2026-12-26.md`, `docs-248-2026-12-26.md`,
  `checker-tooling-elf-2026-12-27.md`, `docs-268-2026-12-27.md`,
  `leafk-2026-12-27.md`, `checker-widen-forms-2026-12-27.md`, `docs-1876-2026-12-27.md`,
  `checker-forms-round2-2026-12-27.md`, `misc2-2026-12-27.md`, `docs-1885-2026-12-27.md`,
  `l2sim3-2026-12-27.md`, `checker-hardening-round3-2026-12-27.md`, `docs-1887-2026-12-27.md`,
  `trim-imports-2026-12-27.md`, `checker-index-constfold-2026-12-27.md`,
  `docs-384-2026-12-27.md`, `checker-const-index-2026-12-27.md`, `docs-392-2026-12-27.md`,
  `checker-const-prop-2026-12-27.md`, `docs-424-2026-12-27.md`,
  `checker-pointerarith-2026-12-26.md`, `e11-tabletop-2026-12-26.md`,
  `checker-restoreprov-2026-12-26.md`, `reskmodel-2026-12-26.md`,
  `reskreplay-2026-12-26.md`, `reskleaf-2026-12-26.md`,
  `l2sim-generic-2026-12-26.md`, `checker-rattleframe-2026-12-26.md`,
  `checker-analyzer-2026-12-26.md`, `h1-step-sound-2026-12-26.md`,
  `checker-hardening-2026-12-26.md`, `arbk-2026-12-26.md`,
  `runtime-integration-2026-12-26.md`, `real-elf-2026-12-26.md`,
  `proof-closures-2026-12-26.md` and the earlier
  `resources-instance-2026-12-25.md`, `l3model-2026-12-25.md`, `p03-intoyr-2026-12-25.md`,
  `modelp-2026-12-25.md`, `h1-link-2026-12-25.md` record the current results. `gen_manifest.py`
  still emits the stale stage label `M1-toy-L3`; its source declaration regex undercounts
  `Allow`/`Check`/`StackMachine`/`ResourcesInst`/`H1Link`/`ResK`/`H1StepMatch`/`H1StepSound`/`L2SimHalting`/`ResKModel`/`ResKReplay`/`ResKLeaf`/`L2SimBridge`/`L2SimValidR`/`L2SimValidRLeaf`/`TableWitness`/`LeafK`
  (heuristic sum 1844 vs 1887; `P03Concrete` is counted exactly). `STACK-BOUNDED.md` keeps
  `stack_overflow: OPEN_PENDING_HAS_RES`.
