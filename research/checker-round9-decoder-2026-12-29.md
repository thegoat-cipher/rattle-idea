# Report — checker26 (round 9 conservative decoder/checker coverage)

- Date: 2026-12-29
- Workdir: `D:\rq1-work\work-checker26`
- Task: round 9, conservative legacy SSE/backend coverage; keep 634 baseline green, add focused tests.
- No antt calls, no commit/push, nothing edited outside `work-checker26` and this report.

## Verdict

PASS. `certcheck/decode.py` extended with five sound, bounded legacy (non-VEX) SSE/GPR form
groups. All new memory operands are read-class (exact width) or XMM-only register operations;
the only new GPR writer is the explicit `F2/F3 0F 2C/2D` destination, which is killed through
the existing `dest_reg`/`NonConstRsp`/`OtherRbpWrite` machinery. All 634 baseline tests remain
green and 19 focused tests were added. Fixture files and dependent hashes are unchanged.

## Final test run

Command: `python -m unittest discover -s tests -v` (from `D:\rq1-work\work-checker26`)

Tail:

```
----------------------------------------------------------------------
Ran 653 tests in 30.367s

OK
```

653 tests = 634 baseline + 19 new in `tests/test_round9_decoder.py`; no skips, no failures.

Verified unchanged hashes:

- `tests/test_certcheck.py` sha256 `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
- `tests/fixtures_elf/rattle_shapes_pie.elf` sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`
- `tests/fixtures_elf/rattle_shapes_pie.plan.json` sha256 `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`
- `tests/fixtures_elf/backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`
- `tests/fixtures_elf/backend_forms_pie.plan.json` sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`

## Files changed

- `certcheck/decode.py` — new two-byte branches (packed float arithmetic/converts, packed
  bitwise logical, comiss/comisd, `F2/F3 0F 2D`) plus module docstring round-9 paragraph.
- `tests/test_round9_decoder.py` — new, 19 hand-built tests (decode metadata, prefix/MMX
  rejections, exact frame bounds + tampered-bound rejection, GPR destination kills,
  indexed lea-provenance rejection, stack base+index `unsupported_operand`, stack-pointer
  destination classes, unmatched rsp rejection).
- `README.md` — workdir/round-9 header, round-9 test/layout entry, decoder table rows,
  rejected-form wording, run line test count.
- `tests/fixtures_elf/README.md` — remaining-rejection item 4 wording updated for the new
  accepted forms (no fixture bytes touched).
- `tests/last_run.txt` — refreshed exact verbose output of the 653-test run.

## Accepted forms — exact classification

All new branches live in `_two_byte`; memory operands follow the existing `movups` pattern
(`StackOp(base=rsp|rbp, disp, width, is_read=True)` for stack bases, `_other_mem(...,
is_read=True, is_write=False)` Neutral metadata otherwise, including indexed/provenance
rejection and red-zone/fp_unknown/bounds handling).

1. Packed SSE float arithmetic (`0F 58/59/5C/5E/51`, no prefix = ps, `66` = pd):
   - register form (mod=3): `Neutral` (no `dest_reg`, no `extra_writes`; XMM-only dest).
   - memory form: read-class, `width=16` `StackOp` / `_other_mem` Neutral.
2. Packed SSE float converts (`0F 5A`):
   - bare `0F 5A` cvtps2pd xmm, xmm/m64: `Neutral` register, read-class memory `width=8`.
   - `66 0F 5A` cvtpd2ps xmm, xmm/m128: `Neutral` register, read-class memory `width=16`.
   - existing `F2/F3 0F 5A` scalar widths stay 8/4.
3. Packed bitwise logical:
   - `0F 54/55/56/57` (andps/andnps/orps/xorps) and `66` variants (andpd/andnpd/orpd/xorpd):
     `Neutral` register / read-class `width=16` memory.
   - `66 0F DB/DF/EB/EF` (pand/pandn/por/pxor xmm, xmm/m128): `Neutral` register /
     read-class `width=16` memory.
   - Bare `0F DB/DF/EB/EF` (MMX) reject `unsupported_instr`.
   - `LOCK`/`F2`/`F3` on `0F 54–57`; non-`66` or `LOCK`/`F2`/`F3` on `0F DB/DF/EB/EF`:
     reject `unsupported_instr`.
4. Float compare `0F 2F` (comiss, width 4) / `66 0F 2F` (comisd, width 8):
   - `Neutral` register / read-class `StackOp`/`_other_mem` (no GPR write, `is_write=False`).
   - shared branch with existing `0F 2E` ucomiss/ucomisd; `F2`/`F3`/`LOCK` reject
     `unsupported_instr`.
5. Rounded float→GPR converts `F2/F3 0F 2D` (cvtsd2si/cvtss2si):
   - merged with existing `F2/F3 0F 2C` path (same classes): register `Neutral` with
     `dest_reg` (kill), `StackOp` read with `dest_reg` for stack memory, `_other_mem` Neutral
     read with `dest_reg` otherwise; dest rsp → `NonConstRsp(form="alu_rsp_reg")` (with read
     metadata for stack memory), dest rbp → `OtherRbpWrite` (with read metadata).
   - memory read width 8 (F2) / 4 (F3); `REX.W` selects 64-bit GPR dest, still kills canonical
     dest. Bare/`66`/`LOCK`/missing F2/F3 reject `unsupported_instr`.
6. Common gating for all new forms: stack-base + index operands rejected
   `unsupported_operand` by `_modrm` (unchanged); non-stack indexed operands carry the frozen
   indexed metadata and hit existing `indexed_stack_access`/provenance rules; `66` with
   `F2`/`F3` on `0F 5x` rejects `unsupported_instr`.

## Checked / already covered in earlier rounds (no change needed)

- `86/87` xchg r/m,r: reg-reg already kills both canonical GPRs via `dest_reg` +
  `extra_writes`; memory forms already carry read+write `StackOp`/`_other_mem` metadata;
  `rsp`/`rbp` destinations already classify `NonConstRsp`/`OtherRbpWrite`. Byte high-byte
  canonicalization already in place.
- `adc`/`sbb` GPR imm/reg/mem: already kill dest and mark memory read+write (round 8).
- `F7 /6 /7` div/idiv: already write `extra_writes=("rax","rdx")` and carry read-class
  metadata (mod=3 and memory); no change needed.
- `98/99/9F` cbw/cwde/cdqe/cwd/cdq/cqo/lahf and multi-byte nop/fences: already accepted.
- 8/16-bit partial destination writes already kill the canonical GPR (xchg/ALU/setcc/cmov/
  shifts/tests verified in existing suite).

## Dropped forms and reasons

- Bare `0F DB/DF/EB/EF`: these are MMX pand/pandn/por/pxor (mm registers), not XMM; accepting
  them would misclassify MMX. Explicitly rejected.
- `0F 12/13` (movlps/movhps/movhlps/movlpd/movhpd): multiple mixed XMM/GPR/m64 shapes and
  existing frozen tests require `0F12` rejection; skipped, not needed for backend coverage.
- Packed integer arithmetic (`padd*`/`psub*`/`pmul*`/`pcmp*`/`punpck*`/`pshuf*` etc.):
  many opcodes with widths/prefix rules; not part of this round's high-value set, left
  rejected as unknown SSE/MMX forms.
- Streaming stores (`0F 2B` movntps/movntpd, `66 0F E7` movntdq): write-class memory forms;
  adding write-side stack metadata without a concrete need adds review surface; left rejected.
- VEX/AVX variants: the decoder already has a separate bounded VEX table; no changes made,
  avoiding prefix-space risk.
- Non-SSE GPR extras (`div`/`idiv` new model, xchg swap const model, `D2/D3` shifts, etc.):
  verified already-conservative; deliberately not extended (round 8 documented exclusions).

## Remaining limits (unchanged by round 9)

- Decoder still rejects: x87/MMX, EVEX/unknown AVX, SSE forms outside the table (movlps/
  movhps/movhlps, shuffles, packed-integer arithmetic, most SSE3/SSSE3/SSE4 forms),
  `ud2`/`syscall`/`int`/`rdtsc`/`cpuid`/`in`/`out`, string ops, `enter`, `ret imm16`, far
  forms, `pushfq`/`popfq`, `loop*`/`jrcxz`, segment moves, `0F AE` forms other than the
  exact fences and `/7` clflush, prefetch mod=3, `0F BA /0–/3`, LOCK on unsupported opcodes,
  and prefix combinations outside the table.
- No XMM value/provenance tracking: XMM registers are ignored (only memory operands and
  stack bounds are modeled); `cvtsd2si/cvtss2si` value is not propagated, only the GPR
  destination kill.
- New packed/logical ops are read-only on memory; no store-side forms were added, so the
  `access_above_entry` store rule is unaffected. Above-entry reads remain allowed as before.
- Memory read widths are exact (4/8/16) but cache-line crossing is not modeled (same as
  existing SSE movs); stack-base+index operands still reject `unsupported_operand`; indexed
  lea-provenance operands still reject `indexed_stack_access`; rbp-Top gap/`fp_unknown`,
  red-zone-with-call, and frame-bound containment rules apply unchanged.
