# Red-team soundness review — round-7 constant propagation (2026-12-29)

Workdir: `D:\rq1-work\work-redteam-constprop`
Verdict: **3 bugs found and fixed** (all decode-layer high-byte / 32-bit-lea
modeling bugs that interact with the round-7 constant/provenance state).
The round-7 const metadata (`lea`/`movzx`/`movsx`/`movsxd`/shifts) and
`_const_result` themselves survived adversarial probing without an unsound
accept; the decoder fixes below close the real accepts found.

## Round-7 core: no unsoundness found

Checked and exercised with adversarial encodings in
`tests/test_redteam_constprop.py`:

- REX.W/R/X/B extension on `lea` module/rm, `movzx`/`movsx`/`movsxd`
  destinations and sources (r8–r15, r12b, r13), SIB no-base with REX.B=1
  (treated as no base, not r13), SIB index r12 with REX.X=1, SIB index rbp
  rejecting constant folding.
- High-byte 8-bit sources (`ah/ch/dh/bh`, no REX, rm 4..7) carry no
  `const_op`; `spl/bpl` with REX are excluded by rsp/rbp source checks; rsp/rbp
  sources in movsxd/movsx/movzx/lea are excluded or rejected.
- 32-bit lea result zero-extension: base/index/product/sum must each fit
  32 bits and are rejected on wrap/overflow (conservative, not unsound).
- `movsx`/`movsxd` sign-extension and 32-bit result masking; `movzx` masking.
- Shifts: count 0, width-1, width, >width (hardware count masking conservatively
  rejected), 32-bit count masking, `shl`/`sal` shifted-out bits rejected,
  `sar` only on non-negative bit patterns, `shr` exact; byte/by-CL/rotate/66
  forms carry no `const_op`.
- 66-prefixed 16-bit mov/ALU/inc-dec kills constants; `66` on shifts rejected.
- Kill order in `_resolve_lea_accesses`: `_const_result` uses pre-instruction
  map, then every written canonical GPR is killed, then `const_imm`/`new_const`
  is installed; provenance + constant remain mutually exclusive in practice;
  incoming targets, calls/jumps/rets/leave clear both.

## Bug 1 — 32-bit `lea` with an `rsp`/`rbp` base was modeled as a 64-bit stack pointer/address

`decode.py` `0x8D` ignored `REX.W` when the base was rsp/rbp, so
`lea eax,[rsp+8]` (`8d 44 24 08`) decoded as
`LeaStackAddr(base="rsp", imm=8, dest_reg="rax")`; `lea esp,[rsp+8]`
(`8d 64 24 08`) decoded as `LeaRsp(imm=8)`; `lea ebp,[rsp+8]` as `LeaRbp`;
`lea esp,[rbp+8]` as `LeaRspRbp`.

Counterexample before fix:

```
48 83 ec 20          sub rsp,0x20
8d 44 24 08          lea eax,[rsp+8]
48 89 08             mov [rax],rcx
48 83 c4 20          add rsp,0x20
c3                   ret
```

Analyzer emitted a certificate **accepted** by the checker with
`frame_bound=32` claiming the store is a stack store at `rsp+8` (depth 32).
Actual x86-64 semantics: `lea eax,[rsp+8]` computes the 64-bit EA, truncates it
to 32 bits and zero-extends `rax`, so the store targets a low-32-bit address,
not `rsp+8`; the certified stack access is false. The same hole let a 32-bit
`lea esp,...`/`lea ebp,...` be treated as a 64-bit stack-pointer write.

Fix: for `8D` with base rsp/rbp and `not rex.W`, decode as `Neutral(dest_reg)`
(no const/provenance), or `NonConstRsp` when dest is rsp, or `OtherRbpWrite`
when dest is rbp. Regression: `TestLea32StackBaseRegression`.

## Bug 2 — `8A` byte load from stack with high-byte destination misattributed the write

No-REX `8A` with reg field 4..7 means `ah/ch/dh/bh` (canonical rax/rcx/rdx/rbx),
but the stack-base branch returned `dest_reg = REGS[reg]` = `rsp/rbp/rsi/rdi`.
It neither killed the real canonical GPR's constant nor its `LeaStackAddr`
provenance (and wrongly killed rbp/rsi/rdi or skipped rsp).

Counterexamples before fix (both **accepted**):

- Provenance survives a partial write:
  `sub rsp,0x20; lea rax,[rsp-0x10]; mov ah,[rsp-0x10] (8a 64 24 f0); mov rax,[rax] (48 8b 00); add rsp,0x20; ret`
  accepted, `frame_bound=56`, with `mov rax,[rax]` folded as a stack read at
  `rsp-0x10`; hardware changed `ah`, so `rax` is no longer the stack pointer.
- Constant survives an index write:
  `sub rsp,0x20; lea rax,[rsp-0x10]; mov edx,3; mov dh,[rsp-0x10] (8a 74 24 f0); mov rcx,[rax+rdx*8] (48 8b 0c d0); add rsp,0x20; ret`
  accepted, `frame_bound=49`, folding index 3 even though `dh` clobbered the
  runtime index (`edx` becomes `0x??03`); for an out-of-frame byte the access
  leaves the certified frame.

Fix: use `_byte_canon(dest_i, rex)` for the stack-load `dest_reg`. Also use
canonical register naming for `88`/`8A` store sources (`store_reg` of `mov
[rsp],ah` was `rsp`; width-1 stores cannot pass the frame-save check, fixed for
correctness). Regression: `TestHighByteDestRegression`.

## Bug 3 — byte ALU with memory source and high-byte destination misattributed the write

In the `00..3B` ALU binary memory-source path, `dest = REGS[m["reg"]]` was used
without byte canonicalization. For no-REX reg 4..7: `ah` looked like `rsp`
(returned `NonConstRsp` for stack forms), `ch` like `rbp` (`StackOp` with
`writes_rbp=True`), `dh` like `rsi`, `bh` like `rdi`. Thus constants and
provenance on rax/rcx/rdx/rbx survived the partial write.

Counterexample before fix (**accepted**, `frame_bound=49`):

```
48 83 ec 20
48 8d 44 24 f0        lea rax,[rsp-0x10]
ba 03 00 00 00        mov edx,3
02 74 24 f0           add dh,byte [rsp-0x10]
48 8b 0c d0           mov rcx,[rax+rdx*8]
48 83 c4 20
c3
```

`add dh,[rsp-0x10]` was attributed to `rsi`, so `edx` stayed 3 and the
indexed access folded to an in-frame stack read. Non-stack forms too:
`or dh,[rcx]` (`0a 31`) left `edx` constant.

Fix: canonicalize `dest` when `byte`
(`_byte_canon(m["reg"], rex) if byte else REGS[m["reg"]]`). Regression:
`TestHighByteDestRegression` (`test_alu_mem_source_dest_canonical`,
`test_alu_mem_source_kills_dh_const`).

## Files changed in private copy

- `certcheck/decode.py` — 32-bit stack-base `0x8D` handling; canonical
  high-byte destinations in `8A` stack loads and byte ALU memory-source paths;
  canonical high-byte store source naming in `88`/`8A`.
- `tests/test_redteam_constprop.py` — new 19-test adversarial regression suite
  (round-7 REX/SIB/shift/movx probes + the three fixes).

## Tests

`python -m unittest discover -s tests` in `D:\rq1-work\work-redteam-constprop`
(456 prior + 19 new = 475, all OK):

```
.......................................................................................................................
.......................................................................................................................
.......................................................................................................................
.......................................................................................................................
........
----------------------------------------------------------------------
Ran 475 tests in 19.868s
OK
```

## Open soundness concerns

- Other pre-existing decoder canonicalization was spot-checked for byte
  opcodes (`86/87`, `80/81/83` mod=3, `F6/F7`, `FE`, `C0/D0`, `B0`, `C6`,
  `0F B0/B1/C0/C1`, `0F 90-9F`, `0F B6/B7/BE/BF`) and these use
  `_byte_canon` or have no high-byte destination; no additional hole found.
- `66`-prefixed lea/shifts are rejected; 32-bit `lea` with non-stack bases
  remains folded conservatively by `_const_result` (exact-fit only).
- The new decode choices for 32-bit stack-base `lea` (`Neutral` dest, not a
  rejection) mean a program using `lea eax,[rsp+...]` is treated as a non-stack
  pointer computation; it is accepted only as a non-stack access, never as a
  certified stack access.
