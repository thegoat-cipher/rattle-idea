# Report — checker round 10 (decoder/constprop extension + self red-team)

- Date: 2026-12-30
- Workdir: `D:\rq1-work\work-checker27` (private copy; repo untouched)
- Task: round 10 sound decoder/constprop extensions, focused tests, self red-team
- No antt calls, no commit/push, no repo edits.

## Verdict

PASS. 708 -> **751** tests green (43 new in `tests/test_round10_decoder.py`; all 708
existing tests pass unchanged, `tests/test_certcheck.py` unchanged). Fixture ELF/plan
bytes untouched. No skips, no failures.

## Final test run

Command (cwd `D:\rq1-work\work-checker27`):
`python -m unittest discover -s tests`

Exact tail:

```
----------------------------------------------------------------------
Ran 751 tests in 21.282s

OK
```

Verbose capture refreshed in `tests/last_run.txt` (`Ran 751 tests in 20.846s`, OK).

Verified hashes:

- `tests/test_certcheck.py` sha256
  `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
- `tests/fixtures_elf/rattle_shapes_pie.elf` sha256
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`
- `tests/fixtures_elf/rattle_shapes_pie.plan.json` sha256
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`
- `tests/fixtures_elf/backend_forms_pie.elf` sha256
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`
- `tests/fixtures_elf/backend_forms_pie.plan.json` sha256
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`

All modified text files are UTF-8 LF, no BOM. No fixture files added or changed.

## New forms — exact classification

### 1. Rotates rol/ror (`C0/C1/D0/D1/D2/D3 /0 /1`)
- Prefix/width: byte (`C0/D0/D2`), 16-bit (`66 C1/D1/D3` with no REX.W, width 2),
  32-bit (default / `66 C0` byte-prefix ignored), 64-bit (`REX.W` wins over `66`);
  `_ALLOWED_66_ONE` now permits `C0/C1/D0/D1/D2/D3`.
- Decoder metadata:
  - `C1 /0 /1` imm8 and `D1 /0 /1` by 1, w=4/8: `Neutral`, `dest_reg`, `const_op="rol"/"ror"`,
    `const_width`, `const_arg` (imm8 raw 0..255 or 1).
  - `D3 /0 /1` w=4/8 by CL: `Neutral`, `dest_reg`, `const_cl="rol"/"ror"`,
    `const_width` (`const_op=None`, preserving frozen by-CL metadata convention).
  - byte and 16-bit rotate register forms: `Neutral`, `dest_reg` canonical, kill-only,
    no `const_op`/`const_cl`/`const_arg`; byte `spl`/`bpl` -> `NonConstRsp/partial_rsp` /
    `OtherRbpWrite`; 16-bit `rsp` -> `NonConstRsp/partial_rsp`, `rbp` -> `OtherRbpWrite`.
  - 32/64 `rsp` -> `NonConstRsp/form="alu_rsp_reg"`, `rbp` -> `OtherRbpWrite`.
  - memory forms: `StackOp` read+write width w (`base` rsp/rbp) or `_other_mem`
    read+write width w with base/rip/abs/index metadata; no const fold through memory.
- Rejections preserved: rcl/rcr `/2 /3` `unsupported_instr`; 16-bit `66` shift `/4-/7`
  `unsupported_instr` (frozen tests); REX.R group extension outside 0..7 `decode`;
  LOCK/F2/F3/67/duplicate 66 rejected by existing gates; stack-base+index
  `unsupported_operand`; truncated imm -> `decode_overrun`.
- Constprop (`checker.py`): `_const_result` handles `"rol"/"ror"` imm8/by-1:
  count masked 0x1F (32-bit) / 0x3F (64-bit) then modulo operand bits; count 0 keeps
  value; 32-bit result zero-extends; operand constant wider than width drops to unknown.
  `_const_cl_updates` handles `const_cl` when `rcx` is tracked: count = low byte of rcx
  masked 0x1F/0x3F then modulo bits; pre-write rcx value used even when dest is rcx;
  unknown rcx/dest kills only.

### 2. One-operand mul/imul/div/idiv (`F7 /4-/7`, 32/64-bit register forms)
- Decoder: mod=3, w=4/8 (REX.W; `66`+REX.W still 64-bit) register operand not rsp/rbp:
  `Neutral`, `dest_reg="rax"`, `extra_writes=("rdx",)`,
  `const_op="mul1"/"imul1"/"div"/"idiv"`, `const_src` (operand GPR), `const_width`.
- 16-bit (`66`, w=2) and byte `F6 /4-/7` forms: `Neutral`, `extra_writes=("rax","rdx")`,
  no const metadata, kill both canonical GPRs conservatively (byte F6 mul/imul actually
  preserves rdx; over-kill retained).
- Memory forms (`F7 /4-/7`, mod != 3): existing read-class `StackOp`/`_other_mem`
  metadata preserved (width 1/2/4/8, is_read, extra_writes), no const fold; div/idiv
  memory forms read-only.
- Stack-pointer operands: non-byte `/4-/7` register `rsp/rbp` (incl. 16-bit) rejects
  `unsupported_operand`; byte `F6 /4-/7` with REX present rm 4/5 (`spl/bpl`) rejects
  `unsupported_operand`; no-REX `ah/ch/dh/bh` and REX.B-extended `r12b/r13b` stay
  decodable. F7 `/0 /1` TEST forms unchanged (ext 0/1 never rejected).
- Constprop: `_const_updates` wraps `_const_result` and adds `_const_muldiv_updates`:
  - `mul1`/`imul1`: exact double-width product from pre-write `rax` and source; low half
    -> rax, high half -> rdx; 32-bit uses low 32 of both tracked operands and zero-extends
    each canonical result; 64-bit exact; signed imul uses signed 32/64 operands and
    two's-complement 128-bit extraction.
  - `div`/`idiv`: requires tracked rdx and rax; `div` exact unsigned dividend `(rdx:rax)`,
    `idiv` signed 128-bit dividend (32-bit uses low 32 of rdx/rax); nonzero known divisor,
    quotient must fit operand width else drop to unknown; remainder exact; 32-bit halves
    zero-extend. Divide-by-zero and quotient overflow return no update and kill both
    rax/rdx.
  - updates computed before `_written_gprs` clearing and installed after; aliases
    (`mul rax`, `mul edx`, `div rdx`) use pre-write constants; both rax/rdx constants and
    provenance invalidated on every write.

### 3. Packed integer SSE2 decoder
- `66 0F 60-6D` (`punpcklbw/lwd/ldq/packsswb/pcmpgtb/w/d/packuswb/punpckhbw/hwd/hdq/
  packssdw/punpcklqdq/hqdq`), `66 0F 74-76` (`pcmpeqb/w/d`):
  register mod=3 -> `Neutral` (XMM-only dest, no GPR write); memory -> `StackOp` read
  width 16 (`base` rsp/rbp) or `_other_mem` read width 16 with base/rip/abs/index
  metadata; `is_write=False`.
- `66 0F 71/72/73` groups: `71 /2,/4,/6`, `72 /2,/4,/6`, `73 /2,/3,/6,/7`, mod=3 only,
  imm8 consumed, `Neutral` XMM-only; invalid extension or memory form -> `decode`.
- Rejections: bare MMX, F2/F3/LOCK, `REX.W` on `66` forms -> `unsupported_instr`
  (`66480f66c1` frozen test preserved via REX.W reject); truncated imm8 ->
  `decode_overrun`; REX.R on 71-73 group ext -> `decode`; REX.R/B on two-operand forms
  extend XMM indices and decode; stack-base+index `unsupported_operand`; indexed
  lea-provenance still rejects `indexed_stack_access`; stack read bounds/above-entry
  read rules unchanged.

## Files changed / added in `work-checker27`

Changed:
- `certcheck/decode.py` — `Instr.const_cl`; `_ALLOWED_66_ONE` shift/rotate entries;
  rotate branch (ext /0 /1 + existing shifts; 16-bit partial classes); F7 `/4-/7`
  register metadata and stack-pointer operand rejection; packed integer SSE2 branches;
  round-10 docstring.
- `certcheck/checker.py` — `_const_result` rol/ror; new `_const_cl_updates`,
  `_const_muldiv_updates`, `_const_updates`; `_resolve_lea_accesses` installs update maps;
  docstring.
- `README.md` — round-10 header/notes, layout entry, decoder table rows, const tracking
  and rejection wording, updated run line.
- `tests/fixtures_elf/README.md` — remaining-rejection wording updated for round-10
  accepted forms (no fixture bytes touched).
- `tests/last_run.txt` — refreshed verbose 751-test output.

Added:
- `tests/test_round10_decoder.py` — 43 hand-built deterministic tests.
- `D:\rq1-work\reports-stage\report-checker-round10-2026-12-30.md` — this report.

Untouched: `tests/test_certcheck.py`, all other existing tests, `certcheck/elf.py`,
`certcheck/analyzer.py`, `certcheck/tooling.py`, fixtures/plans.

## Test count breakdown (new file)

- `TestRound10RotateDecode` — 6
- `TestRound10RotateConstProp` — 7
- `TestRound10MulDivDecode` — 4
- `TestRound10MulDivConstProp` — 13
- `TestRound10PackedIntegerDecode` — 5
- `TestRound10RedTeamRegressions` — 6
- `TestRound10EndToEnd` — 2
- Total new: **43**; suite total 708 + 43 = **751**.

## Soundness notes and self red-team findings/fixes

Soundness invariants:
- Partial-width rotates (8/16-bit) never fold: they kill the canonical GPR constant and
  provenance. 32-bit results zero-extend; 64-bit exact.
- Rotate counts use hardware masking (imm8/CL masked 0x1F/0x3F, then modulo width); count
  0 leaves value unchanged; wider-than-width tracked canonical operands drop to unknown
  (conservative for 32-bit forms).
- By-CL rotate reads pre-write rcx low byte even when dest is rcx; unknown rcx kills.
- F7 mul/div results only folded for w=4/8 register forms with all inputs tracked; 16/8-bit
  and memory forms kill rax/rdx without folding. Division overflow/zero drops and clears
  old constants; signed/unsigned 32/64 formulas tested on negative, min-int, max-value,
  carry-producing and alias cases.
- All new memory forms are read-class (packed ints) or RMW with exact width (rotates) and
  preserve base/mem_kind/index metadata; no new form sets `raw_load`, so RIP-relative
  provenance is never established by them; `_written_gprs` sees new dest_reg/extra_writes.

Red-team findings/fixes:
- RT10-1: initial by-CL rotate branch keyed on `D2` (byte opcode) instead of `D3`
  (32/64 by-CL), so 32/64 rotate by CL was left unfolded/no `const_cl`. Fixed branch and
  tests for D3 metadata/folds, including low-byte-only (`rcx=0x100000002`), width masks
  (32/64, 64/65/256/257), rcx destination old-CL semantics.
- RT10-2: initial F7 rsp/rbp rejection also caught ext `/0 /1` TEST forms
  (`66 F7 C4 imm16`); restricted rejection to `/4-/7`, keeping test/not/neg behavior.
- RT10-3: byte `F6 /4-/7` REX `spl/bpl` operands were accepted as source into implicit
  results; now reject `unsupported_operand`, while no-REX high-byte `ah/ch/dh/bh` stays
  accepted and REX.B `r12b/r13b` decodes.
- RT10-4: 16-bit rotate to rsp classified `NonConstRsp/alu_rsp_reg`; corrected to
  `partial_rsp` (consistent with 16-bit partial writes).
- Additional adversarial checks (regressions added): implicit-result aliases (`mul edx`,
  `div edx`), 32-bit low-half reads of wide tracked operands, `66+REX.W` 64-bit mul,
  quotient-overflow and divide-zero dropping old constants, 16/8-bit partial kills,
  high-byte vs spl/bpl decode, packed-int REX.W reject preserving frozen test, and
  packed shift invalid extension/memory/truncation rejections.
- Existing 708 tests were not modified; no stale kill expectations had to be switched.

## Remaining limits

- 8/16-bit partial-width const folding (bitwise/not/neg/imul/ALU/rotates) remains kill-only
  (frozen tests lock old kill expectations; would require partial-register canonical model).
- By-CL shifts (`D2/D3 /4-/7`), `xchg` constant swap, 66-prefixed shifts stay kill-only
  (frozen by existing tests).
- One-operand mul/div memory forms and 16/8-bit forms kill rax/rdx without folding.
- Flags are not modeled (same stack-cert model as before); rotate/mul/div flag clobbers
  do not affect stack bounds/provenance.
- No XMM value/provenance tracking; packed integer forms and existing SSE forms ignore XMM
  destinations and only model memory reads/stack bounds.
- Packed integer SSE forms outside `66 0F 60-6D/74-76/71-73` (e.g. more SSE3/SSSE3/SSE4,
  `66 0F 12/13`, shuffles) remain rejected; x87/MMX, xsave/ldmxcsr, `0F BA /0-/3`, enter,
  ret imm16, runtime-only forms remain rejected.
- ET_EXEC/E7 limits unchanged from round 9 (synthetic fixtures; no Linux host).
