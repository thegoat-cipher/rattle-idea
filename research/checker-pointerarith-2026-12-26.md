# cert-checker pointer arithmetic provenance + 64-bit `mov GPR,rbp` copy origins (2026-12-26)

Working copy: `D:\rq1-work\work-checker7\prototype\cert-checker` (copied from
`D:\rq1-work\work-checker6\prototype\cert-checker`, excluding `__pycache__` and `out`).
Private copy only. Nothing under `C:\Users\Avi\Documents\Default Project`, other work copies,
eval, or any `.antt` file was modified. No `antt` tool was run.

## Result

- Test count before: **168** (168 passed, 0 failed, 0 errors).
- Test count after: **195** (195 passed, 0 failed, 0 errors).
- New test file: `tests/test_pointer_arith.py` with **27** test methods (net +27).
- Minimal frozen assertions updated in two existing files (method counts unchanged):
  - `tests/test_hardening.py`: `test_stack_pointer_escapes_rejected` now uses `89e8`
    (`mov eax,ebp`, 32-bit ebp copy still unsupported) instead of `4889e8` (`mov rax,rbp`,
    now accepted as LeaStackAddr copy origin).
  - `tests/test_frame_restore_provenance.py`: `test_mov_reg_rsp_copy_origin_decodes` uses
    `("89e0", "89e8")` instead of `("89e0", "4889e8")` for the same reason.
- `tests/test_certcheck.py` was **not modified**: sha256
  `b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`, identical to
  work-checker6, so that hash is unchanged.

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0;
`tests/last_run.txt` refreshed):

```text
----------------------------------------------------------------------
Ran 195 tests in 0.402s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py` — `Instr` gained `src_reg`, `arith_op`, `arith_imm`; 64-bit
  `mov GPR,rbp` copy origins; exact 64-bit self-adjustment metadata; 64-bit reg-reg mov
  `src_reg` metadata.
- `certcheck/checker.py` — `_provenance_adjustment`, `_provenance_copy`; resolver keeps/
  adjusts/copies provenance; `_match_frame_restore`, `_match_slot_origin` track exact
  adjustments and reg-reg mov copies.
- `certcheck/analyzer.py` — docstring updated only; analyzer behavior updated through the
  shared checker resolver/matcher imports (`_resolve_lea_accesses`, `_match_frame_restore`).
- `tests/test_pointer_arith.py` (new, 27 tests).
- `tests/test_hardening.py` (one frozen hex assertion changed).
- `tests/test_frame_restore_provenance.py` (one frozen hex assertion changed).
- `tests/last_run.txt` (refreshed verbose 195-test output).
- `README.md` (working-dir path, layout/test count, decoder table rows/invariants, matched
  restore/spilled-slot/pointer-arithmetic rules, unsupported_operand wording).

No other file in the copy differs from work-checker6 (generated `__pycache__` removed).

## Rules added (precise semantics)

### 1. Decoder (`certcheck/decode.py`)

- `Instr` new fields: `src_reg: Optional[str] = None`, `arith_op: Optional[str] = None`,
  `arith_imm: int = 0`.
- **64-bit `mov GPR,rbp` copy origins**: both `89` (mov r/m,r) and `8B` (mov r,r/m)
  register-register forms with 64-bit width (`REX.W`, `w == 8`, destination not rsp/rbp)
  and source `rbp` decode as `LeaStackAddr(base="rbp", imm=0, dest_reg=GPR)` — the same
  shape as `lea GPR,[rbp+0]` / `mov GPR,rsp`. Examples: `4889e8`/`488bc5` -> `rax`,
  `4889e9`/`488bcd` -> `rcx`, `4989e8`/`4c8bc5` -> `r8`.
- **32-bit / 16-bit copies remain rejected**: 32-bit `mov GPR,ebp` and `mov GPR,esp`
  (`89e8`, `8bc5`, `4189e8`, `448bc5`) and 16-bit `66` forms (`6689e8`, `668bc5`) raise
  `unsupported_operand`. `mov rbp,rsp` remains `MovRbpRsp`; `mov rbp,<other>` remains
  `OtherRbpWrite`; `mov rsp,reg` remains `NonConstRsp(mov_rsp_reg)`.
- **Pure 64-bit reg-reg mov copy metadata**: non-stack 64-bit `mov dest,src` (`89`/`8B`
  reg-reg, `w == 8`, dest not rsp/rbp) decodes as `Neutral(dest_reg=dest, src_reg=src)`
  (including `src == dest` self moves). 32-bit forms and byte/16-bit forms carry no
  `src_reg`.
- **Exact 64-bit self adjustment metadata** (pure register forms only; no memory effect):
  - group-1 `80/81/83` ext `/0` add and `/5` sub on a non-stack GPR with `w == 8`:
    `Neutral(dest_reg=reg, arith_op="add"|"sub", arith_imm=imm|-imm)`; `imm` is signed
    sign-extended (`83` s8, `81` s32). Other group-1 extensions (`or/adc/sbb/and/xor`)
    carry no `arith_op` metadata.
  - accumulator `05` add rax/eax,imm32 and `2D` sub rax/eax,imm32: with `REX.W` ->
    `Neutral(dest_reg="rax", arith_op="add"|"sub", arith_imm=s32|-s32)`; without REX.W
    (32-bit write) -> plain `Neutral(dest_reg="rax")` (invalidates only). `66` forms
    remain outside the subset.
  - `lea reg,[reg+k]` (`8D`, non-stack base equal to destination, `REX.W`):
    `Neutral(dest_reg=reg, arith_op="lea", arith_imm=disp)`.
  - `FF /0` inc and `FF /1` dec on a non-stack GPR with `w == 8`:
    `Neutral(dest_reg=reg, arith_op="inc"|"dec", arith_imm=1|-1)`. 32/16-bit forms and
    rsp/rbp destinations keep existing classes and carry no metadata.
- Stack-pointer/other-register behavior unchanged: `add/sub rsp,imm` remains
  `AddRspImm/SubRspImm`, `add/sub/inc/dec rbp` remains `OtherRbpWrite`, `lea rsp/rbp`
  unchanged, indexed memory remains `base_reg=None`, all `unsupported_instr`/`decode`
  frozen cases preserved.

### 2. Resolver provenance (`certcheck/checker.py`, shared with analyzer)

`_provenance_adjustment(ins)` returns `(dest_reg, delta)` only for a `Neutral` with
`arith_op in {"add","sub","inc","dec","lea"}`, non-rsp/rbp destination, no `extra_writes`,
no memory read/write, no `base_reg`. `_provenance_copy(ins)` returns `(dest,src)` only for
a pure `Neutral` with `src_reg`, non-rsp/rbp dest, no `extra_writes`/memory/`arith_op`.

In `_resolve_lea_accesses` (straight-line fall-through segment, provenance per register
`(kind, disp0, rsp_delta)`):

- Provenance starts at `LeaStackAddr` (`lea reg,[rsp/rbp+disp]`, 64-bit `mov reg,rsp` or
  `mov reg,rbp`) as `(base, disp0, 0)`; it still replaces any prior provenance for `dest`.
- If an exact adjustment targets a provenance register `reg`, `disp0 += delta`
  (`add +imm`, `sub -imm`, `lea self +k`, `inc +1`, `dec -1`), provenance survives and
  the generic write invalidation is skipped for that instruction only.
- If a pure 64-bit reg-reg move has destination `dest`: `dest` gets the source's active
  provenance tuple when the source has provenance; if the source has no provenance,
  `dest`'s provenance is cleared; `dest == src` preserves existing provenance.
- Any other write to the register (`dest_reg`, `extra_writes`, `pop reg`, etc.) still
  pops its provenance. rbp writes still drop all rbp-kind provenance; unknown rsp writes
  still drop all rsp-kind provenance; rbp writes do not drop rsp-kind provenance and rsp
  changes are still tracked for rsp-kind provenance exactly as before. Unknown arithmetic,
  all 32-bit/16-bit/8-bit writes, and any non-listed GPR rewrite end provenance.
- Flags are not provenance state: `cmp`/`test`/Guard/Jcc do not clear fall-through
  provenance; any incoming intra-function branch target (direct or resolved jump-table)
  still clears all provenance at that pc before access resolution (and a fresh
  `LeaStackAddr` at that pc starts new provenance).
- Resolved access displacement: rsp-based `disp0 + rsp_delta + ins.disp`; rbp-based
  `disp0 + ins.disp`. rbp-Top accesses still reject `fp_unknown` in checker and analyzer.
- `mov GPR,rbp` enters this path unchanged as `LeaStackAddr(base="rbp", imm=0)`:
  rbp-based provenance is ended by any rbp write and rejected `fp_unknown` while rbp is
  Top. No new special case was needed in the resolver.

### 3. Matched restores and spilled-slot origins (`certcheck/checker.py`)

- `_match_frame_restore` direct-origin path: scans backward tracking the value-chain
  register `cur_reg` (starts as `reg` of `mov rsp,reg`) and accumulated exact adjustment
  delta `reg_adj`. Exact adjustments on `cur_reg` add to `reg_adj` (deltas on other
  registers are ignored); pure reg-reg mov copies with dest `cur_reg` switch `cur_reg` to
  the source; a direct `LeaStackAddr` (rsp/rbp) / `LeaRbp` / `MovRbpRsp` origin returns
  `(base, origin_disp + reg_adj, origin_pc)`. Unknown Neutral ops and 32-bit/unknown
  arithmetic still abort. rbp-based origins still reject if `rbp_written`; incoming branch
  target in `(origin, mov]` still aborts; 64-instruction lookback unchanged.
- `_match_frame_restore` spilled-slot path: after a matching `mov reg,[slot]` reload, the
  reload register is tracked through subsequent copies/adjustments; `_match_spilled_origin`
  receives the reloaded register and the outer matcher adds `reg_adj` to the matched
  origin displacement. `reg == rsp`/`rbp` spilled forms and all existing strict rules
  (width 8, pure store/load, canonical slot agreement, no slot overwrite/alias, rbp write
  invalidation, incoming branch) remain unchanged.
- `_match_slot_origin`: scans backward from the slot store for the origin of
  `store_reg`, tracking `cur_reg` and `reg_adj` through exact adjustments and pure reg-reg
  copies; returned displacement folds `reg_adj` plus existing rsp depth drift/extra slot
  drift for rsp origins, and folds `reg_adj` for rbp origins. Other-register adjustments
  are ignored (they do not change the tracked value chain); unknown Neutral ops, pops of
  the tracked/original register, calls/branches, and rbp writes for rbp origins still
  reject. rbp-Top restore behavior unchanged (`fp_unknown` unless a matched rsp-based
  fallback).
- Analyzer uses the same shared `_match_frame_restore` and `_resolve_lea_accesses`, so
  its dataflow transfer, access validation (`fp_unknown`, `access_above_entry`,
  `frame_bound`, `red_zone_call`) and P2 window/P3 probe deltas include folded adjustment
  displacements automatically. `certcheck/analyzer.py` source change is docstring only.

## Test coverage added (`tests/test_pointer_arith.py`, 27 methods)

- `TestPointerArithDecoder` (5): 64-bit `mov GPR,rbp` both encodings and extended regs;
  32-bit/16-bit `mov ebp/esp` `unsupported_operand`; exact 64-bit adjustment metadata for
  group-1/accumulator/lea-self/inc-dec; 64-bit-only mov copy metadata (including self
  move); non-exact/32-bit ALU (reg-reg, 32-bit, and/other, cmp, non-self lea, 32-bit
  accumulator) carries no adjustment metadata.
- `TestPointerArithmeticAccess` (11): `sub imm` boundary accept; `add imm` above-entry
  reject (analyzer + manual checker); wrong/tampered final-depth claim reject; `lea
  reg,[reg+k]` accept/reject; `inc`/`dec` boundary accept/reject; `cmp` flags not ending
  provenance; `mov` copy propagation/chain reject/accept; copy overwrite clears, source
  overwrite does not affect copy, self-move preserves, direct overwrite clears; unknown
  arithmetic (`add rax,rcx`, 32-bit add/inc, 32-bit lea, imul, xor, shr) ends provenance;
  incoming branch target clears, fall-through branch preserves adjusted provenance.
- `TestRbpCopyProvenance` (6): `mov rax,rbp` / lea-rbp access with rbp Top rejects
  `fp_unknown` (analyzer + manual checker); known rbp access accepts at bound 16, and
  above-entry arithmetic rejects; 32-bit `mov eax,ebp` rejects by analyzer + checker;
  rbp write ends mov-rbp provenance; direct restore known accepts and rbp Top manual
  rejects; spilled restore known accepts (dynamic=[], bound 40), rbp Top rejects
  `fp_unknown`, and rbp write between origin/store rejects `unsupported_dynamic` /
  `unsupported_rsp`.
- `TestPointerArithmeticRestore` (5): direct restore with `add`/`sub` adjustment accepts;
  adjustment underflow rejects `rsp_underflow`; direct copy-chain restore accepts with
  depth transition `0->0->0->0->32->0`; spilled restore with copied+adjusted rsp origin
  and rbp-origin+adjusted spilled origin accepts (`dynamic=[]`, bound 40); unknown/32-bit
  arithmetic on restore register rejects `unsupported_dynamic` / `unsupported_rsp`.

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Current count is 195; eval copies may still carry 97/113/125/145/168. For this round:

- Line 6 docstring: replace the `prototype/cert-checker -- <old>-test suite` literal with
  `195-test suite` (or update the current count literal in that docstring to 195).
- E7-SUITE expected string: `expected = "Ran 195 tests, OK (exit 0)"`.
- E7-SUITE result condition: `"pass" if (ok and n == 195) else "fail"`.
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime.
  `tests/test_certcheck.py` was **not modified** this round, so its hash is unchanged
  (`b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`); no refresh is
  required for that hash. Modified existing test files are
  `tests/test_hardening.py` (`134246ca0503d064ffc2cee4f6e598023ce9829bc5bba04af85ca6886fe8aa6a`)
  and `tests/test_frame_restore_provenance.py`
  (`c3cbcc87545213efc852bad30784c7a8fa81b786d9f95269ece860492533b27c`); if any external
  manifest pins those hashes, refresh them. New file
  `tests/test_pointer_arith.py` is discovered automatically by
  `python -m unittest discover -s tests`; the eval row only hashes `test_certcheck.py`.

## Remaining gaps / deliberate skips

- Pointer arithmetic provenance is limited to exact 64-bit static self adjustments on the
  provenance register (`add/sub imm`, `lea self`, `inc/dec`) and pure 64-bit `mov`
  copies. 32/16/8-bit arithmetic, reg-reg/shift/imul/xor, and memory-source ALU end
  provenance as before. Accumulator forms `05/2D` are supported for 64-bit; byte
  accumulator `04/2C` and 16-bit `66` forms remain outside the subset.
- Provenance remains straight-line fall-through only; no join/loop/call propagation
  (calls/ret/jmp clear; incoming branch targets clear at target pc; rbp writes drop
  rbp-kind provenance; unknown rsp writes drop rsp-kind provenance).
- rbp-based provenance (`lea reg,[rbp+d]`, `mov reg,rbp`, `lea rbp` via rbp interval)
  still rejects `fp_unknown` while claimed/tracked rbp is Top; no interval guessing.
- Indexed stack bases and memory accesses through lea-derived bases with rsp/rbp
  destination (`mov rsp,[reg]`, `mov rbp,[reg]`) and indirect `call/jmp [reg+k]` remain
  unconverted/unchecked as before.
- Spilled-slot matching between store and reload still rejects any unknown Neutral
  operation (including arithmetic/copies on the slot register between store and reload);
  only origin→store adjustments/copies and post-reload adjustments/copies are folded.
  Spilled forms require store_reg == reload register and width 8; `reg == rbp/rsp` spilled
  forms remain unmatched; direct `mov rsp,[slot]` still needs a `DynEntry` or matched
  restore.
- Probe witness synthesis still gathers only rsp-based consecutive `StackOp` touch
  stores; lea-derived/adjusted accesses are not synthesized as probe touches.
- Analyzer widening remains crude (`rsp_hi -> MAX_PHI`, unstable rbp -> `[0, MAX_PHI]`);
  register-indirect provenance heuristic unchanged; `ud2`/`syscall` remain runtime-only
  `unsupported_instr`; other x87/MMX/SSE/AVX/`leave`/`ret imm16`/far/string/loop forms
  remain rejected.
