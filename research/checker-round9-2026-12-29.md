# RQ1 cert-checker — integration report 3 (2026-12-29)

## Verdict

PASS. Both green round-9 work copies (checker25 static ET_EXEC/E7 script; checker26
legacy SSE decoder forms) are integrated into `D:\rq1-work\work-integrate3` (fresh copy
of the current 659-test tree with red-team round-8 fixes). All 690 tests pass with no
skips; all red-team round-8 fixes and all prior tests are preserved. Only
`work-integrate3` and this report were edited; source work copies, rattle-src and the
main project directory were untouched.

## Final test run

Command (cwd `D:\rq1-work\work-integrate3`):
`python -m unittest discover -s tests` (verbose output saved to `tests/last_run.txt`)

Exact tail:

```
----------------------------------------------------------------------
Ran 690 tests in 28.663s

OK
```

690 = 659 current baseline (incl. `test_redteam_round8.py`, `test_round8_decoder.py`,
`test_fuzz_round8.py`) + 12 `tests/test_elf_exec_static.py` + 19
`tests/test_round9_decoder.py`. No skips, no failures, no old tests dropped or
modified.

Verified unchanged hashes:

- `tests/test_certcheck.py` sha256
  `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
- rattle ELF `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`,
  plan `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`
- backend ELF `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`,
  plan `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`

All text files in the workdir are LF-only (no CR); only the binary fixture
`tests/fixtures_elf/rattle_shapes_pie.elf` contains CR byte values as data.

## Files changed / added in `work-integrate3`

Changed:
- `certcheck/elf.py` — taken from checker25 (strict static non-PIE ET_EXEC support;
  ET_DYN policy unchanged).
- `certcheck/decode.py` — checker26 round-9 SSE additions applied onto the current
  659 decoder (red-team round-8 fixes preserved, not overwritten).
- `scripts/e7_real_elf_prepare.sh` — taken from checker25 (static-only compile policy,
  `E7_CFLAGS`/`E7_LDFLAGS`, explicit failure message).
- `README.md` — merged: round-9 integrated header/pieces, checker25 ELF type policy
  and E7 script section, checker26 decoder table rows and rejected-form wording,
  round-9/red-team-round-8 notes, layout/script/run updates (690 tests).
- `tests/fixtures_elf/README.md` — applied checker26 remaining-rejection item 4 wording
  for round-9 accepted forms, retaining the current round-8 addendum and fixture text.
- `tests/last_run.txt` — regenerated from the final 690-test verbose run.

Added:
- `tests/test_elf_exec_static.py` (12 tests, from checker25).
- `tests/test_round9_decoder.py` (19 tests, from checker26).

Untouched: `certcheck/checker.py`, `certcheck/analyzer.py` (current 659 red-team
versions retained), all existing tests and ELF fixture bytes/plans.

## checker26 decode additions applied (and red-team preservation)

Applied only the isolated 25->26 delta onto the 659 `decode.py`:
- Module docstring round-9 paragraph.
- `0F 2E/2F` shared branch: added `0F 2F`/`66 0F 2F` comiss/comisd (read width 4/8;
  `F2`/`F3`/`LOCK` reject `unsupported_instr`).
- `0F 58/59/5C/5E/51/5A`: prefix handling now allows bare (packed ps, width 16) and
  `66` (packed pd, width 16), except bare `0F 5A` cvtps2pd reads width 8; existing
  `F2`/`F3` scalar widths stay 8/4; `LOCK` and `66` with `F2`/`F3` reject.
- New packed bitwise logical branch: `0F 54/55/56/57` (bare/`66`) and `66 0F
  DB/DF/EB/EF` (pand/pandn/por/pxor), register `Neutral` / memory read width 16
  `StackOp` or `_other_mem`; bare `0F DB/DF/EB/EF` (MMX) and invalid prefixes reject
  `unsupported_instr`.
- `F2/F3 0F 2C` branch extended to `0F 2D` (cvtsd2si/cvtss2si) with the same class
  logic and updated rejection detail.

Red-team round-8 fixes verified preserved in the integrated `decode.py`:
- `0F A3/AB/BB` memory bit-test with register bit offset still raises
  `DecodeError("unsupported_operand", ...)`.
- `_other_rbp_mem()` remains and every OtherRbpWrite memory path keeps read/write/
  base/disp/width/index metadata, including the extended `0F 2C/2D` destination-rbp
  path (`_other_rbp_mem(pc, m, width, is_read=True, is_write=False)`).
- VEX `mulx` destination-rbp/rsp branches retain `extra_writes=(high, low)` and
  `writes_rbp` on the StackOp path.
- `certcheck/checker.py` and `certcheck/analyzer.py` were not touched by this
  integration.

## checker25 ELF/script changes applied

- `certcheck/elf.py`: `ET_EXEC = 2`; header accepts `ET_DYN` or `ET_EXEC`; strict
  ET_EXEC checks after PT_LOAD validation and before writable/overlap checks: any
  `PT_DYNAMIC` -> `elf_header`; `e_entry` must lie in `[vaddr, vaddr+filesz)` of an
  executable PT_LOAD else `elf_header`. Existing PT_INTERP (`interp`), machine/version,
  PT_LOAD bounds/alignment/overlap/writable-text, PT_DYNAMIC tag policy, RELA and
  section handling unchanged.
- `scripts/e7_real_elf_prepare.sh`: static-only compile policy (`-fPIE -pie -static-pie`
  preferred; `-fno-pie -no-pie -static` fallback; dynamic `-pie`/`-no-pie` removed),
  `E7_CFLAGS`/`E7_LDFLAGS` overrides, updated usage/docs (`^(main|add3|sel|mix)$`), clear
  exit-2 failure message; job/verify/determinism flow and exit codes retained.
- `tests/test_elf_exec_static.py` added; baseline tests untouched.

## Test updates / drops

None. No existing test needed modification and no test was skipped or dropped; the new
round-9 accepted SSE forms did not conflict with any current rejection test. Baseline
`test_certcheck.py` unchanged.

## Remaining limits

- No Linux host/WSL/gcc/nm/bash here: E7 script checked only statically and at
  Python-level host-guard paths; all ELF fixtures remain synthetic.
- ET_DYN policy unchanged (no PT_INTERP/DT_NEEDED, inert PT_DYNAMIC tags + RELA
  relative only, RELRO section constraints, decoder subset only).
- ET_EXEC residual: section-header `SHT_RELA`/IRELATIVE and `.got`/`.got.plt` pointer
  slots not modeled; non-zero bases beyond 0x401000/0x601000 and real CRT/glibc output
  not exercised.
- Round-9 decoder limits: no XMM value/provenance tracking (only memory/stack bounds;
  cvtsd2si/cvtss2si propagate no value, only GPR dest kill); no store-side packed forms;
  exact read widths 4/8/16 without cache-line crossing; x87/MMX (incl. bare
  `0F DB/DF/EB/EF`), `0F 12/13`, shuffles, packed-integer arithmetic, most
  SSE3/SSSE3/SSE4 and EVEX/unknown AVX remain rejected; register-offset memory
  bit-tests stay conservatively rejected.
