# Red-team round 10c — 788-tree soundness audit (round-10b mechanisms) — 2026-12-30

Workdir: `D:\rq1-work\work-redteam-round10c` (copy of repo `prototype/cert-checker` 788-test tree).
Pristine comparison copy: `D:\rq1-work\work-redteam-round10c-pristine` (repo copy, untouched).
Private tree result: **806 tests OK** (788 baseline + 18 new in `tests/test_redteam_round10c.py`).
`tests/test_certcheck.py` sha256 unchanged:
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
Repo untouched; no commit/push; all edited/added files UTF-8 LF no BOM.

On the pristine 788 tree, `tests/test_redteam_round10c.py` runs 18 tests with **15 failures**
(all 15 bug tests fail as unsound accepts; 3 positive controls pass on both trees).

## Findings fixed

### 1. 64-bit `xchg` with `rbp` leaves the other GPR's rbp provenance untracked (high)
- Inputs (all accepted on the 788 tree at phi 8):
  - `xchg rax,rbp; mov rcx,[rax+8]; ret` (`48 95 48 8b 48 08 c3`)
  - `xchg rax,rbp; mov [rax+8],rcx; ret` (`48 95 48 89 48 08 c3`)
  - `xchg rcx,rbp; mov rcx,[rcx+8]; ret` (`48 87 cd 48 8b 49 08 c3`)
    and `mov [rcx+8],rcx` (`48 87 cd 48 89 49 08 c3`)
  - reversed ModRM `xchg rcx,rbp` (`48 87 e9 ...`)
  - `xchg r8,rbp` (`49 87 e8 49 8b 50 08 c3`, `49 87 e8 49 89 50 08 c3`)
- Why unsound: `xchg rax,rbp` (and the 86/87 mod=3 forms) decoded as
  `OtherRbpWrite extra_writes=(other,)`; the resolver only dropped both operands from
  `active` and did not give the other GPR rbp provenance. `rax` (or `rcx`/`r8`) then holds
  the full frame pointer, but later `[rax+disp]` accesses are treated as ordinary non-stack
  argument memory and pass all stack bound/above-entry checks. Direct `mov reg,rbp` would
  have produced rbp-based provenance and rejected `fp_unknown`.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`): additive `Instr.xchg_rbp` set only for
  full 64-bit register `xchg` involving rbp (90+rd with REX.W, and 86/87 mod=3 w==8; 32/16-bit
  and `xchg rbp,rbp` stay conservative). Resolver installs `active[other]=("rbp",0,0)` after the
  instruction cleanup so the swapped rbp value gets normal rbp-based provenance and is rejected
  by the existing `fp_unknown` path; rbp itself is dropped via `OtherRbpWrite`. `xchg rsp,*`
  stays rejected as `unsupported_dynamic` (`xchg_rsp`), and 32-bit `xchg eax,ebp` stays accepted
  as analyzed (control).
- Regression tests: `TestXchgRbpProvenance` (6 tests incl. 32-bit control).

### 2. rbp-relative stack slots never carry taint; saved rbp / tainted pointer laundering via `[rbp+disp]` (high)
- Inputs (all accepted on the 788 tree):
  - `push rbp; mov rbp,rsp; mov rcx,[rbp]; mov rdx,[rcx+8]; pop rbp; ret`
    (`55 48 89 e5 48 8b 4d 00 48 8b 51 08 5d c3`) — accepted phi 16; reads saved rbp from stack
    then uses it as base untracked.
  - `push rbp; mov rbp,rsp; sub rsp,0x20; mov rcx,[rsp+0x20]; mov [rbp-8],rcx;
    mov rdx,[rbp-8]; mov rax,[rdx+8]; add rsp,0x20; pop rbp; ret` — accepted phi 40.
  - `push rbp; mov rbp,rsp; push qword [rbp]; pop rcx; mov rdx,[rcx+8]; pop rbp; ret`
    (`55 48 89 e5 ff 75 00 59 48 8b 51 08 5d c3`) — accepted phi 24.
  - resolved rbp provenance: `push rbp; mov rbp,rsp; sub rsp,0x20; mov rcx,[rsp+0x20];
    lea rdx,[rbp-8]; mov [rdx],rcx; mov rax,[rdx]; mov rdx,[rax+8]; add rsp,0x20; pop rbp; ret`
    (`55 48 89 e5 48 83 ec 20 48 8b 4c 24 20 48 8d 55 f8 48 89 0a 48 8b 02 48 8b 50 08 48 83 c4 20 5d c3`)
    — accepted phi 40.
- Why unsound: round-10b `slot_ranges`/`_slot_read`/`_slot_written` only covered rsp-based
  `StackOp`/resolved accesses and `push [rsp+disp]`. `StackOp base=rbp` reads/writes, resolved
  `la.base=rbp` accesses, and `push [rbp+disp]` were ignored (except a narrow store-rbp →
  global `stack_tainted` case). Loading saved rbp or tainted-pointer spills from rbp-relative
  slots produced an untracked GPR whose `[reg+disp]` access bypassed all stack checks.
- Fix (`certcheck/checker.py`): resolver tracks `rbp_depth` (stack-depth coordinate of rbp when
  `rbp_sp`, set by `MovRbpRsp`/`LeaRbp`, cleared on rbp writes/incoming/terminators/leave),
  and applies `slot_ranges` overlap taint to `StackOp base=rbp` reads/writes, resolved
  `la.base=rbp` reads/writes, and `push [rbp+disp]` reads; fallback raises `stack_tainted` for
  rbp/known-sp/tainted stores to rbp-based slots when gap unknown.
- Regression tests: `TestRbpSlotTaint` (7 tests incl. clean rbp-local control).

### 3. `lea rsp,[rbp+disp]` reset resolver depth to None while rbp depth stayed known; slot tracking silenced (high)
- Inputs (all accepted on the 788 tree):
  - `push rbp; mov rbp,rsp; sub rsp,0x20; mov rcx,[rsp+0x20]; lea rsp,[rbp+0];
    mov [rbp-8],rcx; mov rdx,[rbp-8]; mov rax,[rdx+8]; pop rbp; ret`
    (`55 48 89 e5 48 83 ec 20 48 8b 4c 24 20 48 8d 65 00 48 89 4d f8 48 8b 55 f8 48 8b 42 08 5d c3`)
    — accepted phi 40.
  - `push rbp; mov rbp,rsp; lea rsp,[rbp+0]; pop rcx; mov rdx,[rcx+8]; ret`
    (`55 48 89 e5 48 8d 65 00 59 48 8b 51 08 c3`) — accepted phi 8/16.
- Why unsound: `LeaRspRbp` dropped all `rsp` provenance and set `depth = None`. The slot taint
  block was gated on `depth is not None`, and `Pop` depth tracking was too, so subsequent
  rbp-relative spills and pops of the saved-rbp slot were invisible to taint while rbp remained
  a known stack pointer. Pointers reloaded from the tainted slots escaped untracked.
- Fix (`certcheck/checker.py`): `LeaRspRbp` now sets `depth = rbp_depth - disp` when
  `rbp_sp` and `rbp_depth` are known (exact stack coordinate, matching the P2/P3 gap arithmetic);
  plus an explicit rbp-slot tracking path for the remaining `depth is None` case (NonConstRsp
  etc.) so rbp-based slots still taint/flag.
- Regression tests: `TestRbpSlotTaint.test_lea_rsp_rbp_keeps_depth_for_slot_tracking`,
  `test_pop_after_lea_rsp_rbp_tainted`.

### 4. Tainted-pointer GPR laundering through arithmetic and cmov dest retention (high)
- Inputs (all accepted on the 788 tree; base is
  `push rbp; mov rcx,[rsp]; <op>; mov rdx,[rcx+8]; pop rbp; ret`):
  - `imul rcx,rcx,1` (`48 6b c9 01`); `imul rdx,rcx,1` (`48 6b d1 01`, source taint)
  - `add rcx,rdx` (`48 01 d1`), `sub rcx,rdx` (`48 29 d1`)
  - source taint `add rdx,rcx` (`48 01 ca`), `sub rdx,rcx` (`48 29 ca`)
  - `and rcx,-16` (`48 83 e1 f0`), `xor rcx,0` (`48 83 f1 00`)
  - `shl rcx,0` (`48 c1 e1 00`), `rol rcx,0` (`48 c1 c1 00`)
  - `neg rcx` (`48 f7 d9`), `not rcx` (`48 f7 d1`)
  - source taint `and rdx,rcx` (`48 21 ca`)
  - cmov dest-tainted/source-clean: `xor edx,edx; cmovne rcx,rdx; mov rdx,[rcx+8]`
    (`55 48 8b 0c 24 31 d2 48 0f 45 ca 48 8b 51 08 5d c3`) — accepted phi 16 (cmovne not taken
    after xor sets ZF=1, so rcx retains the rbp pointer).
- Why unsound: resolver taint propagation only covered 64-bit mov copies, `lea`, `xchg`, and
  cmov when the *source* was tainted. Every write not explicitly handled removed the register
  from `tainted_regs`; add/sub reg-reg had no decode source metadata, so both dest-tainted and
  source-tainted pointer arithmetic lost taint, and cmov with a previously tainted destination
  dropped it unless the source was also tainted. The result is an rbp-derived pointer in an
  untracked GPR whose `[reg+disp]` access bypasses stack bounds.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`): additive `Instr.taint_src` on 32/64-bit
  `add/sub r,r` reg-reg forms; checker preserves taint conservatively through 64/32-bit
  arithmetic/bitwise/shift/rotate/imul/mul/div operations when either dest or a source
  (`const_src`/`const_index`/`taint_src`) is tainted, propagates source taint to dest, and keeps
  old taint on a written tainted GPR unless the instruction is an explicit clean overwrite
  (constant, zero idiom, pure mov, lea, movzx/movsx, memory load, pop, GPR<-XMM, xchg). cmov now
  keeps taint when either `cond_src` or the old dest is tainted (conditional non-taken path).
- Regression tests: `TestTaintArithmeticLaundering` (5 tests incl. clean overwrite controls
  `xor ecx,ecx` / `xor rcx,rcx`).

## Areas audited with no new findings

- `raw_mov` gating: grep confirms only the plain 0x89/0x8B memory store/load paths (`_mem_store_from`
  raw_mov=True / `_mem_load_to` raw_load=True at `decode.py` lines 816/836) set the raw flags;
  movbe/popcnt/imul/cvt/cmov/SSE/byte/xchg memory paths decode raw_mov False (or unset), and
  `_other_mem`/`_other_rbp_mem` carry the flag. Both `_match_spilled_origin` and
  `_match_frame_restore` require raw_mov on `StackOp` and folded `Neutral` slot loads/stores
  (plus width 8 and matching base/dest/store). No transformed form retains raw_mov=True and no
  plain 64-bit mov load/store path lost the flag (false rejects only).
- P3 `LeaRspRbp` probe drop: `_static_drop_amount` lowering `-(gap+disp)` with exact in-block
  gap, else claimed `(rbp_hi-disp)-lo`, else `-disp`; zero/negative/positive disp and multiple
  `lea rbp`/`lea rsp` sequences update `rbp_gaps` consistently (`LeaRspRbp` sets gap `-disp`).
  `_check_probe_witness` reuses the same formula and positive-lowering/touch-depth checks; no
  unsound accept found.
- `xchg_regs` non-rbp provenance swap: 64-bit pair swap, 32/16-bit partial kill, `xchg rsp,*`
  rejected via `xchg_rsp`/`unsupported_dynamic`, taint swap both directions correct; only the
  rbp side was missing (finding 1).
- Round-10 constprop/rotate/F7/packed SSE2 interactions: targeted adversarial spot checks of
  constant/taint interactions found no new unsound accept beyond the arithmetic taint finding
  above; existing 788 tests pass unchanged.

## Remaining notes

- Taint preservation is intentionally conservative: arithmetic on a tainted GPR that could be
  re-used to form a pointer (neg/not/shift/etc.) now retains taint and may false-reject clean
  shapes. `movzx`/`movsx`/`movsxd` and 32-bit/16-bit zero-extending overwrites still drop taint
  (result is not a canonical 64-bit stack pointer).
- `slot_ranges` grows monotonically within a straight-line segment (no slot clearing), which is
  a conservative false-reject source only.
- `rbp_depth` is preserved across rsp adjustments/`LeaRspRbp` but cleared on rbp writes,
  incoming targets, calls/jumps/rets and `Leave`, matching the existing `rbp_sp` reset points.
