# report-checker11 — 2026-12-27

Subagent work-checker11: targets **B3 (certificate/manifest/CLI)** and **B4 (E7 real-ELF prep)**.
Private copy: `D:\rq1-work\work-checker11\prototype\cert-checker`. No commits, no pushes.
Existing files untouched (zero edits to `certcheck/` analyzer/decoder/checker, `tests/test_certcheck.py`, README, `__init__.py`, `__main__.py`).

## Verification

- Final command: `cd D:\rq1-work\work-checker11\prototype\cert-checker; python -m unittest discover -s tests`
- Exit code 0.
- Exact final output tail:

```
----------------------------------------------------------------------
Ran 268 tests in 3.250s

OK
```

- Count: **248 existing + 20 new = 268 tests, OK**.
- `tests/test_certcheck.py` sha256 unchanged: `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
- Private copy has no `.git` metadata; filesystem timestamps confirm only new files were written.

## Files new / changed (exact paths)

All files are NEW; no existing file was changed.

| Path (relative to `D:\rq1-work\work-checker11\prototype\cert-checker`) | Status | Size |
|---|---|---|
| `certcheck/tooling.py` | new | 20800 B |
| `certcheck/emit_cli.py` | new | 4803 B |
| `tests/test_tooling.py` | new | ~43 KB |
| `tests/fixtures_elf/__init__.py` | new | 75 B |
| `tests/fixtures_elf/rattle_pie.py` | new | 14973 B |
| `tests/fixtures_elf/build_fixtures.py` | new | 1202 B |
| `tests/fixtures_elf/rattle_shapes_pie.elf` | new (binary) | 16384 B |
| `tests/fixtures_elf/rattle_shapes_pie.plan.json` | new | 949 B |
| `tests/fixtures_elf/README.md` | new | 8264 B |

Fixture hashes:
- `rattle_shapes_pie.elf`: `76b8090cd7df3e821ed14ca4e013cd4a9ba7f8b944c5c0f5a7825729793e9471`
- `rattle_shapes_pie.plan.json`: `1b610ff0d09c63a0eb53cb38572d1352310047b14ca0c132a9582f96658b0360`

## Per-file summary

### `certcheck/tooling.py` (B3)

Additive tooling layer over the frozen reference model; imports `analyzer.analyze`, `checker.check`, `canonical.parse_json_bytes` only. Does not alter certificate format or checker semantics.

- **Policy wiring** (`POLICIES`, `POLICY_PROFILES`, `validate_policy`):
  - `claim` = P1+P2 move-first lowering window; `ProbeWitness` lists forbidden.
  - `explicit` = P1+P2+P3; probe witnesses required for static lowerings >= 4096.
  - `policy_report(elf, cert)` runs `check` under BOTH policies and returns normalized verdict objects (`accepted`, `code`, `at`, `detail`, `meta` with `phi` keyed as decimal strings).
- **Strict job document** (`JOB_FORMAT = "rq1-stack-cert-job/1"`, `Job`, `parse_job_bytes`):
  - Uses `canonical.parse_json_bytes` (rejects duplicate keys, BOM, non-UTF-8, trailing data).
  - Validates exact allowed keys, types (bool/float rejected in int positions), `mir_id` u32, `size` positive u64, addresses as int or `0x`-hex string, non-empty functions, unique `mir_id`, optional `name`, optional non-empty `hints` list (`pc`, `targets[]`), optional policy, optional `budget {B_root, E_rt, E_sig}` turned into `Budget(..., reserve=RESERVE, threshold=sum)`.
- **Analyzer driver** (`EmitResult`, `emit_certificate`, `emit_job`):
  - Runs `analyzer.analyze(...)` with the requested probe policy.
  - On `AnalyzerFailure`: no cert bytes, status `analyzer_failed`, manifest records `{class, detail, at}`.
  - On success: runs `check` under both policies; status is `verified` only if the checker accepts under the requested policy, else `rejected` (certificate bytes still returned for diagnosis, never labelled verified). Does not loosen anything.
  - Canonical manifest (`MANIFEST_FORMAT = "rq1-stack-cert-manifest/1"`, `serialize_manifest`): compact UTF-8 JSON, fixed key order, image sha256/size, policy, status, certificate sha256/size or null, analyzer name/version or null, per-function summary (`mir_id`, `entry`, `size`, `frame_bound`, `probes`, `dynamic`), both policy verdicts, failure or null. Deterministic across runs.
- **Manifest validation** (`parse_manifest_bytes`, `verify_manifest_bytes`):
  - Strict schema/type validation, status/field consistency (`verified`/`rejected`/`analyzer_failed`).
  - `verify_manifest_bytes` checks canonical bytes, image binding, certificate binding, re-runs `policy_report` and compares recorded verdicts and status; returns list of problems (`[]` = ok).

### `certcheck/emit_cli.py` (B3 CLI)

Runnable without touching existing `certcheck/__main__.py`:

- `python -m certcheck.emit_cli emit <job.json> [--out-dir DIR] [--elf PATH] [--policy claim|explicit]`
  - Strict job parse; ELF resolved relative to job file unless `--elf`; `--policy` overrides job policy.
  - Writes `<stem>.cert.json` (only if a certificate was produced) and `<stem>.manifest.json`; stdout summary JSON; exit 0 only for `status == "verified"`, 1 for `rejected`/`analyzer_failed`, 2 for usage/IO/malformed job.
- `python -m certcheck.emit_cli verify <elf> <cert> [--policy claim|explicit]`
  - Prints both-policy report JSON; exit 0 iff accepted under requested policy.
- `python -m certcheck.emit_cli verify-manifest <elf> <manifest> [--cert PATH]`
  - Prints `{"ok": bool, "problems": [...]}`; exit 0 iff ok.

### `tests/test_tooling.py` (B3 + B4 tests, 20 cases)

New test module only; imports existing helpers read-only. Covers job parsing/strict rejections, emit driver statuses, cross-policy direction, manifest strict parse/verify/tamper detection, CLI subprocess behavior, fixture binary/builder equality, decode coverage of all newly accepted forms, fixture analyzer/checker results under claim and explicit policies, and fixture-based rejection probes.

### `tests/fixtures_elf/rattle_pie.py` (B4 builder)

Self-contained deterministic byte builder for an x86-64 ELF64 static PIE (`build_rattle_pie()`), plus `build_plan_obj()`, `FUNCS`, `EXTRA_FUNCS`, `function_bodies()`, `jump_table_targets()`, `extra_specs()`.

ELF layout: `PT_LOAD` R at 0x0 (ELF header + 7 phdrs + PT_NOTE bytes), `PT_LOAD` RX text at 0x1000, `PT_LOAD` R rodata at 0x2000 (raw slot 0x2000, RELA slot 0x2010, RELA table 0x2020 with 2 × `R_X86_64_RELATIVE` entries), `PT_LOAD` RW data at 0x3000 (RELA-covered pointer 0x3000, `PT_DYNAMIC` at 0x3080: `DT_RELA`, `DT_RELASZ=48`, `DT_RELAENT=24`, `DT_NULL`), `PT_DYNAMIC`, `PT_NOTE`, `PT_GNU_STACK` RW non-exec. `e_type=ET_DYN`, no `PT_INTERP`.

Certified functions (mir 0–7) exercise every contract form:
- `0 std_leave` @0x1000: `push rbp; mov rbp,rsp; sub rsp,0x30` Rattle-style prologue; `lea`-derived stack accesses (`rsp+0x20`, `rbp-0x18`, `rsp+8`); `call leaf`; `leave`; `ret`.
- `1 leaf` @0x1100: standard prologue/epilogue with `leave`.
- `2 frame_lea_above_save` @0x1140: `lea rax,[rsp-0x48]; cmp rax,r15; jb` outside; above-entry callee-saved save `mov [rsp+8],rbp`; `lea rbp,[rsp-8]`; matched `mov rsp,rax` restore; `lea rcx,[rbp-0x10]` store; `lea rsp,[rbp+8]`; `mov rbp,[rbp]`; `ret`.
- `3 jump_table_raw` @0x1200: prologue; `jmp [rip+0x2000]` raw qword slot -> intra-function target 0x1213; dead fall-through `ret`; `add rsp,0x20; pop rbp; ret`.
- `4 jump_table_rela` @0x1280: same via `R_X86_64_RELATIVE` slot 0x2010 -> target 0x1293.
- `5 spilled_restore` @0x1300: prologue; `mov rax,rsp` origin; `sub rsp,0x28`; `mov [rbp-8],rax` spill; `mov rax,[rbp-8]` reload; matched spilled `mov rsp,rax` restore (disp 40); `pop rbp`; `ret`.
- `6 push_pop_mem` @0x1380: prologue; `push [rsp+0x10]`; `pop [rsp+0x10]`; `push [rbp-0x10]`; `pop rcx`; lea-derived store; `leave`; `ret`.
- `7 probe_drop` @0x1400: `mov [rsp-4096],rdi`; `sub rsp,4096`; `cmp rsp,r15; jb` outside; `add rsp,4096`; `ret` (P3 witness required under `explicit`).

Extra non-certified probe functions in text (mir 8–11, outside all certified regions): `panic_ud2` (`ud2`), `unmatched_mov_rsp_reg` (`mov rsp,rax; ret`), `above_entry_non_save` (`mov [rsp+8],rdi; ret`), `misaligned_call` (`sub rsp,0x20; call leaf` at depth 32).

### `tests/fixtures_elf/build_fixtures.py`

Deterministic regeneration script: `python tests/fixtures_elf/build_fixtures.py` writes `rattle_shapes_pie.elf` and `rattle_shapes_pie.plan.json` and prints sha256s.

### `tests/fixtures_elf/rattle_shapes_pie.elf` / `.plan.json`

Pre-built binary fixture and the strict job plan (`root_id 0`, 8 certified functions, `policy "claim"`, hints `[]`), consumed by the fixture tests and the CLI tests.

### `tests/fixtures_elf/README.md`

Documents ELF layout, function table, expected analyzer/checker results, extra probe functions, and the remaining rejection points for a real Rattle ELF (same list as below).

## New test names (20)

`tests/test_tooling.py`:

- `TestRattlePieFixture` (6):
  1. `test_fixture_binary_matches_builder_and_elf_shape`
  2. `test_fixture_decodes_all_newly_accepted_forms`
  3. `test_fixture_claim_certificate_verified_and_manifest`
  4. `test_fixture_explicit_certificate_probe_and_policy_direction`
  5. `test_fixture_extra_functions_are_outside_certified_regions`
  6. `test_remaining_rejection_points_on_fixture`
- `TestJobDocument` (3):
  7. `test_job_plan_roundtrip`
  8. `test_job_validation_rejects_bad_documents`
  9. `test_policy_profiles_cover_both_policies`
- `TestEmitDriver` (5):
  10. `test_emit_job_policy_override_and_bad_policy`
  11. `test_emit_unknown_root_records_analyzer_failure`
  12. `test_emit_rejected_status_when_checker_refuses`
  13. `test_emit_analyzer_failure_manifest`
  14. `test_policy_report_matches_manifest_and_checker`
- `TestManifestStrictAndVerify` (2):
  15. `test_manifest_parse_rejects_malformed_and_inconsistent`
  16. `test_verify_manifest_detects_tampering`
- `TestEmitCli` (4):
  17. `test_cli_emit_claim_then_verify`
  18. `test_cli_emit_explicit_override_and_verify_manifest`
  19. `test_cli_emit_rejected_and_analyzer_failed_exit_codes`
  20. `test_cli_error_handling`

Fixture measured results (asserted by tests):

- Frame bounds `{0:64, 1:24, 2:72, 3:40, 4:40, 5:48, 6:56, 7:4104}`; `w_max = 4096`; all `dynamic` lists empty.
- Jump-table targets: mir 3 pc `0x120c -> [3]`, mir 4 pc `0x128c -> [4]`; raw slot value `0x1213`, RELA addend `0x1293`.
- `claim` analyzer: no probes; `check(claim)` accepts, `check(explicit)` rejects `probe_missing` at `(7, 0x1408)`.
- `explicit` analyzer: probe `drop_pc=0x1408, touch_pcs=[0x1400], ks=[4096]`; `check(explicit)` accepts, `check(claim)` rejects `probe_unexpected` at `(7, 0x1408)`.
- Removing the probe from the explicit cert reproduces the claim cert byte-for-byte and is rejected under `explicit` with `probe_missing`.
- Rejected-status manifest check: budget `E_sig=17` with `w_max=4096` -> claim-emitted cert: claim rejects `window_exceeded`, explicit rejects `probe_missing`; explicit-emitted cert: explicit rejects `window_exceeded`, claim rejects `probe_unexpected`; manifest status `rejected` verifies cleanly.

## Remaining rejection points for a real Rattle ELF

All conservative (reject, never silently accept); exercised where possible in `test_remaining_rejection_points_on_fixture`:

1. **ELF container**: only `ET_DYN` x86-64 little-endian, `e_phentsize == 56`, no `PT_INTERP` (static PIE only), no PF_X+PF_W `PT_LOAD` (`writable_text`), no `DT_TEXTREL`, no `DT_NEEDED` (`dynamic_needed`), no `DT_INIT`/`DT_FINI`/non-empty init/fini arrays (`init_code`), no `DT_REL`. Real dynamically linked / non-PIE Rattle binaries reject at `parse_elf`.
2. **Relocations**: only `R_X86_64_RELATIVE` accepted. `R_X86_64_IRELATIVE` -> `ifunc`; any other relocation type (GLOB_DAT, JUMP_SLOT, 64, PC-relative, …) -> `elf_bounds`.
3. **Address/segment caps**: vaddrs within `MAX_ADDR = 2^40`; function bytes in one PF_X PT_LOAD with `p_offset ≡ p_vaddr (mod 4096)`; `p_filesz <= p_memsz`.
4. **Runtime-only / unsupported opcodes**: `ud2`, `syscall`, `int`, `int3`, `hlt`, `rdtsc`, `cpuid`, `in/out`, string ops, x87/MMX, `enter`, `ret imm16`, far forms, `pushfq/popfq`, `loop`/`jrcxz`, segment moves, EVEX/unknown SSE/AVX/VEX forms, LOCK on non-supported opcodes -> `unsupported_instr` / `decode`. Outlined panic/runtime paths inside certified functions must be excluded from function regions or rejected.
5. **Stack-pointer escapes**: stack-indexed operands `[rsp/rbp + index*scale]`, 32-bit `mov GPR,esp/ebp`, 16-bit stack-pointer moves, `rsp/rbp` into XMM, cmov/imul/mulx/ALU with `rsp/rbp` -> `unsupported_operand`.
6. **Unmatched `NonConstRsp`**: any `mov rsp,reg` / `lea rsp,[other+disp]` / `pop rsp` / `xchg rsp` / `and rsp,imm`-style realignment not matching a frame restore (lea/copy provenance chain, exact 64-bit self adjustments, reg-reg copies, or spilled slot; within 64-instruction lookback; no incoming intra-function branch) -> `unsupported_rsp` (checker) / `unsupported_dynamic` (analyzer).
7. **Large static lowerings / P2 window**: under `explicit`, every `SubRspImm >= 4096`, `LeaRsp <= -4096`, matched restore with delta `>= 4096`, or large positive `leave` drop needs a `ProbeWitness` from *consecutive* preceding rsp-based stack stores with gaps <= 4096 (`probe_missing`, `probe_order`, `probe_gap`); stack-probe loops or non-consecutive stores fail. Under both policies `E_sig + W_max <= 4112` and the lowering hull since the last recognized `cmp rsp/reg,r15; jcc out` guard must stay `<= 4112` (`window_exceeded`); other guard forms -> `decode_mid`.
8. **Control flow / calls**: every `call rel32` target must be a listed certified function entry (`target_unknown`); calls/indirect calls must be at exact depth `≡ 8 (mod 16)` (`rsp_not_exact`, `align`); `ret`/tail jumps at exact depth 0 (`ret_offset`, `tail_call`). Branches joining different depths widen intervals; loops widen to `MAX_PHI` and fail exactness.
9. **Indirect control flow / jump tables**: `call/jmp [rip+slot]` requires a PF_W-clear readable slot resolving at link time to a certified entry (RELATIVE addend or raw qword) or, for in-function jump tables, to a decoded instruction start whose container id is listed in `targets` (`unsupported_indirect`, `target_closure`). Slots in writable `.data.rel.ro`/`.data`, relative-offset tables, computed `[base+index*8]` tables, and pointers into mid-instruction/out-of-range reject. Register-indirect calls need linear `mov reg,[rip+slot]` provenance or explicit hints.
10. **rbp/frame provenance**: rbp-based accesses, `lea rsp,[rbp+disp]`, `leave`, memory `push/pop` with rbp operands and rbp-based restores need a known rbp interval or in-block rbp-rsp gap within 64 instructions; rbp writes, loads into rbp, calls and incoming branch targets reset the gap (`fp_unknown`).
11. **Store policy**: writes overlapping return-address slot `[0,8)` or above-entry non-save stores -> `access_above_entry`; above-entry stores admitted only as single 8-byte pure stores of `rbp/rbx/r12-r15` ending at depth `<= 0`. Memory `pop` aborts spilled-slot/frame-restore matching.
12. **Function region metadata**: sizes must exactly match linear instruction decoding; padding/embedded data/`int3` inside the certified size reject; analyzer requires explicit `FuncSpec(mir_id, entry, size)` from the job document — it does not discover function boundaries.

## Rejected routes (and why)

- **Editing `certcheck/analyzer.py`, `decode.py`, `checker.py`, `tests/test_certcheck.py`, `__init__.py`, `__main__.py`, or README**: rejected for merge safety with work-checker10 (owns analyzer/decoder/test_certcheck). All tooling landed in new modules (`tooling.py`, `emit_cli.py`) and a separate CLI entry (`python -m certcheck.emit_cli`).
- **Embedding manifest fields in the certificate JSON**: rejected because `rq1-stack-cert/1` schema/canonicality is frozen and checked byte-for-byte; manifest is a separate canonical sidecar bound by image sha256/size and certificate sha256/size.
- **Auto-discovering function boundaries in ELF**: rejected as unsound/out of scope; job document supplies explicit `FuncSpec` metadata (mir ids, entries, sizes), and checker still validates.
- **Implementing P3 probe synthesis in the driver/CLI**: rejected; `analyzer.analyze(probe_policy=...)` already synthesizes policy-specific witnesses, and `check(probe_policy=...)` enforces them. Tooling wires `probe_policy` and cross-checks both policies instead of duplicating semantics.
- **Trusting manifest verdicts in verification**: rejected; `verify_manifest_bytes` recomputes `check` under both policies and compares, plus re-serializes for canonicality.
- **Reusing `tests/realfixtures.py` / `fixtures.py` builders**: rejected to keep `tests/fixtures_elf/` self-contained and avoid coupling to files another subagent may touch; fixture builder is independent and deterministic.
- **Using a real Rattle ELF**: unavailable on this Windows host per verified context (no real x86-64 ELF / prebuilt stage0; debug antt OOM). Synthetic byte-built static PIE used instead.
- **Adding a second manifest parser accepting loose JSON / floats**: rejected; strict parser reuses `canonical.parse_json_bytes` and explicit type checks (bool/float/non-ASCII-digit phi keys rejected).

## Remaining limits

- Prototype/reference scope only: no real Rattle ELF or real backend artifact has been analyzed end-to-end here; synthetic fixture only.
- Policy surface is exactly the prototype's two policies (`claim` = P1+P2, `explicit` = P1+P2+P3); no additional policy levels or tuning knobs.
- The job document validates structure but not semantic correctness (overlapping functions / wrong sizes / wrong mir ids are caught later by analyzer/checker and surface as `analyzer_failed`/`rejected`).
- Emitted manifests are unsigned tooling artifacts, not part of the `rq1-stack-cert/1` certificate schema; no authentication.
- `emit_certificate` returns a `rejected` result with certificate bytes (for diagnosis) rather than raising; callers must check `status`/`ok` (CLI does; exit 1).
- Cross-policy verification runs the checker twice per emission (2x work; fine for prototype fixtures).
- Fixture covers one synthetic layout (8 certified + 4 probe functions); real Rattle binaries may hit any of the rejection points listed above.
