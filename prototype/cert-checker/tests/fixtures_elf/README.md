# tests/fixtures_elf — synthetic Rattle-shaped static-PIE fixtures (E7 / B4 prep)

Synthetic only: no real Rattle build artifact is checked in. The binary is
byte-built deterministically by `rattle_pie.py` (x86-64 ELF64, ET_DYN, no
PT_INTERP) and regenerated with:

```
python tests/fixtures_elf/build_fixtures.py
```

## Files

- `rattle_pie.py` — ELF/fixture builder (`build_rattle_pie()`, `build_plan_obj()`,
  `FUNCS`, `EXTRA_FUNCS`, `jump_table_targets()`).
- `build_fixtures.py` — deterministic regeneration script.
- `rattle_shapes_pie.elf` — 16384-byte ELF64 PIE fixture,
  sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`.
- `rattle_shapes_pie.plan.json` — strict `rq1-stack-cert-job/1` job document
  for the fifteen certified functions mir 0..14 (consumed by
  `python -m certcheck.emit_cli`), size 1681 B, sha256
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`.

## ELF shape

All vaddrs are link-time PIE vaddrs (offset == vaddr):

| phdr | flags | off/vaddr | contents |
|---|---|---|---|
| PT_LOAD | R | 0x0000 | ELF header, 7 phdrs, PT_NOTE bytes |
| PT_LOAD | R E | 0x1000 | text (0xA00 bytes): 15 certified + 9 probe functions |
| PT_LOAD | R | 0x2000 | rodata: raw slot 0x2000, RELA slot 0x2010, RELA table 0x2020 (2 x 24B) |
| PT_LOAD | R W | 0x3000 | data: RELA-covered pointer 0x3000, escape-probe slot 0x3010, PT_DYNAMIC at 0x3080 |
| PT_DYNAMIC | R W | 0x3080 | DT_RELA=0x2020, DT_RELASZ=48, DT_RELAENT=24, DT_NULL |
| PT_NOTE | R | 0x0200 | 32 zero bytes |
| PT_GNU_STACK | R W | 0 | non-exec stack |

RELA entries (`R_X86_64_RELATIVE`): `0x2010 -> jump_table_rela target`,
`0x3000 -> 0x2000` (cross-segment data pointer).

## Certified functions (`FUNCS`, mir 0..14)

| mir | entry | form exercised |
|---|---|---|
| 0 `std_leave` | 0x1000 | `push rbp; mov rbp,rsp; sub rsp,0x30` prologue; `lea rax,[rsp+0x20]`/`lea rdx,[rbp-0x18]`/`lea rcx,[rsp+8]` lea-derived stack accesses; `call leaf`; `leave`; `ret` |
| 1 `leaf` | 0x1100 | standard prologue; `mov [rsp+8],rdi`; `leave`; `ret` |
| 2 `frame_lea_above_save` | 0x1140 | `lea rax,[rsp-0x48]`; `cmp rax,r15; jb` trap; above-entry `mov [rsp+8],rbp` save; `lea rbp,[rsp-8]`; `mov rsp,rax` matched restore; `lea rcx,[rbp-0x10]` store; `lea rsp,[rbp+8]`; `mov rbp,[rbp]`; `ret` |
| 3 `jump_table_raw` | 0x1200 | prologue; `jmp [rip+0x2000]` raw slot -> intra-function target 0x1213; dead `ret`; `add rsp,0x20; pop rbp; ret` |
| 4 `jump_table_rela` | 0x1280 | same with RELA-covered slot 0x2010 -> target 0x1293 |
| 5 `spilled_restore` | 0x1300 | prologue; `mov rax,rsp`; `sub rsp,0x28`; `mov [rbp-8],rax` spill; `mov rax,[rbp-8]` reload; `mov rsp,rax` spilled restore (disp 40); `pop rbp`; `ret` |
| 6 `push_pop_mem` | 0x1380 | prologue; `push [rsp+0x10]`; `pop [rsp+0x10]`; `push [rbp-0x10]`; `pop rcx`; lea-derived store; `leave`; `ret` |
| 7 `probe_drop` | 0x1400 | `mov [rsp-4096],rdi`; `sub rsp,4096`; `cmp rsp,r15; jb` trap; `add rsp,4096`; `ret` (P3 witness required under `explicit`) |
| 8 `shld_shrd_forms` | 0x1500 | prologue; `shld rax,rcx,4`; `shld rdx,rsi,cl`; `shrd rax,rcx,8`; `shrd qword [rsp+0x10],rcx,3` (stack read+write); `shld r8,r9,1`; stack store; `add rsp,0x20; pop rbp; ret` |
| 9 `movbe_crc32_forms` | 0x1580 | prologue; `movbe rax,[rsp+0x10]`; `movbe [rsp+0x18],rax`; `movbe rdx,rax`; `crc32 rax,[rsp+0x10]` (qword); `crc32 ecx,[rsp+0x14]` (dword); `crc32 r9d,[rsp+0x1c]` (dword); `crc32 r10,[rsp+0x10]` (qword); `bswap rax`; `popcnt r11,rax`; `lzcnt r12,r11`; `tzcnt r13,r12`; `lfence`; `mfence`; `sfence`; `clflush [rsp+0x10]`; `add rsp,0x20; pop rbp; ret` |
| 10 `call_loop` | 0x1600 | prologue `sub rsp,0x10`; `xor ecx,ecx`; `L: call leaf` at depth 24 (8 mod 16) inside a stable-depth loop (`inc rcx; cmp rcx,4; jl L`); `add rsp,0x10; pop rbp; ret` (P2 window: call is a transient dip, no per-lap +8 growth) |
| 11 `const_index_fold` | 0x1640 | prologue `push rbp; mov rbp,rsp; sub rsp,0x30`; `mov edx,2` (32-bit imm zero-extended); `lea rax,[rsp-0x20]`; `mov rcx,[rax+rdx*8]` (constant-index folded: disp `-0x20 + 2*8 = -0x10`, access depth 72, read bound 80); `leave`; `ret` |
| 12 `const_prop_chain` | 0x1680 | prologue `push rbp; mov rbp,rsp; sub rsp,0x30`; `mov ecx,1`; `mov edx,ecx` (copy); `add rdx,1` (ALU → 2); `movzx eax,dl` (→ 2); `lea rdx,[rax+1]` (constant lea → 3); `lea rax,[rsp-0x20]`; `mov rcx,[rax+rdx*8]` (folded: disp `-0x20 + 3*8 = -8`, rsp depth 56, access depth 64, read bound 72); `leave`; `ret` |
| 13 `bitwise_const_chain` | 0x16C0 | prologue `push rbp; mov rbp,rsp; sub rsp,0x30`; `mov ecx,6`; `imul edx,ecx,3` (→ 18); `and edx,0x1f` (→ 18); `or edx,5` (→ 23); `xor edx,0x15` (→ 2); `not edx` (→ 0xfffffffd); `neg edx` (→ 3); `lea rax,[rsp-0x20]`; `mov rcx,[rax+rdx*8]` (folded: disp `-0x20 + 3*8 = -8`, rsp depth 56, access depth 64, read bound 72); `leave`; `ret` |
| 14 `backend_ops_round8` | 0x1780 | 98 B round-8 integer/SSE forms: prologue `push rbp; mov rbp,rsp; sub rsp,0x40`; `mov [rsp+0x10],rdi`; `movdqu xmm0,[rsp+0x10]` (read 16); `movq xmm1,rax` (66 48 0F 6E); `movq [rsp+0x18],xmm1` (66 0F D6 store 8); `movq xmm2,[rsp+0x20]` (F3 0F 7E load 8); `cmovne rax,rcx`; `setne al`; `bsf r8,rax`; `bt rax,5`; `bts qword [rsp+0x28],3` (RMW 8); `xadd [rsp+0x30],rdx` (RMW 8); `cmpxchg [rsp+0x38],rsi` (RMW 8); `adc r9,r10`; `imul rbx,rsi,7`; `not rdx`; `neg rcx`; `pause`; `prefetcht0 [rsp+0x10]` (read width 1); nop dword; `leave`; `ret`; phi 72 |

Expected analyzer/checker results (claim policy):

- frame bounds: `{0:64, 1:24, 2:72, 3:40, 4:40, 5:48, 6:56, 7:4104, 8:40, 9:40, 10:32, 11:80, 12:72, 13:72, 14:72}`
- `w_max = 4096` (from mir 7; mir 10 contributes 32 = 24 depth + 8 call peak);
  all `dynamic` lists empty; all `probes` lists empty under `claim`;
  `explicit` synthesizes one probe for mir 7
  (`drop_pc=0x1408, touch_pcs=[0x1400], ks=[4096]`).
- jump-table `targets`: mir 3 pc `0x120c -> [3]`, mir 4 pc `0x128c -> [4]`;
  no other function has `targets`.
- `claim`-emitted certificate: accepted under `claim`, rejected under
  `explicit` (`probe_missing`); `explicit`-emitted certificate: accepted under
  `explicit`, rejected under `claim` (`probe_unexpected`).

## Extra probe functions (`EXTRA_FUNCS`, mir 15..23, not in the plan)

| mir | entry | probe |
|---|---|---|
| 15 `panic_ud2` | 0x1480 | `ud2` -> analyzer `unsupported_instr` (runtime-only) |
| 16 `unmatched_mov_rsp_reg` | 0x1490 | `mov rsp,rax; ret` -> `unsupported_dynamic` |
| 17 `above_entry_non_save` | 0x14a0 | `mov [rsp+8],rdi; ret` -> `access_above_entry` |
| 18 `misaligned_call` | 0x14c0 | `sub rsp,0x20; call leaf; add rsp,0x20; ret` at depth 32 -> `align` (with leaf mir 1 also listed) |
| 19 `indexed_stack_access_probe` | 0x1700 | `sub rsp,0x20; lea rax,[rsp-0x10]; mov rcx,[rax+rdx*8]; add rsp,0x20; ret` -> `indexed_stack_access` at 0x1709 |
| 20 `stack_ptr_escape_probe` | 0x1720 | `sub rsp,0x20; lea rax,[rsp-0x10]; mov [rip+0x3010],rax; mov rdx,[rip+0x3010]; mov [rdx],rdi; add rsp,0x20; ret` -> `stack_ptr_escape` at 0x1730 |
| 21 `killed_const_index_probe` | 0x1740 | `sub rsp,0x20; lea rax,[rsp-0x10]; mov edx,2; mov edx,ecx` (write kills the tracked constant); `mov rcx,[rax+rdx*8]`; `add rsp,0x20; ret` -> `indexed_stack_access` at 0x1750 |
| 22 `wrap_const_index_probe` | 0x1760 | `sub rsp,0x20; lea rax,[rsp-0x10]; mov edx,0xffffffff; add edx,1` (32-bit wrap drops the constant to unknown); `mov rcx,[rax+rdx*8]`; `add rsp,0x20; ret` -> `indexed_stack_access` at 0x1771 |
| 23 `imul_overflow_probe` | 0x1800 | `sub rsp,0x20; lea rax,[rsp-0x10]; mov edx,0x10000; imul edx,edx` (signed 32-bit overflow drops the constant to unknown); `mov rcx,[rax+rdx*8]`; `add rsp,0x20; ret` -> `indexed_stack_access` at 0x1811 |

## Remaining rejection points for a real Rattle ELF

These are current prototype boundaries (not bugs in the fixture); all are
conservative rejections, never silent acceptance:

1. ELF container: only `ET_DYN` x86-64 LSB with `e_phentsize == 56`, no
   `PT_INTERP` (static PIE only), no writable+exec `PT_LOAD`, no `DT_TEXTREL`,
   no `DT_NEEDED` (`dynamic_needed`), no nonzero `DT_INIT`/`DT_FINI` or any
   nonzero pointer/size on init/fini/preinit arrays (`init_code`), no
   `DT_REL`/`DT_RELR` (`elf_bounds`). Inert dynamic table/flag tags are
   accepted when they cannot affect certified text; unknown or duplicate
   dynamic tags reject `elf_bounds`. Real dynamically linked or non-PIE Rattle
   binaries reject at `parse_elf`.
2. Relocations: only `R_X86_64_RELATIVE` is accepted. `R_X86_64_IRELATIVE`
   rejects `ifunc`; any other type (GLOB_DAT/JUMP_SLOT/64/PC-relative...) is
   `elf_bounds`; overlapping RELATIVE relocations reject `elf_bounds`.
3. Address/segment caps: vaddrs must stay within `MAX_ADDR = 2^40`; function
   bytes must lie in one PF_X PT_LOAD. `p_align` must be 0/1 or a power of two
   and `p_offset ≡ p_vaddr (mod max(4096, p_align))` (so 0x1000 and 0x200000
   aligned segments and nonzero first-load vaddr offsets are supported).
4. Runtime-only / unsupported opcodes: `ud2`, `syscall`, `int`, `int3`, `hlt`,
   `rdtsc`, `cpuid`, `in/out`, string ops, x87/MMX, `enter`, `ret imm16`, far
   forms, `pushfq/popfq`, `loop`/`jrcxz`, segment moves, EVEX/unknown SSE/AVX
   forms (incl. movddup/shuffle/packed-integer arithmetic not in the table; round 9
   accepts packed ps/pd float arithmetic, 0F 54-57/66 DB/DF/EB/EF bitwise logical,
   0F 5A converts, comiss/comisd and F2/F3 0F 2D cvtsd2si/cvtss2si; round 10 adds
   66 0F 60-6D/74-76 packed integer and 66 0F 71-73 shift-by-imm8 groups, rol/ror
   rotates, and 32/64-bit F7 /4-/7 one-operand mul/imul/div/idiv), 0F AE forms
   other than E8/F0/F8 fences and `/7` clflush (e.g. fxsave/xsave/ldmxcsr,
   prefixed or REX.R fences), prefetch with a register operand (`0F 18` mod=3),
   `0F BA /0–/3`, and LOCK on non-supported opcodes reject
   `unsupported_instr`/`decode`. Round 8 accepts bare `0F BC/BD` bsf/bsr,
   `0F BA /4–/7` bt/bts/btr/btc imm8, accumulator-immediate ALU forms
   (`adc`/`sbb` etc.), `F3 0F 7E`/`66 0F D6` movq, and classifies prefetch as a
   read-class width-1 memory operand. Outlined panic/runtime paths inside
   certified functions need separate treatment or exclusion from function
   sizes.
5. Stack-pointer escapes: stack-indexed operands `[rsp/rbp + index*scale]`,
   32-bit `mov GPR,esp/ebp`, 16-bit stack-pointer moves, `rsp/rbp` into XMM,
   cmov/imul/mulx/ALU and F7 /4-/7 one-operand mul/div with `rsp/rbp` (or REX
   `spl/bpl` for byte F6) reject `unsupported_operand`; non-constant
   indexed memory operands (`[base+index*scale]`, `[index*scale+disp]`, indexed
   push/pop/movbe/crc32/clflush) through a lea-derived stack address reject
   `indexed_stack_access` (a SIB base with provenance plus a tracked in-block
   constant index folds `c*scale`; a no-base SIB with a constant index stays an
   ordinary non-stack access; a provenance index still rejects); a non-stack
   read after a stack-derived pointer was stored to non-stack memory in the same
   straight-line segment rejects `stack_ptr_escape`.
6. Unmatched `NonConstRsp`: any `mov rsp,reg` / `lea rsp,[other+disp]` /
   `pop rsp` / `xchg rsp` / `and rsp,imm`-style realignment that is not a
   matched frame restore (lea/copy provenance chain, 64-bit self adjustments,
   reg-reg copies, or spilled slot within the 64-instruction lookback and no
   incoming intra-function branch) rejects `unsupported_rsp` (checker) /
   `unsupported_dynamic` (analyzer).
7. Large static lowering: under `explicit` policy every `SubRspImm >= 4096`,
   `LeaRsp <= -4096`, matched restore with delta `>= 4096`, or large positive
   `leave` drop needs a `ProbeWitness` built from *consecutive* preceding
   rsp-based stack stores within 4096-byte gaps (`probe_missing`,
   `probe_order`, `probe_gap`); real stack-probe loops or non-consecutive
   stores fail. Under both policies `E_sig + W_max <= 4112` and the P2 window
   hull since the last recognized `cmp rsp/reg,r15; jcc out` guard must stay
   `<= 4112` (`window_exceeded`). `CallRel`/`CallInd` is a transient dip:
   the call site checks/records `s + 8` (peak, included in `W_max`) but
   propagates `s` unchanged, so loops containing a call at stable depth are
   accepted (mir 10); loops whose own push/sub/lea depth grows each lap still
   reject.
8. Control flow / calls: every `call rel32` target must be a listed function
   entry (`target_unknown`); calls, indirect calls and `ret` must occur at
   exact depth `≡ 8 mod 16` (calls) / `0` (ret, tail jumps) (`rsp_not_exact`,
   `align`, `ret_offset`, `tail_call`). Branches that join different stack
   depths widen intervals; loops widen to `MAX_PHI` and fail exactness.
9. Indirect control flow: `call/jmp [rip+slot]` needs a readable slot
   resolving at link time to a consumed entry (RELATIVE addend or raw qword):
   either a PF_W-clear PT_LOAD, or an 8-byte slot wholly inside a validated
   `.data.rel.ro` / `.data.rel.ro.local` section (`SHT_PROGBITS`,
   `SHF_ALLOC|SHF_WRITE`, no `SHF_EXECINSTR`, fully covered by `PT_GNU_RELRO`,
   matching PF_W PT_LOAD file bytes). Register-indirect calls need linear
   `mov reg,[rip+slot]` provenance or explicit hints (`unsupported_indirect`).
   A jump table in a non-RELRO writable `.data`/`.data.rel.ro` (no or partial
   `PT_GNU_RELRO`, wrong flags/type, bad section names/bytes), relative-offset
   tables, computed tables (`[base+index*8]`), or pointers into mid-instruction
   / out-of-range (`target_closure`) reject; in-function jump-table targets
   must be decoded instruction starts.
10. rbp/frame provenance: rbp-based accesses, `lea rsp,[rbp+disp]`, `leave`,
    memory `push/pop` with rbp operands and rbp-based restores need a known
    rbp interval or in-block rbp-rsp gap within 64 instructions; rbp writes,
    loads into rbp, calls and incoming branch targets reset the gap
    (`fp_unknown`).
11. Store policy: writes overlapping the return-address slot `[0,8)` or
    above-entry non-frame-save stores reject `access_above_entry`; above-entry
    stores are only single 8-byte pure stores of `rbp/rbx/r12-r15` below depth
    0. Memory `pop` aborts spilled-slot/frame-restore matching.
12. Function regions: sizes must match linear instruction decoding; padding /
    embedded data / `int3` after `ret` inside the certified size reject.
    `analyze(...)` still takes explicit `FuncSpec`(mir_id, entry, size) values;
    the tooling job layer can derive them from ELF `.symtab`/`.dynsym`
    `STT_FUNC` symbols via `"symbols": {"source": ...}` / `discover_functions`
    (strict: defined, non-overlapping, zero-size/out-of-range/out-of-section
    reject). This checked-in fixture has no section/symbol tables, so its job
    uses explicit `functions`.

## backend_forms_pie.elf (round 7 / E7, separate fixture)

Byte-built synthetic backend-shaped static-PIE ELF64 (not compiler output), built by
`backend_forms_pie.py` and regenerated by `python tests/fixtures_elf/build_backend_forms.py`.
Separate from `rattle_shapes_pie.*`; this builder does not touch those files.

- `backend_forms_pie.elf`: 16384 B, sha256
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`
- `backend_forms_pie.plan.json`: sha256
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`
- Segments: R header, RX text 0x1000-0x2000, R rodata 0x2800 (RELATIVE slot), RW data
  0x3000 + PT_DYNAMIC 0x3080, PT_NOTE, PT_GNU_STACK RW.
- Certified functions (mir 0..6, claim and explicit both verify; phi):
  0 `backend_leave_sse` 0x1000 phi 72 (prologue, SSE movsd/movups/movaps/addsd, leave)
  1 `movbe_crc32_fences` 0x1140 phi 72 (movbe load/store/reg, crc32, bswap, popcnt/lzcnt/
    tzcnt, lfence/mfence/sfence, clflush [rsp+0x10], SSE spill/reload)
  2 `shld_shrd_stream` 0x1280 phi 56 (shld/shrd reg,reg + shrd memory + SSE)
  3 `call_dip_loop` 0x13A0 phi 32 (stable loop call + consecutive call at same depth)
  4 `folded_const_index` 0x1400 phi 96 (mov edx,2; lea rax,[rsp-0x20]; folded
    mov rcx,[rax+rdx*8] and movbe rax,[rax+rdx*8]; SSE; leave)
  5 `const_prop_fold` 0x1480 phi 72 (mov edx,3; add edx,1; shl edx,1; folded
    mov rcx,[rax+rdx*8] at rsp+0x10; leave)
  6 `push_pop_sse_leave` 0x1500 phi 72 (push/pop [rsp+0x10], push [rbp-0x10], pop rcx,
    SSE spill/reload, lea store, leave)
- Probe functions (mir 7..9, outside certified regions):
  7 `indexed_stack_access_probe` 0x1800 -> analyzer fails `indexed_stack_access`
  8 `unmatched_mov_rsp_reg` 0x1820 -> analyzer fails `unsupported_dynamic`
  9 `panic_ud2` 0x1830 -> analyzer fails `unsupported_instr`
