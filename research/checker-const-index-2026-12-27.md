# report-checker15 — 2026-12-27 (round 5: 32-bit imm const index, negative C7, no-base SIB, fixture mir 11)

Subagent work-checker15. Work dir: `D:\rq1-work\work-checker15` (clean copy of the
current repo cert-checker state, HEAD 01c2527). No commits, no pushes, no edits
outside this copy. Python 3.13 / Windows 11.

## Verification

- Command: `cd D:\rq1-work\work-checker15; python -m unittest discover -s tests`
- Final: **392 tests, OK** = 384 existing + 8 new (7 in
  `tests/test_index_constfold.py`, 1 in `tests/test_tooling.py`).
  All 384 pre-existing tests stay green. One existing assertion in
  `tests/test_hardening_round3.py` had to be updated from `range(11)` to
  `range(12)` because the fixture plan now has certified mir 11 (see Files).
  `tests/test_certcheck.py` was not touched.
- Exact final output tail (stdout; stderr carries only the PowerShell
  `NativeCommandError` wrapper for the progress dots):

```
----------------------------------------------------------------------
Ran 392 tests in 10.015s

OK
```

- `tests/test_certcheck.py` sha256 unchanged:
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`
- Fixture builder determinism: `python tests/fixtures_elf/build_fixtures.py` run
  twice produced identical hashes (`48819a...` / `bc978e...` below).
- Byte comparison against baseline `prototype/cert-checker` (excluding
  `__pycache__`): only the 8 files listed below differ; no files added/deleted.

## Files changed / new (relative to cert-checker root `D:\rq1-work\work-checker15`)

| File | Status | sha256 |
|---|---|---|
| `certcheck/checker.py` | modified (docstring only, no transfer/folding logic change) | `49a0eacb06f5d2ee8c3d189910ecc95a79cf69f61cc1ad49e67e04081b6096c9` |
| `certcheck/decode.py` | unchanged (already tracks 32-bit B8/C7 zero-extended and REX.W C7 sign-extended at HEAD) | `e4816798492f783fb0471b478735e0c4daa2951c8e6a9d9c7289ae85567f5b70` |
| `certcheck/analyzer.py` | unchanged | `395795a9b86e019790f2091ee42a44479fbab7dc57132bda8e6051cdc5b544d8` |
| `tests/test_index_constfold.py` | modified (7 new tests) | `63cb0a56e05fa2a7709fc607b133027abb6d2c963c93f17bdeeec81cab5b78f3` |
| `tests/test_tooling.py` | modified (fixture expectations + 1 new test) | `1548d2aa33d3e25bcd07216d8f5dc78cd681b651463040dc35523573da7a42fd` |
| `tests/test_hardening_round3.py` | modified (one manifest id-list assertion `range(11)` -> `range(12)`) | `cd9e046e7f4fbaa8bda5e4dcfe7a511edc1b4ee2cd226f1cc48ad2d11e77966e` |
| `tests/fixtures_elf/rattle_pie.py` | modified | `c70fdeb87f3fd50f8e06d84ec9ebd28d04972ca4be3ea0ef77a509e10f04aabb` |
| `tests/fixtures_elf/rattle_shapes_pie.elf` | regenerated | `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` |
| `tests/fixtures_elf/rattle_shapes_pie.plan.json` | regenerated (1361 bytes) | `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` |
| `tests/fixtures_elf/README.md` | modified | `72228898fc42c98dbae202e8a3d424b7e6645d9373c255a6fa54248eee4d8a53` |
| `tests/test_certcheck.py` | unchanged | `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035` |
| `README.md` (root) | unchanged in copy (deltas below) | — |

### Why `tests/test_hardening_round3.py` changed

`test_cli_roundtrip_both_policies_and_byte_determinism` asserted the fixture
manifest function ids are exactly `list(range(11))`. Adding certified mir 11 to
the fixture plan makes that list `0..11`; the assertion was updated to
`list(range(12))` (one line). No rejection/acceptance or soundness expectation
was loosened. This is the only edit outside the files explicitly owned in the
contract.

## Per-file summary

### `certcheck/decode.py` (no functional change required)

- Verified at HEAD 01c2527 that the decoder already implements all contract
  forms:
  - `C7 /0` mod=3 with `w == 8` (REX.W, including `66 48 C7`): imm32 is
    sign-extended (`raw - 2^32` when `raw >= 2^31`) and stored as
    `const_imm = imm & 0xFFFFFFFFFFFFFFFF` (e.g. `-1` ->
    `0xFFFFFFFFFFFFFFFF`);
  - `C7 /0` mod=3 with `w == 4`: raw `u32` stored as-is (zero-extended to 64
    bits);
  - `B8+rd` with REX.W: `u64` stored; without REX.W: `u32` stored (zero-extended
    to 64 bits);
  - `rsp`/`rbp` destinations remain `NonConstRsp`/`OtherRbpWrite` with no
    `const_imm`; 16-bit/8-bit moves, reg-reg copies, loads, lea and all other
    forms leave `const_imm=None`.
- No code change was made; all four immediate-move encodings are now pinned by
  new targeted tests (including high-bit zero-extension and REX.W negative
  sign-extension).

### `certcheck/checker.py` (docstring update only)

- `_resolve_lea_accesses` docstring now explicitly documents the no-base SIB
  decision: operands with `sib_base_reg is None` are not folded; a constant
  index with no provenance base is already an ordinary non-stack access, and
  marking it resolved would suppress escaped-store/escaped-read tracking; a
  provenance index there still adds `extra["indexed"]`.
- No change to `consts`, `_s64`, folding arithmetic, kill rules, or
  `_check_access`; existing behavior already implements contract item 1 and
  preserves soundness for contract item 2.

### `tests/test_index_constfold.py` (+7 tests)

New class `TestRound5ImmIndexAndNoBaseSib` added at end of file:

1. `test_fold_32bit_b8_and_c7_imm_index` — `mov edx,2` via both 32-bit
   `B8+rd` (`ba 02000000`) and 32-bit `C7 /0` (`c7 c2 02000000`) has
   `const_imm == 2`, folds with `lea rax,[rsp-0x10]` + `rdx*8` to disp 0,
   frame bound 40, claimed depth 32.
2. `test_fold_32bit_imm_zero_extends_high_bit` — 32-bit immediates
   `0xFFFFFFFF` and `0x80000000` via both B8 and C7 zero-extend (metadata check)
   and a store through the folded address rejects `access_above_entry` (would
   be wrongly accepted in-frame if sign-extended).
3. `test_fold_c7_64bit_sign_extended_negative_index` — REX.W `C7 /0 rdx,-1`
   gives `const_imm == 0xFFFFFFFFFFFFFFFF`; with `lea rax,[rsp-0x10]` and
   scale 8 folds to disp -24, access depth 56, frame bound 64; manual cert with
   frame bound 63 rejects `frame_bound` at the access pc; B8 imm64 `-1` agrees.
4. `test_partial_width_writes_kill_new_const` — after a 32-bit B8 constant,
   `mov dx,5` (`66 c7 c2 05 00`), `mov dl,5` (`b2 05`), `mov edx,ecx`
   (`89 ca`), and `mov ecx,edx; mov rdx,rcx` each kill the constant and the
   indexed access rejects `indexed_stack_access`.
5. `test_no_base_sib_constant_index_stays_non_stack` — `mov rdx,2;
   mov rcx,[rdx*8+0x2000]` decodes with `base_reg=None`, `sib_base_reg=None`,
   `index_reg="rdx"`, `scale=8`, `disp=0x2000`; resolver returns no lea map and
   no `indexed` entry; analyzer accepts with `frame_bound == 8`; the matching
   store with no active provenance also accepts with `frame_bound == 8`.
6. `test_no_base_sib_provenance_index_still_rejected` — `lea rdx,[rsp-0x10];
   mov rcx,[rdx*8+0x2000]` still rejects `indexed_stack_access` in analyzer and
   manual checker.
7. `test_no_base_sib_constant_index_escape_still_tracked` — storing a stack
   pointer via constant-index no-base SIB `mov [rdx*8+0x2000],rax` still arms
   escape tracking, so a following no-base SIB read rejects `stack_ptr_escape`
   in analyzer and manual checker.

Test counts in this file: 36 -> 43.

### `tests/test_tooling.py` (+1 test, fixture expectations updated)

- `FIXTURE_SHA256` -> new ELF hash; `EXPECTED_PHI[11] = 80`.
- Decode test adds `const_index_fold` assertions: classes
  `["Push","MovRbpRsp","SubRspImm","Neutral","LeaStackAddr","Neutral","Leave","Ret"]`,
  `imm 0x30`, `dest_reg rdx const_imm 2`, lea `rsp -0x20 -> rax`, indexed load
  `index_reg rdx scale 8 sib_base_reg rax disp 0 is_read True`.
- New `test_fixture_const_index_fold_function`: claim certificate verified,
  mir 11 `frame_bound == 80`, pcs claims
  `[(0,0),(8,8),(8,8),(56,56),(56,56),(56,56),(56,56),(0,0)]`, accepted under
  `claim` policy.
- Manifest/plan ids extended to `range(12)`; plan function count 11 -> 12; job
  `names[11] == "const_index_fold"` and spec entry `0x640`.
- Extras expectation `[12,13,14,15,16,17,18]`; rejection probe test ids shifted
  (+1: old 11..16 -> 12..17) and new extra 18 `killed_const_index_probe` expects
  `indexed_stack_access` at `extra[18][0] + 0x10` (0x1750).
- Test counts in this file: 20 -> 21.

### `tests/fixtures_elf/rattle_pie.py`

- New certified function mir 11 `const_index_fold` at `TEXT_VA + 0x640`
  (size 24): `push rbp; mov rbp,rsp; sub rsp,0x30; mov edx,2 (32-bit B8
  immediate); lea rax,[rsp-0x20]; mov rcx,[rax+rdx*8]; leave; ret`. Fold gives
  disp `-0x10` at depth 56, access depth 72, read bound 80, `frame_bound 80`.
- Existing extras renumbered +1: mir 12..17 (`panic_ud2` 0x1480,
  `unmatched_mov_rsp_reg` 0x1490, `above_entry_non_save` 0x14a0,
  `misaligned_call` 0x14c0, `indexed_stack_access_probe` 0x1700,
  `stack_ptr_escape_probe` 0x1720).
- New extra mir 18 `killed_const_index_probe` at `TEXT_VA + 0x740` (size 25):
  `sub rsp,0x20; lea rax,[rsp-0x10]; mov edx,2; mov edx,ecx; mov rcx,[rax+rdx*8];
  add rsp,0x20; ret` -> analyzer `indexed_stack_access` at 0x1750.
- `TEXT_SPAN` kept at 0x800 (new bodies fit at 0x640 and 0x740 with no segment/
  layout changes); `FUNCS` now 12 entries, `EXTRA_FUNCS` 7 entries.
- Module/function docstrings updated; `function_bodies()` keys 0..11, 12..18.

### `tests/fixtures_elf/rattle_shapes_pie.elf` / `.plan.json`

- Regenerated deterministically with `python tests/fixtures_elf/build_fixtures.py`
  twice; ELF remains 16384 bytes, plan 1361 bytes. Segment offsets, rodata/data
  slots, RELA entries and PT_DYNAMIC unchanged.
- New hashes:
  - ELF: `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`
  - plan: `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`

### `tests/fixtures_elf/README.md`

- Updated hashes, certified count/table/phi (added mir 11 row and phi 80),
  extras table/ids (12..18, added probe 18), text span description (12 certified
  + 7 probes), and rejection-point item 5 wording (constant-index folding
  exception; non-constant indexed operands reject; no-base SIB constant index
  stays non-stack; provenance index still rejects).

### `tests/test_hardening_round3.py`

- One line: manifest function id assertion `list(range(11))` ->
  `list(range(12))`; see explanation above.

## New test names and count

Total new test methods: **8** (384 -> 392).

`TestRound5ImmIndexAndNoBaseSib` in `tests/test_index_constfold.py` (7):
- `test_fold_32bit_b8_and_c7_imm_index`
- `test_fold_32bit_imm_zero_extends_high_bit`
- `test_fold_c7_64bit_sign_extended_negative_index`
- `test_partial_width_writes_kill_new_const`
- `test_no_base_sib_constant_index_stays_non_stack`
- `test_no_base_sib_provenance_index_still_rejected`
- `test_no_base_sib_constant_index_escape_still_tracked`

`TestRattlePieFixture` in `tests/test_tooling.py` (1):
- `test_fixture_const_index_fold_function`

## Rejected / unsound routes and reasons

- **Folding no-base SIB `[index*scale+disp]` with a constant index as a
  `resolved` absolute/Neutral access:** rejected. Current behavior already
  treats it as an ordinary non-stack access (no `LeaAccess`, no stack-relative
  claim, no `indexed_stack_access` when no register has provenance). Marking it
  `resolved=True` in `_resolve_lea_accesses` would suppress the conservative
  escaped-store / escaped-read tracking: e.g. `lea rax,[rsp-0x10]; mov edx,2;
  mov [rdx*8+0x2000],rax` stores a stack-derived pointer to non-stack memory,
  and a following non-stack read must still reject `stack_ptr_escape` (pinned by
  `test_no_base_sib_constant_index_escape_still_tracked`). Kept existing
  behavior and documented in the resolver docstring + fixture README.
- **Sign-extending 32-bit `B8+rd` / `C7 /0` immediates:** rejected. 32-bit GPR
  writes architecturally zero-extend to 64 bits; sign-extending would make
  `0xFFFFFFFF` look like `-1` and could silently fold an out-of-frame/above-entry
  store into an in-frame accepted address. New test pins zero-extension for both
  encodings and both high-bit patterns (store rejects `access_above_entry`).
- **Tracking 16/8-bit partial immediate moves as constants:** not added; partial
  writes do not determine the full 64-bit value, and the canonical `dest_reg`
  write still kills any prior constant (new test covers `mov dx,5` and
  `mov dl,5` killing a 32-bit B8 constant).
- **Constant propagation through reg-reg copies / ALU / xor-zero:** still not
  added; any write kills the constant. `mov edx,ecx` and
  `mov ecx,edx; mov rdx,rcx` are pinned as kill cases.
- **Folding no-base SIB with a provenance index:** not folded; the address is
  stack-relative/dynamic via the index value, so it still rejects
  `indexed_stack_access` (new test covers it).
- **No decoder/analyzer functional edits:** the baseline at HEAD already had
  correct `const_imm` handling and folded-access phase-3 validation; changes
  were limited to tests, fixture, fixture README, and a clarifying checker
  docstring.

## README deltas (root `README.md` NOT edited in private copy)

Current root README still shows the pre-round-4 state (e.g. run line 348). For
round 5, when folding into the root README:

- `tests/test_tooling.py` line: 20 cases -> 21 cases; mention new
  `test_fixture_const_index_fold_function` and updated fixture expectations
  (12 certified functions, extra probes renumbered 12..18 incl. mir 18
  `killed_const_index_probe`).
- Add/update `tests/test_index_constfold.py` entry: 36 -> 43 cases; add
  `TestRound5ImmIndexAndNoBaseSib` 7 new tests (32-bit B8/C7 zero-extended
  constants, high-bit zero-extension store rejection, REX.W C7 -1 sign-extended
  negative index with frame-bound reject, partial/copy kills, no-base SIB
  constant-index non-stack + escape tracking, no-base SIB provenance-index
  rejection). (Round-4 README delta for the original 36-test entry is still
  pending in root README.)
- `tests/test_hardening_round3.py` description: manifest function ids
  `0..10` -> `0..11`; case count stays 13.
- `tests/fixtures_elf/` entry: ELF sha256 ->
  `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`
  (16384 B); 12 certified functions mir 0..11 (add 11 `const_index_fold`,
  phi 80); 7 uncertified probes mir 12..18 (add 18 `killed_const_index_probe`;
  old 11..16 shifted +1); plan 1361 B sha256 ->
  `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`
  (12 functions).
- Run line: update test count to 392 (`Ran 392 tests ... OK`).
- Decoder/lea-access/limits sections: if round-4 deltas are applied, note that
  the const-index folded path accepts 32-bit B8/C7 immediates; no-base SIB
  `[index*scale+disp]` with constant index stays non-stack (not folded) while
  provenance index still rejects; folded spilled-slot restore matching remains
  unsupported.
- `tests/fixtures_elf/README.md` is updated in the private copy (hashes, tables,
  limits item 5).

## Remaining limits

- Constants are still tracked only from full-width immediate `mov` (`B8+rd` /
  `C7 /0`, 32-bit zero-extended or 64-bit sign-extended/imm64) and only within a
  straight-line segment; any write (full or partial, arithmetic, copies)
  kills them; branch targets / calls / jumps / rets / leave clear all constants.
  No propagation through `mov reg,reg`, ALU, or `xor reg,reg` zeroing.
- No-base SIB `[index*scale+disp]` is never folded into a stack-relative
  `LeaAccess`; with a constant/no-provenance index it remains an ordinary
  non-stack access and still participates in escaped-store/read tracking; with
  a provenance index it rejects `indexed_stack_access`.
- Folded spilled-slot restore matching remains unsupported: matchers only
  recognize `StackOp` slot loads/stores; a folded indexed slot reload is still
  `unsupported_dynamic`.
- `_s64` folded offsets remain signed 64-bit; offsets crossing 2^63 behave like
  directly encoded far offsets (far-above reads allowed, writes reject
  `access_above_entry`, far-below accesses reject `frame_bound`).
- Fixture `TEXT_SPAN` remains 0x800; new mir 11 and probe 18 fit in unused space.
  Adding more functions will eventually require growing the text segment and
  re-verifying layout/offset expectations.
- Round-3/4 pre-existing limits (single straight-line segment provenance,
  `enter`/`ret imm16` rejected, per-function window, 64-instruction restore
  lookback, etc.) are untouched.
