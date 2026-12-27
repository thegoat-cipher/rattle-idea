# report-checker12 — 2026-12-27 (round 2: sound extensions + fixtures)

Subagent work-checker12. Work dir: `D:\rq1-work\work-checker12` (a clean copy of the
cert-checker root: `certcheck/`, `tests/`, `README.md`). No commits, no pushes, no edits
outside this copy.

## Verification

- Command: `cd D:\rq1-work\work-checker12; python -m unittest discover -s tests`
- Exit code 0 (stderr just carries the PowerShell NativeCommandError wrapper).
- Exact final output tail (from captured `cc12_final.txt`):

```
----------------------------------------------------------------------
Ran 335 tests in 4.456s

OK
```

- Count: **335 tests, OK** = 313 existing + 22 new (`tests/test_forms_round2.py`).
  Existing methods in `tests/test_tooling.py` were extended in place (no new method
  names there) for the expanded fixture.
- `tests/test_certcheck.py` untouched; sha256 unchanged:
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.

## Files changed / new (relative to cert-checker root `D:\rq1-work\work-checker12`)

| File | Status | Size |
|---|---|---|
| `certcheck/checker.py` | modified (P2 window call handling) | 83685 B |
| `certcheck/decode.py` | modified (0F AE fences + clflush, docstring) | 90041 B |
| `tests/test_tooling.py` | modified (expanded fixture expectations) | 46374 B |
| `tests/test_forms_round2.py` | **new** (22 tests) | 19173 B |
| `tests/fixtures_elf/rattle_pie.py` | modified (3 certified + 2 probe functions, span 0x800) | 20041 B |
| `tests/fixtures_elf/rattle_shapes_pie.elf` | regenerated (binary) | 16384 B |
| `tests/fixtures_elf/rattle_shapes_pie.plan.json` | regenerated | 1256 B |
| `tests/fixtures_elf/README.md` | modified (table, hashes, limits) | 10421 B |
| `tests/test_certcheck.py` | unchanged | sha256 above |
| `certcheck/analyzer.py` | unchanged (no window pass in analyzer; CallRel already identity in rsp transfer) | — |

`certcheck/tooling.py`, `certcheck/emit_cli.py`, `certcheck/errors.py`, `tests/test_widen_and_forms.py`
unchanged.

Fixture hashes (after `python tests/fixtures_elf/build_fixtures.py`, rebuilt twice identically):

- `tests/fixtures_elf/rattle_shapes_pie.elf` (16384 B):
  `e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18`
- `tests/fixtures_elf/rattle_shapes_pie.plan.json` (1256 B):
  `6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1`

## Per-file summary

### `certcheck/checker.py` — P2 window loop-with-call fix

`_check_window` (`_cfg_successors` unchanged) now treats `CallRel`/`CallInd` as a
**transient return-slot dip** instead of a permanent lowering:

- At a call pc, with incoming since-check lowering `s`: `call_peak = s + 8`,
  `delta = 0` → `out_s = s` is propagated to the fall-through (the callee returns to the
  same `rsp`; the callee's own body is accounted from its own entry/window in its own
  function certificate).
- `peak = max(out_s, call_peak)` is checked against `RESERVE` (`window_exceeded` at
  `(mir_id, pc)` if `peak > 4112`), and `w_max` records `max(s, call_peak, out_s)` so the
  call dip still counts toward `E_sig + W_max <= 4112`.
- Non-call behaviour identical (delta table unchanged; guard resets unchanged).
- Why sound: the only stack touch by `call` itself is the 8-byte return-slot push at
  `rsp-8`; it is checked at the call site (`s+8 <= reserve`, recorded in `w_max`) and does
  not persist after the return. The window obligation is per-function on the caller's own
  executed lowering since its last `cmp rsp,r15; jcc` guard; callee frames are covered by
  their own window + frame_bound/table-agree obligations. Any loop that lowers `rsp` itself
  (push / sub / lea) still grows `s` each lap, widens to MAX_PHI and is rejected as before.
- Effect: the stable-depth loop `push rbp; L: call leaf; inc rcx; cmp rcx,10; jl L; pop
  rbp; ret` now verifies (was `window_exceeded` at 4120, `w_max` now 16); straight-line
  consecutive calls no longer accumulate (+8 each) into `w_max` (two calls at depth 8:
  `w_max` 16, not 24). Existing `w_max` expectations (48/64/32/4096/etc.) stay green
  because existing peak values are unchanged (e.g. realistic main's call peak 48 is still
  below H's 64; base fixture F's call peak 48; probe_drop 4096).
- Docstring of `_check_window` updated.

### `certcheck/decode.py` — 0F AE fences and clflush

New `_two_byte` handler for `0F AE` (placed after bswap, before prefetch), plus docstring
note. Most listed "neutral codegen ops" (`bswap` 0F C8+, `popcnt` F3 0F B8, `lzcnt`/`tzcnt`
F3 0F BD/BC, `setcc` 0F 90-9F, `cmovcc` 0F 40-4F, `xchg r/m` 86/87, `nop` 90 / multi-byte
0F 1F / `pause` F3 90) were already present at HEAD; only the missing 0F AE forms were
added:

- `0F AE E8` lfence, `0F AE F0` mfence, `0F AE F8` sfence: exact ModRM (mod=3, reg 5/6/7,
  rm=0), **no** legacy/REX prefix, decoded as `Neutral` with no GPR write, no memory
  operand, no stack access. Any other mod=3 `0F AE` byte, any prefix (66/F2/F3/LOCK/REX),
  rejects `unsupported_instr`.
- `0F AE /7` clflush m8 (mod != 3, ModRM.reg == 7 so REX.R must be 0; REX.B/X allowed for
  r8-r15 base/index; REX.W rejected): decoded as a **read-class** memory operand —
  `StackOp(base=rsp|rbp, disp, width=1, is_read=True)` for stack bases, otherwise
  `_other_mem(..., width=1, is_read=True, is_write=False)` carrying base_reg/mem_rip/abs/
  index metadata so the shared resolver applies lea-provenance (`LeaAccess` read, bound
  accounted in phi), `indexed_stack_access`, `stack_ptr_escape`, `fp_unknown`, and
  `red_zone_call` rules. clflush never writes a GPR or the stack pointer.
- All other 0F AE forms (fxsave/fxrstor/ldmxcsr/stmxcsr/xsave/xrstor/xsaveopt, `/0..6`
  memory or mod=3) reject `unsupported_instr`; 66-prefixed `clflushopt`/`clwb` reject via
  the 66 gate.

### `tests/fixtures_elf/rattle_pie.py`

- `TEXT_SPAN` 0x600 → 0x800 (file size, segment offsets/vaddrs unchanged); new
  `ESCAPE_SLOT = DATA_VA + 0x10`.
- Certified `FUNCS` now mir 0..10 (11 functions):
  - 8 `shld_shrd_forms` @0x1500 (59 B): Rattle prologue; `shld rax,rcx,4`;
    `shld rdx,rsi,cl`; `shrd rax,rcx,8`; `shrd qword [rsp+0x10],rcx,3` (StackOp
    read+write); `shld r8,r9,1`; store; epilogue. phi 40.
  - 9 `movbe_crc32_forms` @0x1580 (105 B): prologue; `movbe rax,[rsp+0x10]`;
    `movbe [rsp+0x18],rax`; `movbe rdx,rax`; `crc32 rax,[rsp+0x10]` (qword);
    `crc32 ecx,[rsp+0x14]` (dword); `crc32 r9d,[rsp+0x1c]` (dword);
    `crc32 r10,[rsp+0x10]` (qword); `bswap rax`; `popcnt r11,rax`; `lzcnt r12,r11`;
    `tzcnt r13,r12`; lfence/mfence/sfence; `clflush [rsp+0x10]`; epilogue. phi 40.
  - 10 `call_loop` @0x1600 (34 B): prologue `sub rsp,0x10`; `xor ecx,ecx`;
    `L: call leaf` at depth 24; `inc rcx; cmp rcx,4; jl L`; epilogue. phi 32
    (w_max contribution 32 = 24 + call peak 8). Exercises the P2 fix end-to-end.
- `EXTRA_FUNCS` renumbered to mir 11..16: 11 `panic_ud2` @0x1480, 12 `unmatched_mov_rsp_reg`
  @0x1490, 13 `above_entry_non_save` @0x14a0, 14 `misaligned_call` @0x14c0 (unchanged
  bodies/addresses), plus new:
  - 15 `indexed_stack_access_probe` @0x1700 (15 B): `sub rsp,0x20; lea rax,[rsp-0x10];
    mov rcx,[rax+rdx*8]; add rsp,0x20; ret` → analyzer fails `indexed_stack_access`
    at (15, 0x1709).
  - 16 `stack_ptr_escape_probe` @0x1720 (27 B): `sub rsp,0x20; lea rax,[rsp-0x10];
    mov [rip+0x3010],rax; mov rdx,[rip+0x3010]; mov [rdx],rdi; add rsp,0x20; ret` →
    analyzer fails `stack_ptr_escape` at (16, 0x1730).
- Plan: `root_id 0`, 11 functions, `policy "claim"`, `hints []` (programmatic jump tables
  need no hints).

### `tests/test_tooling.py` (extended expectations, no new test methods)

- `FIXTURE_SHA256` updated; `EXPECTED_PHI` extended `{8:40, 9:40, 10:32}`.
- `test_fixture_decodes_all_newly_accepted_forms`: asserts StackOp/dest_reg/Natural layouts
  of mir 8, 9, 10 (shld/shrd forms incl. stack read+write, movbe/crc32 dests and widths,
  fences, clflush read, call_loop CallRel at entry+0x0E).
- `test_fixture_claim_certificate_verified_and_manifest`: manifest function ids `range(11)`,
  phi map includes new entries, `w_max` still 4096.
- `test_fixture_explicit_certificate_probe_and_policy_direction`: probes empty for all
  functions except mir 7.
- `test_fixture_extra_functions_are_outside_certified_regions`: extras ids `[11..16]`,
  certified ids `range(11)`.
- `test_remaining_rejection_points_on_fixture`: extra ids renumbered; added assertions for
  `indexed_stack_access` at (15, 0x1709) and `stack_ptr_escape` at (16, 0x1730).
- `test_job_plan_roundtrip`: 11 functions, ids `range(11)`, names[8..10].
- Fix-up: `test_fixture_explicit_...` now checks `f.mir_id != 7` over all functions
  (previously iterated `[:7]` only).

### `tests/fixtures_elf/README.md`

Updated filenames/plan hash, ELF shape (text 0x800, escape slot 0x3010), certified table
mir 0..10 with the three new rows, expected phi/-w_max/targets, extras table mir 11..16
with the two new probes, rejection-point items 4/5/7 (0F AE subset, `indexed_stack_access`
/ `stack_ptr_escape`, P2 transient call dip / loop-with-call).

## New tests (22, all in new file `tests/test_forms_round2.py`)

`TestWindowLoopWithCall` (10):
1. `test_stable_loop_with_call_accepts`
2. `test_stable_sub_add_loop_with_call_accepts`
3. `test_mixed_push_pop_loop_with_call_accepts`
4. `test_stable_loop_with_call_inside_rattle_leave_frame_accepts`
5. `test_stable_loop_with_indirect_call_accepts`
6. `test_consecutive_calls_do_not_accumulate_window`
7. `test_call_peak_counts_toward_signal_margin` (E_sig 4096 accept / 4097 reject)
8. `test_growing_push_loop_with_call_rejected` (`rsp_not_exact`)
9. `test_growing_sub_loop_with_call_rejected` (`interval` MAX_PHI)
10. `test_manual_cert_stable_call_loop_passes_window` (hand-built two-function cert)

`TestFencesAndClflush` (9):
11. `test_fences_decode_as_gpr_free_neutral`
12. `test_fence_only_and_provenance_preserved`
13. `test_fence_other_encodings_rejected`
14. `test_clflush_decode_metadata`
15. `test_clflush_stack_read_bound_accounted`
16. `test_clflush_red_zone_with_call_rejected`
17. `test_clflush_lea_provenance_and_indexed_rejected`
18. `test_clflush_rbp_top_rejected_and_gap_accepted`
19. `test_clflush_extended_base_register_accepted`

`TestLzcntTzcnt` (3):
20. `test_lzcnt_tzcnt_decode_metadata`
21. `test_lzcnt_tzcnt_stack_pointer_classes`
22. `test_lzcnt_tzcnt_memory_and_checker`

## Rejected / unsound routes and exact reasons

- **Reset `s := 0` at every call** (non-transient model): rejected because it drops the
  return-slot push at `rsp-8` from both the reserve check and `W_max`, weakening the
  `E_sig + W_max <= 4112` signal-frame margin. The transient-peak model keeps the `s+8`
  check and records it in `w_max`, while propagating `s` after the call returns.
- **Composing callee frame bounds into the caller window**: out of scope and unsound to
  do locally; the checker is per-function, callees have their own window + `frame_bound`
  and `TableAgree(phi, ...)` covers the call-stack sum. No cross-function state added.
- **0F AE `/0..6` (fxsave/fxrstor/ldmxcsr/stmxcsr/xsave/xrstor/xsaveopt)**: rejected
  `unsupported_instr` — not neutral (state load/store, faulting), no Rattle codegen need.
- **`66 0F AE /7` clflushopt and `66 0F AE /6` clwb**: rejected `unsupported_instr` (66 gate);
  not needed and their ordering semantics are distinct from clflush.
- **REX.W / REX.R on `0F AE` fences or clflush, prefixed fences**: rejected
  `unsupported_instr` — REX.W clflush/ fence encodings are outside the conservative exact
  byte patterns; REX.B/X alone is allowed for clflush addressing (`41 0F AE 38` =
  `clflush [r8]`).
- **`clflush` modeled as write**: rejected; it never changes architectural state, so it
  is a read-class access (cannot smuggle stack-pointer changes); write classification
  would only add false rejects (e.g. above-entry/return-slot store rules).
- **Re-implementing bswap/popcnt/lzcnt/tzcnt/setcc/cmovcc/xchg/nop/pause**: already
  present at HEAD with tests in `test_hardening.py` / `test_rbp_fallback_ops.py`; added
  only missing lzcnt/tzcnt decode/class assertions in the new file.
- **`enter` / `ret imm16`**: still rejected `unsupported_instr` (unchanged; reasons in the
  previous round report).
- **`pause` with prefixes / `nop` with REX.W etc.**: unchanged gates (`F3 90` bare only).

## README deltas (root `README.md` NOT edited)

Suggested updates for the orchestrator merging into the repo root README:

- Test count 313 → 335; mention new file `tests/test_forms_round2.py` (22 tests:
  P2 loop-with-call, 0F AE fences/clflush, lzcnt/tzcnt).
- Decoder table: add `0F AE E8/F0/F8` lfence/mfence/sfence (Neutral, no GPR/memory, no
  prefixes/REX) and `0F AE /7` clflush m8 (read-class: StackOp rsp/rbp read or metadata
  Neutral; indexed/provenance/red-zone rules apply); all other 0F AE reject.
- P2 window paragraph: `CallRel`/`CallInd` is a transient dip (peak `s+8` checked against
  reserve and included in `W_max`; `s` propagated unchanged). Loops containing a call at
  stable depth now accept; growing push/sub/lea loops still reject.
- Fixture section: 11 certified functions (mir 0..10) + 6 probe functions (mir 11..16);
  text span 0x800; new `.elf`/`.plan.json` sha256s; frame bounds
  `{0:64,1:24,2:72,3:40,4:40,5:48,6:56,7:4104,8:40,9:40,10:32}`; `w_max` 4096; probe
  extras 15 (`indexed_stack_access`) / 16 (`stack_ptr_escape`); extras renumbered 11..16.
- `tests/fixtures_elf/README.md` was edited directly in this copy (see above).

## Remaining limits

- P2 window is per-function: a loop with `call` at stable depth is accepted, but the
  callee's frame is not composed into the caller's `w_max` (covered by frame_bound /
  call-stack budget / TableAgree, not the window pass). Indirect calls need resolvable
  targets as before; growing-depth loops still reject (`rsp_not_exact` / `interval`).
- `clflush` is approximated as a 1-byte read; real cache-line granularity (64 B) may touch
  neighbours, but for in-frame addresses those lie in mapped stack and clflush cannot
  write; frame-bound growth from a negative disp is `|disp| + 1`, which is conservative
  for the modeled operand only. Cache-line crossing is not represented.
- `clflushopt`/`clwb` and other cache-management forms remain `unsupported_instr`.
- Fences are decoded only as bare exact encodings (no REX prefix); assemblers that emit
  redundant REX prefixes on fences reject.
- Fixture is synthetic only; mir 15/16 cover one indexed shape and one escape-store shape.
  Real Rattle binaries may hit any remaining rejection point listed in
  `tests/fixtures_elf/README.md`.
- Escape/provenance rules remain straight-line-segment scoped (unchanged from HEAD).
