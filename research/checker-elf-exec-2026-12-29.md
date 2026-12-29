# RQ1 cert-checker — checker25 report (2026-12-29)

## Verdict

PASS. Strict static non-PIE `ET_EXEC` support implemented soundly with no change to
`ET_DYN` policy; E7 prepare script is now explicit static-only and honest about
rejecting dynamic PIE; README documents the ELF type policy, script behavior, and
remaining real-ELF blockers. Workdir:
`D:\rq1-work\work-checker25`. No commits/pushes, no edits outside workdir and this
report, no antt calls.

## Final test run

Command (cwd `D:\rq1-work\work-checker25`):
`python -m unittest discover -s tests`

Tail:

```
Ran 646 tests in 30.935s

OK
```

- 646 tests > 634 baseline; 0 skips (`skip-count=0`); deterministic (repeated runs
  same result; new tests contain no randomness/time/order dependence).
- Baseline fixture/test hashes verified unchanged:
  - `tests/test_certcheck.py` sha256
    `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
    (matches required `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
  - `tests/fixtures_elf/rattle_shapes_pie.elf` sha256
    `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`.
  - `tests/fixtures_elf/rattle_shapes_pie.plan.json` sha256
    `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`.
  - `tests/fixtures_elf/backend_forms_pie.elf` sha256
    `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`.
  - `tests/fixtures_elf/backend_forms_pie.plan.json` sha256
    `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`.

## Files changed

1. `certcheck/elf.py`
   - Added `ET_EXEC = 2`; header check now accepts `ET_DYN` or `ET_EXEC`.
   - Strict ET_EXEC conditions (after PT_LOAD validation, before writable/overlap
     checks): reject any `PT_DYNAMIC` with code `elf_header`; require `e_entry`
     inside an executable PT_LOAD's file bytes (`vaddr <= e_entry < vaddr+filesz`)
     else code `elf_header`.
   - Existing `PT_INTERP` reject (`interp`), machine/version, PT_LOAD bounds,
     alignment, overlap, writable-text, PT_DYNAMIC tag policy, RELA and section
     handling unchanged.
2. `scripts/e7_real_elf_prepare.sh`
   - Compile policy now explicit static-only: preferred `-fPIE -pie -static-pie`
     (ET_DYN static PIE); fallback `-fno-pie -no-pie -static` (ET_EXEC strict
     static non-PIE); removed dynamic `-pie` and dynamic `-no-pie` attempts.
   - Failure exits 2 with clear message explaining certcheck requires static ELF
     (static-pie preferred, static non-PIE fallback) and rejects dynamic
     PIE/PT_INTERP/DT_NEEDED.
   - Added `E7_CFLAGS` base-flag override and `E7_LDFLAGS` extra linker flags;
     kept `E7_CC`, `E7_POLICY`, `E7_FUNC_REGEX`; fixed header default regex doc to
     `^(main|add3|sel|mix)$`.
   - Deterministic job JSON (`LC_ALL=C nm -n -S`), two emits, `verify`,
     `verify-manifest --cert`, `cmp -s` determinism checks, exit codes 0/1/2/3
     retained; LF line endings and `set -eu` retained.
3. `tests/test_elf_exec_static.py` (new, 12 tests)
   - Local deterministic fixed-address ET_EXEC builder (non-zero first PT_LOAD
     vaddr 0x400000, RX 0x401000, rodata 0x402000, RW 0x403000, RELRO section
     `.data.rel.ro.local`, optional sections/interp/dynamic/extra loads).
   - Positive: ET_EXEC parse/analyze/check/emit (jump-table RELRO raw slot,
     folded-const body phi 96, const-prop body phi 72) with claim/explicit and
     manifest verify; no-sections variant; alternate base 0x601000 absolute
     entry/analysis; RELRO-loss jump slot rejects `unsupported_indirect`.
   - Negative: ET_EXEC+PT_INTERP -> `interp`; ET_EXEC+PT_DYNAMIC
     (empty/inert/DT_NEEDED) -> `elf_header`; rebased/out-of-exec entry ->
     `elf_header`; wrong machine and e_type 0/1/4 -> `elf_header`; writable
     text -> `writable_text`; overlapping/out-of-file PT_LOAD and misalignment
     -> `elf_bounds`.
   - Script static checks: static-pie before non-PIE, exact
     `-fno-pie -no-pie -static`, no dynamic-pie attempt/log, E7_CFLAGS/E7_LDFLAGS
     overrides, explicit failure text, retained job/verify/determinism tokens,
     optional `bash -n`/non-Linux guard checks without skips.
4. `README.md`
   - Updated layout bullets for `elf.py` and script, run count to 646, and added
     section "ELF type policy and E7 script (2026-12-29, checker25)" covering
     ET_DYN/ET_EXEC policy, soundness rationale, baseline preservation, new
     tests, script policy/env/exit behavior, and remaining real-ELF blockers.

## ELF type policy decision and soundness rationale

Implemented strict static non-PIE `ET_EXEC` support; it is tractable because the
whole pipeline already operates on absolute virtual addresses:

- `ElfImage.exec_bytes` / `ro_bytes` / `load_file_range` / `exec_segment_for`
  translate `vaddr - segment.vaddr` to file offsets; no base subtraction or
  base-0 assumption exists.
- Analyzer/checker entry maps, function ranges and indirect jump-table target
  resolution compare absolute vaddrs (`fs.entry`, `entry + size`,
  `pointer_slot`, `entries_map`); tooling discovers absolute `st_value`s and the
  script parses absolute `nm` addresses.
- For a fixed-address non-PIE ET_EXEC, link-time virtual addresses are runtime
  addresses. Rejecting `PT_INTERP` and any `PT_DYNAMIC` removes dynamic linking,
  `DT_NEEDED`, init/fini code, and all load-time relocation processing from the
  accepted shape. Requiring `e_entry` in file-backed executable PT_LOAD bytes
  rejects rebased/base-0 entries and headers/data/end entries.
- Existing PT_LOAD checks remain: filesz <= memsz, file range in file, 64-bit
  wrap, `MAX_ADDR` limit, power-of-two p_align, offset/vaddr congruence (>=4096),
  no writable executable segments, page-granular non-overlap. Overlap/out-of-range
  still reject `elf_bounds`.
- ET_EXEC `.data.rel.ro`/`.data.rel.ro.local` RELRO raw qword slots are readable
  through `pointer_slot` (no RELA -> raw qword); section flags/bytes/RELRO
  validation unchanged, so missing RELRO stays `unsupported_indirect`.
- Baseline rejections remain valid without editing baseline tests:
  `build_base5_elf` patched to `e_type=2` has `e_entry=0` (rejects
  `elf_header` via entry check); `rattle_shapes_pie` and `realistic_pie_elf`
  patched to `e_type=2` contain `PT_DYNAMIC` (reject `elf_header` via strict
  PT_DYNAMIC rule). `test_certcheck.py` untouched.
- No existing rejection check was weakened. The only expectation/behavior change
  is that a narrowly defined static `ET_EXEC` (no PT_INTERP/PT_DYNAMIC, valid
  executable entry) is now accepted; previously all ET_EXEC were rejected.

## Test updates

- No baseline tests were modified or skipped; all 634 remained green unchanged.
- Added 12 tests in `tests/test_elf_exec_static.py` (646 total).
- Existing `tests/test_e7_backend_forms.py` script assertions still pass because
  the script retains `-fPIE`, `-static-pie`, `-no-pie`, `cmp -s`,
  `rq1-stack-cert-job/1`, and `CFLAGS=` (substring of `BASE_CFLAGS=`).

## Remaining limits / real-ELF blockers

- No Linux host here; no WSL distro, usable bash/gcc/clang/nm; E7 script not
  executed end-to-end, only static checks and Python-level host-guard paths. All
  ELF fixtures remain synthetic byte-built files, not compiler outputs.
- Rattle/real ET_DYN assumptions unchanged: PT_DYNAMIC limited to accepted inert
  tags + RELA relative relocations; no DT_NEEDED, nonzero init/fini, DT_TEXTREL,
  REL/RELR, IRELATIVE, unknown tags, or PT_INTERP; RELRO jump slots need exact
  `.data.rel.ro`/`.data.rel.ro.local` names, matching section/PT_LOAD bytes, and
  full page-granular PT_GNU_RELRO; symbols need strict SHT_SYMTAB/SHT_DYNSYM
  layout; decoder subset only; `nm` regex/command and Rattle frame shapes may
  need first-Linux-run adjustment.
- ET_EXEC residual: section-header `SHT_RELA`/IRELATIVE (e.g. glibc static ifunc
  GOT resolution in `.rela.plt`) is not parsed/modeled, same as section relocs
  without PT_DYNAMIC; `.got`/`.got.plt` are not readable pointer slots so such
  indirect targets conservatively reject; section-based text relocations are not
  detected (such binaries should not be treated as certified by this prototype).
- Real gcc/clang CRT/glibc startup code, Linux `-static-pie` library availability,
  non-zero fixed bases beyond tested 0x401000/0x601000, and ET_EXEC symbol-derived
  job discovery were not exercised on real ELF output.
