# Red-team round 8 review — certificate checker / round-8 constprop and decoder forms

Date: 2026-12-29
Workdir copy: `D:\rq1-work\work-redteam-round8`
Baseline: 634 tests green (`work-integrate2` copy: round7 + redteam fixes + round8 constprop/decoder/fuzz)

## Verdict

**Sound after fixes: 3 bug classes found and fixed** (two stack-access / frame-bound unsound
accept classes, one VEX write-kill class found while fixing the second). All 659 tests pass
(634 existing + 25 new adversarial regression tests).

## Method

- Line-by-line review of the round-8 decoder handlers in `certcheck/decode.py` and
  `_const_result` / provenance resolver in `certcheck/checker.py`.
- Differential execution of the new const-prop operations against the real CPU via
  generated x86-64 machine code (7,224 + 2,310 randomized/edge cases: and/or/xor imm/reg,
  accumulator forms, not/neg, imul2/imul3, both 32- and 64-bit, reg-reg both directions,
  negative/sign-extended immediates, min-int/overflow edges). Zero mismatches between the
  folded constant and hardware.
- Real-CPU verification of memory bit-test semantics (`bt/bts/btr/btc` with imm8 and with a
  register bit offset) on a 16-byte buffer; confirmed the imm8 form masks modulo width (so
  the decoder model is right) while the register form shifts the memory address.
- Hand-built adversarial encodings through `tests/test_redteam_round8.py` (decode one,
  `decode_region`, `analyze` + `check` end-to-end), including every strict prefix of new
  instruction forms to confirm `DecodeError` rather than crashes.

## Bug 1 — BT/BTS/BTC memory form with register bit offset (unsound write/read)

**Root cause.** `0F A3` (BT r/m, r), `0F AB` (BTS r/m, r), `0F BB` (BTC r/m, r) with
`mod != 3` were decoded as a fixed `[base+disp]` access of width 4/8. On x86-64 the register
bit offset is *not* masked for memory operands: the effective address is
`base + disp + (bit_offset / operand_bits) * width` (signed). The decoder ignored the offset
register entirely.

**Confirmed on CPU.** `48 0F AB 0C 24` (`bts qword [rsp], rcx`) with `rcx = 64` writes at
`rsp+8`, not `rsp`. In the certificate

```
sub rsp, 8
mov ecx, 64
bts qword [rsp], rcx     ; modeled [rsp..rsp+8], actual write at entry_rsp (return slot)
add rsp, 8
ret
```

the old checker accepted it (`frame_bound = 16`) because the modeled store sat at depth 8..16;
the real store sets bit 0 of the saved return address. `bt qword [rsp], rcx` (read-only) also
bypasses access bounds, and values ≥ 64 / negative shift arbitrarily.

The imm8 form (`0F BA /4-/7`) is different: tested on the CPU for 16/32/64-bit operands, the
immediate is masked modulo operand width (bit 64 on qword rewrites bit 0 at the same qword;
bit 200 on dword touches bit 8 at the same dword), so its fixed `[base+disp]` model is sound.

**Fix.** `certcheck/decode.py` rejects memory operands for `0F A3/AB/BB` with
`DecodeError("unsupported_operand", ...)`; register operands (`mod == 3`) and all imm8
`0F BA` forms remain decoded as before. Regression tests in
`TestBitTestRegisterOffsetMemory` include the exact exploit body and the in-frame/existing
imm8 tests.

## Bug 2 — OtherRbpWrite memory accesses dropped metadata (stack-derived loads/stores bypass)

**Root cause.** Whenever an instruction wrote `rbp` from memory (or exchanged `rbp` with
memory) and the base was a non-stack register, the decoder returned a bare
`OtherRbpWrite()` without `base_reg`/`disp`/`width`/`is_read`/`is_write`/index metadata.
The shared `_resolve_lea_accesses` resolver only resolved `cls == "Neutral"` accesses, and
the checker/analyzer `OtherRbpWrite` transfer branches never consulted memory metadata or
checked a direct stack base. This covered existing instructions (`mov rbp,[rbx]`,
`add rbp,[rbx]`, `movzx/movsx rbp`, `movsxd rbp`, `mov bpl`, `xchg rbp,[rbx]`,
`xadd [rbx],rbp`, VEX destinations) and the new round-8 forms `cmovcc rbp,[...]`,
`imul rbp,[...]`, `bsf/bsr rbp,[...]`.

**Concrete unsound accepts before fix** (all now rejected or accounted):

- `sub rsp,0x20; lea rbx,[rsp-0x100]; mov rbp,[rbx]; add rsp,0x20; ret`:
  accepted with `frame_bound = 32` although the load touches depth 288..296. Now
  `frame_bound = 296`.
- `sub rsp,0x20; lea rax,[rsp-0x10]; cmovne rbp,[rax+rdx*8]; ...` with dynamic `rdx`:
  indexed stack access was not flagged. Now rejected `indexed_stack_access` (constant-index
  folding still resolves and bounds-checks soundly).
- `sub rsp,0x20; lea rbx,[rsp+0x20]; xchg rbp,[rbx]; ...` (and `xadd [rbx],rbp`):
  store overlapping the return slot was accepted because the memory write was dropped. Now
  rejected `access_above_entry` (and below-frame stores are counted in `frame_bound`).
- Same pattern reaches the new round-8 `cmov`/`imul`/`bsf`/`bsr` destination-rbp forms.

**Fix.**
- `certcheck/decode.py`: added `_other_rbp_mem()` (delegates to `_other_mem`, rewrites class
  to `OtherRbpWrite`, preserving base_reg/index/scale/width/read/write/extra_writes). Applied
  to `_mem_load_to`, byte `bpl` load, `movzx/movsx`, `movsxd`, ALU load into rbp, imul
  69/6B/0F AF, cmovcc, bsf/bsr, float-to-int (legacy and VEX), `xchg rbp,[mem]`,
  `xadd [mem],rbp`, and VEX destination-rbp cases.
- `certcheck/checker.py`: `_resolve_lea_accesses` now resolves OtherRbpWrite memory accesses
  (non-indexed provenance and constant-index folding) and includes them in the escaped
  read/write tracking; the `OtherRbpWrite` transfer branch checks both resolved lea accesses
  and direct `base in ("rsp","rbp")` accesses via `_check_access`.
- `certcheck/analyzer.py`: matching validation/accounting for OtherRbpWrite memory accesses
  (resolved lea access or direct stack base), so `frame_bound` and above-entry rejects match
  the checker.

## Bug 3 — VEX mulx destination-rbp/rsp dropped the other written register (write-kill)

**Root cause.** `mulx r64, r64, r/m64` writes both `high` (ModRM.reg) and `low` (VEX.vvvv).
When either was `rbp` (or `rsp`), the decoder returned `OtherRbpWrite()` /
`NonConstRsp(...)` without `extra_writes=(high, low)`, so constants and provenance on the
other destination survived.

**Concrete exploit before fix.**

```
sub rsp,0x20
lea rax,[rsp-0x10]
mov edx,2
mulx rbp,rdx,rcx        ; writes rbp AND rdx; old model left rdx const = 2
mov rcx,[rax+rdx*8]     ; folded using stale rdx=2 -> accepted [rsp]
```

The actual `rdx` is an attacker-controlled product, so the folded stack access is unsound.
After the fix the same body is rejected as `indexed_stack_access`.

**Fix.** `certcheck/decode.py` preserves `extra_writes=(high, low)` on all mulx
destination-rbp/rsp branches (mod=3, stack-base, non-stack) and sets `writes_rbp` on the
StackOp path where applicable. Regression test covers both decode metadata and the stale
constant exploit.

## Sound areas confirmed (no bug found)

- `_const_result` round-8 ops match hardware on all tested edges: 32-bit and/or/xor/not/neg/
  imul zero-extend via low-width masking; 64-bit negative results keep full two's-complement;
  reg-reg 32-bit reads only low 32 bits of sources; `and/or/xor` imm8/imm32 sign-extension is
  masked to width; `neg` min-int drops; `imul` signed overflow (including INT_MIN * -1,
  (2^63-1)*2) drops; imul3 imm8/imm32 sign-extension and overflow bounds correct; high-byte
  and 16-bit forms only kill.
- Decoder conditional-write kills: cmovcc kills destination for reg/memory forms (and
  writes_rbp on stack form); setcc kills canonical rax/rcx/rdx/rbx for ah/ch/dh/bh, maps REX
  spl/bpl to partial_rsp/OtherRbpWrite, REX.B r8b correctly; bsf/bsr dest kill incl. 16-bit
  partial, source rsp/rbp rejected, zero-source undefined handled by kill only.
- 0F BA bt read-only vs bts/btr/btc read+write on memory/reg, 16/32/64 widths; prefetch
  /0-/3 read-class width-1 with index metadata and register-operand rejection; F3 0F 7E and
  66 0F D6 movq widths, 66 0F 7E movd/movq GPR dest kills and rsp destination rejection;
  accumulator ALU groups 04/05+grp metadata/widths; no crashes on truncated/malformed
  encodings.

Note (non-bug): 66-prefixed accumulator forms (e.g. `66 05 imm16`) are rejected earlier by
the `_ALLOWED_66_ONE` prefix gate, so the 16-bit accumulator branch is unreachable; this is a
conservative rejection, not an unsound accept.

## Files changed in the copy

- `certcheck/decode.py` — reject register-offset memory bit-test forms; `_other_rbp_mem`
  and all OtherRbpWrite memory metadata preservation; mulx extra-writes preservation.
- `certcheck/checker.py` — OtherRbpWrite resolution in `_resolve_lea_accesses`; access checks
  in the OtherRbpWrite transfer branch.
- `certcheck/analyzer.py` — OtherRbpWrite validation/`frame_bound` accounting.
- `tests/test_redteam_round8.py` — new 25-test adversarial regression suite.

## Tests

`python -m unittest discover -s tests` from `D:\rq1-work\work-redteam-round8`:

```
Ran 659 tests in 35.091s

OK
```

(Full suite count: 634 baseline + 25 new tests = 659; all green.)

## Open concerns

- The `0F A3/AB/BB` memory forms are now rejected conservatively even when the bit-offset
  register could be proven constant; no unsound accept remains, but some rare valid code
  using memory bit ops with a register offset will fail analysis.
- The OtherRbpWrite metadata fix also touches pre-existing forms (mov rbp/[mem], movzx/movsx,
  movsxd, xchg/xadd, VEX float/int/mulx). Full suite passed, but this broadened checking may
  reject previously accepted code that stores/loads through a lea-derived pointer into rbp;
  that rejection/accounting is intentional for soundness.
- `mulx` with `rsp` destination is still rejected as `NonConstRsp` (non-constant rsp write);
  no accepted path remains, but it is not modeled as a dynamic stack change.
