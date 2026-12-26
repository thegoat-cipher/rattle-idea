# cert-checker cross-base spilled restores + lea-derived stack accesses (2026-12-26)

Working copy: `D:\rq1-work\work-checker6\prototype\cert-checker`
Private copy only (copied from `work-checker5`, excluding `__pycache__`/`out`). Nothing under
`C:\Users\Avi\Documents\Default Project`, other work copies, eval, or any `.antt` file was modified.
No `antt` tool was run.

## Result

- Test count before: **145** (145 passed, 0 failed, 0 errors)
- Test count after: **168** (168 passed, 0 failed, 0 errors)
- New test file: `tests/test_lea_access_and_crossbase.py` with **23** test methods (net +23).
- No existing test files were modified (`tests/test_certcheck.py` sha256 unchanged vs work-checker5;
  all 145 existing cases still pass unchanged).

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0; `tests/last_run.txt` refreshed):

```text
----------------------------------------------------------------------
Ran 168 tests in 0.367s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/decode.py`
- `certcheck/checker.py`
- `certcheck/analyzer.py`
- `tests/test_lea_access_and_crossbase.py` (new, 23 tests)
- `README.md` (layout/test count, decoder table/notes, spilled-slot cross-base/drift rules,
  LeaStackAddr-derived access rules, unsupported_operand wording, work-checker6 path)
- `tests/last_run.txt` (refreshed verbose 168-test output)

No other file in the copy differs from work-checker5.

## Rules added (precise semantics)

### 1. Decoder metadata (`certcheck/decode.py`)

- `Instr` gained `base_reg: Optional[str]` and `extra_writes: Tuple[str, ...]`.
- `_modrm` records `base_reg` for memory operands whose base is a plain non-stack GPR and there is
  no index register. Indexed `[reg+index*scale]` and absolute/rip forms leave `base_reg=None`.
- Non-stack GPR memory accesses (`[reg+k]`) decode as `Neutral` with access metadata:
  `base_reg`, `disp=k`, `width`, `is_read`, `is_write`, `dest_reg` (load destination when a GPR),
  `store_reg` (store source when a GPR). Covered forms: mov r/m,r / mov r,r/m (8/16/32/64,
  including byte canonical dest), C6/C7 imm stores, xchg, ALU group-1 imm memory, ALU
  binary/test memory (read/write/read-only and load-into-GPR with dest_reg), group-3 F6/F7
  memory (incl. mul/imul/div/idiv `extra_writes=("rax","rdx")`), FE/FF inc/dec, shifts, movsxd,
  movzx/movsx, imul 69/6B and 0F AF, cmov, setcc, bt/bts/btc, cmpxchg/xadd (incl. implicit
  `rax`/source register extra writes), all SSE/SSE2 and VEX memory forms in the subset, popcnt/
  lzcnt/tzcnt, pshufd, roundss/roundsd, rorx, mulx. Existing stack-base forms (`rsp`/`rbp`) keep
  their classes unchanged.
- GPR-writing instructions now record canonical `dest_reg` for provenance invalidation:
  register-register mov/ALU/shift/movzx/movsx/movsxd/imul/cmov/setcc/bswap/popcnt/rorx/mulx/
  xchg/cmpxchg/xadd/inc-dec/not-neg and `_gpr_write`/`_gpr_read_into` neutral results; byte
  writes use canonical GPR names (`RAX/RCX/RDX/RBX` for non-REX AH/CH/DH/BH, REX spl/bpl/…
  canonical). `extra_writes` records second/implicit destinations (xchg both operands,
  cmpxchg `rax`, xadd source, mul/div `rax`,`rdx`, mulx high/low). `mov reg,rsp` remains
  `LeaStackAddr(base="rsp", imm=0, dest_reg=reg)` exactly as before.
- Existing LeaStackAddr decode results and all frozen decoder classifications are unchanged.

### 2. Checker + analyzer: LeaStackAddr-derived memory accesses

Shared helpers in `certcheck/checker.py` (imported by analyzer):

- `_rbp_gap_map(instrs, entry, size, incoming)` tracks `gap = rbp - rsp` (address difference) per
  instruction entry on straight-line fall-through. It is set exactly by `mov rbp,rsp` (0),
  `lea rbp,[rsp+k]` (k) and `lea rsp,[rbp+disp]` (`-disp`); adjusted through exact rsp depth
  changes: push `gap += 8`, pop `gap -= 8`, sub rsp imm `gap += imm`, add rsp imm `gap -= imm`,
  lea rsp disp `gap -= disp`. It is reset to unknown (`None`) at function entry and any incoming
  intra-function branch target (including resolved jump-table targets), at `OtherRbpWrite`,
  `StackOp.writes_rbp`, `pop rbp`, unknown rsp writes (`NonConstRsp`), and after `call`/`ret`/
  `jmp`/`jmp [mem]`. `pop` of rbp/rsp resets; `pop` other adjusts by -8.
- `_written_gprs(ins)` returns Pop.reg, MovRbpRsp/LeaRbp/OtherRbpWrite `rbp`, NonConstRsp `rsp`,
  `dest_reg`, `writes_rbp` (`rbp`), and `extra_writes`.
- `_resolve_lea_accesses(instrs, incoming)` scans forward with per-register provenance
  `(kind, disp0, rsp_delta)`:
  - `LeaStackAddr` (`lea reg,[rsp/rbp+disp]` or 64-bit `mov reg,rsp`) starts/replaces provenance
    for `dest_reg` (non-rsp/rbp) as `(base, disp0, delta=0)`.
  - At an instruction that is an incoming branch target, all active provenance is cleared before
    resolution, so an access at that pc is not classified (and a fresh lea at that pc starts new
    provenance).
  - Before instruction effects, any `Neutral` memory access with `base_reg == active reg`, width>0
    and read/write becomes a resolved `LeaAccess`: rsp-based effective displacement
    `disp0 + rsp_delta + access_disp` relative to rsp at the access pc; rbp-based effective
    displacement `disp0 + access_disp` relative to rbp at the access pc. Indexed or
    provenance-less accesses remain non-stack `Neutral` unchecked as before.
  - Exact rsp depth changes are tracked for rsp-based provenance: push +8, pop -8, sub rsp imm
    +imm, add rsp imm -imm, lea rsp `-disp`. Unknown rsp writes (`NonConstRsp`, `lea rsp,[rbp+d]`)
    end rsp-based provenance.
  - Any rbp write (`MovRbpRsp`, `LeaRbp`, `OtherRbpWrite`, `StackOp.writes_rbp`, `pop rbp`,
    rbp write via extra/dest) ends rbp-based provenance. rsp-based provenance survives rbp writes.
  - Any GPR write to the provenance register from `_written_gprs` (including a load into the same
    register on the access instruction itself, resolved first then invalidated) ends/replaces it.
  - `call rel/ind`, `ret`, `jmp rel`, `jmp ind` clear all provenance; `jcc`/`guard` keep
    fall-through provenance (its intra-function target is an incoming target that clears there).
- Checker: `_FuncState.lea_accesses` populated in `_check_function`; for a resolved pc, the
  `Neutral`/`LeaStackAddr` transfer branch runs `_check_access` with the resolved effective
  base/disp/width/read/write/store_reg before continuing edges. This applies the normal store
  rule (above-entry save rule intact), `frame_bound`, `red_zone_call` (rsp base with effective
  disp<0 in a calling function), and raises `fp_unknown` for rbp-based resolved access when
  claimed rbp is Top.
- Analyzer: same resolver and gap map computed in `_analyze_function`; in the validation pass a
  resolved `Neutral` access is checked with the same `_store_access_ok`, `fp_unknown` (rbp Top),
  `access_above_entry`, `frame_bound` requirement and `red_zone_call` rules. Dataflow transfer is
  unchanged (resolved accesses never write rbp; rsp unchanged).
- Conservative cases: unknown/ended provenance or indexed base stays non-stack Neutral (accepted
  as today, no stack bound imposed); rbp-based provenance while rbp is Top rejects `fp_unknown` in
  both checker and analyzer rather than guessing an interval. rsp/rbp-destination memory forms
  through a lea-derived base (e.g. `mov rsp,[rax]`, `mov rbp,[rax]`) keep their existing
  NonConstRsp/OtherRbpWrite handling and are not converted into resolved stack accesses.

### 3. Checker + analyzer: cross-base spilled restore slots and static rsp drift

Shared matcher changes in `certcheck/checker.py`; `_match_frame_restore` gained optional
`rbp_gaps` (computed via `_rbp_gap_map` once per function by checker and analyzer and passed in;
if omitted it computes its own map).

- `_slot_eff_disp(base, disp, gap)`: rsp access → `disp`; rbp access → `gap + disp` if the tracked
  in-block rbp-rsp gap is known, else `None`. `_slot_overlaps` compares intervals with actual
  widths.
- `_match_spilled_origin` now canonicalizes both the store slot and reload slot to rsp-relative
  displacement at the reload pc. For a store at index `c`, canonical displacement is
  `drift_after + eff_store`, where `drift_after` is the exact static rsp depth increase from that
  instruction to the reload (accumulated while scanning backward through allowed exact rsp
  changes); reload canonical is `eff_load`. Equality requires
  `drift_after + eff_store == eff_load` and width 8 both sides, register match `store_reg == reg`.
  Equivalent cases accepted: same-base rsp with drift (`d_load == d_store + drift`), rbp store →
  rsp reload (`d_load == drift + gap_store + d_store`), rsp store → rbp reload
  (`drift + d_store == gap_load + d_load`), rbp→rbp requires unchanged rbp and gap equality.
- In-block rbp relation: an rbp-based store/reload needs a known gap from the forward gap map
  (in-block `mov rbp,rsp` / `lea rbp,[rsp+k]` with only tracked rsp changes since). No implicit
  ABI rbp allowance; no gap at an incoming target/unknown write → unmatched (`unsupported_rsp` /
  `unsupported_dynamic`). Unknown gap on any intervening store (between reload and mov, or
  between store and reload) aborts conservatively as possible alias; with known gap, canonical
  overlap is computed precisely (disjoint allowed, any overlap rejects unless it is the matching
  store with equal canonical displacement, width 8 and register).
- Store→reload scan now also allows exact static rsp drift instructions (`Push` +8, `Pop` -8,
  `SubRspImm` +imm, `AddRspImm` -imm, `LeaRsp` -disp) alongside the previously allowed
  Guard/trap-Jcc pair, pure stack stores, rbp writes (subject to rbp rules) and other-register
  LeaStackAddr. `pop reg` rejects if it clobbers `reg`; `pop rbp` counts as rbp write;
  `NonConstRsp`, `LeaRspRbp`, calls, returns, jumps, non-trap Jcc, stack reads and every other
  class still abort. Drift is exact only; lookback limits (`remaining`) unchanged.
- rbp strictness: if load base or candidate store base is rbp, any rbp write encountered from
  store through mov (including post-reload scan) rejects as unmatched; `reg == rbp` forms remain
  unmatched; `rbp_written` continues to invalidate rbp-based source origins.
- `_match_slot_origin` gained `extra_delta` (the store→reload drift) folded into rsp-based source
  origin displacement: returned effective disp = `d0 + delta_origin_to_store + drift_store_to_mov`.
  This keeps checker/analyzer restore depths correct when rsp drifts between the slot store and
  reload (previously only origin→store drift was folded). rbp-based source origin returns `d0`
  unchanged and still requires tracked rbp interval at the mov (fp_unknown if Top).
- Same-base matcher strictness preserved: wrong store/reload displacement, wrong width/register,
  slot overwrite, post-load slot store, missing source origin, clobbered reg, incoming branch into
  `(origin, mov]` all remain unmatched. Analyzer uses the same shared matcher so restore deltas
  automatically participate in dataflow, window and probe rules unchanged.

## Test coverage added (`tests/test_lea_access_and_crossbase.py`, 23 methods)

- `TestLeaDecoderMetadata` (3): LeaStackAddr still decodes; `[rax]` store/load metadata
  (`base_reg`, disp, width, read/write, store_reg, dest_reg); indexed `[rax+rcx*2]` leaves
  `base_reg=None`; GPR writes record `dest_reg`/`extra_writes` (mov, add, mov [rdx+8], xchg).
- `TestLeaDerivedStackAccess` (11): `lea rax,[rsp+0x10]; mov [rax],rdi` accepts with expected
  depths/frame_bound 32; lea rsp load accepts; computed depth above-entry rejects analyzer and
  manual cert `access_above_entry`; tampered depth claim `[0,32]` rejects `access_above_entry`;
  static rsp drift between lea and access is folded (frame_bound 56 accepts; phi 48 rejects
  `frame_bound`); `mov rax,rcx` overwrite ends provenance (accepts with no access check); incoming
  Jcc target ends provenance; rbp-based lea with rbp Top rejects `fp_unknown` (analyzer and
  checker); known rbp lea accepts; rbp write (`mov rbp,rsp`) ends rbp provenance; memory through
  plain non-lea GPR is not stack.
- `TestCrossBaseAndDriftedSpilledRestore` (9): rbp store/rsp reload accepts (dynamic=[],
  frame_bound 40); rsp store/rbp reload accepts; `lea rbp,[rsp-8]` relation + drift store accepts;
  same-base store/reload with sub-rsp drift accepts (depth transition 0→8→0, frame_bound 40);
  cross-base rbp store/rsp reload with sub-rsp drift accepts (48 depth, frame_bound 48); cross-base
  wrong reload disp rejects analyzer `unsupported_dynamic` / checker `unsupported_rsp`; same-base
  drifted wrong reload disp rejects; cross-base with rbp relation reset by incoming target rejects
  `unsupported_rsp`; rbp write (`mov rbp,rsp`) between store and reload rejects
  `unsupported_dynamic`.

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Current checked-out/staged eval copies may carry 97, 113, 125, or 145; for this round:

- Line 6 docstring: `prototype/cert-checker -- <old>-test suite` -> `168-test suite` (replace the
  current literal in that docstring with 168).
- E7-SUITE expected string: `expected = "Ran 168 tests, OK (exit 0)"`
- E7-SUITE result condition: `"pass" if (ok and n == 168) else "fail"`
- `E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime.
  `tests/test_certcheck.py` was **not modified** this round (sha256 identical to work-checker5)
  and no other existing test file changed, so that hash is unchanged. If a manifest pins the hash,
  no refresh needed. The new `tests/test_lea_access_and_crossbase.py` is picked up by
  `python -m unittest discover -s tests`; the eval row references only `test_certcheck.py` for its
  hash. No other hardcoded test count was found in the observed eval row.

## Remaining gaps / deliberate skips

- Lea-derived access provenance is only for `Neutral` memory forms through a plain GPR base in the
  decoded subset; `lea` copies via ALU/cmov/imul/mov-from-rbp remain `unsupported_operand`; no
  propagation across calls (cleared, even for callee-saved regs), branches/joins, or unknown rsp
  changes. rbp-based provenance rejects `fp_unknown` while rbp is Top rather than guessing.
  Memory accesses through lea-derived bases with rsp/rbp destination (`mov rsp,[reg]`,
  `mov rbp,[reg]`) and indirect `call/jmp [reg+k]` are not converted to resolved stack accesses.
  Probe witness touch lists still only check `StackOp` stores; lea-derived stores are not
  synthesized as probe touches.
- Cross-base slot canonicalization depends on the forward linear gap map; branches/incoming
  targets, calls, unknown rsp writes and rbp writes reset the gap (conservative rejection).
  `LeaRspRbp` sets an exact gap `-disp` but is still rejected as an intervening rsp drift
  instruction between slot store and reload (only push/pop/sub/add/lea rsp are accepted there).
  Spilled-slot lookback remains 64 instructions; `reg == rbp`/`rsp` spilled forms unmatched;
  direct `mov rsp,[slot]` remains `unsupported_rsp` without DynEntry; direct lea/mov restores with
  rsp drift between direct lea and mov still reject (only spilled-slot paths track store→reload
  drift).
- Analyzer widening remains crude (`rsp_hi -> MAX_PHI`, unstable rbp -> `[0, MAX_PHI]`);
  register-indirect provenance heuristic unchanged; `ud2`/`syscall` still runtime-only
  `unsupported_instr`; other x87/MMX/SSE/AVX/`leave`/`ret imm16`/far/string/loop forms rejected.
