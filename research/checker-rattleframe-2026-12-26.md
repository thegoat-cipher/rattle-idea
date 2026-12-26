# cert-checker Rattle frame-shape support (2026-12-26)

Working copy: `D:\rq1-work\work-checker3\prototype\cert-checker`
Nothing under `C:\Users\Avi\Documents\Default Project` was modified.

## Result

- Test count before: **97** (97 passed)
- Test count after: **113** (113 passed, 0 failed, 0 errors)
- New test file: `tests/test_rattle_frame.py` with **16** new test methods (net +16 tests; several old frozen-gap assertions were updated in place).

Exact unittest tail (captured from `python -m unittest discover -s tests`, exit 0):

```text
----------------------------------------------------------------------
Ran 113 tests in 0.372s

OK
```

(`unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py`
- `certcheck/checker.py`
- `certcheck/analyzer.py`
- `tests/test_rattle_frame.py` (new)
- `tests/test_certcheck.py` (updated conflicting frozen assertions)
- `tests/test_hardening.py` (updated conflicting frozen assertions + backend-shaped analyzer expectation)
- `README.md` (decoder table, access-save rule, dynamic/frame-restore rule, analyzer rbp note, test count)

## Rules added (precise semantics)

### 1. Decoder: `LeaStackAddr`

- `lea GPR,[rsp+disp]` and `lea GPR,[rbp+disp]` where the destination is not `rsp`/`rbp` now decode as class `LeaStackAddr` with `base="rsp"|"rbp"`, `imm=disp`, `dest_reg=GPR`.
- `lea rsp,[rsp+disp]` remains `LeaRsp`; `lea rsp,[rbp+disp]` remains `LeaRspRbp`; `lea rbp,[rsp+disp]` remains `LeaRbp`; `lea rbp,[rbp+disp]` remains `OtherRbpWrite`.
- `LeaStackAddr` itself does not change rsp/rbp; it only feeds matched `mov rsp,reg` typing (below). It remains Neutral-like for stack-bound checking, so arbitrary later memory operands based on that GPR are not tracked as stack accesses (see remaining gaps).
- Memory stores now record `store_reg` (the GPR source) on `StackOp`.

### 2. Decoder: non-VEX `movaps` / `movapd`

- `0F 28 /r` = movaps load, `0F 29 /r` = movaps store; optional `66` = movapd. Width 16.
- Stack base (`rsp`/`rbp`) yields `StackOp` read (`28`) / write (`29`); register-register and non-stack bases yield `Neutral`.
- `F0` (LOCK), `F2`, `F3` prefixes on `0F 28/29` reject `unsupported_instr`.

### 3. Decoder/checker: `ud2` and `syscall` scope

- `0F 0B` (`ud2`) and `0F 05` (`syscall`) remain rejected as `unsupported_instr` with an explicit runtime-only detail.
- They are never decoded as `Neutral`. Runtime/panic code containing them requires a separate runtime-only category outside the certified user-code subset; existing tests for both are preserved and a new explicit test asserts the detail.

### 4. Checker: stack store rule and above-entry frame save

`_store_access_ok(is_write, is_read, width, loD, hiD, store_reg)`:

- Reads are unchanged: above-entry loads remain allowed subject to the existing frame bound.
- A store is admitted only if either:
  1. `loD >= 8`: the abstract access interval `[loD, hiD+width)` starts at or below depth 8, so it lies entirely below the entry return-address slot `[0,8)`; or
  2. `hiD + width <= 0` AND `is_write and not is_read` AND `width == 8` AND `store_reg in {rbp, rbx, r12, r13, r14, r15}`. This is the above-entry frame save shape (`mov [rsp+8],rbp` at depth 0 has `loD=hiD=-8`, `hiD+8=0`).
- Otherwise the store rejects `access_above_entry`.
- Consequences:
  - `mov [rsp+8],rbp`, `mov [rsp+16],rbx` at depth 0 accept.
  - `mov [rsp+8],rdi` rejects (non-callee-saved source).
  - `mov [rsp+8],ebp` rejects (width 4).
  - `mov [rsp+4],rbp` rejects (above-entry but `hiD+8 > 0`, crosses the return-slot boundary).
  - `mov [rsp],rbp` at depth 0 now rejects (old rule only checked `hiD < 0`; new `loD >= 8` check protects the return-address slot `[0,8)`).
  - Existing below-entry writes such as `mov [rsp-8],rbp` at depth 0 (`loD=8`) and realistic `movups [rsp+0x38],xmm0` at depth 64 (`loD=8`) still accept.
- `frame_bound` math is unchanged (`max(0, hiD + width) <= frame_bound`), so above-entry saves contribute bound 0.

### 5. Checker: matched `mov rsp,reg` frame restore (no DynEntry required)

`_match_frame_restore(instrs, idx, entry, size, incoming)` matches a `NonConstRsp` with `form="mov_rsp_reg"`, `reg != "rsp"` to an earlier `LeaStackAddr` (`dest_reg == reg`, `base` rsp or rbp) on the same straight-line fall-through segment, or for `reg == "rbp"` to an earlier `LeaRbp` (`lea rbp,[rsp+disp]`).

Conservative match conditions:

- Backward lookback is capped at 64 instructions; `Neutral` and all classes not listed below abort the match.
- No incoming intra-function branch target (direct jcc/jmp or resolved `jmp [rip+slot]` jump-table target) may lie in `(lea.pc, mov.pc]`.
- Only these intervening instructions are allowed: `Guard`; a `Jcc` whose target is outside the function and immediately preceded (contiguous) by a `Guard`; a pure stack store `StackOp` (`is_write and not is_read`); `LeaRbp` / `MovRbpRsp` / `OtherRbpWrite` when `reg != "rbp"`; another `LeaStackAddr` with `dest_reg != reg`.
- Any call, rsp-modifying instruction, `Ret`, jmp, intra-function `Jcc`, memory-reading StackOp, or register-writing instruction aborts the match.
- If the defining `LeaStackAddr` uses `base="rbp"`, any intervening rbp write (`LeaRbp`/`MovRbpRsp`/`OtherRbpWrite`) aborts the match.
- For `reg == "rbp"`, any intervening rbp write aborts; candidate `LeaRbp` returns effective `base="rsp"`.

Typing when matched:

- Base `rsp`: `out = [lo - disp, hi - disp]`.
- Base `rbp`: requires the tracked rbp interval at the mov (`fp_unknown` if Top); `out = [rbp_lo - disp, rbp_hi - disp]`.
- Negative new depth rejects `rsp_underflow`; upper depth above `MAX_PHI` rejects `interval_overflow`.
- No `DynEntry` is needed. If a `DynEntry` is also listed at the same pc, the existing DynEntry witness rules take precedence (literal/rodata).
- Unmatched `mov rsp,reg` still rejects `unsupported_rsp` (preserves existing tests such as plain `mov rsp,rax`, `mov rsp,rbp`, test-first guard shape without a defining `lea`).

Trap-guard and window integration:

- `cmp reg,r15; jcc outside` (test-first guard) accepts a `mov rsp,reg` later on the fall-through segment if it is matched to a `lea reg,[rsp/rbp+disp]` whose pc precedes the `Guard` pc; the previous immediate-next `mov rsp,reg` legacy shape remains accepted for the existing test.
- P2 window (`_check_window`) counts a matched restore's delta as `-disp` when no guard reset applies, and places `s := 0` at a matched `mov rsp,reg` following a matching checked guard whose defining `lea` precedes the guard. A guarded frame above `RESERVE` therefore accepts with `w_max=0`; the same unguarded frame rejects `window_exceeded`.
- `lea rsp,[rbp+disp]` continues to use the tracked rbp interval (`LeaRspRbp`): new depth = `rbp_depth - disp`; negative depth rejects `rsp_underflow`, rbp Top rejects `fp_unknown`.

### 6. Analyzer rbp tracking and matched restore support

- Analyzer state is now `(rsp_lo, rsp_hi, rbp_interval_or_None)` where rbp `None` is Top; joins are interval joins for both rsp and rbp, widening after 64 updates remains crude (`rsp_hi -> MAX_PHI`; unstable rbp -> `[0, MAX_PHI]`).
- `MovRbpRsp` sets rbp to current rsp interval; `LeaRbp` sets rbp to `[lo-disp, hi-disp]` unless negative or above `MAX_PHI` (then Top); `Pop rbp`, `StackOp` with `writes_rbp`, and `OtherRbpWrite` reset rbp to Top.
- PcEntries emit `rbp_lo/rbp_hi` while rbp is non-Top; entry remains rbp Top. `frame_bound` phi includes claimed rbp upper bounds.
- Matched `mov rsp,reg` restores use the same shared matcher and are typed like `LeaRsp` / `LeaRspRbp` during dataflow and validation; unmatched `NonConstRsp` still raises `unsupported_dynamic`.
- `LeaStackAddr` is handled as fall-through in CFG successors and analyzer validation.
- Analyzer applies the same `_store_access_ok` store rule and rbp-based access bounds as the checker.

## Updating `prototype/eval/eval/run_eval.py` (NOT edited)

The actual path in this checkout is `prototype/eval/eval/run_eval.py`.

Exact required E7-SUITE changes:

- Line 446: change
  `expected = "Ran 97 tests, OK (exit 0)"`
  to
  `expected = "Ran 113 tests, OK (exit 0)"`
- Line 450: change
  `"pass" if (ok and n == 97) else "fail", artifact_hash,`
  to
  `"pass" if (ok and n == 113) else "fail", artifact_hash,`
- Line 6 docstring comment: update `97-test suite` to `113-test suite` for consistency (non-functional).
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime; because `tests/test_certcheck.py` changed, that hash changes automatically. No hardcoded hash was found requiring manual update. The new test file `tests/test_rattle_frame.py` is picked up by `python -m unittest discover -s tests`; the eval row description/hash only references `test_certcheck.py`, so no other manifest edit is needed for the count.

## Known remaining gaps

- `ud2` / `syscall` remain outside the certified user subset (`unsupported_instr`); raw Rattle runtime/panic functions still cannot be certified without a separate runtime-only scope/category.
- Matched restore provenance only recognizes `lea reg,[rsp/rbp+disp]` in the same straight-line block within 64 instructions. It does not verify saved stack pointers loaded from memory (`mov reg,[slot]; mov rsp,reg`), `mov reg,rsp` copies (`unsupported_operand`), or values flowing through `Neutral` instructions.
- `LeaStackAddr` is accepted as a Neutral-like stack-address computation; subsequent memory accesses through that GPR are still ignored for stack bounds (`base="other"`). Only rsp-based, rbp-based, and matched `mov rsp,reg` uses are constrained.
- `lea rsp,[rbp+disp]` still requires a concrete rbp interval (`fp_unknown` if rbp Top); no DynEntry fallback exists for rbp-Top teardown.
- Above-entry saves are narrowly scoped to 8-byte pure stores of callee-saved GPRs wholly above the return slot; above-entry stores of other registers, partial widths, or touching depths `0..7` remain rejected.
- Explicit probe synthesis/checking (`probe_policy="explicit"`) still recognizes large drops only for `SubRspImm` / `LeaRsp`, not matched `lea+mov rsp,reg` drops >= 4096.
- Analyzer widening is still crude; the register-indirect provenance heuristic is unchanged; intra-function jump-table CFG edges are still not synthesized by the analyzer (checker handles resolved `jmp [rip+slot]` targets when the certificate supplies them).
- Other Rattle/x86 forms outside the subset remain rejected as before (for example x87/MMX, unknown SSE/AVX/VEX, `leave`, `ret imm16`, far/string/loop ops, `pop r/m`).
