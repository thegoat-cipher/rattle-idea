# cert-checker rbp-Top gap fallback + neutral integer codegen ops (2026-12-26)

Working copy: `D:\rq1-work\work-checker8\prototype\cert-checker` (copied from
`D:\rq1-work\work-checker7\prototype\cert-checker`, excluding `__pycache__` and `out`).
Private copy only. Nothing under `C:\Users\Avi\Documents\Default Project`, other work copies,
eval, or any `.antt` file was modified. No `antt` tool was run.

## Result

- Test count before: **195** (195 passed, 0 failed, 0 errors).
- Test count after: **218** (218 passed, 0 failed, 0 errors).
- New test file: `tests/test_rbp_fallback_ops.py` with **23** test methods (net +23).
- Minimal frozen assertion updated in one existing file (method count unchanged):
  - `tests/test_pointer_arith.py`, `TestRbpCopyProvenance.test_mov_rbp_direct_restore_known_and_top`:
    the manual certificate claiming rbp Top everywhere for
    `mov rbp,rsp; mov rax,rbp; mov rsp,rax; ret` now **accepts** via the in-block
    `mov rbp,rsp` gap fallback (`rbp = rsp + 0`), so `assertReject(..., "fp_unknown")`
    was changed to `assertAccept(...)` and the comment updated. The same test's
    no-origin body (`mov rax,rbp; mov rsp,rax; ret`) still rejects `fp_unknown`.
- `tests/test_certcheck.py` was **not modified**: sha256
  `b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`, identical to
  work-checker7, so that hash is unchanged.
- Other modified test hash: `tests/test_pointer_arith.py` sha256
  `b18599b62aa9caa7008b65e47e026277f293d248b1bc82fada769991eae621b2`.
  New `tests/test_rbp_fallback_ops.py` sha256
  `260c610c18d12bdf349aabb3713b832dc7c2e288271440fccc2a399de619ea13`.

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0;
`tests/last_run.txt` refreshed):

```text
----------------------------------------------------------------------
Ran 218 tests in 0.428s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py` — `90–97` xchg accumulator forms with REX.B/66/REX.W and
  `dest_reg`/`extra_writes` metadata; `98`/`99`/`9F` GPR-write metadata; `9B` wait
  Neutral; `66` allowed on `90–99`; bare `F3 90` pause only (REX-prefixed `F3 90`
  rejected); docstring updated.
- `certcheck/checker.py` — `_FuncState.rbp_gaps`; `_check_access(..., rbp_gap=...)`
  rbp-Top gap fallback; fallback in matched `NonConstRsp` restores; rbp gap passed to
  StackOp/LeaAccess/CallInd/JmpInd access checks and probe-witness rbp touch checks;
  P2 window delta for rbp-base restores uses `-(gap + disp)`.
- `certcheck/analyzer.py` — same rbp-Top gap fallback in validation for lea accesses,
  direct StackOps, `call [rbp+disp]`, and matched restores; `_transfer_out` accepts
  `rbp_gap` and resolves rbp-Top matched restores through it; dataflow calls pass
  `rbp_gaps[idx]`; docstring updated.
- `tests/test_rbp_fallback_ops.py` (new, 23 tests).
- `tests/test_pointer_arith.py` (one frozen `fp_unknown` assertion changed to accept,
  documented above).
- `tests/last_run.txt` (refreshed verbose 218-test output).
- `README.md` (working-dir path, layout/test count, decoder table rows/invariants,
  rbp-Top gap fallback rules, window delta note, rejected runtime forms).

No other file in the copy differs from work-checker7 (generated `__pycache__` removed).

## Rules added (precise semantics)

### 1. rbp-Top gap fallback (checker + analyzer)

The existing `_rbp_gap_map` tracks `gap = rbp - rsp` per instruction entry on straight-line
fall-through: set exactly by `mov rbp,rsp` (0), `lea rbp,[rsp+d]` (d), `lea rsp,[rbp+disp]`
(`-disp`); adjusted through exact rsp changes (push +8, pop -8, sub rsp +imm, add rsp -imm,
`lea rsp` -disp); reset to unknown at function entry, incoming intra-function branch targets
(including resolved jump-table targets), `OtherRbpWrite`, `StackOp.writes_rbp`, `pop rbp/rsp`,
`NonConstRsp`, calls, `ret`, and `jmp`. When `gap` is known at a pc, `rbp = rsp + gap` on that
segment.

- **Checker `_check_access`** gained optional `rbp_gap: Optional[int] = None`. For `base ==
  "rbp"`:
  - if the claimed rbp interval is known: existing behavior unchanged (`loD = rbp_lo - disp`,
    `hiD = rbp_hi - disp`, no red-zone check);
  - if rbp is Top and `rbp_gap` is None: reject `fp_unknown` as before;
  - if rbp is Top and `rbp_gap` is known: effective rsp displacement `eff = rbp_gap + disp`,
    `loD = p.lo - eff`, `hiD = p.hi - eff`, and the normal store rule (`_store_access_ok`),
    `frame_bound`, and `red_zone_call` (`eff < 0` in a function with a call) apply as for an
    rsp-based access.
  - Applied to direct rbp `StackOp` accesses, resolved rbp-based `LeaStackAddr` accesses,
    `call/jmp [rbp+disp]` memory operands, and probe-witness rbp touch stores (touch depth
    computed from `qp.lo/hi - (gap + disp)` when rbp is Top).
- **Checker matched `mov rsp,reg` restores** (`NonConstRsp` with `restores[pc]`): when the
  matched origin base is `rbp` and claimed rbp is Top, use `gap = rbp_gaps[idx]`; if `gap` is
  None reject `fp_unknown`; otherwise `eff = gap + disp` and new depth `[lo - eff, hi - eff]`
  (with existing `rsp_underflow` / `interval_overflow` checks). Known-rbp restores still use
  the rbp interval. Unmatched rbp Top restores still reject `fp_unknown`.
- **Checker P2 window**: for a matched `NonConstRsp` restore with base `rbp`, the lowering
  delta is now `-(gap + disp)` (rsp-base remains `-disp`); if the gap is unknown the delta is
  0 (such a restore is rejected `fp_unknown` anyway unless rbp is known, and known rbp implies
  a tracked gap). `_static_drop_amount` for P3 probes is unchanged (`-disp` for matched
  restores) to preserve the existing explicit-probe interpretation/test.
- **Analyzer**: validation uses the same gap fallback for rbp-based lea accesses, direct rbp
  `StackOp`s, `call [rbp+disp]` operands, and matched rbp-based restores (including
  `red_zone_call` for effective negative rsp displacement on lea/StackOp accesses).
  `_transfer_out(..., rbp_gap=...)` resolves rbp-Top matched restores through `gap + disp` so
  dataflow and completion claims match the checker; both phase-1 and phase-2 calls pass
  `rbp_gaps[idx]`. Unmatched rbp Top still fails `fp_unknown`.
- **Existing frozen test conflict**: only
  `test_pointer_arith.TestRbpCopyProvenance.test_mov_rbp_direct_restore_known_and_top`'s
  manual rbp-Top certificate for a body with `mov rbp,rsp` changed from reject to accept.
  Other `fp_unknown` tests (no origin, gap reset by `pop rbp`/rbp write/incoming target) still
  reject unchanged.

### 2. Decoder neutral/additional integer instructions (`certcheck/decode.py`)

- **`90–97` xchg accumulator forms** (previously only bare `90` was Neutral and `91–97` were
  undecoded):
  - `rd = (op - 0x90) | (8 if rex.B else 0)`; `w` is 16-bit for `66` without `REX.W`, else
    64-bit with `REX.W`, else 32-bit.
  - `rd == 0` (bare `90`, `48 90`, `66 90`, `40 90`): `Neutral` nop, no writes.
  - `rd == 4` (`rsp`): `NonConstRsp(form="xchg_rsp", extra_writes=("rax",))` (covers
    `94`, `48 94`, `66 94`; 32/16-bit forms still write/zero-extend rax).
  - `rd == 5` (`rbp`): `OtherRbpWrite(extra_writes=("rax",))` (`95`, `48 95`, `66 95`).
  - other `rd`: `Neutral(dest_reg="rax", extra_writes=(REGS[rd],))` — both operands written
    (`91–97`, `REX.B` forms such as `41 90`/`49 90` → r8, `41 94` → r12, `41 95` → r13,
    `66 41 90` → r8w).
  - `66` is allowed on `90–97` (16-bit xchg forms).
  - Bare `F3 90` (no REX prefix) remains `pause` Neutral; `F3` + REX + `90` is rejected
    `unsupported_instr` rather than treated as pause.
- **`98` cbw/cwde/cdqe** (`66 98`, `98`, `48 98`): `Neutral(dest_reg="rax")` (writes
  ax/eax/rax; canonical rax). `66` allowed.
- **`99` cwd/cdq/cqo** (`66 99`, `99`, `48 99`): `Neutral(dest_reg="rdx")` (writes
  dx/edx/rdx; rax is read only). `66` allowed.
- **`9F` lahf**: `Neutral(dest_reg="rax")` (writes ah; canonical rax).
- **`9B` wait/fwait**: `Neutral` (no GPR/memory/stack write).
- **`9E` sahf, `F5` cmc, `F8` clc, `F9` stc, `FC` cld, `FD` std**: `Neutral` no GPR write.
- **Already supported, now covered by tests**: `F3 0F 1E FA` endbr64 Neutral; `0F 1F /0`
  multi-byte nop Neutral (including `66`/REX forms).
- **Still rejected**: `0F 05` syscall, `0F 0B` ud2, `F4` hlt, `CC` int3, `CD` int,
  `0F 31` rdtsc, `0F A2` cpuid, `E4–E7` in/out, `C9` leave (unsupported_instr/decode as
  before; never Neutral).

### 3. `leave` handling — skipped

`leave` (`C9`) remains `unsupported_instr`. Implementing it soundly requires resolving
`rsp := rbp; pop rbp` against the rbp interval, the P2 window delta (`-(gap + 8)`), and P3
explicit-probe drop/witness synthesis when rbp is below rsp; the interaction with gap-map
resets at incoming targets and probe synthesis was judged too risky for this round. It is
listed as a remaining gap.

## Test coverage added (`tests/test_rbp_fallback_ops.py`, 23 methods)

- `TestRbpGapFallbackAccess` (9): `lea rbp,[rsp-8]` origin + rbp-based `LeaStackAddr` access
  with manual rbp Top accepts; `mov rbp,rsp` origin accepts; above-entry rbp access rejects
  `access_above_entry` (lea and direct StackOp, analyzer + manual rbp Top); direct rbp StackOp
  store/load with rbp Top fallback accepts (bound 40 / 24); no-origin rbp access/StackOp still
  rejects `fp_unknown`; incoming branch target resets gap and rejects; rbp write resets gap and
  rejects; rewrite `mov rbp,rsp` after `lea rbp` uses new gap 0; analyzer rbp-Top fallback via
  `lea rbp,[rsp+8]` (rbp above entry) load accepts / store rejects.
- `TestRbpGapFallbackRestore` (6): direct rbp restore with rbp Top accepts; nonzero effective
  disp (`lea rax,[rbp+0]` → depth 8 then `add rsp,8`) accepts and `lea rax,[rbp+0x10]` rejects
  `rsp_underflow`; spilled rbp-origin restore with rbp Top accepts (gap 40, depth 0); rbp-slot
  spilled restore with rbp Top accepts; spilled rbp origin with gap reset by incoming target
  rejects `unsupported_dynamic`/`unsupported_rsp`; no-origin rbp restore and gap-reset restore
  reject `fp_unknown`.
- `TestNeutralDecoderOps` (4): `98/99/9F` dest metadata and `9E/9B/F5/F8/F9/FC/FD` no-write
  Neutral; `90–97` xchg metadata (nop, 32/64/16-bit, REX.B extended regs, rsp/rbp classes);
  endbr64/multi-byte nop metadata; privileged/runtime/leave/`F3+REX+90` still rejected.
- `TestNeutralProvenanceInvalidation` (4): `cdq/cqo/cwd` clobber rdx provenance (baseline
  above-entry reject, post-op accept); `cdqe/cwde/cbw/lahf` clobber rax provenance; `xchg`
  writes both operands (64-bit, 32-bit, only-rax, only-rcx, `xchg rax,r8`); `wait`/flags/
  nop/endbr64 preserve rax provenance (still reject above-entry).

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Current count is 218; eval copies may still carry 97/113/125/145/168/195. For this round:

- Line 6 docstring: replace the `prototype/cert-checker -- <old>-test suite` literal with
  `218-test suite` (or update the current count literal in that docstring to 218).
- E7-SUITE expected string: `expected = "Ran 218 tests, OK (exit 0)"`.
- E7-SUITE result condition: `"pass" if (ok and n == 218) else "fail"`.
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime.
  `tests/test_certcheck.py` was **not modified** this round, so its hash is unchanged
  (`b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`); no refresh is
  required for that hash. Modified existing test file is `tests/test_pointer_arith.py`
  (`b18599b62aa9caa7008b65e47e026277f293d248b1bc82fada769991eae621b2`); if any external
  manifest pins that hash, refresh it. New file `tests/test_rbp_fallback_ops.py` is discovered
  automatically by `python -m unittest discover -s tests`; the eval row only hashes
  `test_certcheck.py`.

## Remaining gaps / deliberate skips

- `leave` (`C9`) remains `unsupported_instr` (see above).
- rbp-Top gap fallback is straight-line only: gap is reset at incoming branch targets, calls,
  returns/jumps, unknown rsp writes, and rbp writes without a known gap; no join/loop
  propagation. `_rbp_gap_map` also resets on `NonConstRsp` (including matched restores), so a
  subsequent rbp-based access with rbp Top after a matched restore still rejects `fp_unknown`
  unless rbp is claimed/tracked.
- P3 explicit-probe drop amount for matched restores still uses `-disp` (existing
  interpretation, preserved by the frozen `test_explicit_rbp_based_matched_restore_probe_accepts`
  test); the P2 window delta for rbp-base restores now uses `-(gap + disp)`. A large rbp-based
  restore whose gap shifts the true drop across the 4096 probe gap can therefore still be
  under-counted by P3.
- `_static_drop_amount` does not treat `leave` (unsupported) or other future lowering forms.
- Decoder neutral forms added are limited to the listed integer forms; x87/MMX/SSE/AVX forms
  outside the existing table, `ret imm16`, far/string/loop forms, `in`/`out`/`rdtsc`/`cpuid`
  and other privileged/runtime forms remain rejected.
- Pointer arithmetic provenance remains limited to exact 64-bit static self adjustments and
  pure 64-bit reg-reg mov copies; 32/16/8-bit arithmetic, reg-reg/shift/imul/xor, and
  memory-source ALU end provenance as before. Spilled-slot matching between store and reload
  still rejects unknown Neutral operations; probe witness synthesis still gathers only
  rsp-based consecutive `StackOp` touch stores.
- Analyzer widening remains crude (`rsp_hi -> MAX_PHI`, unstable rbp -> `[0, MAX_PHI]`);
  register-indirect provenance heuristic unchanged.
