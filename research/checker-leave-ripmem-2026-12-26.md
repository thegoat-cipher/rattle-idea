# cert-checker leave (C9) + RIP-relative/absolute memory metadata + push/pop r/m64 (2026-12-26)

Working copy: `D:\rq1-work\work-checker9\prototype\cert-checker` (copied from
`D:\rq1-work\work-checker8\prototype\cert-checker`, excluding `__pycache__` and `out`).
Private copy only. Nothing under `C:\Users\Avi\Documents\Default Project`, other work copies,
eval, or any `.antt` file was modified. No `antt` tool was run.

## Result

- Test count before: **218** (218 passed, 0 failed, 0 errors).
- Test count after: **248** (248 passed, 0 failed, 0 errors).
- New test file: `tests/test_leave_ripmem.py` with **30** test methods (net +30).
- `tests/test_certcheck.py` **hash changed** because two frozen `leave` assertions directly
  conflicted with the new `Leave` class (both method counts unchanged):
  - `TestExtraRejects.test_R_unsupported_instr_and_decode`: the `c9` (`leave`) entry was
    replaced with `c8 00 00 00` (`enter`, still `unsupported_instr`).
  - `TestExtraRejects.test_R_unsupported_instr_before_pc_mismatch`: body changed from `c9`
    to `c2 08 00` (`ret imm16`, still `unsupported_instr`).
  - Old sha256: `b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`.
  - New sha256: `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`.
- `tests/test_rbp_fallback_ops.py` also changed (one frozen rejection-list entry):
  `TestNeutralDecoderOps.test_privileged_runtime_forms_still_rejected` replaced `c9` with
  `c8` (`enter`, still rejected). Old sha256
  `260c610c18d12bdf349aabb3713b832dc7c2e288271440fccc2a399de619ea13`, new sha256
  `f91d3265ab04385393ed135ca71b07237d592acc42dbeb274d90fdef4bd48e67`.
- New `tests/test_leave_ripmem.py` sha256
  `d30005fb7bc0a36bf0b7fab85d880ffb1b31a2de31ad5ab551a2d06c52f7c1e5`.

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0;
`tests/last_run.txt` refreshed):

```text
----------------------------------------------------------------------
Ran 248 tests in 0.709s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py` — explicit `Leave` class for `C9`; `_modrm` records
  `mem_kind="mem_rip"` for RIP-relative and `mem_kind="abs"` for SIB no-base/no-index
  absolute operands; `_other_mem` / `_mem_load_to` attach `mem_kind`/`rip_disp`/`disp`/
  `width`/`is_read`/`is_write`/`dest_reg`/`store_reg` to RIP-relative and absolute
  non-branch memory forms (including `OtherRbpWrite` loads into rbp); `FF /6` memory
  `push r/m64` and `8F /0` `pop r/m64` (register and memory) decoded with stack/memory
  metadata; docstring updated.
- `certcheck/checker.py` — `_written_gprs` Leave writes rsp/rbp; `_rbp_gap_map` resets gap
  at Leave; `_resolve_lea_accesses` clears all provenance at Leave; `_match_slot_origin` /
  `_match_spilled_origin` abort on memory `Pop` (`reg is None`); `_check_function` Leave
  transfer, memory `Push` source read check, memory `Pop` destination store check;
  `_cfg_successors` Leave fallthrough; `_check_window` Leave drop accounting;
  `_leave_drop_amount` helper; `_check_probes` / `_check_probe_witness` accept Leave as a
  static lowering with the same drop amount.
- `certcheck/analyzer.py` — `_transfer_out` Leave transfer; `_func_successors` Leave
  fallthrough; validation for Leave, memory `Push` source reads, memory `Pop` destination
  stores; explicit probe synthesis for Leave; docstring updated.
- `tests/test_leave_ripmem.py` (new, 30 tests).
- `tests/test_certcheck.py` (two frozen `leave` assertions replaced, documented above).
- `tests/test_rbp_fallback_ops.py` (one frozen `c9` rejection entry replaced with `c8`).
- `tests/last_run.txt` (refreshed verbose 248-test output).
- `README.md` (working-dir path, layout/test count, decoder table rows/invariants, Leave
  semantics, push/pop r/m64 memory rules, P2/P3/analyzer notes).

No other file in the copy differs from work-checker8 (generated `__pycache__` removed).

## Rules added (precise semantics)

### 1. `leave` (C9) — explicit `Leave` class

Decoder: bare `C9` (and REX-prefixed `48 C9`) decodes as `Instr(cls="Leave", length=1/2)`;
`66 C9`, `F0 C9`, `F2 C9`, `F3 C9` remain `unsupported_instr` via the existing prefix gates.
`C9` was removed from the rejected opcode list.

Transfer (checker `_check_function` and analyzer `_transfer_out` / validation):

- **Depth convention note:** the checker/analyzer depth is `entry_rsp - rsp` (push `+8`,
  pop `-8`). `leave = mov rsp,rbp; pop rbp` sets `rsp = rbp + 8`, so the new depth is
  `rbp_depth - 8` (the task text's "+8" is the rsp address increase; under the checker's
  depth convention pop raises rsp and subtracts 8 from depth). The return address is at
  `rbp + 8`, i.e. at the post-leave rsp.
- **Known rbp interval `[rbp_lo, rbp_hi]`:** new depth interval is
  `[rbp_lo - 8, rbp_hi - 8]`; non-singleton intervals use the interval bounds directly
  (conservative, no guessing). rbp resets to Top.
- **rbp Top with known in-block rbp-rsp gap at the leave pc** (`_rbp_gap_map`):
  `rbp_depth = rsp_depth - gap`, so new depth is `[lo - gap - 8, hi - gap - 8]`.
- **rbp Top without gap:** reject `fp_unknown` (checker and analyzer).
- **Saved-rbp read at `[rbp]`:** requires `rbp_lo >= 8` (`rsp_underflow`) and
  `rbp_hi + 8 <= frame_bound` (`frame_bound`); `rbp_hi - 8 > MAX_PHI` rejects
  `interval_overflow` (defensive; claimed rbp_hi is already bounded by frame_bound).
- **State invalidation:** `_rbp_gap_map` resets gap to None at Leave; `_resolve_lea_accesses`
  clears all rsp/rbp lea-derived provenance at Leave; `_written_gprs` reports rsp/rbp;
  restore/spilled-slot matchers abort at Leave (default unknown-instruction rejection).
- **P2 window:** Leave adds `-(gap) - 8` when the gap is known, else the conservative
  maximum lowering `(rbp_hi - 8) - lo` when only the claimed rbp interval is known, else 0
  (leave rejects `fp_unknown` in that case). `out_s > reserve` rejects `window_exceeded`.
- **P3 explicit probes:** `_leave_drop_amount` returns the same drop amount. A Leave with
  drop `>= 4096` requires a `ProbeWitness` at the leave pc (`probe_missing`); the witness
  is validated like other static lowerings (consecutive preceding stack stores, `ks` gaps,
  touch depth implied by the claimed state). The analyzer synthesizes Leave probe witnesses
  from consecutive preceding rsp-based `StackOp` stores, like matched restores. A Leave
  drop `< 4096` needs no witness.

### 2. RIP-relative and absolute non-branch memory metadata

- `_modrm` now records `mem_kind="mem_rip"` for ModRM `mod=0, rm=5` (RIP-relative) and
  `mem_kind="abs"` for SIB `base=5, mod=0` with no index register (absolute `[disp32]`);
  indexed no-base SIB (`[index*scale+disp32]`) keeps `base_reg=None, mem_kind=None`.
- `_other_mem` emits `Neutral` with `base_reg=None`, `mem_kind="mem_rip"` (plus `rip_disp`
  and `disp`) or `mem_kind="abs"` (plus `disp`), and the normal `width`/`is_read`/
  `is_write`/`dest_reg`/`store_reg`/`extra_writes` metadata. `_mem_load_to` emits the same
  for RIP/absolute loads into GPRs; loads into rbp remain `OtherRbpWrite` (rbp := Top) but
  now carry `mem_kind`/`rip_disp`/`disp`/`width`/`is_read`.
- Covered forms include `mov reg,[rip+disp]`, `mov [rip+disp],reg`, `mov [rip+disp],imm`,
  `cmp [rip+disp],imm`, `add/sub/... reg,[rip+disp]`, `add [rip+disp],reg`, `test`,
  `movzx/movsx/movsxd`, `imul`, `cmovcc`, `setcc`, `bt/bts/btc`, `cmpxchg/xadd`,
  `mul/div`, SSE and VEX memory forms, and the corresponding absolute `[disp32]` forms.
- These are not stack accesses: `base_reg=None` so `_resolve_lea_accesses` never treats
  them as stack accesses; stack bounds are unaffected. GPR-writing loads record `dest_reg`
  (provenance invalidation); pure stores/ALU-memory-destination/cmp/test do not write GPRs
  (provenance preserved); `extra_writes` still records implicit writes (xchg/cmpxchg/xadd/
  mul/div).
- Branch RIP-relative handling is unchanged: `FF /2`/`FF /4` `call/jmp [rip+disp]` remain
  `CallInd`/`JmpInd` with `mem_kind="mem_rip"`; `mov rsp,[rip+disp]` remains
  `NonConstRsp` form `mov_rsp_mem_rip`; `CallRel`/`JmpRel` unchanged.

### 3. `push`/`pop` r/m64 forms

- `push imm8` (`6A`) and `push imm32` (`68`) were already `Push`; `FF /6` register form was
  already `Push`. `FF /6` memory form now decodes as `Push` with `base`/`disp`/`width=8`/
  `is_read=True`/`mem_kind` (`mem_stack`, `mem_rip`, `abs`, `mem_other`; `base_reg` for
  register-based other memory). `66 FF /6` remains `unsupported_instr`.
- `8F /0` now decodes `pop r/m64`: register form `Pop(reg=...)` (`8F C4` pop rsp →
  `NonConstRsp` form `pop_rsp`; `8F C5` pop rbp → `Pop(reg="rbp")` resets rbp Top);
  memory form `Pop` with `base`/`disp`/`width=8`/`is_write=True`/`mem_kind` (`mem_stack`,
  `mem_rip`, `abs`, `mem_other`; `base_reg` for register-based other memory). `8F /1–/7`
  rejects `decode`; `66/F0/F2/F3 8F` reject `unsupported_instr`.
- Checker/analyzer semantics:
  - `Push` depth `+8`, frame bound `hi+16`; a stack-based memory source (`[rsp+disp]` or
    `[rbp+disp]`) is checked as an 8-byte read at the pre-push state: bounds, `frame_bound`,
    `red_zone_call` for negative rsp displacement / negative effective rbp displacement in
    a function with a call, and `fp_unknown` for rbp Top without gap (gap fallback applies).
    Non-stack memory sources do not affect stack bounds.
  - `Pop` depth `-8`, requires `lo >= 8` and `hi + 8 <= frame_bound`; `pop rbp` resets rbp
    Top; destination GPR writes invalidate provenance. A stack-based memory destination is
    checked as an 8-byte store at the post-pop state: rsp-based operands use the incremented
    rsp (`lo-8, hi-8`), rbp-based operands use the unchanged rbp interval or in-block gap;
    normal store rule (`access_above_entry`), `frame_bound`, `red_zone_call`, and rbp-Top
    gap fallback apply. Non-stack memory destinations do not affect stack bounds.
  - `_rbp_gap_map` adjusts gap through Push/Pop as before (memory Pop has `reg=None`, so gap
    decreases by 8); `_resolve_lea_accesses` tracks rsp provenance drift and invalidates
    register destinations; window pass uses Push `+8` / Pop `-8`.
  - Memory `Pop` (`reg is None`) conservatively aborts `_match_slot_origin`,
    `_match_spilled_origin` (both the store→reload scan and the reload→mov scan), and the
    direct restore matcher (which already rejects any Pop), so a memory pop cannot silently
    clobber a spilled stack-pointer slot.

## Test coverage added (`tests/test_leave_ripmem.py`, 30 methods)

- `TestLeaveDecoder` (1): `C9`/`48 C9` explicit `Leave`; prefixed `66/F0/F2/F3 C9` rejected.
- `TestLeaveTransfer` (10): standard `push rbp; mov rbp,rsp; sub; store; leave; ret` accept
  with rbp interval/depth checks; `lea rbp,[rsp+0]` and `push rbp; sub; lea rbp,[rsp+0x20]`
  known-interval accepts; rbp-Top gap fallback accepts (`mov rbp,rsp` and `lea rbp,[rsp-8]`);
  rbp Top without gap rejects `fp_unknown` (bare leave, `push rbp; leave`, incoming branch
  target resets gap); underflow rejects (`mov rbp,rsp`, `lea rbp,[rsp-4]`); saved-rbp
  `frame_bound` reject; wrong claimed depth (`interval_inconsistent`) and `ret_offset`;
  non-singleton rbp interval bounds (`rsp_not_exact`, `interval_inconsistent`,
  `rsp_underflow`); leave resets rbp Top (`fp_unknown`); leave invalidates rsp/rbp lea
  provenance; leave aborts frame-restore matching (`unsupported_dynamic`/`unsupported_rsp`).
- `TestLeaveWindowProbes` (4): leave drop 4088 accepts under P2; leave drop 8184 rejects
  `window_exceeded`; explicit probe witness synthesized/accepted for leave drop 4104 with
  preceding store at depth 8, claim cert rejects `probe_missing` under explicit; explicit
  leave drop without preceding stores fails analyzer `probe`.
- `TestRipAbsDecoder` (4): RIP-relative load/store/byte/32-bit metadata; RIP-relative
  ALU/cmp/test/movzx/movsxd/SSE/mov-imm metadata; absolute load/store/cmp/add/32-bit
  metadata and indexed no-base not classified absolute; branch RIP-relative forms unchanged.
- `TestRipAbsCheckerAnalyzer` (4): RIP/absolute accesses accept with stack bounds unaffected;
  RIP/absolute loads invalidate provenance; RIP/absolute stores and cmp preserve provenance;
  RIP/absolute stores at entry accept.
- `TestPushPopForms` (7): push imm/register/memory decode metadata; pop r/m64 register and
  memory decode metadata plus invalid extension/prefix rejects; push/pop register depth,
  `pop rbp` reset, `pop rsp` reject, `pop rax` provenance invalidation; push memory bounds
  (`[rsp]`, `[rsp+8]`, `[rsp-8]`, `[rbp-8]` fp_unknown/known-gap accept, `red_zone_call`);
  pop memory bounds (`[rsp-8]` accept, `[rsp]`/`[rsp+8]` above-entry reject, deep
  `[rsp-0x100]` frame_bound, `[rbp-8]` fp_unknown/known-gap accept, non-stack destinations,
  `red_zone_call`); memory pop aborts spilled-restore matching.

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Current count is 248; eval copies may still carry 97/113/125/145/168/195/218. For this round:

- Line 6 docstring: replace the `prototype/cert-checker -- <old>-test suite` literal with
  `248-test suite` (or update the current count literal in that docstring to 248).
- E7-SUITE expected string: `expected = "Ran 248 tests, OK (exit 0)"`.
- E7-SUITE result condition: `"pass" if (ok and n == 248) else "fail"`.
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime.
  `tests/test_certcheck.py` **was modified** this round (two frozen `leave` assertions
  replaced), so its hash changed from
  `b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0` to
  `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`; refresh any pinned
  expected hash for `test_certcheck.py`. Modified existing test file
  `tests/test_rbp_fallback_ops.py` hash changed from
  `260c610c18d12bdf349aabb3713b832dc7c2e288271440fccc2a399de619ea13` to
  `f91d3265ab04385393ed135ca71b07237d592acc42dbeb274d90fdef4bd48e67`; refresh if any
  external manifest pins it. New file `tests/test_leave_ripmem.py` is discovered
  automatically by `python -m unittest discover -s tests`; the eval row only hashes
  `test_certcheck.py`.

## Remaining gaps / deliberate skips

- `leave` is straight-line only for the rbp-Top gap fallback (gap resets at incoming branch
  targets, calls, returns/jumps, unknown rsp writes, rbp writes, and Leave itself); no
  join/loop gap propagation. Non-singleton rbp intervals are handled with interval bounds
  (conservative) and therefore generally cannot reach an exact `ret` depth without further
  exact operations; no special rejection of non-singleton intervals was added.
- P3 explicit probe synthesis for Leave (and matched restores) still gathers only
  consecutive preceding rsp-based `StackOp` stores; rbp-based or lea-derived touch stores
  are not synthesized (checker accepts them if manually witnessed).
- `leave` with `66`/LOCK/F2/F3 prefixes remains `unsupported_instr`; `enter` (`C8`),
  `ret imm16` (`C2`), far/string/loop forms, x87/MMX/SSE/AVX forms outside the table,
  `in`/`out`/`rdtsc`/`cpuid`, `ud2`/`syscall` remain rejected.
- RIP-relative/absolute metadata is attached to non-branch memory forms; `lea` with
  RIP/absolute base remains a plain `Neutral` address computation (not a memory access),
  and `mov rsp,[rip+disp]` remains the existing `NonConstRsp` dynamic-site form.
- Memory `push`/`pop` with indexed stack bases (`[rsp+index*scale]`, `[rbp+index*scale]`)
  remain `unsupported_operand` via `_modrm`; memory `pop` conservatively aborts
  spilled-slot/frame-restore matching rather than modeling slot clobbering precisely.
- Existing gaps from work-checker8 remain: rbp-Top gap fallback is straight-line only;
  P3 drop amount for matched rbp-base restores still uses `-disp` (existing frozen test);
  pointer arithmetic provenance limited to exact 64-bit static self adjustments and pure
  64-bit reg-reg mov copies; analyzer widening crude; register-indirect provenance
  heuristic unchanged.
