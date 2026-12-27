# Report — checker16 (round 6, sound intra-block constant propagation)

Date: 2026-12-27
Work copy: `D:\rq1-work\work-checker16`
Base: HEAD 4b4db4f (392/392 tests green)
No commits, no pushes. Private copy only.

## Files changed / new (relative to cert-checker dir)

- `certcheck/decode.py` — additive `Instr` fields + `const_op` metadata on
  constant-producing register ops; module docstring updated.
- `certcheck/checker.py` — new `_const_result` helper and resolver constant
  update in `_resolve_lea_accesses`; resolver docstring updated.
- `certcheck/analyzer.py` — module docstring only (shared resolver is used
  directly; no duplicated const logic existed).
- `tests/test_index_constprop.py` — NEW, 32 cases.
- `tests/test_index_constfold.py` — 3 stale no-propagation expectations
  updated to use non-propagated killers (count unchanged at 36); no other edits.
- `README.md` — round 6 working-dir/test summary bullet.
- `tests/last_run.txt` — regenerated verbose run log.

`tests/test_certcheck.py` unchanged: sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
`tests/fixtures_elf/*`, `tests/test_tooling.py`, `tests/test_hardening_round3.py`
untouched.

## Per-file constant-propagation rules

### `certcheck/decode.py`

Additive fields appended to frozen `Instr` dataclass (all defaults, existing
fields/shape unchanged):

- `const_op: Optional[str]` — `"mov"` (reg copy), `"zero"` (xor/sub same reg),
  `"add"` / `"sub"` / `"inc"` / `"dec"`, `"shl"` / `"shr"`.
- `const_src: Optional[str]` — source GPR for `"mov"`.
- `const_width: int` — result width in bytes (4 or 8).
- `const_arg: int` — signed immediate or shift count.

Metadata attached only on pure register `Neutral` forms, non-rsp/rbp dest,
32/64-bit operand size, no reads/writes/extra writes:

- `89/8B` reg-reg mov, w=4/8: `const_op="mov"`, `const_src`, `const_width`.
  Existing `src_reg` stays 64-bit-only provenance copy; 32-bit copies now carry
  `const_width=4`.
- ALU binary `28/29` sub and `30/31` xor, mod=3, dest==src, w=4/8: `"zero"`.
  (16-bit `66` w=2 and 8-bit forms returned earlier → no metadata.)
- Group 1 `81/83` reg,imm and accumulator `05/2D` rax/eax,imm32: add/sub,
  signed imm as decoded (`imm32` s32 / `imm8` s8), w=4/8. 64-bit retains
  existing `arith_op`/`arith_imm`; 32-bit intentionally has `arith_op=None`
  (zero-extend would not preserve 64-bit provenance) but gets `const_op`.
- `FF /0 /1` inc/dec reg, w=4/8: `"inc"`/`"dec"`, arg=1 (64-bit keeps
  `arith_op`/`arith_imm`).
- `C1 /4 /5` shl/shr reg,imm8 and `D1 /4 /5` shift-by-1, w=4/8 only:
  `const_op`, `const_width`, `const_arg`; `C0/D0` byte, `D2/D3` by-CL,
  `C1 /6 /7` sal/sar and 16-bit forms get no metadata (kill only).

Existing `const_imm` handling (B8 imm64/imm32, C7 /0 imm32 sign/zero-extended)
is unchanged. No new rejection classes or decoder gates added.

### `certcheck/checker.py`

`_const_result(ins, consts)` computes the exact unsigned 64-bit result of a
`const_op` from the pre-instruction constant map:

- `"mov"`: source must be in `consts`; result `src & mask` (64-bit exact;
  32-bit zero-extends low 32 bits). Self-copy works.
- `"zero"`: 0.
- `"add"/"sub"/"inc"/"dec"`: dest must be in `consts` with `a <= mask`; result
  `a + arg` (add) / `a + arg` with inc arg=1, `a - arg` (sub/dec). Accepted
  only if `0 <= result <= mask`; 32-bit results are zero-extended; any
  overflow/underflow/wrap (including negative) drops to unknown.
- `"shl"`: count must be `0 <= count < 8*width`; result `a << count` accepted
  only if it fits the width (shifted-out bits → unknown). `"shr"`: `a >> count`
  exact. Counts `>= width` (hardware masks) are conservatively unknown.
- Guards: `cls=="Neutral"`, no extra_writes/is_read/is_write/base_reg, dest not
  rsp/rbp, width 4/8, source not rsp/rbp.

In `_resolve_lea_accesses`: `new_const = _const_result(ins, consts)` is
computed before the `_written_gprs(ins)` kill loop (so copies read the old
source value); the loop still kills every written canonical GPR; then the
existing `const_imm` move sets a constant, else `new_const` sets it on
`ins.dest_reg`. Existing clears at incoming branch targets, calls/jumps/rets,
leave and partial/write kills are unchanged. `_const_result` is the single
shared implementation; the analyzer calls `_resolve_lea_accesses` with no
duplication.

### `certcheck/analyzer.py`

Docstring only; phase-3 folded push/pop and frame checks already consume
`_resolve_lea_accesses` output.

## New tests — `tests/test_index_constprop.py` (32)

Class `TestDecodeConstOpMeta` (3): `test_const_op_metadata_shapes`,
`test_frozen_fields_unchanged_on_new_forms`,
`test_untracked_forms_have_no_const_op`.

Class `TestCopyPropagation` (5): `test_64bit_mov_copy_chain`,
`test_32bit_mov_copy_and_self_copy`, `test_32bit_copy_zero_extends`,
`test_copy_from_unknown_kills`, `test_copy_chain_branch_target_clears`.

Class `TestZeroIdiom` (3): `test_xor_and_sub_self_zero_32_64`,
`test_zero_then_add_and_copy`, `test_zero_then_fold_exact_bounds`.

Class `TestArithmeticPropagation` (7): `test_add_sub_inc_dec_32bit_chain`,
`test_add_sub_inc_dec_64bit_chain`, `test_accumulator_add_sub_forms`,
`test_32bit_result_zero_extends`, `test_negative_imm_add_sub`,
`test_overflow_and_wrap_drop_to_unknown`,
`test_64bit_add_overflow_final_step_unknown`.

Class `TestShiftPropagation` (4): `test_shl_and_shr_imm`,
`test_shift_by_zero_keeps_value`, `test_shift_overflow_or_wide_count_unknown`,
`test_untracked_shifts_kill`.

Class `TestKillsAndPartialWrites` (4): `test_partial_width_ops_kill`,
`test_unknown_alu_and_other_writes_kill`, `test_copy_after_kill_stays_unknown`,
`test_silent_kill_on_unknown_add_imm`.

Class `TestLoopAndControlFlow` (3): `test_loop_variable_back_edge_clears_const`,
`test_loop_var_not_const_rejected`, `test_call_clears_propagated_const`.

Class `TestPropEndToEnd` (3): `test_rattle_framed_prop_chain_end_to_end`,
`test_checker_rejects_frame_bound_one_short`,
`test_two_function_call_copy_chain_end_to_end`.

## Existing test expectations updated (stale under round 6 semantics)

In `tests/test_index_constfold.py` (owned copy), three cases asserted old
"no propagation" behavior for xor-zero and add/sub, which round 6 now
intentionally propagates and folds:

- `TestResolverConstFold.test_resolver_write_and_partial_write_kill_const`:
  killers `31d2` (xor edx,edx) and `4883c201` (add rdx,1) replaced with
  non-propagated killers `4883e201` (and rdx,1) and `48f7da` (neg rdx).
- `TestConstKilledRejected.test_partial_and_alu_writes_kill_const`:
  `31d2`, `4883c201`, `4883ea01` replaced with `4883e201`, `4883ca01`
  (or rdx,1), `48f7da`.
- `TestRound5ImmIndexAndNoBaseSib.test_partial_width_writes_kill_new_const`:
  churn `89d1 + 4889ca` replaced with `89d1 + 4883e201` (an unknown-source
  copy chain now propagates; an ALU write still kills).

All other 389 original tests pass unmodified.

## Final test output tail

```
----------------------------------------------------------------------
Ran 424 tests in 8.296s

OK
```

Exact count: 424 tests, 0 failures, 0 errors (392 before + 32 new; 36-case
`test_index_constfold.py` count unchanged).

## Rejected / unsound routes and reasons

- **Exact modular wrap for add/sub/inc/dec**: dropped even though the 64-bit
  unsigned representation could model mod-2^64 wrap exactly. Per contract
  ("overflow/wrap cases treated as unknown"), results outside `[0, 2^w-1]`
  are dropped to unknown, forcing conservative `indexed_stack_access` rejection.
- **Hardware shift-count masking (`count & 31/63`)**: not modeled; counts
  `>= width` are dropped to unknown instead of treating e.g. `shl eax,32` as
  count 0. Sound, slightly less precise.
- **Logical shifts with shifted-out bits**: `shl` only tracked when the result
  fits the width; lossy shifts drop to unknown.
- **Shift by CL (`D2/D3`), sar/sal (`/6 /7`), rotate**: not tracked; kill only.
- **16-bit / 8-bit ALU and copy forms**: partial writes kill constants; not
  propagated because only canonical GPR writes are modeled and byte/word
  semantics would need extra width handling.
- **lea reg,[reg+k] / lea with constant base**: intentionally not used for
  constant propagation; lea remains provenance-only (and kills a prior const
  on dest since `_written_gprs` includes dest_reg; `_provenance_adjustment`
  handles active provenance).
- **Multi-register ops (add/sub/xor reg,reg`, imul, xchg, cmov, etc.)**:
  not propagated; only same-register xor/sub zero idiom is allowed; all others
  kill.
- **Constants through memory / spills**: still not tracked (unchanged limit).
- **`mov reg,reg` where source has provenance and dest had a constant**: dest
  constant cleared; provenance copy proceeds only for 64-bit `src_reg`.
- **rax/eax accumulator as index with rax as SIB base**: tests reorder
  arithmetic before the `lea` because clobbering rax legitimately kills the
  base provenance; not a soundness relaxation.

## README deltas

- Header working-dir line: `work-checker16` round 6 summary (32 new tests,
  `decode.py`/`checker.py` modified, 3 stale expectations updated in
  `test_index_constfold.py`; prior round 4 history retained).
- New bullet for `tests/test_index_constprop.py` with 32-case breakdown and
  424 total test count.
- Existing `test_index_constfold.py` bullet left intact (36 cases).

## Remaining limits

- Constants only tracked within a single straight-line segment; cleared at
  every incoming branch target, call/jump/ret and leave; no loop-invariant or
  cross-block propagation.
- No constant tracking through memory (spill/reload), lea, or multi-register
  arithmetic.
- No-base SIB operands `[index*scale+disp]` are still never folded as
  stack-relative (existing limit; constant index there stays ordinary
  non-stack).
- Folded spilled-slot restores still unsupported (`unsupported_dynamic`;
  existing limit).
- Shifts beyond logical shl/shr by immediate/1 and wrap-exact add/sub remain
  conservatively unknown.
- `const_op` metadata is additive on `Instr`; any external consumer comparing
  full `Instr` repr/field tuple will see four extra defaulted fields.
