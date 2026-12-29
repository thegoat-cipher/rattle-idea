# report-checker-integrate — 2026-12-29

Integration target: `D:\rq1-work\work-checker-integrate`
Baselines: `work-checker20` (433 tests, checker20 / E7 additions) + sources `work-checker17`
(constprop round 7, 456), `work-checker18` (real-ELF reader shapes, 462), `work-checker19`
(hardening/manifest/CLI, 454). `tests/test_certcheck.py` untouched.

## Verdict

GREEN. **533/533 tests, OK, no skips.** `python -m unittest discover -s tests` exact tail:

```
----------------------------------------------------------------------
Ran 533 tests in 35.054s

OK
```

Verbose run saved at `tests/last_run.txt` (547 lines, no skip/FAIL/ERROR lines).

Count arithmetic: 433 (checker20 baseline) + 32 (checker17) + 38 (checker18) + 22
(checker19 `test_hardening_round7.py`) + 8 (checker19 additions to `test_tooling.py`) = 533.
No tests dropped or merged away.

## Files changed / added relative to checker20 baseline (424 + E7)

Changed:
- `certcheck/analyzer.py` — A docstring + C component-wise `_widen_state`/restore call-site.
- `certcheck/checker.py` — A `_const_result` (lea/movx/sal/sar) + resolver docstring, B
  `_ro_pointer` delegates to `ElfImage.pointer_slot`, C folded-slot restore matching helpers
  and `lea_accesses` plumbing.
- `certcheck/decode.py` — copied from checker17 (A) only (`const_index`/`const_scale`, lea /
  movx / shifts metadata).
- `certcheck/elf.py` — copied from checker18 (B) only (sections/RELRO slots/dynamic tags/
  symbol discovery/PT_LOAD alignment).
- `certcheck/tooling.py` — B `symbols` job form/`discover_functions`/`_analyzer_failed_result`,
  C manifest canonical order/verify/functions+analyzer checks/verdict consistency.
- `README.md` — combined round-7 coverage for all four sources.
- `tests/fixtures_elf/rattle_pie.py` — from checker17 (A): mir 12 `const_prop_chain`, probes
  shifted to 13..19, new probe 20 `wrap_const_index_probe`.
- `tests/fixtures_elf/rattle_shapes_pie.elf`, `.plan.json` — regenerated fixture from checker17.
- `tests/fixtures_elf/README.md` — A fixture counts/hashes/probes + B rejection-point policy
  updates + checker20 backend_forms section retained.
- `tests/last_run.txt` — regenerated final verbose run (533).
- `tests/test_e7_backend_forms.py` — checker20 E7 test: rattle hash constants updated to the
  round-7 13-function fixture hashes (see conflict resolutions).
- `tests/test_hardening_round3.py` — from A only (manifest id range 0..11 -> 0..12).
- `tests/test_index_constprop.py` — from A only (2 stale `sar` no-propagation cases moved to
  still-untracked byte/by-CL killers; 32 cases unchanged).
- `tests/test_tooling.py` — merged A fixture expectations (13 functions mir 0..12, extras
  13..20) + C `TestRound7ManifestHardening`/`TestRound7CliHardening` (8 new cases).

Added:
- `tests/test_constprop_round7.py` (A, 32 cases)
- `tests/test_round7_elf_shapes.py` (B, 38 cases)
- `tests/test_hardening_round7.py` (C, 22 cases)

Unchanged: `tests/test_certcheck.py` (sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`), checker20 E7 fixtures
and script, all other baseline tests.

## Per-source feature summary (all present and tested)

### A — checker17 constprop round 7
- Decoder: `lea` const metadata (`const_op="lea"`, `const_width` 4/8, `const_arg=disp`,
  `const_src`, `const_index`, `const_scale` 1/2/4/8), `movzx`/`movsx` (`0F B6/B7/BE/BF`) and
  REX.W `movsxd` (63) register-source metadata, `sal`/`sar` shift metadata (`C1/D1 /6 /7`).
- `_const_result`: exact lea folding with overflow/underflow/scale/wrap rejection; movx
  mask/sign-extend; sar only on non-negative bit patterns; shifts count < width and shl/sal
  no shifted-out bits. 16-bit `66` partial-write forms stay untracked/kill.
- Fixture: 13 certified functions mir 0..12 (`const_prop_chain` @0x1680 phi 72), probes
  13..20 (`wrap_const_index_probe` @0x1760 rejects `indexed_stack_access` at 0x1771).

### B — checker18 real-ELF reader shapes
- `elf.py`: optional section header parser; validated `.data.rel.ro`/`.data.rel.ro.local`
  pointer slots (PROGBITS, ALLOC|WRITE, non-exec, full PT_GNU_RELRO coverage, matching PF_W
  PT_LOAD bytes); explicit PT_DYNAMIC tag policy (inert whitelist, reject NEEDED/INIT/FINI
  nonzero/TEXTREL/REL/RELR/unknown/duplicate/malformed, overlapping RELATIVE rejection);
  `.symtab`/`.dynsym` STT_FUNC `function_symbols` discovery; PT_LOAD `p_align` power-of-two
  and `max(4096, p_align)` congruence.
- `tooling.py`: `Job.symbol_source`, optional `"symbols": {"source": auto|symtab|dynsym"}`
  mutually exclusive with `"functions"`, `discover_functions`, discovery Reject ->
  `analyzer_failed` class `elf`.
- `checker.py`: `_ro_pointer` delegates to shared `ElfImage.pointer_slot`.

### C — checker19 hardening round 7
- Folded const-index spilled-slot restore matching (`_folded_slot_access`,
  `_neutral_skippable`, `lea_accesses` on `_match_frame_restore`/`_match_spilled_origin`/
  `_match_slot_origin`, checker + analyzer call sites).
- Component-wise rbp snapping in `_widen_state`.
- `tooling.py`: manifest canonical schema key-order check (`_order_manifest`), `functions`
  summary and `analyzer` name/version recomputed against parsed certificate, verdict
  `accepted`/`code` consistency, non-empty functions, strictly ascending unique mir_ids.

### checker20 / E7 (preserved)
- `scripts/e7_real_elf_prepare.sh`, `tests/fixtures_elf/backend_forms_pie.*`,
  `tests/test_e7_backend_forms.py` all intact.

## Conflict resolutions

1. `certcheck/tooling.py` import hunk conflict: B added `from .elf import parse_elf`, C
   changed canonical/errors imports. Combined as `from .canonical import Budget, StackCert,
   parse_cert, parse_json_bytes`, `from .elf import parse_elf`, `from .errors import CODES,
   Reject, Verdict`; all remaining B and C hunks applied cleanly.
2. `certcheck/checker.py`: A (`_const_result` ~line 315), B (`_ro_pointer` ~line 964), C
   (restore matching ~537-1298) applied sequentially with line-offset recalculation; no
   semantic overlap.
3. `certcheck/analyzer.py`: A docstring hunk + C `_widen_state`/call-site/docstring hunks
   applied cleanly.
4. `tests/test_tooling.py`: A fixture expectations + C new classes applied cleanly together.
5. `tests/test_e7_backend_forms.py` asserted the old 12-function rattle fixture hashes
   (`48819adf...`/`bc978e60...`). Updated `RATTLE_ELF_SHA256`/`RATTLE_PLAN_SHA256` to A's
   round-7 hashes (`d0f268a8...`/`3f3a148d...`); the assertions still verify the fixture
   bytes equal `rattle_pie.build_rattle_pie()` and the plan hash. No weakening.
6. Fixture README: A patch (derived from 424 base) deleted the checker20 `backend_forms_pie`
   section; restored that section from checker20 (phrase adjusted: separate from rattle
   fixture, builder does not touch rattle files). B rejection-point 1/2/3/9/12 updates and A
   counts/hashes/probes combined.
7. `README.md`: merged all four round-7 notes into one header/layout/run/instruction
   table/constant-propagation/restore-matching/widening/ELF-shape-policy/limits section;
   run line now `work-checker-integrate`, 533 tests, no skips.

## Fixture hashes (sha256)

| File | sha256 |
|---|---|
| `tests/fixtures_elf/rattle_shapes_pie.elf` (A, 16384 B) | `d0f268a8c548dd8bdcce5255e52b4cabc1d09c09ab5d42ebba058b680066709f` |
| `tests/fixtures_elf/rattle_shapes_pie.plan.json` (A, 1466 B, 13 functions) | `3f3a148d80a1bdb23f94e2ae7efdbaffeb8a6f257b94758c13a44cf899d16463` |
| `tests/fixtures_elf/backend_forms_pie.elf` (unchanged) | `78ADF329B12AB7A89755C8DB3B4B332FA5E209B9C4657C81900E6C8D90922558` |
| `tests/fixtures_elf/backend_forms_pie.plan.json` (unchanged) | `997F1FF1051F8F9DBD02997B18B655D21F56BE7956184D849AD60DCD5296BD04` |
| `tests/test_certcheck.py` (unchanged) | `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035` |

## Merged/dropped tests

- None dropped. A's 32, B's 38, C's 30 (22 + 8) all present.
- Only non-additive test edits: `tests/test_e7_backend_forms.py` rattle hash constants (item 5
  above), A's `tests/test_index_constprop.py` 2 stale `sar` no-prop cases (already part of A),
  A's `tests/test_tooling.py` fixture counts/indices and `tests/test_hardening_round3.py` id
  range (already part of A).

## Remaining limits

- All per-source round-7 limits stand as documented in `README.md` and
  `tests/fixtures_elf/README.md`: straight-line constant scope; no memory/multi-register
  const tracking; 16-bit `66` partial writes and 8-bit/by-CL/rotate shifts kill; sar
  sign-bit-set unknown; lea RIP/abs/wrap unknown; folded spilled-slot restore needs in-block
  constant index/width 8/same register; `.data.rel.ro` not a `ro_bytes` dynamic-witness
  source; `DT_NEEDED`, `PT_INTERP`, writable+exec PT_LOAD, `DT_TEXTREL`, nonzero init/fini
  remain rejected; symbol discovery requires valid section headers; `p_align < 4096` keeps
  4096 congruence; E7 real-ELF script still only executable on a Linux x86-64 host.
- One merge-adjusted checker20 test constant (rattle hash) documented above.
