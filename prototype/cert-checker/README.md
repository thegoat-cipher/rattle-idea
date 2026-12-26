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
  fixtures, 79 baseline unittest cases (A1–A32 + positives + extra codes).
- `tests/realfixtures.py`, `tests/test_hardening.py` — synthesized realistic multi-PT_LOAD ELF
  fixtures (RX/RW, RELA, rodata slots, backend-shaped prologue/epilogue/SSE streams; synthesized
  from backend encoding specs, not a real Rattle build) and 18 hardening cases (decoder, P2 policy,
  dynamic sites, real-ELF); 97 cases total.
- `tests/last_run.txt` — exact verbose output of the last test run.

Run: `python -m unittest discover -s tests` from `D:\rq1-work\work-checker2`.

## Supported instruction subset (decoder)

Legacy prefixes are parsed before one optional REX prefix (`0x40–0x4F`). Supported prefix forms:
`66` on the 16-bit mov/ALU/test/group-1/group-3/FF inc-dec forms and on the SSE/SSE2 forms listed
below; `F2`/`F3` on scalar float moves/arithmetic/converts, `F3` on popcnt/lzcnt/tzcnt, `F3 90`
pause, `F3 0F 1E FA` endbr64; `F0` (LOCK) only on `xchg` (`86/87`), `xadd` (`0F C0/C1`) and
`cmpxchg` (`0F B0/B1`) with a memory operand. Other prefix/opcode combinations reject
`unsupported_instr`; `0x67`/segment prefixes reject `unsupported_instr`.

| Encoding | Instruction | Class |
|---|---|---|
| `90` (with optional REX/66), `F3 90` | nop / pause | Neutral |
| `50–57` | push r64 | Push |
| `58–5F` | pop r64 (`5C` pop rsp → NonConstRsp/pop_rsp) | Pop (`pop rbp`: rbp := Top) |
| `68`, `6A` | push imm32 / imm8 | Push |
| `E8` | call rel32 | CallRel |
| `E9`, `EB` | jmp rel32 / rel8 | JmpRel |
| `70–7F`, `0F 80–8F` | jcc rel8 / rel32 | Jcc |
| `C3` | ret (`C2` ret imm16 → unsupported_instr) | Ret |
| `88`, `89`, `8A`, `8B` (+`66` 16-bit) | mov r/m,r / r,r/m (8/16/32/64) | Neutral / StackOp / MovRbpRsp / OtherRbpWrite / NonConstRsp / partial_rsp |
| `C6 /0`, `C7 /0` (+`66` imm16) | mov r/m, imm8/imm16/imm32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp (mov rsp,imm) / partial_rsp |
| `B0–B7` | mov r8, imm8 | Neutral (spl/bpl → NonConstRsp/OtherRbpWrite when REX) |
| `B8–BF` | mov r32/r64, imm32/imm64 | Neutral / OtherRbpWrite / NonConstRsp |
| `8D` | lea r, m | LeaRsp (`rsp←rsp+disp`), LeaRspRbp (`rsp←rbp+disp`), LeaRbp (`rbp←[rsp+disp]`), Neutral, OtherRbpWrite, NonConstRsp, unsupported_operand |
| `69/6B` | imul r, r/m, imm32/imm8 | Neutral / StackOp / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `80/81/83` /0–/7 (+`66` 16-bit) | group-1 imm ALU (add,or,adc,sbb,and,sub,xor,cmp) | SubRspImm/AddRspImm for add/sub rsp with REX.W; Neutral/OtherRbpWrite/StackOp/NonConstRsp/partial_rsp otherwise |
| `00–3D` (r/m forms), `84/85` (+`66` 16-bit) | add/or/adc/sbb/and/sub/xor/cmp, test | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp / Guard (`cmp r,r15` either order, REX.W, `39`/`3B`; `reg` records the compared GPR) |
| `F6/F7` /0–/7 (+`66` 16-bit) | test/not/neg/mul/imul/div/idiv | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp |
| `FE/FF` /0,/1 (+`66` 16-bit) | inc/dec r/m8 / r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp |
| `FF /2`, `FF /4` | call/jmp r/m64 | CallInd / JmpInd (reg, [rip+disp], [rsp/rbp+disp], other-mem) |
| `FF /6` reg | push r/m64 (register form) | Push (`FF /6` memory → unsupported_instr) |
| `86/87` (+`F0` LOCK) | xchg r/m,r | Neutral / StackOp (read+write) / OtherRbpWrite / NonConstRsp (`xchg_rsp`, `partial_rsp`) |
| `C0/C1/D0–D3` /4–/7 | shl/shr/sar by imm8/1/CL | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `63` | movsxd r, r/m32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F B6/B7/BE/BF`, `0F AF` | movzx/movsx, imul r,r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F 40–4F` | cmovcc r, r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `0F 90–9F` | setcc r/m8 | Neutral / StackOp (write) / OtherRbpWrite / NonConstRsp (partial_rsp) |
| `0F C8–CF` | bswap r32/r64 | Neutral / OtherRbpWrite / NonConstRsp |
| `0F 18 /0–/3` | prefetch | Neutral |
| `0F A3/AB/BB` | bt/bts/btc r/m,r | Neutral / StackOp (read or read+write) / OtherRbpWrite / NonConstRsp / partial_rsp |
| `0F B0/B1`, `0F C0/C1` (+`F0` LOCK) | cmpxchg / xadd r/m,r | Neutral / StackOp (read+write) / OtherRbpWrite / NonConstRsp / partial_rsp |
| `0F 10/11` (+`66`/`F2`/`F3`) | movups/movupd/movss/movsd xmm, xmm/m | Neutral / StackOp (read/write; width 16/4/8) |
| `66/F3 0F 6F/7F` | movdqa/movdqu xmm, xmm/m | Neutral / StackOp (read/write; width 16) |
| `66 0F 6E/7E` | movd/movq xmm, r/m and r/m, xmm | Neutral / StackOp (width 4/8) / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `0F 2E` (+`66`) | ucomiss/ucomisd xmm, xmm/m | Neutral / StackOp (read; width 4/8) |
| `F2/F3 0F 58/59/5C/5E/51/5A` | scalar float arithmetic/converts | Neutral / StackOp (read; width 4/8) |
| `F2/F3 0F 2A/2C` | int↔float converts | Neutral / StackOp (read; width 4/8) / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `F3 0F B8/BC/BD` | popcnt/lzcnt/tzcnt r, r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `66 0F 70 /r ib` | pshufd xmm, xmm/m, imm8 | Neutral / StackOp (read; width 16) |
| `66 0F 3A 0A/0B /r ib` | roundss/roundsd xmm, xmm/m, imm8 | Neutral / StackOp (read; width 4/8) |
| `C5/C4` VEX (maps 0F/0F38/0F3A) | vzeroupper, vmovups/upd/ss/sd, vmovaps/apd, vmovdqa/dqu, vmovq, packed/scalar float arith/converts, vucomis*, vpmovmskb/vmovmsk*, vpcmpeqq, vfmadd*, vpbroadcast*, rorx, mulx | Neutral / StackOp (read/write with VEX.L width 16/32 or scalar 4/8) / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `0F 1F /0` (+`66`) | multi-byte nop | Neutral |
| `98/99/9E/9F/F5/F8/F9/FC/FD` | cbw/cwde/cdqe, cdq/cqo, sahf/lahf, cmc/clc/stc/cld/std | Neutral |
| `F3 0F 1E FA` | endbr64 | Neutral |

`NonConstRsp` = a write to rsp that is not a static immediate add/sub/lea/push/pop: `mov rsp,reg`,
`mov rsp,[mem]`, `pop rsp`, `lea rsp,[other+disp]`, `mov rsp,imm` (literal DynEntry candidate),
partial `spl` writes, ALU/inc/shift/cmov/imul/xchg writing rsp. The checker rejects it
`unsupported_rsp` unless a `DynEntry` covers the pc (`tls` → `tls_charge`; witness verification →
`dynamic_witness`; hull `[lo, hi+max_delta]`). `LeaRspRbp` (`lea rsp,[rbp+disp]`) is modeled with
the tracked rbp interval: new depth = `rbp_depth - disp`; rbp Top → `fp_unknown`, negative depth →
`rsp_underflow`.

Rejected as `unsupported_instr` (recognized x86 but outside the subset): `enter`, `leave`, `ret imm16`,
far call/jmp/ret, string ops (`A4–AF`), `xlat`, `syscall`, `int`, `int3`, `ud2`, `hlt`, `pushfq/popfq`,
`loop*`, `jrcxz`, push/pop segment, `mov` to/from segment regs, `pop r/m` (`8F`), `FF /3,/5,/7`
handled as decode, non-VEX `movaps` (`0F 28/29`), x87/MMX, unknown SSE/AVX/VEX forms, rotations
(`D0–D3 /0–/3`), LOCK on unsupported opcodes, and `66`/`F2`/`F3` on forms outside the table.
Rejected as `decode`: unassigned long-mode opcodes (`06,07,0E,16,17,1E,1F,27,2F,37,3F,60,61,62,82,
9A,CE,D4,D5,D6,EA,F1`), bad ModRM extensions (`C6/C7 != /0`, `FE` not /0,/1, `FF /3,/5,/7`,
group-3 extension > 7), `lea` reg form, LOCK with register operand, instructions > 15 bytes.
Truncated end → `decode_overrun`.
`unsupported_operand`: `[rsp/rbp + index*scale]` memory operands; `lea GPR,[rsp/rbp+disp]`;
`mov/alu/cmov/imul/mulx GPR ← rsp/rbp` (derived stack pointers the interval domain cannot track);
byte `spl/bpl` copied into another GPR; `rsp/rbp` copied into an XMM register.

Guard / window: `cmp r,r15` (REX.W, both operand orders, `39`/`3B`, `r != r15`) decodes as `Guard`
with `reg = r`. In the window pass a `Guard` immediately followed (fall-through) by a `Jcc` whose
target is **outside** the function region is treated as a checked guard: that `Jcc` is allowed to
branch out (trap). For `cmp rsp,r15` the fall-through resets `s := 0`; for test-first LowerStack
`cmp reg,r15; jcc outside; mov rsp,reg` the checked `mov rsp,reg` resets `s := 0`. Any other `Jcc`
target outside the function rejects `decode_mid` (including `cmp reg,r15; jcc outside` without the
following `mov rsp,reg`). P2 window checks run under both `claim` and `explicit` policies; the
window pass follows resolved intra-function `jmp [rip+slot]` jump-table edges.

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
- P2 move-first window applies under both `claim` and `explicit` policies (the explicit policy adds
  P3 page-probe witnesses on top of P1+P2). `s` is the net lowering hull since the last guard reset
  (clamped at 0; push/sub/lea-lowering/call add, pop/add/lea-raising subtract, dynamic site adds
  `max_delta`; join = max). `E_sig + W_max > reserve` rejects `window_exceeded`.
- Dynamic entries (stage L1 interpretation): `DynEntry` pc must be a `NonConstRsp` instruction.
  `literal` verifies only `mov rsp, imm` with `0 <= imm <= max_delta` (negative immediates reject);
  `rodata_const` verifies only `mov rsp, [rip+disp]` whose effective address equals `source`, source
  readable from a PF_W-clear PT_LOAD word of the instruction's width (4 or 8 bytes) ≤ `max_delta`;
  hull `[lo, hi+max_delta]`. `scope`/`alloc` treat `max_delta` as the hull amount; `tls` rejects
  `tls_charge`.
- Resource caps: image 1 GiB, cert 64 MiB, JSON depth 8, functions 2^20, pcs/instructions per
  function 2^20, total instructions 2^26, function size 64 MiB, addresses `MAX_ADDR = 2^40`,
  frame/interval `MAX_PHI = 2^40`, targets per site 65536, probes 65536, touch list 4096, dynamic 65536.
- All 50 rejection codes of §2.10 appear in the code. `missing_pc_invariant` is only a defensive
  branch (unreachable while pcs alignment is checked first); `window_exceeded` is reused for
  `E_sig + W_max > reserve`.
