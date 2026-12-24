# certcheck — rq1-stack-cert/1 prototype checker (Python 3, stdlib only)

Working dir: `D:\rq1-work\work-checker`. Design source:
`research/certificate-checker-design-2026-12-23.md` (+ corrected budget arithmetic from
`research/esig-probing-memo-2026-12-23.md` §3–4 and `research/runtime-handshake-impl-2026-12-23.md`).

## Layout

- `certcheck/errors.py` — frozen rejection codes (`CODES`), `Reject`, `Verdict`.
- `certcheck/canonical.py` — strict JSON parser, typed schema (`StackCert` …), canonical writer.
- `certcheck/elf.py` — ELF64 ET_DYN x86-64 reader, PT_LOAD / PT_DYNAMIC / RELA checks.
- `certcheck/decode.py` — bounded x86-64 decoder subset (classes of design §2.3).
- `certcheck/checker.py` — `V(E, C)` (`check(elf_bytes, cert_bytes, probe_policy="claim"|"explicit")`).
- `certcheck/analyzer.py` — untrusted reference analyzer for small ELF fixtures (`analyze(...)`).
- `certcheck/__main__.py` — `python -m certcheck <elf> <cert> [--policy claim|explicit]`.
- `tests/elfbuild.py`, `tests/fixtures.py`, `tests/test_certcheck.py` — synthetic ELF builder,
  fixtures, 79 unittest cases (A1–A32 + positives + extra codes).
- `tests/last_run.txt` — exact verbose output of the last test run.

Run: `python -m unittest discover -s tests` from `D:\rq1-work\work-checker`.

## Supported instruction subset (decoder)

All forms accept one optional REX prefix (`0x40–0x4F`). `0x66`, `0x67`, segment, `LOCK`, `F2`
prefixes reject `unsupported_instr`; `F3 0F 1E FA` (endbr64) is `Neutral`.

| Encoding | Instruction | Class |
|---|---|---|
| `90` (with optional REX) | nop / xchg rax,rax | Neutral |
| `50–57` | push r64 | Push |
| `58–5F` | pop r64 (`5C` pop rsp → NonConstRsp/pop_rsp) | Pop (`pop rbp`: rbp := Top) |
| `68`, `6A` | push imm32 / imm8 | Push |
| `E8` | call rel32 | CallRel |
| `E9`, `EB` | jmp rel32 / rel8 | JmpRel |
| `70–7F`, `0F 80–8F` | jcc rel8 / rel32 | Jcc |
| `C3` | ret (`C2` ret imm16 → unsupported_instr) | Ret |
| `88`, `89`, `8A`, `8B` | mov r/m,r / r,r/m (8/32/64) | Neutral / StackOp / MovRbpRsp / OtherRbpWrite / NonConstRsp |
| `C6 /0`, `C7 /0` | mov r/m, imm8/imm32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp (mov rsp,imm) |
| `B0–B7` | mov r8, imm8 | Neutral (spl/bpl → NonConstRsp/OtherRbpWrite when REX) |
| `B8–BF` | mov r32/r64, imm32/imm64 | Neutral / OtherRbpWrite / NonConstRsp |
| `8D` | lea r, m | LeaRsp (`rsp←rsp+disp`), LeaRbp (`rbp←[rsp+disp]`), Neutral, OtherRbpWrite, NonConstRsp, unsupported_operand |
| `80/81/83` /0–/7 | group-1 imm ALU (add,or,adc,sbb,and,sub,xor,cmp) | SubRspImm/AddRspImm for add/sub rsp with REX.W; Neutral/OtherRbpWrite/StackOp/NonConstRsp otherwise |
| `00–3D` (r/m forms), `84/85` | add/or/adc/sbb/and/sub/xor/cmp, test | Neutral / StackOp / OtherRbpWrite / NonConstRsp / Guard (`cmp rsp,r15` either order, REX.W, `39`/`3B`) |
| `F6/F7` /0–/7 | test/not/neg/mul/imul/div/idiv | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `FE/FF` /0,/1 | inc/dec r/m8 / r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `FF /2`, `FF /4` | call/jmp r/m64 | CallInd / JmpInd (reg, [rip+disp], [rsp/rbp+disp], other-mem) |
| `FF /6` reg | push r/m64 (register form) | Push (`FF /6` memory → unsupported_instr) |
| `C0/C1/D0–D3` /4–/7 | shl/shr/sar by imm8/1/CL | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `63` | movsxd r, r/m32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F B6/B7/BE/BF`, `0F AF` | movzx/movsx, imul r,r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F 1F /0` | multi-byte nop | Neutral |
| `98/99/9E/9F/F5/F8/F9/FC/FD` | cbw/cwde/cdqe, cdq/cqo, sahf/lahf, cmc/clc/stc/cld/std | Neutral |

`NonConstRsp` = a write to rsp that is not a static immediate add/sub/lea/push/pop: `mov rsp,reg`,
`mov rsp,[mem]`, `pop rsp`, `lea rsp,[other+disp]`, `mov rsp,imm` (literal DynEntry candidate),
partial `spl` writes, ALU/inc/shift writing rsp. The checker rejects it `unsupported_rsp` unless a
`DynEntry` covers the pc (`tls` → `tls_charge`; witness verification → `dynamic_witness`; hull
`[lo, hi+max_delta]`).

Rejected as `unsupported_instr` (recognized x86 but outside the subset): `enter`, `leave`, `ret imm16`,
far call/jmp/ret, string ops (`A4–AF`), `xlat`, `syscall`, `int`, `int3`, `ud2`, `hlt`, `pushfq/popfq`,
`loop*`, `jrcxz`, `xchg`, push/pop segment, `mov` to/from segment regs, `pop r/m` (`8F`), `FF /3,/5,/7`
handled as decode, all SSE/AVX/x87 (`0F xx` not listed), rotations (`D0–D3 /0–/3`), LOCK prefix.
Rejected as `decode`: unassigned long-mode opcodes (`06,07,0E,16,17,1E,1F,27,2F,37,3F,60,61,62,82,
9A,CE,D4,D5,D6,EA,F1`), bad ModRM extensions (`C6/C7 != /0`, `FE` not /0,/1, `FF /3,/5,/7`,
group-3 extension > 7), `lea` reg form, instructions > 15 bytes. Truncated end → `decode_overrun`.
`unsupported_operand`: `[rsp/rbp + index*scale]` memory operands; `lea GPR,[rsp/rbp+disp]`;
`mov/alu GPR ← rsp/rbp` (derived stack pointers the interval domain cannot track); byte `spl/bpl`
copied into another GPR.

Guard / window: `cmp rsp,r15` (REX.W, both operand orders) decodes as `Guard`. In the window pass a
`Guard` immediately followed (fall-through) by a `Jcc` whose target is **outside** the function region
is treated as a checked guard: that `Jcc` is allowed to branch out (trap), and `s := 0` on the
fall-through. Any other `Jcc` target outside the function rejects `decode_mid`.

## Checker notes / prototype interpretations

- Budget (corrected): `reserve == 4112`; `E_rt >= 16`; `threshold == B_root + E_rt + E_sig <= 2^63-1`;
  `E_rt` does not include reserve (`E_rt^A = 16 + X_rt`); `B_root <= MAX_B = 2^40` (prototype choice).
- `E_sig + W_max <= reserve` is checked at the end and rejects `window_exceeded` if violated
  (W_max returned in `Verdict.meta`).
- Access bounds follow design §2.4 literally: `loD = lo - disp`, `hiD = hi - disp`, range
  `[loD, hiD+w)`, `max(0, hiD+w) <= frame_bound`, store with `hiD < 0` → `access_above_entry`,
  `rsp`-relative `disp < 0` in a function containing `CallRel/CallInd` → `red_zone_call`.
- Push requires `hi+8 <= phi` and `hi+16 <= phi`; pop requires `8 <= lo` and `hi+8 <= phi`;
  call requires exact depth, `lo % 16 == 8`, `lo+8 <= phi`.
- Indirect closure is checked for RIP-relative read-only pointer slots (`call/jmp [rip+disp]`):
  slot readable from a PF_W-clear PT_LOAD and effective value (RELATIVE addend or raw qword) must be
  an entry whose every alias id is listed in `targets`. Register-indirect `call rax` (and register
  `jmp` treated as indirect tail jump requiring depth 0) is well-formedness only; closure rests on
  `L2.dyn`/`Cover`. Intra-function `jmp [rip+slot]` pointers to decoded pcs are accepted as jump
  tables when `targets` contains the containing function id.
- Dynamic entries (stage L1 interpretation): `DynEntry` pc must be a `NonConstRsp` instruction.
  `literal` verifies only `mov rsp, imm` with `imm <= max_delta`; `rodata_const` verifies only
  `mov rsp, [rip+disp]` whose effective address equals `source`, source readable from an 8- or 4-byte
  PF_W-clear PT_LOAD word ≤ `max_delta`; hull `[lo, hi+max_delta]`. `scope`/`alloc` treat `max_delta`
  as the hull amount; `tls` rejects `tls_charge`.
- Resource caps: image 1 GiB, cert 64 MiB, JSON depth 8, functions 2^20, pcs/instructions per
  function 2^20, total instructions 2^26, function size 64 MiB, addresses `MAX_ADDR = 2^40`,
  frame/interval `MAX_PHI = 2^40`, targets per site 65536, probes 65536, touch list 4096, dynamic 65536.
- All 50 rejection codes of §2.10 appear in the code. `missing_pc_invariant` is only a defensive
  branch (unreachable while pcs alignment is checked first); `window_exceeded` is reused for
  `E_sig + W_max > reserve`.
