# Integration report — RQ1 certificate-checker round 8 (2026-12-29)

Workdir: `D:\rq1-work\work-integrate2`
Verdict: **GREEN** — 634 tests, OK, no skips.
Command: `python -m unittest discover -s tests -v`
Exact tail:

```
----------------------------------------------------------------------
Ran 634 tests in 77.048s

OK
```

## Final count

634 = 581 (round-7 integrated 533 + red-team fixes) + 22 (`test_constprop_round8.py`)
+ 21 (`test_round8_decoder.py`) + 10 (`test_fuzz_round8.py`).

Unchanged protected artifacts:
- `tests/test_certcheck.py` sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`
- `tests/fixtures_elf/backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`
- `tests/fixtures_elf/backend_forms_pie.plan.json` sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`

## Files changed/added (relative to round-7 533 baseline `work-checker-integrate`)

Changed:
- `README.md` — merged round 7 + red-team + round 8 A/B/C notes, decoder tables, limits, fixture data.
- `certcheck/analyzer.py` — docstring only (round-8 const ops).
- `certcheck/checker.py` — `_const_result` round-8 and/or/xor, not, neg, imul2/imul3 rules.
- `certcheck/decode.py` — merged A const metadata + B conservative decoder forms + red-team fixes.
- `certcheck/elf.py` — red-team page-granular multi-RELRO/overlap fixes preserved from current repo.
- `tests/last_run.txt` — regenerated verbose run, LF only, 634 tests OK.
- `tests/fixtures_elf/rattle_pie.py` — combined 15 certified functions + 9 probes, text span 0xA00.
- `tests/fixtures_elf/rattle_shapes_pie.elf` / `.plan.json` — regenerated via builder.
- `tests/fixtures_elf/README.md` — combined fixture layout/hashes/counts.
- `tests/test_constprop_round7.py` — combined fixture phi list/probe id.
- `tests/test_e7_backend_forms.py` — combined hashes/comment.
- `tests/test_forms_round2.py` — B: bare bsf/bsr accepted.
- `tests/test_hardening.py` — B: prefetch read-class expectation.
- `tests/test_hardening_round3.py` — combined fixture function range.
- `tests/test_index_constfold.py`, `tests/test_index_constprop.py` — A: stale bitwise/not/neg kill expectations switched to still-killing forms.
- `tests/test_round7_elf_shapes.py` — red-team page-granular RELRO updates preserved.
- `tests/test_tooling.py` — combined fixture hashes/phi/ids/names/ranges/probe.

Added:
- `tests/test_constprop_round8.py` (A, 22 tests; fixture ids updated to combined).
- `tests/test_round8_decoder.py` (B, 21 tests; combined fixture counts; not/neg kill cases rewritten).
- `tests/test_fuzz_round8.py` (C, 10 tests).
- `tests/test_redteam_constprop.py`, `tests/test_redteam_elf_shapes.py` (red-team, preserved).

## Combined fixture

`tests/fixtures_elf/rattle_shapes_pie.elf` (16384 B) sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`
`tests/fixtures_elf/rattle_shapes_pie.plan.json` (1681 B, 15 functions, policy claim) sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`

Certified functions mir 0..14 (phi):
0 std_leave 64, 1 leaf 24, 2 frame_lea_above_save 72, 3 jump_table_raw 40,
4 jump_table_rela 40, 5 spilled_restore 48, 6 push_pop_mem 56, 7 probe_drop 4104,
8 shld_shrd_forms 40, 9 movbe_crc32_forms 40, 10 call_loop 32, 11 const_index_fold 80,
12 const_prop_chain 72, 13 bitwise_const_chain @0x16C0 72, 14 backend_ops_round8 @0x1780 72.

Probes mir 15..23 (all outside certified regions):
15 panic_ud2 0x1480, 16 unmatched_mov_rsp_reg 0x1490, 17 above_entry_non_save 0x14a0,
18 misaligned_call 0x14c0, 19 indexed_stack_access_probe 0x1700,
20 stack_ptr_escape_probe 0x1720, 21 killed_const_index_probe 0x1740 -> 0x1750,
22 wrap_const_index_probe 0x1760 -> 0x1771, 23 imul_overflow_probe 0x1800 -> 0x1811.

Text span grew from 0x800 to 0xA00 so both added functions and the imul probe fit;
RODATA/DATA VAs unchanged.

## Per-source features

- Source A (`work-checker21`): bitwise/logical + imul constprop — decode metadata for
  and/or/xor (81/83 /1 /4 /6, accumulator 0D/25/35, reg-reg 09/21/23/31/33), not/neg
  (F7 /2 /3), imul3 (69/6B), imul2 (0F AF); `_const_result` exact bitwise, width-wise
  not/neg, signed imul with overflow/min-int drops; mir 13 `bitwise_const_chain` + probe;
  22 tests.
- Source B (`work-checker22`): conservative decoder/backend forms — cmovcc/setcc write-kill,
  bsf/bsr (0F BC/BD, 16/32/64), 0F BA /4-/7 bt*, prefetch read-class width-1 memory operand,
  accumulator-immediate ALU forms, F3 0F 7E / 66 0F D6 movq, imul-imm rbp StackOp; mir 14
  `backend_ops_round8`; 21 tests.
- Source C (`work-checker23`): deterministic fuzz/robustness suite only; 10 tests; no
  `certcheck/` changes.
- Red-team (preserved): 32-bit stack-base lea -> Neutral/NonConstRsp/OtherRbpWrite;
  high-byte canonicalization in 88/8A/ALU paths; `elf.py` page-granular RELRO/overlap
  rejection; red-team tests retained; `test_round7_elf_shapes.py` updated.

## Conflict resolutions

- `decode.py` accumulator ALU: B's full accumulator-immediate dispatcher (byte/16-bit
  partial kills, add/sub metadata) merged with A's bitwise const metadata for groups
  0D/25/35 (REX.W width 8, else 4). adc/sbb/other groups remain kill-only.
- `decode.py` group-1 81/83: A's and/or/xor const metadata added after B/write-kill logic;
  byte forms remain untracked.
- `decode.py` F7: A's not/neg metadata only on pure register w=4/8 after rsp/rbp checks;
  one-operand mul/imul/div untouched.
- `decode.py` 69/6B: A's imul3 metadata on pure register w=4/8 (byte/word/stack stay
  kill); B's memory-dest-rbp `StackOp(writes_rbp=True)` preserved.
- `decode.py` 0F AF: A's imul2 metadata on pure register w=4/8; B's existing memory/stack
  classification preserved.
- `decode.py` red-team fixes retained exactly: 32-bit stack-base lea handling, high-byte
  canonicalization in 88/8A/ALU, stored byte regs for memory stores.
- Semantic interaction: A's not/neg of a known constant now propagates exactly, so B's
  old tests expecting `not/neg` to kill a known constant were modified to unknown-source
  killers (`imul r,r/m` with rcx, `movzx r,cl`). No write-kill semantics weakened; unknown
  sources still kill the tracked constant.
- Fixture IDs/offsets: combined certified 0..14, probes 15..23, imul probe moved 0x1780 ->
  0x1800, text span 0x800 -> 0xA00; all referencing tests updated consistently.
- Existing A/B kill-test updates from each source merged; combined `test_index_constprop` /
  `test_index_constfold` use A's updated expectations.

## Tests dropped/modified

None dropped. Modified B `test_round8_decoder.py` not/neg kill expectations (semantic
merge above); A's combined-fixture expectations updated for 15 functions and probe 23
offset; B's combined-fixture expectations updated for 15 functions and phi 13. All other
test updates are fixture hash/count/range/ID shifts or source-supplied expectation updates.

## Remaining limits

Straight-line intra-block constants only; 8/16-bit bitwise/not/neg/imul and 66 forms
untracked; by-CL shifts, rotate, xchg, one-operand mul/imul and division untracked;
memory/spill constants never tracked; imul signed-overflow and neg min-int conservatively
drop; opcode 0B not in decoder; no XMM state/provenance/constant tracking; prefetch
approximated as 1-byte read; cmov/bsf/bsr/setcc only kill destinations; fixture remains
synthetic; fuzz is deterministic seeded sampling, not exhaustive.
