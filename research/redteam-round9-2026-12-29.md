# Red-team round 9 review — 2026-12-29

Workdir: `D:\rq1-work\work-redteam-round9` (copy of round-9 cert-checker at 690 green tests)
Reviewer: adversarial soundness subagent
Scope: round-9 static ET_EXEC support, round-9 SSE decoder forms, E7 prepare-script static policy, and interactions with the existing analyzer/checker.

## Verdict

**2 analyzer/provenance soundness bugs found and fixed** (both reachable through the new round-9 `F2/F3 0F 2D` form; one shared with pre-existing transformed RIP-relative loads). No unsound ET_EXEC acceptance or SSE stack-bound/width bypass was found after the fixes. Decoder prefix/truncation/ModRM/SIB invariants held under adversarial testing.

Final suite: **708 tests, OK** (690 baseline + 18 new adversarial tests). `tests/test_certcheck.py` sha256 unchanged: `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.

## Bugs found and fixed

### RT9-1 — `F2/F3 0F 2D` RIP-relative load treated as raw pointer provenance

Location: `certcheck/analyzer.py` phase-3 `prov` construction (pre-fix line ~503). Any `Neutral` instruction with `dest_reg` and `rip_disp` had its target slot value read with `_ro_pointer` and installed as `prov[dest_reg]`. That is valid only for a plain 64-bit `mov r64, [rip+slot]`. `F2/F3 0F 2D` (and pre-existing `F2/F3 0F 2C`, `popcnt/lzcnt/tzcnt`, `crc32`, `movbe`) writes the GPR with a **transformed** value, not the raw slot qword.

Counterexample (verified accepted before the fix):

```
text @ 0x401000:
  f2 48 0f 2d 05 f7 0f 00 00    ; cvtsd2si rax, qword [rip+0xff7] -> slot 0x402000
  ff e0                         ; jmp rax
rodata @ 0x402000: qword 0x401100
other function g @ 0x401100: c3 ; ret
```

Pre-fix `analyze(elf, [FuncSpec(0,0x401000,11), FuncSpec(1,0x401100,1)], 0)` emitted `FuncCert(frame_bound=8, pcs[0].targets=[1])`; `check(elf, cert, "claim")` returned `accepted=True`. At runtime the slot bits `0x0000000000401100` interpreted as an IEEE-754 double are a subnormal ~2e-317, `cvtsd2si` converts it to `0`, so `jmp rax` goes to address `0`, not certified entry `g`. The same happened with `F3 48 0F 2D` / `F2 0F 2C` and no-REX 32-bit destinations (`F3 0F 2D 05 ...`).

Fix:
- `certcheck/decode.py`: added `Instr.raw_load: bool = False`; `_mem_load_to(..., raw_load=False)` propagates it to the `mem_kind="mem_rip"` Neutral result; only the plain `mov r64, [mem]` load call site passes `raw_load=True`.
- `certcheck/analyzer.py`: `prov` is now established only when `ins.raw_load and ins.width == 8 and ins.mem_kind == "mem_rip"`; all other RIP-relative results (cvtsi/cvttsi, popcnt family, crc32, movbe, narrower loads) kill provenance instead. Legitimate `mov rax,[rip+slot]; jmp/call rax` still certifies (regression test included).

### RT9-2 — pointer provenance not killed by GPR destination writes

Location: `certcheck/analyzer.py` phase-3 `prov` map. The map was never cleared when a later instruction wrote the same canonical GPR, so the new round-9 `0F 2D` destination kill did not invalidate a previously loaded pointer provenance.

Counterexample:

```
48 8b 05 <disp32 to slot 0x402000>   ; mov rax, [rip+slot]  (slot = 0x401100)
f2 0f 2d c0                          ; cvtsd2si rax, xmm0  (kills rax)
ff e0                                ; jmp rax
```

Pre-fix the analyzer kept `prov["rax"] = [1]` from the first instruction and certified `jmp rax` as targeting `g` even though `cvtsd2si rax,xmm0` overwrites `rax` with a value unrelated to the slot pointer. (The same stale-provenance flaw existed for any other GPR write, e.g. `xor eax,eax`.)

Fix:
- `certcheck/analyzer.py`: at the top of the per-instruction phase-3 loop, `for r in _written_gprs(ins): prov.pop(r, None)` (using the shared `_written_gprs` helper imported from `checker.py`). A raw 64-bit mov load later in the same iteration re-establishes provenance. Both the modern `rax` and `xmm0` kill cases now fail `analyze` with `AnalyzerFailure("unsupported_indirect", ...)`.

## ET_EXEC attack results

No unsound accept found in the round-9 static non-PIE policy. Adversarial cases exercised (new tests in `tests/test_redteam_round9.py::TestRound9ExecAdversarial` plus baseline):
- non-zero first `PT_LOAD` / non-zero text bases (0x401000, 0x601000), absolute `.data.rel.ro` RELRO jump-table raw qword slot at alternate base;
- `e_entry` at `vaddr+filesz` and one past filesz rejected (`elf_header`); `e_entry` in executable BSS (`memsz > filesz`) rejected; entry in non-exec/data/header/zero rejected; last file byte accepted by parser policy only;
- ET_EXEC + `PT_INTERP` -> `interp`; ET_EXEC + `PT_DYNAMIC` (even empty/inert/RELA tags) -> `elf_header`;
- non-x86 `e_machine` (3, 183, 0) rejected; wrong e_type rejected (baseline);
- PF_W|PF_X text -> `writable_text`; offset/vaddr congruence mismatch -> `elf_bounds`; page-overlapping/congruent PT_LOADs -> `elf_bounds`;
- RELRO slot unreadable when RELRO segment or section is absent (`unsupported_indirect` at analyze);
- ET_EXEC symbol-table discovery and symbol-derived job emit/verify manifest; symbols outside `.text` or pointing to non-exec PROGBITS rejected `elf_bounds`;
- ET_EXEC + `F2 48 0F 2D` RIP-slot exploit rejected after RT9-1/RT9-2.

Rationale check: `parse_elf` checks every accepted ET_EXEC load/section/address path with absolute vaddrs; no base-0 assumption exists in `checker`/`analyzer`/`tooling`. ET_EXEC cannot carry relocations or dynamic init code through `PT_DYNAMIC`/`PT_INTERP`; `R_X86_64_RELATIVE` slots are absent and `pointer_slot` returns raw file qword.

## SSE decoder attack results

No stack-bound bypass, write-flag misclassification, width error, or malformed-prefix crash found in the new forms. Adversarial tests cover:
- all truncations of every round-9 opcode/prefix through ModRM+SIB+disp raise `DecodeError` (no non-`DecodeError` exception);
- LOCK on all new forms, `66+F2/F3` combinations, legacy prefix after REX, duplicate prefixes rejected; REX after 66 accepted;
- bare MMX `0F DB/DF/EB/EF` rejected; bare/66 `0F 2C/2D` and F2/F3 on `0F 2E/2F` rejected;
- width matrix: packed ps/pd 16, bare `0F 5A` 8, `66 0F 5A` 16, scalar F2/F3 8/4, comiss/comisd 4/8, cvtsi F2/F3 8/4;
- stack base+index rejected `unsupported_operand`; REX.R/B/X extensions, RIP/abs/indexed metadata, no-base SIB indexing, and XMM-only dest/no GPR writes checked; `0F 2C/2D` memory forms read-only with GPR dest kill / rsp `NonConstRsp` / rbp `OtherRbpWrite`;
- indexed provenance and stack bounds/red-zone checks covered by existing round-9 tests plus adversarial rip/abs/index cases.

## Files changed in workdir copy

- `certcheck/decode.py` — added `Instr.raw_load`; `_mem_load_to` parameter; plain mov load marks `raw_load=True`.
- `certcheck/analyzer.py` — import `_written_gprs`; kill `prov` on every written GPR; restrict RIP-load provenance to raw 64-bit mov loads.
- `tests/test_redteam_round9.py` — new 18-test adversarial suite.

No edits to existing tests or `scripts/e7_real_elf_prepare.sh`. No commits/pushes. Temporary probe scripts removed.

## E7 script notes

Static policy text and actual compile commands agree: first `-fPIE -pie -static-pie` (static PIE ET_DYN), fallback `-fno-pie -no-pie -static` (static non-PIE ET_EXEC), otherwise exit 2 with the documented static-ELF failure text; no dynamic `-pie` attempt remains; deterministic job/emit/verify/manifest/cmp flow unchanged. Existing tests are static source inspection + bash syntax only; script was not executed end-to-end on this Windows host (README already records this). `E7_CFLAGS`/`E7_LDFLAGS` remain free-form environment overrides appended to the compiler command; a hostile override could produce a non-static artifact, but `certcheck` rejects `PT_INTERP`/`PT_DYNAMIC DT_NEEDED` downstream, so policy enforcement remains at the checker.

## Open concerns (not introduced/fixed this round)

1. **Checker-side register-indirect targets are an L2 obligation**: `check()` accepts any well-formed strictly ascending `targets` list on register-indirect `call`/`jmp` (baseline test `test_A12_icf_alias` explicitly accepts `targets=[2]` for `call rax`). Thus a hand-written certificate can still claim targets for `jmp rax` without matching runtime value; the RT9-1/RT9-2 fixes restore analyzer witness soundness, not full checker verification for this baseline contract.
2. **Section-header `SHT_RELA` / `IRELATIVE` on ET_EXEC** remain unparsed/modeled (documented README residual at lines 588-595). Static non-PIE binaries using glibc `.rela.plt` ifunc slots could have runtime-patched pointer slots differing from raw checker bytes; not fixed to avoid rejecting ordinary informational section tables.
3. ET_EXEC `e_entry` inside exec file bytes may be at the last byte or unaligned per policy; certificate analysis still requires valid decodable function regions, so this is a consent-crudeness issue, not an accept of unsafe code.
4. Script not run on Linux x86-64; real compiler/linker output remains untested in this workspace.

## Unittest tail

```
Ran 708 tests in 80.750s
OK
```
