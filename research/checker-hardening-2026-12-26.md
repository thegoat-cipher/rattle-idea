# Checker/analyzer hardening — 2026-12-26

Status: hardened copy at `D:\rq1-work\work-checker2`; 97/97 unittest cases pass; no AnTT run; no
commits or pushes. The main repository was not edited except for this report; `cipher-portfolio/`
and `dec15_17_interesting.txt` were not touched. All ELF fixtures are synthesized from the Rattle
backend encoding specs; no real Rattle ELF was provided or used.

## 1. Changed / added files (under `D:\rq1-work\work-checker2`)

| Path | Change |
|---|---|
| `certcheck/decode.py` | Extended decoder: legacy-prefix parsing (`66`, `F2`, `F3`, `F0`), 16-bit forms, one-byte `imul` imm, `cmovcc`, `setcc`, `bswap`, prefetch, bit ops, `xchg`/`xadd`/`cmpxchg` (optional LOCK), SSE/SSE2 moves and scalar float ops, `roundss/sd`, `pshufd`, popcnt/lzcnt/tzcnt, VEX subset, `Guard` for any GPR vs `r15`, `LeaRspRbp`, `mov_rsp_reg` source register, memory width on `NonConstRsp` RIP loads. |
| `certcheck/checker.py` | Added `LeaRspRbp` transfer (`new depth = rbp_depth - disp`; rbp Top -> `fp_unknown`, negative -> `rsp_underflow`); test-first `cmp reg,r15; jcc outside; mov rsp,reg` guard acceptance; window reset at the checked `mov rsp,reg`; window pass follows resolved intra-function `jmp [rip+slot]` edges; `literal` witness rejects negative immediates; `rodata_const` reads the instruction's exact 4/8-byte width; P2 comments clarified for both policies. |
| `certcheck/analyzer.py` | `LeaRspRbp` fallthrough handling and explicit `fp_unknown` diagnostic (analyzer still claims rbp Top). |
| `tests/realfixtures.py` | New: flexible multi-`PT_LOAD` ELF64 builder, synthesized realistic PIE fixture (RX/R/RW, `PT_DYNAMIC` inside RW, `PT_NOTE`, `PT_GNU_STACK`, two `R_X86_64_RELATIVE` entries, rodata pointer/size slots), backend-shaped prologue/epilogue fixture, manual certificate builder. |
| `tests/test_hardening.py` | New: 18 tests covering decoder forms/rejections, P2 policy in claim and explicit modes, dynamic-site edge cases, and realistic/backend-shaped ELF fixtures. |
| `README.md` | Updated decoder table, prefix rules, `LeaRspRbp`, P2 policy note, dynamic witness rules, fixture/test layout. |
| `tests/last_run.txt` | Refreshed verbose output of the 97-test run. |

## 2. Decoder inventory and new forms

Specs read (read-only): `compiler/backend/x86/assembler/src/{instruction,encode}.rt`,
`compiler/backend/x86/assembler/specs/Encoding.antt`, `compiler/backend/x86/encode/src/{table,forms}.rt`,
`compiler/backend/x86/inst/src/lib.rt`, `compiler/backend/codegen/baseline/src/{prologue,call,frame,function,codegen,thunks,memory}.rt`,
`compiler/backend/codegen/baseline/src/statics/main_thunk.rt`, `.../statement/cases.rt`,
`.../vector/{lanes,masked}.rt`, `.../number/float.rt`, `compiler/backend/codegen/optimizing/emit/src/encode.rt`,
`compiler/backend/codegen/optimizing/ir/mid/src/lib.rt`.

Gaps found in the baseline decoder: no legacy-prefix handling beyond endbr64; no 16-bit forms; no
`cmov`/`setcc`/`bswap`/prefetch/bit-test; no `xchg`/`xadd`/`cmpxchg`; no SSE/SSE2 scalar moves or
float ops; no VEX; `Guard` only `cmp rsp,r15`; `lea rsp,[rbp+disp]` classified `NonConstRsp`; no
one-byte `imul` imm; no `mov rsp,reg` source register for test-first guards.

New supported forms and classification:

- **Prefixes**: `66` on 16-bit `mov`/ALU/test/group-1/group-3/`FF` inc-dec and on the listed SSE
  forms; `F2`/`F3` on scalar float moves/arithmetic/converts and `F3` popcnt/lzcnt/tzcnt; `F3 90`
  pause; `F3 0F 1E FA` endbr64; `F0` LOCK only on `xchg` (`86/87`), `xadd` (`0F C0/C1`) and
  `cmpxchg` (`0F B0/B1`) with memory operands. Other prefix/opcode combinations reject
  `unsupported_instr`; LOCK with a register operand rejects `decode`.
- **Integer/ALU**: one-byte `69/6B` `imul r,r/m,imm32/imm8`; `0F 40–4F` `cmovcc`; `0F 90–9F`
  `setcc`; `0F C8–CF` `bswap`; `0F 18 /0–/3` prefetch; `0F A3/AB/BB` `bt/bts/btc`; `0F B0/B1`
  `cmpxchg`; `0F C0/C1` `xadd`; `86/87` `xchg`; `66` 16-bit `mov`/ALU/test/group-1/group-3/`FF`.
  Register writes to `rsp`/`rbp` classify `NonConstRsp`/`OtherRbpWrite`; partial `spl`/`bpl`/`sp`
  writes classify `NonConstRsp` (`partial_rsp`); stack memory operands classify `StackOp` with
  read/write flags and width; stack-pointer escapes into another GPR/XMM reject
  `unsupported_operand`.
- **SSE/SSE2**: `0F 10/11` (`movups/movupd/movss/movsd` with `66`/`F2`/`F3`), `66/F3 0F 6F/7F`
  (`movdqa/movdqu`), `66 0F 6E/7E` (`movd/movq`), `0F 2E`/`66 0F 2E` (`ucomiss/ucomisd`),
  `F2/F3 0F 58/59/5C/5E/51/5A` scalar float arithmetic/converts, `F2/F3 0F 2A/2C` int/float
  converts, `F3 0F B8/BC/BD` popcnt/lzcnt/tzcnt, `66 0F 70` `pshufd`, `66 0F 3A 0A/0B`
  `roundss/roundsd`. Register forms are `Neutral`; stack memory forms are `StackOp` with width
  4/8/16; GPR destinations `rsp`/`rbp` classify `NonConstRsp`/`OtherRbpWrite`; XMM source from
  `rsp`/`rbp` rejects `unsupported_operand`.
- **VEX subset** (`C5`/`C4`, maps `0F`/`0F38`/`0F3A`): `vzeroupper`, `vmovups/upd/ss/sd`,
  `vmovaps/apd`, `vmovdqa/dqu`, `vmovq`, packed/scalar float arithmetic/converts, `vucomis*`,
  `vpmovmskb`/`vmovmsk*`, `vpcmpeqq`, `vfmadd*`, `vpbroadcast*`, `rorx`, `mulx`. Stack memory
  forms are `StackOp` with VEX.L width 16/32 or scalar 4/8; register forms `Neutral`; stack-pointer
  escapes reject `unsupported_operand`.
- **Guard / rbp-relative rsp**: `cmp r,r15` (REX.W, `39`/`3B`, either order, `r != r15`) decodes
  `Guard` with `reg = r`; `lea rsp,[rbp+disp]` decodes `LeaRspRbp`; `mov rsp,reg` records the
  source register in `reg` for test-first guard matching.

Frozen rejection expectations preserved: non-VEX `0F 28/29` movaps remains `unsupported_instr`
(existing test), as do `66 50`, MMX `0F 6B`, non-endbr64 `F3 0F 1E`, LOCK on unsupported opcodes,
unknown VEX opcodes, `06`, and `FF /3`. All 79 baseline tests still pass unchanged.

## 3. P2 window policy coverage

P2 is enforced under both `claim` and `explicit` policies; the explicit policy adds P3 page-probe
witnesses on top of P1+P2. New tests cover:

- Positive explicit policy: touch store at depth 4096, `sub rsp,4096`, `cmp rsp,r15`, `jb` trap,
  `add rsp,4096`, `ret`; analyzer synthesizes the witness, checker accepts under `explicit`
  (`w_max = 4096`), and rejects the same certificate under `claim` with `probe_unexpected`.
- Negative explicit policy: two `sub rsp,0x1000` before any guard reject `window_exceeded` under
  both `claim` and `explicit`; P2 runs before P3, so `explicit` reports `window_exceeded` rather
  than `probe_missing`.
- Explicit `E_sig + W_max > reserve`: one-touch explicit certificate with `E_sig = 4102` rejects
  `window_exceeded` under `explicit`.
- Test-first guard shape: `cmp rax,r15; jb outside; mov rsp,rax` is accepted as a guard shape
  (reaches `unsupported_rsp`/`dynamic_witness` at the dynamic site, not `decode_mid`);
  `cmp rax,r15; jb outside; ret` rejects `decode_mid`; classic `cmp rsp,r15; jb outside; ret`
  accepts.
- Window pass follows resolved intra-function `jmp [rip+slot]` jump-table edges: a table target
  that lowers `rsp` by 8192 rejects `window_exceeded` at the target pc.

Design note: `esig-probing-memo-2026-12-23.md` §3.2 recommends making P2 a fallback/gated policy
and removing default `W_max` rejection; the existing design §2.6 and baseline tests (A23,
`test_R_window_accumulates_without_guard`, `test_R_sig_plus_wmax_exceeds_reserve`) require P2 in
the default `claim` policy, so that behavior is retained and now explicitly tested for `explicit`.

## 4. Dynamic-site coverage

`DynEntry` handling was verified and tightened:

- `literal`: only `mov rsp, imm`; now requires `0 <= imm <= max_delta` (negative immediates such as
  `mov rsp, -1` reject `dynamic_witness`).
- `rodata_const`: only `mov rsp, [rip+disp]`; `source` must equal the effective address; source must
  be in a `PF_W`-clear `PT_LOAD`; reads the instruction's exact width (4 bytes for a 32-bit load,
  8 bytes for a 64-bit load) and requires `word <= max_delta`.
- Hull: `scope`/`alloc` use `[lo, hi + max_delta]`; `tls` rejects `tls_charge` before witness
  verification; `max_delta = 0` with a zero word accepts; hull exceeding the next claim rejects
  `interval_inconsistent`; hull exceeding `MAX_PHI` rejects `interval_overflow`.
- Structural: dynamic site as last instruction rejects `decode_overrun`; `DynEntry` on a
  non-dynamic instruction rejects `dynamic_witness`; `DynEntry.pc` not an instruction start rejects
  `dynamic_uncovered`; unsorted/duplicate entries reject `malformed`; `source` with `literal` and
  missing `source` with `rodata_const` reject `malformed`.
- Tests cover literal accept/bounds/negative, rodata 8-byte and 4-byte accepts and bounds, short
  read-only segment exact-width rejection, hull edges, tls, source schema errors, and structural
  edges.

## 5. Real-ELF tests (synthesized fixtures)

`tests/realfixtures.py` builds ELF64 files with multiple `PT_LOAD` segments (RX text, R rodata, RW
data), `PT_DYNAMIC` inside the RW load, `PT_NOTE`, `PT_GNU_STACK`, and two `R_X86_64_RELATIVE`
entries. Fixtures are synthesized from the backend encoding specs, not produced by a real Rattle
build.

- **Realistic PIE fixture**: `main` (endbr64, classic prologue, stack store, direct call, memory
  indirect `call [rip+slot]`, register indirect `call rax` with `mov rax,[rip+slot]` provenance,
  `movq`, `movsd`, `cmovne`, `sete`, `imul` imm, `popcnt`, `vzeroupper`, epilogue), `h`
  (frame-pointer-less prologue, `movq`, `movsd`, `movdqu`, `movdqa`, `movups`, `movss`, `addsd`,
  `ucomisd`, `roundsd`, `cmovne`, `sete`, `imul`, `popcnt`, `vzeroupper`, epilogue), `g` (`ret`).
  Analyzer emits `phi = {0: 48, 1: 64, 2: 8}`, `w_max = 64`; checker accepts; emission and checking
  are deterministic; both indirect sites list target id 2; removing id 2 from the memory-indirect
  site rejects `target_closure`; ET_EXEC variant rejects `elf_header`; writable-text variant
  rejects `writable_text`.
- **Realistic multi-load dynamic site**: `mov rsp,[rip+disp]` to a rodata 8-byte word in a
  two-`PT_LOAD` ELF; manual `DynEntry` with `rodata_const` accepts.
- **Backend-shaped fixture**: `mov [rsp-8],rbp; lea rbp,[rsp-8]; sub rsp,0x20; mov [rsp+0x10],rdi;
  movq xmm0,rax; movsd [rsp+0x18],xmm0; lea rsp,[rbp+8]; mov rbp,[rbp]; ret`. Manual certificate
  with rbp intervals accepts (`phi = 32`, `w_max = 32`); analyzer fails with `fp_unknown` (documented
  analyzer gap). `lea rsp,[rbp+8]` with rbp Top rejects `fp_unknown`; `lea rbp,[rsp-8];
  lea rsp,[rbp+16]` rejects `rsp_underflow`.

## 6. Test count and exact output

Before hardening (baseline copy): 79 tests, all passing.

After hardening, from `D:\rq1-work\work-checker2`:

Command:

```text
python -m unittest discover -s tests
```

Output:

```text
.................................................................................................
----------------------------------------------------------------------
Ran 97 tests in 0.545s

OK
```

Verbose output is saved in `tests/last_run.txt` (97 tests, OK). The 79 baseline tests are unchanged
and pass; 18 new tests are in `tests/test_hardening.py`.

## 7. Spec ambiguities and remaining gaps

1. **`lea GPR,[rbp/rsp+disp]` remains `unsupported_operand`.** The baseline test
   `test_R_unsupported_operand` requires `lea rax,[rbp+8]` to reject, so the real backend
   `open_frame` sequence (`lea rax,[rbp-size]` followed by `cmp rax,r15; jb; mov rsp,rax`) cannot
   be certified end-to-end yet. `LeaRspRbp` (`lea rsp,[rbp+disp]`) is supported.
2. **Non-VEX `movaps` (`0F 28/29`) remains `unsupported_instr`.** The baseline test
   `test_R_unsupported_instr_and_decode` requires `0F 28 C0` to reject; the optimizing backend emits
   `Movaps`, so that form is still outside the subset. VEX `vmovaps/vmovapd` is supported.
3. **Test-first `LowerStack` dynamic witness.** `cmp reg,r15; jb outside; mov rsp,reg` is recognized
   as a guard shape and the window resets at the checked `mov rsp,reg`, but stage-L1 `DynEntry`
   witnesses cannot verify `mov rsp,reg`: `literal` requires `mov rsp,imm`, and `rodata_const`
   requires `mov rsp,[rip+disp]`. A `DynEntry` on `mov rsp,reg` therefore rejects
   `dynamic_witness`. Real backend `LowerStack` sites remain outside stage L1.
4. **Broader optimizing-backend vector forms.** VEX support is a subset (moves, scalar/packed
   float, FMA, broadcast, compare, popcnt-style signs, rorx, mulx). Non-VEX `0F 38` mix/FMA forms,
   `0F 3A 4C`, and many optimizing `Long` vector operations/shifts are still `unsupported_instr`.
5. **32-bit `mov rsp,imm32` semantics.** The prototype treats any `mov rsp,imm` as a lowering
   amount for `literal` witnesses; a 32-bit write to `esp` actually zero-extends an absolute value
   into `rsp`. Negative immediates are now rejected, but the positive 32-bit case remains a
   prototype interpretation rather than a precise address semantics.
6. **`rodata_const` and RELA.** `rodata_const` reads raw file bytes from a `PF_W`-clear `PT_LOAD`
   and does not apply an `R_X86_64_RELATIVE` addend if a relocation covers the size word. The design
   says a 4- or 8-byte word at `source`; the checker now uses the instruction's exact width.
7. **Dynamic hull conservatism.** `scope`/`alloc` always use `[lo, hi + max_delta]`, including
   `literal` witnesses; this is conservative but loses precision.
8. **P2 guard shapes.** Only `cmp rsp,r15` and the direct test-first
   `cmp reg,r15; jcc outside; mov rsp,reg` shape are recognized. In-function trap blocks and other
   branch layouts are not; `cmp reg,r15; jcc outside` without the following `mov rsp,reg` rejects
   `decode_mid`. Register jump tables remain unmodeled in the window pass and analyzer; only
   resolved `jmp [rip+slot]` intra edges are followed.
9. **Analyzer limits.** Analyzer still claims rbp Top (backend-shaped rbp functions fail
   `fp_unknown`), emits no dynamic certificates, uses crude widening after 64 updates, and resolves
   register-indirect targets by a linear `mov reg,[rip+disp]` provenance heuristic plus hints.
10. **ELF scope.** Checker accepts ET_DYN only; ET_EXEC rejects `elf_header` per design and baseline
    tests. `R_X86_64_NONE` is rejected as an unknown relocation type; `PT_LOAD` `p_align` is not
    checked; sections/symbols are ignored. Realistic fixtures cover multiple `PT_LOAD`, RX/RW,
    `PT_DYNAMIC` inside a load, `PT_NOTE`, `PT_GNU_STACK`, and RELA slots.
11. **Resource step budget.** The design's `10^8` elementary-step wall-clock cap is still bounded
    structurally rather than counted literally (unchanged from baseline).
12. **Fixtures are synthesized.** No real Rattle ELF was available; all realistic/backend-shaped
    fixtures are constructed from the backend encoding specs. No AnTT run was performed.

## 8. Integration note

Copy the hardened directories back to the main prototype tree:

```text
D:\rq1-work\work-checker2\certcheck\  ->  prototype\cert-checker\certcheck\
D:\rq1-work\work-checker2\tests\      ->  prototype\cert-checker\tests\
```

`README.md` can be copied alongside; `__pycache__` directories can be omitted. Then run from
`prototype\cert-checker\`:

```text
python -m unittest discover -s tests
```

Expected result: 97 tests, OK. No third-party packages; Python 3 stdlib only (tested on 3.13).
