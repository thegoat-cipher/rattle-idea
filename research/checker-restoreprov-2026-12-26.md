# cert-checker saved stack-pointer restore provenance + targeted rbp fallbacks (2026-12-26)

Working copy: `D:\rq1-work\work-checker5\prototype\cert-checker`
Private copy only. Nothing under `C:\Users\Avi\Documents\Default Project`, other work copies, or any `.antt` file was modified. No antt tool was run.

## Result

- Test count before: **125** (125 passed)
- Test count after: **145** (145 passed, 0 failed, 0 errors)
- New test file: `tests/test_frame_restore_provenance.py` with **20** test methods (net +20). Conflicting frozen assertions in two existing test files were updated in place (method counts unchanged).

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0; `tests/last_run.txt` refreshed):

```text
----------------------------------------------------------------------
Ran 145 tests in 0.359s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py`
- `certcheck/checker.py`
- `certcheck/analyzer.py`
- `tests/test_frame_restore_provenance.py` (new)
- `tests/test_certcheck.py` (frozen `unsupported_operand` body updated: `mov rax,rsp` -> `mov eax,esp`)
- `tests/test_hardening.py` (frozen `stack_pointer_escapes_rejected` list updated: `mov rax,rsp` -> `mov rax,rbp`; `mov eax,esp` still covered elsewhere)
- `README.md` (layout/test count, decoder row, matched-restore/spilled-slot rules, rbp fallback, unsupported_operand wording, work-checker5 path)
- `tests/last_run.txt` (refreshed verbose 145-test output)

## Rules added (precise semantics)

### 1. Decoder: `mov reg,rsp` and stack-load destinations (`certcheck/decode.py`)

- 64-bit `mov GPR,rsp` (`89`/`8B` with REX.W, `mod=3`, destination not `rsp`/`rbp`, source `rsp`) now decodes as `LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` — a copy origin equivalent to `lea reg,[rsp+0]` feeding matched restores. It remains Neutral-like for bounds (does not change rsp/rbp).
- 32-bit `mov GPR,esp` still rejects `unsupported_operand` (truncation is not a full stack pointer). `mov GPR,rbp` and ALU/cmov/imul/mulx stack-pointer copies remain `unsupported_operand`.
- Pure stack-memory loads into a GPR now record `StackOp.dest_reg = dest` (e.g. `mov rax,[rsp+8]`, `mov rax,[rbp-8]`, 8/16/32/64 and byte loads into non-spl/bpl). Loads into `rbp` keep `writes_rbp=True` and do not set `dest_reg`. Stack stores already recorded `store_reg`.

### 2. Checker: spilled stack-pointer restore provenance (`_match_frame_restore`, `_match_spilled_origin`, `_match_slot_origin`)

A `NonConstRsp` `mov rsp,reg` (`reg != rsp`) is now additionally matched when, on the same straight-line fall-through segment within the existing 64-instruction lookback:

1. **Reload**: walking backward from `mov rsp,reg` (only Guard, trap `cmp reg,r15; jcc outside` pair, pure stack stores, rbp writes when `reg != rbp`, other `LeaStackAddr` allowed), the first definition of `reg` is a pure read `StackOp` width 8, `dest_reg == reg`, `base in {rsp, rbp}` (`mov reg,[B+d]`). Any other operation (reads, Neutral, rsp write, call, intra-function branch, etc.) aborts the match. `reg == rbp` spilled form is rejected conservatively (existing direct `LeaRbp` / new `MovRbpRsp` direct matches still apply).
2. **Slot store**: scanning backward from the reload, the most recent store to the same slot must be a pure write `StackOp` width 8 with identical `base`, identical `disp`, and `store_reg == reg`. Between that store and the reload:
   - no rsp modification at all (so store/load slot displacements are identical; drift between store and reload rejects as unmatched);
   - no store overlapping the slot (same-base intersection; different-base store is treated as possible alias and rejects);
   - no rbp write when the slot base is `rbp`;
   - no overwrite of `reg` (another `LeaStackAddr` to `reg` aborts);
   - no call/ret/jmp/intra-function jcc/Neutral/other classes.
3. **Stack-pointer origin**: scanning backward from the store, `reg` must have been defined by `LeaStackAddr` (`mov reg,rsp` or `lea reg,[rsp+d0]` / `lea reg,[rbp+d0]`; `lea rbp`, `mov rbp,rsp`, `mov rsp,rbp` when `reg == rbp` as direct candidates) with only:
   - Guard, trap Guard+Jcc pair, pure stack stores, other-register `LeaStackAddr`;
   - rbp writes (only when `reg != rbp`; tracked so an rbp-based origin with any rbp write in between rejects);
   - statically known rsp depth changes: `Push` +8, `Pop` -8 (rejects if `pop reg` clobbers `reg`; `pop rbp` sets rbp-written), `SubRspImm` +imm, `AddRspImm` -imm, `LeaRsp` -disp.
   Allowed between origin and store; everything else aborts.
4. **Arithmetic**:
   - rsp-based origin: effective displacement = `d0 + delta`, where `delta` is the exact static depth change (store-time depth minus origin-time depth) from the origin to the store. New depth at the mov = `current_depth - (d0 + delta)`. Example: `mov rax,rsp; sub rsp,0x28; mov [rsp+0x20],rax; ...; mov rax,[rsp+0x20]; mov rsp,rax` yields disp `0x28` and restores depth `0x28 -> 0`; `lea rax,[rsp-0x18]; sub rsp,0x10; ...` yields disp `-8`.
   - rbp-based origin: requires no rbp write from origin through the mov; returns `("rbp", d0)` and uses the tracked rbp interval at the mov as before (`fp_unknown` if claimed Top).
5. **Incoming branches**: no incoming intra-function branch target (direct jcc/jmp or resolved `jmp [rip+slot]` jump-table target) may lie in `(origin, mov]` (includes store, reload, mov and all intervening pcs).
6. **No store to the slot** after the reload through the mov (checked explicitly; overlapping/different-base store aborts).
7. Unmatched forms still reject: checker `unsupported_rsp`, analyzer `unsupported_dynamic`. Probe/window logic reuses `restores[pc][1]` unchanged (spilled restore deltas automatically participate in P2 window and P3 probe rules as matched restores).

No existing behavior was loosened: a store/load chain with intervening rsp write, slot overwrite, wrong width/reg/base/disp, missing stack-pointer origin, rbp-slot clobber, post-load slot store, or incoming branch remains unmatched.

### 3. Targeted rbp-origin fallbacks (`certcheck/checker.py`, `certcheck/analyzer.py`)

- **`mov rsp,rbp` from `mov rbp,rsp`**: `_match_frame_restore` now accepts an earlier `MovRbpRsp` as a direct origin for `reg == "rbp"`, returning `("rsp", 0, mov_pc)` under the existing straight-line constraints. This is rsp-based, so a certificate claiming rbp Top at the restore no longer fails `fp_unknown` for this shape. Intervening rsp writes still abort.
- **`LeaRspRbp` fallback**: `_match_rbp_lea_origin` scans backward from `lea rsp,[rbp+disp]` (64-instruction lookback) for `lea rbp,[rsp+d]` or `mov rbp,rsp` on the same straight-line segment, allowing only Guard, trap Guard+Jcc pair, pure stack stores, and other `LeaStackAddr` in between (no rsp/rbp writes, calls, memory reads, Neutral, or incoming branch targets in `(origin, lea_rsp]`). Effective displacement is `d + disp` (or `disp` for `mov rbp,rsp`); when claimed rbp is Top, checker and analyzer compute new depth as `rsp_depth - eff`, while a claimed non-Top rbp keeps the existing `rbp_interval - disp` path. P2 window delta for such matched `LeaRspRbp` pcs uses `-eff`; unmatched `LeaRspRbp` with rbp Top still rejects `fp_unknown`.
- Analyzer shares both helpers, passes the fallback map through dataflow transfers and validation, and emits the same claims; existing `LeaStackAddr base=rbp` + rbp-Top certificate behavior was intentionally left unchanged (existing `fp_unknown` test preserved).

## Test coverage added (`tests/test_frame_restore_provenance.py`, 20 methods)

- `TestRestoreProvenanceDecoder` (2): `mov rax,rsp`/`mov r8,rsp`/`mov rax,rsp` 8B form decode as `LeaStackAddr`; 32-bit `mov eax,esp` and `mov rax,rbp` still `unsupported_operand`; stack loads record `dest_reg`; `mov rbp,[rsp]` keeps `writes_rbp` without `dest_reg`.
- `TestSpilledStackPointerRestore` (13): accepts for rsp-slot spill before `sub`, rbp-slot spill, lea-origin with static rsp drift; tampered post-restore depth rejects `interval_inconsistent`; rejects for intervening rsp write, slot overwrite (wrong reg/width), wrong store width, wrong store register, store to slot after load, slot disp mismatch, store without stack-pointer origin, rbp-slot invalidated by rbp write, and incoming branch into provenance (both analyzer and checker).
- `TestRbpOriginTargetedRules` (5): `mov rsp,rbp` from `mov rbp,rsp` accepts with rbp Top manual cert; rejects intervening rsp write; `lea rsp,[rbp+disp]` fallback accepts with rbp Top for `lea rbp` and `mov rbp,rsp` origins; rejects no origin and rbp reset via `mov rbp,[rsp]`.

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Observed current checkout still has `97`; staged copies may have 113/125. For this round:

- Line 6 docstring: `prototype/cert-checker -- 97-test suite, ...` -> `145-test suite` (or replace the current literal in that docstring with 145).
- E7-SUITE expected string: `expected = "Ran 145 tests, OK (exit 0)"`
- E7-SUITE result condition: `"pass" if (ok and n == 145) else "fail"`
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime. `tests/test_certcheck.py` **was modified** this round (updated frozen unsupported-body test), so the expected hash changes automatically at runtime; if a separate manifest pins that hash it must be refreshed for the new copy. No other hardcoded hash was found. `tests/test_frame_restore_provenance.py` is picked up by unittest discover; the eval row references only `test_certcheck.py` for its hash.

## Remaining gaps / deliberate skips

- Spilled-slot provenance is deliberately strict: no rsp modification at all between slot store and reload, same base+disp required, and rbp-based slots cannot tolerate rbp writes. Cross-base slots (`[rbp+d]` store, `[rsp+d]` reload or vice versa even with known rbp-rsp offset), statically drifted store->reload disps (`store_disp - load_disp != 0` via allowed rsp drift), and stores through Neutral/ALU-derived values are not matched; different-base intervening stores conservatively abort as possible aliases.
- `reg == rbp` or `reg == rsp` spilled-slot forms are not matched (only direct `LeaRbp`/`MovRbpRsp` for `mov rsp,rbp`). Direct `mov rsp,[slot]` (`mov_rsp_mem_stack`) remains `unsupported_rsp` without DynEntry.
- `LeaStackAddr` with `base="rbp"` feeding `mov rsp,reg` still requires claimed rbp interval; rbp-Top fallback was applied only to `LeaRspRbp` and `mov rsp,rbp`, to keep the existing `fp_unknown` frozen test intact.
- Analyzer widening remains crude (`rsp_hi -> MAX_PHI`, unstable rbp -> `[0, MAX_PHI]`); register-indirect provenance heuristic unchanged; `ud2`/`syscall` still runtime-only `unsupported_instr`; other x87/MMX/SSE/AVX/leave/ret imm16/far/string/loop forms remain rejected; explicit probe synthesis still only gathers rsp-based consecutive touch stores (checker validates rbp touches when supplied).
