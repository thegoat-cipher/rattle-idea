# Red-team round 10d — 806-tree soundness audit — 2026-12-30

Workdir: `D:\rq1-work\work-redteam-round10d` (copy of repo `prototype/cert-checker` 806-test tree at HEAD 5838c3c).
Pristine comparison copy: `D:\rq1-work\work-redteam-round10d-pristine` (untouched repo copy).
Private tree result: **838 tests OK** (806 baseline + 32 new in `tests/test_redteam_round10d.py`).
`tests/test_certcheck.py` sha256 unchanged:
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
Repo untouched; no commit/push; all edited/added files UTF-8 LF no BOM.

On the pristine 806 tree, `tests/test_redteam_round10d.py` runs 32 tests with **29 failures**
(all 29 bug tests fail as unsound accepts; the 3 positive controls pass on both trees).
Three existing stale expectations accepted the old unsound behavior and were updated (listed below).

## Findings fixed

### 1. Atomic/ADC/SBB source-taint metadata and rbp operands (high)
- Inputs (all accepted on the 806 tree, phi 8/16):
  - `55 488b0c24 31d2 4811ca 488b4208 5d c3` (`adc rdx,rcx` after `xor edx,edx`
    clears CF → rdx = exact rbp pointer; read `[rdx+8]` accepted phi 16).
  - `55 488b0c24 31d2 4819ca 48f7da 488b4208 5d c3` (`sbb rdx,rcx` → -rbp;
    `neg rdx` restores exact rbp; accepted phi 16).
  - `55 488b0c24 31d2 480fc1ca 488b4208 5d c3` (`xadd rdx,rcx`, rdx=0 → rdx=rcx).
  - `55 488b0c24 31c0 31d2 480fb1ca 488b4208 5d c3` (`cmpxchg rdx,rcx`, equal → rdx=rcx).
  - `31c0 31d2 480fb1ea 488b4a08 c3` (`cmpxchg rdx,rbp` equal → rdx=rbp).
  - `31c0 480fc1c5 488b4808 c3` (`xadd rax,rbp`), `31c9 480fc1cd 488b4108 c3`
    (`xadd rbp,rcx` → rcx=old rbp), `31d2 480fc1ea 488b4208 c3` (`xadd rdx,rbp`
    → rdx=rbp, and old decoder did not even record rdx as written),
    `31c0 480fb1cd 488b4808 c3` (`cmpxchg rbp,rcx` mismatch → rax=old rbp).
  - `48872b 488b0b 488b5108 c3` (`xchg [rbx],rbp` stores exact rbp to non-stack memory);
    `480fc12b 488b0b 488b5108 c3` (`xadd [rbx],rbp` stores old mem+rbp).
- Why unsound: `adc`/`sbb`, `xadd`/`cmpxchg` reg-reg decoded as `Neutral` without
  `taint_src` (or for xadd with rbp destination/source, as `OtherRbpWrite` without
  `dest_reg`, and for memory forms without `store_reg`); the taint model lost the
  pointer source, so a later `[rdx+8]`/`[rbx]`-reloaded pointer accessed the stack
  with no bound accounting. `xadd rdx,rbp` also failed to invalidate rdx provenance/writes.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`):
  - group-1 `adc`/`sbb` 32/64 reg-reg forms now carry `taint_src=src`.
  - atomic reg-reg `xadd`/`cmpxchg` carry `taint_src=reg_n`; rbp-operand branches carry
    `taint_src="rbp"` and `dest_reg=rm_n` when the non-rbp destination is written
    (`xadd rdx,rbp` records rdx).
  - `_other_rbp_mem` accepts `store_reg`; `xchg [mem],rbp` and `xadd [mem],rbp` (w==8)
    pass `store_reg="rbp"` so the escaped-store tracking arms.
  - resolver arithmetic propagation also runs for `OtherRbpWrite` and `StackOp` with
    `extra_writes`; pointer-source test treats `rbp`/`rsp` literals and active provenance
    registers as pointer-ish sources; candidate destinations are dest_reg + extra_writes.
- Regression tests: `TestAtomicSourceTaintAndRbpOperands` (6 tests).

### 2. RORX / MOVBE / BSWAP / SHLD/SHRD / MULX / F7 memory taint holes (high)
- Inputs (all accepted on 806):
  - `55 488b0c24 c4e3fbf0d100 488b4208 5d c3` (`rorx rdx,rcx,0` exact copy);
    `... c4e3fbf0d120 c4e3fbf0d220 ...` (two 32-bit rotates reconstruct pointer).
  - `55 488b0c24 480f38f0d1 480f38f0c2 488b5008 5d c3` (`movbe` double byte swap).
  - active: `4883ec20 488d442428 480f38f0d0 480f38f0c2 488938 4883c420 c3`
    (above-entry store through reconstructed pointer).
  - `4883ec20 488d442428 480fc8 480fc8 488938 4883c420 c3` (`bswap rax` twice).
  - `55 488b0c24 31d2 480fa4ca20 48c1e220 31c0 480facc820 48c1e820 4809d0 488b4a08 5d c3`
    (shld/shrd split rbp into clean halves + shift/or rebuild exact pointer).
  - `55 488b0c24 48c7c201000000 c4e2cbf6c1 488b7608 5d c3` (rdx=1; `mulx rax,rsi,rcx`
    → rsi=rcx exact pointer); `55 488b1424 6aff c4e2fbf63424 488b5608 4883c408 5d c3`
    (tainted implicit rdx=rbp, memory -1 → rsi=rbp-1).
  - `55 488b0424 6aff 48f72424 488b4a08 4883c408 5d c3` (`mul qword [rsp]` with
    rax=rbp, memory -1 → high rdx = rbp-1; F7 memory StackOp had no taint propagation).
- Why unsound: these forms either had no source-taint metadata at all, or were surfaced
  as `StackOp`/`Neutral` with `extra_writes` that the resolver never taint-propagated;
  rotate/byteswap/shift/identity combinations reconstruct the pointer into a clean
  GPR; F7 memory preserved the tainted implicit rax but left the other implicit output
  (rdx) clean.
- Fix:
  - decoder `rorx` reg form, `movbe` reg-reg forms, `shld/shrd` reg form carry
    `taint_src`; `shld/shrd` stack/non-stack memory forms carry `store_reg=src` (w 4/8)
    so RMW slots/escaped memory taint; `bswap` reg form carries `taint_src=reg`;
    `mulx` reg form carries `taint_src=src, const_src="rdx"` and memory forms
    `taint_src="rdx"` (implicit multiplicand) via extended `_other_mem`/
    `_other_rbp_mem`.
  - resolver arithmetic now includes `StackOp` with `extra_writes` and Neutral/
    OtherRbpWrite with `extra_writes`, propagating taint when any candidate/tagged
    source is tainted or active.
- Regression tests: `TestRotateSwapAndShiftForms` (7 tests) + `test_f7_mul_memory...`.

### 3. GPR↔XMM and float-convert taint laundering (high)
- Inputs (all accepted on 806, phi 16/32):
  - `55 488b0c24 f2480f2ac1 f2480f2cc0 488b5008 5d c3` (cvtsi2sd+cvttsd2si round-trips
    exact 47-bit stack pointer; no `xmm_gpr` metadata, taint lost).
  - `55 488b0c24 c4e1f96ec1 c4e1f97ec2 488b4208 5d c3` (VEX vmovq xmm,rcx / vmovq rdx,xmm).
  - `55 488b0c24 c4e1fb2ac1 c4e1fb2cc0 488b4208 5d c3` (VEX cvtsi2sd round-trip).
  - `4883ec20 488d442420 660f6ec0 660f7ec2 488b5208 4883c420 c3` (non-VEX movq
    round-trip of an active rsp provenance register; `xmm_gpr` checked only tainted,
    not active).
- Why unsound: GPR→XMM transfers/conversions did not record the GPR source or did not
  flag active provenance; the value crosses XMM and returns to a clean GPR, then is used
  as an untracked memory base.
- Fix:
  - decoder non-VEX `0F 2A` reg form, VEX `2A` reg form, and VEX `6E` reg form set
    `xmm_gpr=src` (non-VEX movq already did).
  - resolver sets `stack_tainted=True` when `xmm_gpr` is tainted or in `active`
    (GPR→XMM source); conservative global guard rejects subsequent non-resolved reads.
- Regression tests: `TestXmmAndFloatTaint` (4 tests).

### 4. Matched `mov rsp,reg` restore erased resolver depth (high)
- Inputs (all accepted on 806, phi 16):
  - `55 4889e0 4889c4 488b0c24 488b5108 5d c3` (direct copy restore; then `[rsp]` reads
    saved rbp slot, laundering via `[rcx+8]`).
  - `55 4889e0 4889c4 4889e5 488b4d00 488b5108 5d c3` (`mov rbp,rsp` after restore
    overwrote known rbp_depth with None).
  - `55 4889e5 4889ec 488b0c24 488b5108 5d c3` (`mov rsp,rbp` restore; rbp_depth known
    but rsp depth became None).
- Why unsound: `NonConstRsp` unconditionally set `depth=None`; for a matched
  `mov rsp,reg` restore the resolver then lost all depth-based slot tracking, and a
  subsequent `mov rbp,rsp` recorded `rbp_depth=None`. Saved-rbp/tainted slots reloaded
  into GPRs escaped untracked.
- Fix (`certcheck/checker.py`): on `NonConstRsp` form `mov_rsp_reg`, compute the restored
  stack depth from the active provenance of the source register (rsp kind: `depth -
  (disp0 + rsp_delta)`; rbp kind: `rbp_depth - disp0`; literal rbp: `rbp_depth`;
  rsp: unchanged depth) before dropping rsp provenance; then `mov rbp,rsp`/`lea rbp`
  derive correct `rbp_depth`.
- Regression tests: `TestRestoreDepthAndSlotTaint` (1 test, 3 bodies).

### 5. Dropped rbp/rsp provenance copies were silently untainted (high)
- Inputs (all accepted on 806):
  - `4889e9 4889e5 488b5108 c3` (mov rcx,rbp; mov rbp,rsp; rcx still old rbp).
  - `488d6c24f8 488d4508 4889e5 488938 c3` (lea rax,[rbp+8] then rbp push).
  - `55 4889e3 4889e0 4889c4 488b0b 488b5108 5d c3` (rsp copy in rbx dropped by restore).
  - `55 4889e5 4889e3 488d6500 488b0b 488b5108 5d c3` (rsp copy dropped by lea rsp,[rbp+0]).
- Why unsound: `drop_kind("rbp")`/`drop_kind("rsp")` cleared active provenance entries on
  rbp/rsp writes/restores without tainting the registers, which still held the old stack
  addresses; later `[reg+disp]` passed unchecked.
- Fix: `drop_kind(kind)` adds dropped non-rsp/rbp register names to `tainted_regs` for
  `kind in ("rbp","rsp")` (written-register cleanup still removes genuinely overwritten
  registers; xchg_rbp sets its fresh rbp provenance after).
- Regression tests: `TestDroppedPointerCopiesAndLeave` first four tests.
- Stale existing tests updated (they asserted the unsound unchecked accept):
  - `tests/test_pointer_arith.py::TestRbpCopyProvenance.test_rbp_write_ends_mov_rbp_provenance`
    now expects `stack_ptr_escape`.
  - `tests/test_lea_access_and_crossbase.py::TestLeaDerivedStackAccess.test_lea_rbp_write_ends_provenance`
    now expects `stack_ptr_escape`.

### 6. LEAVE cleared tainted registers and dropped active pointers untracked (high)
- Inputs (accepted on 806, phi 16):
  - `55 4889e5 4889e0 c9 488b4808 c3` (rax rsp copy active before leave; after leave
    read `[rax+8]`).
  - `55 4889e5 488b0c24 c9 488b5108 c3` (rcx loaded from saved-rbp slot before leave;
    after leave `[rcx+8]`).
- Why unsound: `Leave` cleared `active` and `tainted_regs`; registers still held old
  stack pointers after the frame pop and were used as untracked bases.
- Fix: `Leave` converts active keys to `tainted_regs` and keeps existing tainted regs;
  clears only stack/rbp/rsp/const/slot state.
- Regression tests: `TestDroppedPointerCopiesAndLeave.test_leave_preserves_active_copy`,
  `test_leave_preserves_tainted_reg`.
- Stale existing test updated:
  `tests/test_leave_ripmem.py::TestLeaveTransfer.test_leave_invalidates_lea_provenance`
  both bodies now expect `stack_ptr_escape`.

### 7. Literal rbp as SIB index / LEA index (high)
- Inputs (accepted on 806, phi 8):
  - `31c0 488b0c28 c3` (`xor eax,eax; mov rcx,[rax+rbp*1]` reads `[rbp]`).
  - `31c0 488d0c28 488b11 c3` (`lea rcx,[rax+rbp*1]; mov rdx,[rcx]`).
  - `ff3428 5d c3` (`push qword [rax+rbp*1]; pop rbp; ret`).
- Why unsound: decoder allows `rbp` as a SIB index register; indexed memory/LEA
  operands only checked active/constant/tainted GPRs, not the literal `rbp` index.
  With base 0/constant the effective address is the caller's `rbp` stack pointer.
- Fix: resolver extra `escaped_reads` now flags any non-resolved memory operand with
  literal `rbp`/`rsp` in its base/index registers; 64-bit LEA taint propagation also
  treats `rbp`/`rsp` const_src/const_index as pointer-ish (taints destination).
- Regression tests: `TestLiteralRbpIndex` (3 tests).

### 8. Identity ALU/rotate/bswap operations on active provenance dropped tracking (medium-high)
- Inputs (accepted on 806, phi 32; `lea rax,[rsp+0x28]` is above-entry, then store [rax]):
  - `4883e0ff` (and rax,-1), `4883c800` (or rax,0), `4883f000` (xor rax,0),
    `48c1e000` (shl rax,0), `48c1e800` (shr rax,0), `48c1c000` (rol rax,0),
    `48c1c800` (ror rax,0), `486bc001` (imul rax,rax,1).
  - `4883ec20 488d442428 480fc8 480fc8 488938 4883c420 c3` (bswap twice identity).
- Why unsound: these exact 64-bit identity operations wrote the provenance register
  through paths not recognized by `_provenance_adjustment`; the resolver popped active
  provenance and left the register clean, so the above-entry store was accepted.
- Fix: `_provenance_adjustment` treats exact 64-bit identities (and -1, or/xor 0,
  shift/rotate by masked-zero count, `imul r,r,1`) as zero adjustments; `bswap` carries
  `taint_src=reg` so active/tainted input taints the destination.
- Regression tests: `TestIdentityProvenanceArithmetic` (3 tests) +
  `test_bswap_double_swap_active`.
- Note: non-identity unknown arithmetic on an active-provenance destination remains the
  documented baseline policy (`test_unknown_arithmetic_on_provenance_reg_ends_it`); see
  remaining notes.

## Areas audited with no new findings

- `xchg_rbp` forms: 90+rd (REX.B cannot select rbp, r13 handled), 86/87 mod=3 with
  REX.R/B, `xchg rbp,rbp`, 32/16-bit partial kills, `xchg rsp,*` rejection, interaction
  with `xchg_regs` provenance/taint swap and rbp_sp/rbp_depth clears: no unsound accept
  beyond the `xchg [mem],rbp` store metadata in finding 1.
- `rbp_depth` / depth coordinate math: mov rbp,rsp, lea rbp, push/pop rbp, rsp
  adjustments, incoming targets, calls, leave resets all matched analyzer gaps; rbp
  positive/negative/overlapping slot ranges, resolved rbp stack ops, `push [rbp+disp]`
  direct/resolved, `pop [rbp+disp]`, `lea rsp,[rbp+disp]` disp signs/rbp_depth-None and
  subsequent push/pop/spill: no additional finding beyond findings 4/5/6 (depth restore
  loss and dropped copies).
- `raw_mov` gating / matchers (`_match_spilled_origin`, `_match_slot_origin`,
  `_match_frame_restore`): only plain 0x89/0x8B memory paths set `raw_mov`; all existing
  transformed load/store tests remain conservative; no new hole found.
- Round-10 constprop ↔ taint: consts and tainted_regs are mutually exclusive;
  xor/sub-zero and constant overwrites soundly clear taint; no unsound constant
  folding from tainted values found.
- `movzx`/`movsx`/`movsxd`, `popcnt`/`lzcnt`/`tzcnt`, `bsf`/`bsr`, `setcc`,
  `bt/bts/btr/btc`, `crc32`, `cdqe/cdq/cqo`, `lahf`: results are counts/masks/truncations
  and cannot reconstruct a canonical stack pointer; intentional truncation drop remains
  documented policy. `pinsrw`/`pextrw`/`pshufb` are not in the decoder subset.
- Partial-width 8/16-bit moves/ALU and byte registers, byte `xchg`, `movbe`/`xadd` w<8:
  no full-pointer laundering construction found; `0x67` address-size and segment
  prefixes remain decoder-rejected.
- `leave` frame restoration/matcher abort and P3 probe drop: unchanged and green.

## Remaining notes

- Baseline provenance policy: unknown (non-identity) arithmetic on an active provenance
  register still ends provenance with the result treated as non-stack (e.g.
  `lea rax,[rsp+...]; add rax,rcx`, `shr rax,1`, `xadd rax,rsi` with rsi=0). This is
  pre-existing and explicitly expected by `test_pointer_arith.py`; identity operations
  were fixed in finding 8, but a full provenance-taint preservation policy would require
  updating that documented expectation.
- Calls, jumps/rets and incoming branch targets clear active/tainted/slot state
  (baseline straight-line conservatism); callee-saved registers holding pre-call stack
  pointers after a call are therefore untracked, as previously documented.
- Matched restores through a spilled slot still leave resolver `depth=None` (active
  provenance is absent); they are protected by `stack_tainted` set when the pointer spill
  store occurs. Keep that store-time global taint invariant if the resolver changes.
- `xchg`/`xadd`/`cmpxchg` with an active-provenance destination and clean source remain
  under the same baseline non-identity arithmetic policy as above.
- Report diagnostics only; no commit/push performed.
