# report-checker14 — 2026-12-27 (sound constant-index folding)

Subagent work-checker14. Work dir: `D:\rq1-work\work-checker14` (clean copy of the
current repo cert-checker state, HEAD a1679d9). No commits, no pushes, no edits outside
this copy. Python 3.13 / Windows 11.

## Verification

- Command: `cd D:\rq1-work\work-checker14; python -m unittest discover -s tests`
- Final: **384 tests, OK** = 348 existing + 36 new (`tests/test_index_constfold.py`).
  All 348 pre-existing tests stay green; no frozen expectation was changed.
- Exact final output tail (last full run; stderr carries only the PowerShell
  NativeCommandError wrapper, these tail lines are stdout; runtime varies slightly
  between runs, count and OK are stable):

```
----------------------------------------------------------------------
Ran 384 tests in 10.196s
OK
```

- `tests/test_certcheck.py` untouched; sha256 unchanged (same as base):
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`

## Files changed / new (relative to cert-checker root `D:\rq1-work\work-checker14`)

| File | Status | sha256 |
|---|---|---|
| `certcheck/decode.py` | modified | `E4816798492F783FB0471B478735E0C4DAA2951C8E6A9D9C7289AE85567F5B70` |
| `certcheck/checker.py` | modified | `E920F75622E64F26A1F0E223D1D2DF6DB30193FAB1F7C5A5E0514A43BBE590E5` |
| `certcheck/analyzer.py` | modified | `395795A9B86E019790F2091EE42A44479FBAB7DC57132BDA8E6051CDC5B544D8` |
| `tests/test_index_constfold.py` | **new** (36 tests) | `C194396B2CB483489259FA62FAA682BF6E695FCDBBD0B42182B8865617CDB893` |
| `tests/test_certcheck.py` | unchanged | `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035` |
| `certcheck/errors.py` | unchanged (no new reject code needed) | — |
| `README.md` | unchanged in copy (deltas below) | — |

A byte comparison of all non-`__pycache__` files against the baseline cert-checker copy
confirms only these three modified modules and the one new test file differ.

## Per-file summary

### `certcheck/decode.py`

- New `Instr.const_imm: Optional[int] = None` appended at the end of the frozen dataclass
  shape. Frozen indexed-operand shape (`base_reg=None`, `mem_kind=None`, `index_reg`,
  `scale`, `sib_base_reg`) is untouched.
- `C7 /0` with `mod=3` (group-1 mov r/m, imm): full-width destinations record the exact
  64-bit constant. `w == 8` (REX.W, including `66 48 C7`): imm32 is sign-extended by the
  existing decode (`imm` already signed) and stored as `imm & 0xFFFFFFFFFFFFFFFF`.
  `w == 4` (32-bit, no 66): imm32 raw unsigned is stored as-is (zero-extended to 64 bits).
  `w == 2` (66 16-bit partial) returns earlier via `Neutral(dest_reg=dest)` with no
  `const_imm`. `dest == rsp` is `NonConstRsp/form=mov_rsp_imm`, `dest == rbp` is
  `OtherRbpWrite`; neither carries `const_imm`.
- `B8+rd`: `REX.W` reads imm64 (`c.u64()`) and records it in `const_imm`; without REX.W it
  reads imm32 (`c.u32()`, zero-extended) and records it. `reg == 4` (rsp) stays
  `NonConstRsp/mov_rsp_imm`; `reg == 5` (rbp) stays `OtherRbpWrite`; neither records
  `const_imm`.
- 8-bit `B0–B7` moves, all 8/16-bit mov forms, reg-reg copies (`src_reg` untouched),
  `lea`, loads/stores, `movbe`/`crc32` register forms and every other instruction leave
  `const_imm=None`.
- Docstring notes the `const_imm` contract and that the shared resolver only tracks these
  constants intra-block.

### `certcheck/checker.py`

- New `_s64(v)`: signed 64-bit two's-complement representative of an address offset
  (`v & (2^64-1)`, then subtract `2^64` if `>= 2^63`).
- `_resolve_lea_accesses` now carries `consts: Dict[str, int]` (register -> exact unsigned
  64-bit value) beside `active` provenance, on the same straight-line segment:
  - cleared at every incoming intra-function branch target (`ins.pc in incoming`), at
    `Ret`/`JmpRel`/`JmpInd`/`CallRel`/`CallInd`, and at `Leave` (same points where
    provenance/escape clear);
  - any register in `_written_gprs(ins)` is popped from `consts` after the instruction's
    resolution step. `_written_gprs` already includes `dest_reg` (canonical GPR for all
    partial-width writes), `extra_writes` (xchg/cmpxchg/xadd/mul/div/imul/mulx/VEX), `Pop`
    reg, implicit rax/rdx writers (`cdq/cqo`, group-3, etc.) and `rbp`/`rsp` writers; so
    any full or partial write kills the constant;
  - a `Neutral` with `const_imm is not None`, `dest_reg` not rsp/rbp, no `extra_writes`
    sets `consts[dest_reg] = const_imm` (values checked in `[0, 2^64)`).
  - Constants are never propagated through memory, reg-reg copies, arithmetic or `xor`.
- New indexed folding branch in `_resolve_lea_accesses` (after the existing non-indexed
  `Neutral` base_reg branch): requires `cls in ("Neutral", "Push", "Pop")`,
  `index_reg`/`sib_base_reg` present, `base_reg is None`, `width > 0`,
  `is_read or is_write`, `scale in (1,2,4,8)`, `sib_base_reg != index_reg`,
  `sib_base_reg in active`, `index_reg in consts` and `index_reg not in active`.
  Computes `off = disp0 + (delta if rsp-based) + ins.disp + c * scale`, reduces with
  `_s64(off)`, and records `LeaAccess(kind, off, width, is_write, is_read, dest_reg,
  store_reg)`. `resolved = True` so the pc is not added to `extra["indexed"]` and the
  escaped-read/escape-store flags are skipped for that pc (it is a resolved stack access).
- Non-folded behavior preserved: non-constant index / provenance index / constant base
  with no provenance still add `extra["indexed"]` when any SIB register is active;
  non-provenance indexed operands stay non-stack `Neutral`; no-base SIB
  `[index*scale+disp]` has no provenance base and is not folded (provenance index still
  rejects; constant index with no active register stays non-stack as before). Non-indexed
  `push/pop qword [reg]` through a provenance register is untouched.
- `_check_access` gained optional `depth_shift: int = 0`: shifts the claimed rsp depth
  interval (`(p.lo + depth_shift) - disp`) for rsp-based and rbp-Top-gap formulas; rbp
  interval branch unaffected. Default 0 keeps all existing call sites identical.
- Checker `Push` branch: looks up `st.lea_accesses.get(pc)` and, when present (folded
  indexed push read), validates with `_check_access` (bounds, above-entry rules, red zone
  with call) using the resolved base/disp/width; otherwise existing stack-base push read
  validation.
- Checker `Pop` branch: looks up `st.lea_accesses.get(pc)` and, when present (folded
  indexed pop write), evaluates the destination EA against the post-pop rsp (POP computes
  the destination effective address after rsp += 8):
  - base `rsp`: `_check_access(..., disp=la.disp - 8, depth_shift=-8)`;
  - base `rbp`: `_check_access(..., rbp_gap=(gap - 8 if gap is not None else None),
    depth_shift=-8)` for the rbp-Top gap fallback (rbp-interval branch uses the interval
    directly).
  This keeps depth exact and the red-zone sign relative to post-pop rsp.

### `certcheck/analyzer.py`

- Folded indexed `Neutral` accesses already flow through the existing
  `lea_accesses.get(pc)` path in the `Neutral` phase-3 branch (rsp depth or rbp interval /
  rbp-Top gap fallback, `_store_access_ok`, `max(0, hiD + width)` bound, `red_zone_call`).
- `Push` phase-3 branch: when `lea_accesses.get(pc)` is present, validates the resolved
  access with the same rules (rbp interval or rbp-Top gap, `_store_access_ok`,
  `req_bound.append(max(0, hiD + la.width))`, `red_zone_call`); otherwise existing
  stack-base push memory read validation. The existing `req_bound.append(hi + 16)` is
  unchanged.
- `Pop` phase-3 branch: when `lea_accesses.get(pc)` is present:
  - base `rsp`: post-pop displacement `disp = la.disp - 8` with depths `(lo - 8, hi - 8)`;
    `red_zone = disp < 0`;
  - base `rbp`, rbp interval known: `loD, hiD = rbp[0] - la.disp, rbp[1] - la.disp`;
    rbp Top: `eff = (gap - 8) + la.disp`, depths `(lo - 8, hi - 8)` (post-pop rsp); exact
    depth and post-pop red-zone sign.
  Then `_store_access_ok(la.is_write, la.is_read, la.width, loD, hiD, la.store_reg)`,
  `req_bound.append(max(0, hiD + la.width))`, `red_zone_call`. Otherwise existing
  stack-base pop memory store validation is unchanged. `req_bound.append(hi + 8)` stays.
- Docstring updated with the constant-tracking + folding rules and pop post-pop note.

## New tests (36, all in new file `tests/test_index_constfold.py`)

Classes: `TestConstDecode` (4), `TestResolverConstFold` (5), `TestConstFoldBounds` (9),
`TestConstKilledRejected` (7), `TestFoldedForms` (7), `TestFoldEndToEnd` (4) = 36.

- TestConstDecode:
  1. `test_mov_imm_const_metadata`
  2. `test_partial_and_stack_movs_no_const_metadata`
  3. `test_non_immediate_forms_no_const_metadata`
  4. `test_written_gprs_covers_const_destinations`
- TestResolverConstFold:
  5. `test_s64_helper`
  6. `test_resolver_folds_constant_indexed_rsp_access`
  7. `test_resolver_keeps_indexed_without_const`
  8. `test_resolver_incoming_branch_clears_const`
  9. `test_resolver_write_and_partial_write_kill_const`
- TestConstFoldBounds:
  10. `test_fold_read_exact_bounds_and_depth`
  11. `test_fold_imm_encoding_variants_agree`
  12. `test_fold_scale_factors_exact_bounds`
  13. `test_fold_negative_constant_bounds`
  14. `test_fold_64bit_wraparound_constant`
  15. `test_fold_large_constant_read_allowed_store_rejected`
  16. `test_fold_store_within_frame_and_above_entry_rejected`
  17. `test_fold_rbp_base_read_accepts`
  18. `test_fold_rbp_base_pop_write_accepts`
- TestConstKilledRejected:
  19. `test_write_kills_const_rejects`
  20. `test_partial_and_alu_writes_kill_const`
  21. `test_branch_target_clears_const`
  22. `test_jump_clears_const`
  23. `test_call_clears_const`
  24. `test_ret_clears_const_in_unreachable_tail`
  25. `test_leave_clears_const`
- TestFoldedForms:
  26. `test_folded_movbe_and_crc32`
  27. `test_folded_push_indexed_read`
  28. `test_folded_push_red_zone_with_call_rejected`
  29. `test_folded_pop_indexed_write`
  30. `test_folded_pop_post_pop_red_zone_boundary`
  31. `test_folded_pop_above_entry_rejected`
  32. `test_folded_provenance_index_and_both_provenance_rejected`
- TestFoldEndToEnd:
  33. `test_rattle_framed_constant_index_end_to_end`
  34. `test_two_function_call_constant_index_end_to_end`
  35. `test_fold_manual_cert_claims_containment`
  36. `test_folded_indexed_slot_reload_does_not_match_spilled_restore`

Highlights of what the tests pin down:
- exact folded displacements / frame bounds: lea `[rsp-0x20]` + `rdx=3` *8 -> disp -8,
  access depth 40, `frame_bound` 48 (one byte less rejects `frame_bound` in the manual
  checker); scale 1/2/4/8 with lea `-0x10`, `rdx=3` give `frame_bound` 53/50/44/32;
- REX.W `C7` imm32, `B8` imm64, 32-bit `B8`, 32-bit `C7` all fold identically;
- negative constant (rdx=-2 -> disp -8 -> depth 40, bound 48) and 64-bit wraparound
  (`rdx=0xFFFFFFFFFFFFFFFF` *8 -> -8; lea `[rsp+8]` -> `[rsp]`, `frame_bound` 40, same
  via sign-extended imm32 -1);
- large constant `2^32` scale 1 folds exact: read above entry accepted with unchanged
  `frame_bound` 32, store rejects `access_above_entry` (analyzer + manual checker);
- stores at folded depth 8 accepted, depth 0 rejects `access_above_entry`;
- rbp-based fold with tracked rbp interval accepted (read + folded pop write);
- killed constants: full write, 32-bit/16-bit/8-bit partial writes, xor-zero, add/sub,
  reg-reg copy, jcc incoming target, jmp, call (two-function), ret (dead tail after a
  depth-0 ret) and leave all reject `indexed_stack_access` in the analyzer; full write and
  branch cases also manually rejected by the checker;
- constant base + provenance index, and both-operand provenance, still reject
  `indexed_stack_access`;
- folded `movbe` load/store, `crc32` load, `push qword [rax+rdx*8]` (depths after push,
  red-zone with call), `pop qword [rax+rdx*8]` (depth claims, frame-bound tamper reject,
  post-pop red-zone boundary with call rejects `red_zone_call` in analyzer and manual
  two-function checker cert, above-entry store rejects `access_above_entry` in both);
- end-to-end Rattle leave-frame with constant index: `frame_bound` 40, depth claims,
  byte-identical re-analysis, accepted under `claim` and `explicit` policy; two-function
  call-then-constant-index: `frame_bound` [48, 8], `w_max` 48;
- folded indexed slot reload does not match the spilled frame-restore matcher and remains
  rejected `unsupported_dynamic` (documented limit).

## Rejected / unsound routes and exact reasons

- **Unbounded Python-int folding (no 64-bit wrap reduction):** rejected as unsound.
  Example: `rdx = 0xFFFFFFFFFFFFFFFF`, scale 8, `lea rax,[rsp+8]`. The raw product
  `0xFFFFFFFFFFFFFFFF * 8` plus `-0x10`-style terms in Python integers would land huge
  positive, be treated as an above-entry read (allowed, no bound growth) even though the
  hardware effective address is `rsp` exactly (offset 0); a write could silently hit the
  frame. `_s64` reduces the folded sum mod 2^64 to its signed representative, which is
  the hardware-exact 64-bit offset relative to the base; large magnitudes then behave
  exactly like the same offset encoded directly (writes above entry reject, far-below
  rejects `frame_bound`).
- **Pre-pop displacement shortcut for folded pop destinations:** rejected.
  `pop r/m64` computes the destination effective address after `rsp += 8`; using
  `la.disp` relative to pre-pop rsp (and pre-pop depth) misses red-zone cases where
  `la.disp` is in `[0, 8)` (e.g. `lea rax,[rsp-0x10]; rdx=2` -> `la.disp=0`, which is
  `-8` relative to post-pop rsp). The implementation shifts to post-pop rsp
  (`disp - 8`, depth `-8`, rbp-Top gap `-8`); the boundary test rejects `red_zone_call`
  only because of this shift.
- **Constant propagation through reg-reg copies / arithmetic / `xor reg,reg` zeroing:**
  not added. Any write kills the constant, so `mov rdx,rcx`, `add rdx,1`, `xor edx,edx`,
  `mov edx,ecx`, `mov dx,imm`, `mov dl,imm` all reject `indexed_stack_access` when the
  index is used on a provenance base. This is conservative (no acceptance lost relative to
  the minimal contract) and keeps the state trivially sound; propagating copies is an
  easy future extension.
- **16/8-bit partial imm moves tracked as constants:** no; partial writes don't produce
  an exact 64-bit value and they kill the existing constant via the canonical `dest_reg`
  in `_written_gprs`.
- **No-base SIB `[index*scale+disp]` folding:** not added. With no base register there is
  no provenance base to resolve against; a register carrying provenance is never
  simultaneously tracked as a constant (every write kills constants), and a constant
  index with no provenance base is an ordinary non-stack access (existing behavior).
  Provenance index in a no-base SIB still rejects `indexed_stack_access`.
- **Folded spilled-slot restore matching:** not synthesized. `_match_frame_restore` /
  `_match_spilled_origin` only recognize `StackOp` slot loads/stores; a folded indexed
  slot reload is a `Neutral` with a `LeaAccess`, so the matcher returns `None` and the
  analyzer rejects `unsupported_dynamic`. Widening the restore recognizer to folded
  indexed loads/stores was out of contract and would loosen matched-restore acceptance;
  kept as a documented limit with an explicit test.
- **Non-indexed `push/pop qword [provenance reg]`:** unchanged (existing tests freeze it as
  non-stack Neutral / pop memory abort); folding only applies to indexed operands carrying
  `sib_base_reg` + `index_reg`.
- **Constant state at branch targets on the fall-through path:** cleared at every
  incoming label unconditionally (over-approximate, same scoping as provenance), per the
  contract "reset at branch targets". A loop/forward target therefore treats all
  registers as non-constant at that pc even when one predecessor carried a constant; this
  only loses acceptance, never soundness.
- **Calls clearing callee-saved constants:** conservative per contract; all constants
  clear at `CallRel`/`CallInd` even for rbx/r12-r15.

## README deltas (root README.md NOT edited in private copy)

- Test count: 348 -> 384; add a bullet for `tests/test_index_constfold.py` — 36 cases
  (2026-12-27): constant-index folding (`TestConstDecode` 4 decoder `const_imm` metadata;
  `TestResolverConstFold` 5 shared-resolver fold/s64/kill tests; `TestConstFoldBounds` 9
  exact bounds, encodings, scales, negative/wrap/large constants, stores, rbp base;
  `TestConstKilledRejected` 7 write/partial/branch/jump/call/ret/leave clears;
  `TestFoldedForms` 7 movbe/crc32/push/pop folded forms and rejections;
  `TestFoldEndToEnd` 4 Rattle leave frame, two-function call+constant index, manual claim
  containment, folded slot reload unsupported). `tests/test_certcheck.py` unchanged,
  sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
  Update the "Run: ... (348 tests, OK...)" line to 384.
- Decoder table rows `C7 /0` and `B8–BF`: full-width register immediate moves record
  `Instr.const_imm` (REX.W `C7 /0` imm32 sign-extended; REX.W `B8+rd` imm64; 32-bit
  `B8+rd`/`C7 /0` imm32 zero-extended to 64 bits); 16/8-bit partial moves, rsp/rbp
  destinations, reg-reg copies, lea, loads and all other forms leave `const_imm=None`.
  `Instr` fields appended at end; frozen indexed shape (`base_reg=None`, `mem_kind=None`,
  `index_reg`/`scale`/`sib_base_reg`) unchanged.
- LeaStackAddr-derived accesses section (around lines 282-315): add "intra-block constant
  tracking and constant-index folding": constants from full-width `mov reg,imm` tracked
  on the same straight-line segment; cleared at incoming branch targets, calls/jumps/rets,
  leave; killed by any write to the register (including partial-width writes to the
  canonical GPR) and never propagated through memory/copies/arithmetic. An indexed operand
  whose SIB base carries provenance and whose index register holds a tracked constant `c`
  folds `c*scale` into the displacement via signed 64-bit offset `_s64(disp0 + rsp_delta
  + disp + c*scale)` and is checked like a non-indexed provenance access (`Neutral` load/
  store, `Push` memory read, `Pop` memory write with post-pop rsp: pop destination EA is
  evaluated after `rsp += 8`, so displacement/depth/gap use the post-pop rsp and red-zone
  sign is relative to it). Non-constant index, provenance index, constant base without
  provenance and no-base SIB `[index*scale+disp]` keep the existing
  `indexed_stack_access`/non-stack behavior.
- Rejection codes list: unchanged (no new code; existing `indexed_stack_access` remains
  for non-folded cases).
- Limits section: add constant-tracking limits (only immediate movs, straight-line
  segment, no copy/arith/xor-zero propagation, no folded spilled-slot restore matching,
  no no-base SIB folding).

## Remaining limits

- Constants are tracked only from full-width immediate `mov` (`B8+rd` / `C7 /0`) and only
  within a straight-line segment; any write (full or partial, including arithmetic and
  copies) kills the register, and every branch target / call / jump / ret / leave clears
  all constants. No constant propagation through `mov reg,reg`, no arithmetic constant
  evaluation, no `xor reg,reg` zero idiom.
- No folding of no-base SIB `[index*scale+disp]` stack-derived accesses; a provenance
  index register there still rejects `indexed_stack_access`, and a constant index without
  a provenance base stays an ordinary non-stack access. A constant SIB base with a
  provenance index still rejects.
- Folded spilled-slot restore matching is not supported: the frame-restore/spilled-origin
  matchers recognize only `StackOp` slot loads and stores; a folded indexed slot reload
  remains `unsupported_dynamic` (and a folded indexed slot store/load feeding a matched
  restore will similarly not match).
- `_s64` represents folded offsets as signed 64-bit values; offsets with magnitude
  crossing the 2^63 boundary behave like directly encoded far offsets under the existing
  model (far-above reads allowed, writes reject `access_above_entry`, far-below accesses
  exceed `frame_bound` and reject). No separate "not representable" reject code was added
  because the checker domain itself is unbounded integer depth and every folded value is
  the hardware-exact 64-bit offset; no previously rejecting case became accepting except
  the intended constant-index folds.
- Index register constant values are exact unsigned 64-bit patterns; `rdx`-style negative
  constants come from sign-extended imm32 or imm64 bit patterns and multiply modulo 2^64.
- Pre-existing limits from earlier rounds are untouched (enter / ret imm16 rejected,
  escape/provenance straight-line scope, per-function window, etc.).
