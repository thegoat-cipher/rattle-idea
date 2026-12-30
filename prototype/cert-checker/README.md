# certcheck — rq1-stack-cert/1 prototype checker (Python 3, stdlib only)

Integrated working tree: round 10 + red-team round 10 + round 10b + round 10c + round 10d
(2026-12-30, HEAD `e54370b`; **838 tests green, no skips**; 806 tree + 32 new in
`tests/test_redteam_round10d.py`, `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; fixtures/plans
byte-identical). Round-10 pieces:
- rotate decoder/constprop: `C0/C1/D0/D1/D2/D3 /0 /1` rol/ror (byte/16/32/64 incl. `66`
  prefix; `66` 16-bit shifts still reject; rcl/rcr `/2 /3` reject) with exact 32/64-bit
  const folding by imm8 / by 1 / by CL when `rcx` is a tracked constant via additive
  `Instr.const_cl` (`const_op` stays None for by-CL metadata); imm8/CL counts masked
  0x1F/0x3F then modulo operand bits; 16/8-bit rotates kill the canonical GPR only.
- F7 `/4-/7` one-operand mul/imul/div/idiv: 32/64-bit register forms carry
  `const_op="mul1"/"imul1"/"div"/"idiv"`, `dest_reg="rax"`, `extra_writes=("rdx",)`,
  `const_src`/`const_width`; checker computes exact double-width rax/rdx products and
  div/idiv quotient/remainder (nonzero divisor, quotient-overflow drop, 32-bit halves
  zero-extend); 16/8-bit partial forms remain kill-only; register operand `rsp/rbp` (and
  `spl/bpl` under REX) rejects `unsupported_operand`.
- packed integer SSE2 decoder: `66 0F 60-6D` (punpck/pack/pcmpgt), `66 0F 74-76`
  (pcmpeqb/w/d) read-class width-16 memory / Neutral register, `66 0F 71/72/73` grouped
  packed shifts by imm8 XMM-only (`/2 /4 /6` on 71/72, `/2 /3 /6 /7` on 73; other
  extensions decode error); bare MMX, F2/F3/LOCK, `REX.W` and invalid memory forms reject.
- `tests/test_round10_decoder.py` 43 new tests; fixtures, `test_certcheck.py` and
  `tests/test_round9_decoder.py` etc. unchanged. Self red-team: D3 vs D2 byte/word
  encoding bug and F7 `TEST` ext-0 over-rejection fixed during audit; byte `spl/bpl`
  mul/div source rejection added; regression tests cover aliasing of implicit rax/rdx,
  wide-operand low-32 reads, count masking, overflow drops and partial kills.
Round-10b/10c/10d integrated pieces (2026-12-30):
- red-team round 10 (`research/redteam-round10-2026-12-30.md`, +22 `tests/test_redteam_round10.py`,
  9 soundness bug classes fixed RT10-1..RT10-9: REX.B mod=0 rm=5 r13 memory; push/pop lea-derived
  bases; lea provenance propagation + dynamic-index reject; OtherRbpWrite extra_writes in
  restore/spill matchers; direct/RMW stack_ptr_escape stores; stack spill/reload + push/pop
  pointer taint; DynEntry rodata witness only plain mov rsp/esp RIP loads; P2 rbp window
  interval fallback; P3 probe drop on rbp restore).
- red-team round 10b (`research/redteam-round10b-2026-12-30.md`, +15
  `tests/test_redteam_round10b.py`, 4 bug classes fixed: xchg r64 provenance swap; transformed
  slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`;
  rbp spill/push-pop/XMM/cmov laundering taint; one stale unsound expectation updated in
  `tests/test_rbp_fallback_ops.py`).
- red-team round 10c (`research/redteam-round10c-2026-12-30.md`, +18
  `tests/test_redteam_round10c.py`, 4 bug classes fixed: xchg r64 with rbp provenance;
  rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp]
  depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation).
- red-team round 10d (`research/redteam-round10d-2026-12-30.md`, +32
  `tests/test_redteam_round10d.py`, 8 finding groups fixed: (1) ADC/SBB/XADD/CMPXCHG source
  taint metadata + rbp operands (`taint_src`, `store_reg`); (2) RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/
  F7-memory taint holes; (3) GPR<->XMM and float-convert taint laundering; (4) matched
  `mov rsp,reg` restore depth restore; (5) dropped rbp/rsp pointer copies tainted via
  `drop_kind`; (6) LEAVE preserves active/tainted registers; (7) literal rbp as SIB index / LEA
  index flagged; (8) identity ALU/rotate/bswap on active provenance (and-1, or/xor 0, shift/
  rotate by 0, imul r,r,1) zero adjustment; 3 stale expectations updated in
  `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`,
  `tests/test_leave_ripmem.py`).
Round-9 pieces (preserved):
- checker25 static ET_EXEC + E7 script: `certcheck/elf.py` accepts strict static non-PIE
  ET_EXEC only (no `PT_INTERP`, no `PT_DYNAMIC`, `e_entry` inside file-backed executable
  `PT_LOAD` bytes) with ET_DYN policy unchanged; `scripts/e7_real_elf_prepare.sh` static-only
  compile policy (`-fPIE -pie -static-pie` preferred, `-fno-pie -no-pie -static` fallback,
  no dynamic PIE attempt; `E7_CFLAGS`/`E7_LDFLAGS`); `tests/test_elf_exec_static.py` 12 new
  tests; ELF type policy/E7 script section below.
- checker26 legacy SSE decoder coverage: legacy (non-VEX) packed ps/pd float arithmetic
  (`0F 58/59/5C/5E/51` bare/66, read width 16), packed converts (`0F 5A` bare cvtps2pd
  width 8, `66 0F 5A` cvtpd2ps width 16), packed bitwise logical (`0F 54/55/56/57` bare/66
  and `66 0F DB/DF/EB/EF` pand/pandn/por/pxor, read width 16; bare `0F DB/DF/EB/EF` MMX
  rejected), comiss/comisd (`0F 2F`/`66 0F 2F`, read width 4/8), rounded float-to-GPR
  converts (`F2/F3 0F 2D` cvtsd2si/cvtss2si with existing 0F 2C destination classes);
  `tests/test_round9_decoder.py` 19 new tests; fixtures and hashes unchanged.
- red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 `tests/test_redteam_round9.py`,
  final 708): `certcheck/decode.py` adds `Instr.raw_load: bool = False` (only the plain 64-bit
  `mov r64, [mem]` load call site sets it); `certcheck/analyzer.py` establishes RIP-relative
  pointer provenance only when `ins.raw_load and ins.width == 8 and ins.mem_kind == "mem_rip"`
  (transformed RIP loads F2/F3 `0F 2C/2D`, popcnt/lzcnt/tzcnt, crc32, movbe, narrower loads
  kill provenance instead) and pops `prov` via shared `_written_gprs(ins)` at every instruction
  so GPR destination writes (`cvtsd2si rax,xmm0`, `xor eax,eax`, ...) invalidate stale
  provenance; ET_EXEC and SSE adversarial audit found no unsound accepts; open notes:
  checker-side register-indirect targets remain an L2 obligation (a hand-written cert can
  claim target lists; baseline contract), section-header `SHT_RELA`/`IRELATIVE` on ET_EXEC
  unparsed/documented residual, ET_EXEC entry unaligned/last-byte policy allowed but analysis
  requires decodable regions, E7 script untested on Linux; fixtures unchanged.
- red-team round-8 fixes (preserved from the 659-tree baseline): `0F A3/AB/BB` memory
  bit-test with register offset rejects `unsupported_operand`; `_other_rbp_mem` preserves
  memory access metadata on every OtherRbpWrite memory path (including new 0F 2D
  destination-rbp); VEX `mulx` destination-rbp/rsp preserves `extra_writes`; checker/analyzer
  OtherRbpWrite resolution/accounting; `tests/test_redteam_round8.py` 25 tests retained.
Round-8 pieces (preserved):
- checker21 constprop: `certcheck/decode.py` additive const_op metadata for and/or/xor
  (81/83 /1 /4 /6, accumulator 0D/25/35, reg-reg 09/21/23/31/33), not/neg (F7 /2 /3),
  imul r,r/m,imm (69/6B, `imul3`) and imul r,r/m (0F AF, `imul2`);
  `certcheck/checker.py` `_const_result` extended with exact width rules and
  signed-overflow drops; `tests/test_constprop_round8.py` 22 new tests; fixture adds mir 13
  `bitwise_const_chain` @0x16C0 (phi 72) and probe mir 23 `imul_overflow_probe` @0x1800;
  stale round-6/7 kill expectations using now-propagated forms switched to still-killing
  forms.
- checker22 decoder/backend forms: bare 0F BC/BD bsf/bsr (32/64 and 66 16-bit partial
  kill), 0F BA /4-/7 bt/bts/btr/btc imm8, accumulator-immediate ALU forms, F3 0F 7E /
  66 0F D6 movq, prefetch 0F 18 /0-/3 read-class width-1 memory operand, imul-imm memory
  dest rbp StackOp(writes_rbp); `tests/test_round8_decoder.py` 21 new tests; fixture adds
  mir 14 `backend_ops_round8` @0x1780 (phi 72, 98 B); stale bsf/bsr rejection and prefetch
  classification expectations updated.
- checker23 fuzz: deterministic seeded structured fuzz + ELF/cert/manifest/job mutation
  robustness + CLI garbage handling + generated probe/dynamic summary and manifest tamper
  checks; `tests/test_fuzz_round8.py` 10 new tests; no `certcheck/` changes.
- red-team fixes (preserved from integrated baseline): decode 32-bit stack-base `lea`
  (`lea eax/esp/ebp,[rsp/rbp+disp]`) classified Neutral/NonConstRsp/OtherRbpWrite rather
  than 64-bit stack provenance; high-byte byte-register canonicalization in 88/8A/ALU paths;
  `elf.py` page-granular multi-RELRO/overlap rejection; `tests/test_redteam_constprop.py`
  and `tests/test_redteam_elf_shapes.py` retained; `tests/test_round7_elf_shapes.py`
  updated with newer page-granular RELRO expectations.
Combined fixture: 15 certified functions mir 0..14 (phi 64,24,72,40,40,48,56,4104,40,40,32,
80,72,72,72) + 9 probes mir 15..23; text span grown to 0xA00; rattle ELF sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan (1681 B) sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`. Round-7 pieces:
- checker17 constprop: sound constant propagation through `lea`, `movzx`/`movsx`/`movsxd`,
  `sar`/`sal`/`shl`/`shr`, +32 tests in `tests/test_constprop_round7.py`,
  `certcheck/decode.py` additive `const_index`/`const_scale` fields plus `lea`/`movzx`/
  `movsx`/`sal`/`sar` `const_op` forms, `certcheck/checker.py` `_const_result` extended,
  `certcheck/analyzer.py` docstring-only, fixture 13th certified function mir 12 + wrap
  probe mir 20 (extras shifted to 13..20), 2 stale no-propagation expectations in
  `tests/test_index_constprop.py` updated.
- checker18 ELF shapes: real-Rattle-ELF shape support in `certcheck/elf.py` (validated
  `.data.rel.ro`/`.data.rel.ro.local` jump-table pointer slots, explicit dynamic-tag
  policy, `.symtab`/`.dynsym` `STT_FUNC` discovery, PT_LOAD alignment validation),
  `certcheck/checker.py` `_ro_pointer` delegates to `ElfImage.pointer_slot`,
  `certcheck/tooling.py` `symbols` job form/`discover_functions`, +38 tests in
  `tests/test_round7_elf_shapes.py`.
- checker19 hardening: folded const-index spilled-slot restore matching, component-wise
  rbp widening snapping, manifest key-order canonicality / functions-summary-vs-certificate
  / verdict consistency / empty-functions / ascending-id strictness, +22 tests in
  `tests/test_hardening_round7.py` + 8 in `tests/test_tooling.py`.
- checker20 / E7: real-ELF Linux-host preparation script `scripts/e7_real_elf_prepare.sh`,
  separate deterministic backend-shaped fixture `tests/fixtures_elf/backend_forms_pie.elf`
  + `.plan.json` (builder `backend_forms_pie.py`, regeneration `build_backend_forms.py`, 7
  certified functions + 3 probes) and 9 new tests in `tests/test_e7_backend_forms.py`
  (existing backend fixture bytes/hashes untouched; E7 test updated to assert the round-7
  rattle fixture hashes). Linux-host status: no WSL distribution installed on this Windows
  host, no working bash/gcc/clang/nm; script syntax/execution tests skip here and are
  exercised on Linux x86-64 only. Earlier `work-checker16` round 6: sound intra-block constant
propagation, +32 tests in `tests/test_index_constprop.py`, `certcheck/decode.py` additive
`const_op`/`const_src`/`const_width`/`const_arg` metadata, `certcheck/checker.py` new
`_const_result` shared helper in `_resolve_lea_accesses`, `certcheck/analyzer.py` docstring-only,
3 stale no-propagation expectations updated in `tests/test_index_constfold.py`; earlier
`work-checker15` round 5: 32-bit imm const index, negative C7, no-base SIB note, fixture mir 11
+ probe 18, +8 tests: 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1
in `tests/test_tooling.py`; `certcheck/checker.py` docstring-only; earlier `work-checker14`
round 4: constant-index folding, +36 tests in `tests/test_index_constfold.py`,
`certcheck/decode.py`/`checker.py`/`analyzer.py` modified; earlier `work-checker13` round 3:
hardening / differential / coverage, +13 tests in
`tests/test_hardening_round3.py`, `certcheck/` untouched; `work-checker12` round 2: P2 window
call dip + `0F AE` fences/clflush + expanded fixture; `work-checker10` widening/forms round,
`work-checker9`). Design source:
`research/certificate-checker-design-2026-12-23.md` (+ corrected budget arithmetic from
`research/esig-probing-memo-2026-12-23.md` §3–4 and `research/runtime-handshake-impl-2026-12-23.md`).

## Layout

- `certcheck/errors.py` — frozen rejection codes (`CODES`), `Reject`, `Verdict`.
- `certcheck/canonical.py` — strict JSON parser, typed schema (`StackCert` …), canonical writer.
- `certcheck/elf.py` — ELF64 x86-64 reader: ET_DYN static PIE plus strict static
  non-PIE ET_EXEC (see "ELF type policy and E7 script" below), PT_LOAD / PT_DYNAMIC /
  RELA checks.
- `certcheck/decode.py` — bounded x86-64 decoder subset (classes of design §2.3).
- `certcheck/checker.py` — `V(E, C)` (`check(elf_bytes, cert_bytes, probe_policy="claim"|"explicit")`).
- `certcheck/analyzer.py` — untrusted reference analyzer for small ELF fixtures (`analyze(...)`).
- `certcheck/__main__.py` — `python -m certcheck <elf> <cert> [--policy claim|explicit]`.
- `certcheck/tooling.py` — additive tooling layer over the frozen reference model:
  strict `rq1-stack-cert-job/1` job parser (`Job`, `parse_job_bytes`), P2/P3 policy
  wiring (`POLICIES`, `POLICY_PROFILES`, `validate_policy`, `policy_report`),
  `emit_certificate`/`emit_job` analyzer driver, canonical
  `rq1-stack-cert-manifest/1` sidecar (`serialize_manifest`, `parse_manifest_bytes`,
  `verify_manifest_bytes`); does not alter certificate format or checker semantics.
- `certcheck/emit_cli.py` — `python -m certcheck.emit_cli emit|verify|verify-manifest`
  (separate entry point; `__main__.py` untouched).
- `tests/elfbuild.py`, `tests/fixtures.py`, `tests/test_certcheck.py` — synthetic ELF builder,
  fixtures, 79 baseline unittest cases (A1–A32 + positives + extra codes).
- `tests/realfixtures.py`, `tests/test_hardening.py` — synthesized realistic multi-PT_LOAD ELF
  fixtures (RX/RW, RELA, rodata slots, backend-shaped prologue/epilogue/SSE streams; synthesized
  from backend encoding specs, not a real Rattle build) and hardening cases (decoder, P2 policy,
  dynamic sites, real-ELF).
- `tests/test_rattle_frame.py` — Rattle frame-shape cases (lea stack addresses, non-VEX
  movaps/movapd, above-entry frame saves, matched frame restores, rbp tracking,
  runtime-only instruction scope).
- `tests/test_analyzer_jumptable_probes.py` — analyzer intra-function jump-table
  CFG edges (raw and RELA slots, out-of-range/mid targets, external tail jumps,
  unreadable slots) and explicit probe witnesses for matched frame-restore drops
  (rsp/rbp bases, guarded/unguarded, missing/gap witnesses, incoming
  jump-table targets).
- `tests/test_frame_restore_provenance.py` — saved stack-pointer restore
  provenance (mov reg,rsp copy origins, stack-load dest_reg, spilled rsp/rbp
  slots with static origin drift and rejection cases) and targeted rbp-origin
  fallbacks (`mov rsp,rbp` from `mov rbp,rsp`, `lea rsp,[rbp+disp]` from an
  in-block `lea rbp,[rsp+d]`/`mov rbp,rsp` when rbp is Top).
- `tests/test_lea_access_and_crossbase.py` — lea-derived GPR stack accesses
  (decoder base_reg/dest metadata, computed depth, drift tracking, reg
  overwrite/incoming branch provenance ends, rbp Top/write cases) and
  cross-base/static-rsp-drift spilled-slot restores (rbp<->rsp slots,
  mov/lea rbp relations, rejections).
- `tests/test_pointer_arith.py` — 64-bit `mov GPR,rbp` copy origins, exact
  64-bit pointer self-adjustments (`add/sub reg,imm`, `lea reg,[reg+k]`,
  `inc/dec reg`) and 64-bit reg-reg mov copies preserving provenance in
  lea-derived accesses and matched/spilled restores, plus rejections
  (wrong depth, unknown/32-bit arithmetic, overwrite, incoming branch,
  rbp Top, 32-bit mov ebp).
- `tests/test_rbp_fallback_ops.py` — rbp-Top gap fallback for rbp-based
  `LeaStackAddr` accesses, direct rbp StackOps, matched restores and
  rbp-slot spilled origins (in-block `lea rbp,[rsp+d]` / `mov rbp,rsp`
  origin), unmatched rbp Top rejections, and neutral integer codegen
  decoding/provenance invalidation (`cdqe/cdq/cqo/cwd/cwde/cbw`, `lahf`,
  `wait`, `xchg eax/rax,reg` 90+rd, `endbr64`, multi-byte nop).
- `tests/test_leave_ripmem.py` — explicit `Leave` (C9) decoding and
  checker/analyzer transfer (rbp interval, rbp-Top in-block gap fallback,
  non-singleton interval bounds, underflow/frame_bound/fp_unknown/wrong-depth
  rejections, rbp reset, provenance invalidation, restore-matcher abort, P2
  window drop accounting and P3 explicit probe witness synthesis/requirement),
  RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`,
  bounds unaffected, provenance invalidation/preservation, branch forms
  unchanged), and push/pop r/m64 forms (register and memory operands, stack
  destination bounds/red-zone/fp_unknown, pop rsp, spilled-restore matcher
  conservatism for memory pop).
- `tests/test_tooling.py` — 29+ cases (2026-12-27, extended 2026-12-29 round 7 with
  `TestRound7ManifestHardening` 5 and `TestRound7CliHardening` 3): strict job document
  parse/roundtrip and rejections, policy profiles/report, emit driver statuses
  (`verified`/`rejected`/`analyzer_failed`), cross-policy direction, strict manifest
  parse/verify/tamper detection, `emit_cli` subprocess exit codes, and the deterministic
  ELF fixture (decode coverage, claim/explicit certificates, extra-function regions,
  remaining rejection probes). Round 7 adds manifest length/summary/analyzer-metadata
  tamper, function ordering/duplicate/empty-functions, unknown nested fields, verdict
  accepted/code consistency, non-canonical key order/whitespace/trailing newline,
  duplicate nested keys, job parser missing/extra/wrong-type field edge cases,
  job budget `E_rt < 16` -> checker `budget_mismatch` (rejected) and unknown root via
  `emit_job`, two-emit byte determinism under both policies, `verify`/`verify-manifest`
  nonzero on tampered cert/manifest with deterministic stdout, and missing-input /
  argparse error exit codes. Round 7 (checker17) updates the fixture expectations to 13
  certified functions mir 0..12 (plan/function count 13, `names[11] == "const_index_fold"`,
  `names[12] == "const_prop_chain"`, `EXPECTED_PHI[11] = 80`, `EXPECTED_PHI[12] = 72`),
  extras `[13,14,15,16,17,18,19,20]` (probe ids shifted +1; new extra 20
  `wrap_const_index_probe` rejects `indexed_stack_access` at 0x1771), and keeps
  `test_fixture_const_index_fold_function` plus decode assertions for mir 12.
  Round 5 added mir 11 `const_index_fold` (`frame_bound == 80`, pcs claims
  `[(0,0),(8,8),(8,8),(56,56),(56,56),(56,56),(56,56),(0,0)]`, accepted under
  `claim`) and extra 19 `killed_const_index_probe` (was 18 at round 5).
- `tests/test_widen_and_forms.py` — 45 cases (2026-12-27): bounded threshold widening
  (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32,
  MAX_PHI)`, per-component snapping; stable-depth loops accepted, growing loops rejected),
  indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads
  rejected `stack_ptr_escape`, `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`),
  `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), frozen `enter`/`ret imm16` rejections,
  and Rattle end-to-end fixtures (leave prologue/lea, spilled restore + push/pop r/m, jump
  table + leave, matched `mov rsp,reg` restore).
- `tests/test_forms_round2.py` — 22 cases (2026-12-27 round 2): P2 window loop-with-call
  (`TestWindowLoopWithCall` 10: stable loop with call accepts, stable sub/add and mixed
  push/pop loops with call accept, Rattle leave-frame loop with call accepts, indirect call
  accepts, consecutive calls do not accumulate window, call peak `s+8` counts toward
  `E_sig + W_max` margin (4096 accept / 4097 reject), growing push/sub loops with call reject,
  manual stable call-loop cert passes window), `0F AE` fences and clflush
  (`TestFencesAndClflush` 9: lfence/mfence/sfence decode as GPR-free Neutral, provenance
  preserved, other encodings reject, clflush metadata, stack read bound accounted, red-zone
  with call rejected, lea provenance + indexed rejected, rbp Top rejected / gap accepted,
  extended base register accepted), `lzcnt`/`tzcnt` (`TestLzcntTzcnt` 3).
  335 cases total (313 existing + 22 new; `tests/test_certcheck.py`
  unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
- `tests/test_hardening_round3.py` — 13 cases (2026-12-27 round 3): `TestRandomizedDifferential`
  4 (fixed-seed straight-line differential: structured 160 seed `0x51C0FFEE`, unstructured 100
  seed `0xBADF00D5`, 20 single-bit mutants seed `0x4D07A7E5`; no uncaught exceptions;
  analyzer/cert/check determinism; `policy_report` agrees with `check`; accepted certs
  re-verify; independent conservative `required_bound <= frame_bound`; tampered `frame_bound =
  req - 1` rejected with `frame_bound`/`interval_domain`; explicit probe policy witness on a
  probe-drop program), `TestOutOfFrameBounds` 4 (8 hand-built out-of-frame negative-disp
  programs with exact `req` and `req - 1` reject; above-entry stores reject
  `access_above_entry`; red-zone-with-call rejects `red_zone_call`; 30 seeded random large
  negative-disp store+load samples with exact `frame_bound == |disp| + 8`),
  `TestRejectCodeAudit` 3 (`CODES` 52 unique lowercase; AST audit: 52/52 frozen codes have
  literal raise sites, 0 dead/reserved, `RESERVED_CODES` empty; `decode`/`unsupported_operand`
  DecodeError-only and runtime-asserted to reach analyzer failure/checker verdicts; pinned
  analyzer-only classes `elf`, `interval`, `probe`, `root`, `unsupported_dynamic`,
  `unsupported_indirect`), `TestCliRoundTripHardening` 2 (both policies: two CLI emits produce
  byte-identical cert and manifest bytes, manifest strict-parsed with function ids 0..12 and
  sha bindings, verify/verify-manifest pass; single-byte raw tamper of cert, manifest, ELF
  detected via `verify`/`verify-manifest`). 348 cases total (335 existing + 13 new;
  `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; `certcheck/` untouched,
  no soundness bug found).
- `tests/test_index_constfold.py` — 43 cases (2026-12-27 round 4 constant-index folding,
  extended in round 5): round 5 adds `TestRound5ImmIndexAndNoBaseSib` 7
  (`test_fold_32bit_b8_and_c7_imm_index`: 32-bit `B8+rd` `ba 02000000` and 32-bit `C7 /0`
  `c7 c2 02000000` `mov edx,2` both `const_imm == 2`, fold with `lea rax,[rsp-0x10]` + `rdx*8`
  to disp 0, frame bound 40, claimed depth 32; `test_fold_32bit_imm_zero_extends_high_bit`:
  32-bit `0xFFFFFFFF`/`0x80000000` zero-extend for both B8/C7 and a store through the folded
  address rejects `access_above_entry`; `test_fold_c7_64bit_sign_extended_negative_index`:
  REX.W `C7 /0 rdx,-1` `const_imm == 0xFFFFFFFFFFFFFFFF`, folded disp -24, access depth 56,
  frame bound 64, manual cert `frame_bound` 63 rejects, B8 imm64 -1 agrees;
  `test_partial_width_writes_kill_new_const`: `mov dx,5`, `mov dl,5`, `mov edx,ecx`,
  `mov ecx,edx; mov rdx,rcx` kill the constant and index rejects `indexed_stack_access`;
  `test_no_base_sib_constant_index_stays_non_stack`: `mov rdx,2; mov rcx,[rdx*8+0x2000]`
  decodes `base_reg=None`, `sib_base_reg=None`, `index_reg="rdx"`, scale 8, disp 0x2000;
  resolver returns no lea map and no `indexed` entry; analyzer accepts `frame_bound == 8`, store
  likewise; `test_no_base_sib_provenance_index_still_rejected`: `lea rdx,[rsp-0x10];
  mov rcx,[rdx*8+0x2000]` rejects `indexed_stack_access`; `test_no_base_sib_constant_index_escape_still_tracked`:
  storing a stack pointer via `mov [rdx*8+0x2000],rax` arms escape tracking and a following
  no-base SIB read rejects `stack_ptr_escape`). Round 4 content (36 cases):
  `TestConstDecode` 4 (decoder `const_imm` metadata for full-width `B8`/`C7` reg-immediate
  moves; partial/stack/non-immediate forms leave it `None`; `_written_gprs` covers const
  destinations), `TestResolverConstFold` 5 (`_s64`; resolver folds constant indexed rsp access;
  keeps indexed without const; incoming branch clears const; write/partial-write kills const),
  `TestConstFoldBounds` 9 (exact folded bounds/depths, encoding variants agree, scales
  1/2/4/8, negative constant, 64-bit wraparound, large constant read allowed / store rejected,
  store within frame and above-entry rejected, rbp base read accepts, rbp base pop write
  accepts), `TestConstKilledRejected` 7 (write/partial/ALU kills, branch target, jump, call,
  ret in unreachable tail, leave clear and reject `indexed_stack_access`), `TestFoldedForms` 7
  (folded movbe/crc32, folded push indexed read, push red-zone-with-call rejected, folded pop
  indexed write, pop post-pop red-zone boundary, pop above-entry rejected, provenance index
  and both-provenance rejected), `TestFoldEndToEnd` 4 (Rattle framed constant-index end-to-end,
  two-function call + constant index, manual cert claim containment, folded indexed slot
  reload does not match spilled restore and stays `unsupported_dynamic`). 424 cases at round 6
  (392 existing + 32 new in `tests/test_index_constprop.py`; round 7 adds 32 more in
  `tests/test_constprop_round7.py` for 456 standalone; `tests/test_certcheck.py` unchanged,
  sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
- `tests/test_index_constprop.py` — 32 cases (2026-12-27 round 6 sound intra-block constant
  propagation): `TestDecodeConstOpMeta` 3 (const_op/const_src/const_width/const_arg shapes;
  frozen fields unchanged on new forms; untracked forms have no const_op),
  `TestCopyPropagation` 5 (64-bit mov copy chain; 32-bit mov copy and self copy; 32-bit copy
  zero-extends; copy from unknown kills; copy chain branch target clears),
  `TestZeroIdiom` 3 (xor/sub same-reg zero 32/64; zero then add and copy; zero then fold exact
  bounds), `TestArithmeticPropagation` 7 (add/sub/inc/dec 32-bit chain; 64-bit chain;
  accumulator add/sub forms; 32-bit result zero-extends; negative imm add/sub; overflow and
  wrap drop to unknown; 64-bit add overflow final step unknown), `TestShiftPropagation` 4
  (shl/shr imm; shift by zero keeps value; shift overflow or wide count unknown; untracked
  shifts kill), `TestKillsAndPartialWrites` 4 (partial-width ops kill; unknown ALU and other
  writes kill; copy after kill stays unknown; silent kill on unknown add imm),
  `TestLoopAndControlFlow` 3 (loop variable back edge clears const; loop var not const
  rejected; call clears propagated const), `TestPropEndToEnd` 3 (Rattle framed prop chain end
  to end; checker rejects frame bound one short; two-function call copy chain end to end).
  Round 6 also updated 3 stale no-propagation expectations in `tests/test_index_constfold.py`
  to non-propagated killers (`4883e201` and rdx,1 / `48f7da` neg rdx / `4883ca01` or rdx,1;
  case count unchanged at 43); all other 389 original tests pass unmodified.
- `tests/test_constprop_round7.py` — 32 cases (2026-12-29 round 7): decode metadata for
  `lea` constant forms (`const_src`/`const_index`/`const_scale`/`const_arg`), `movzx`/`movsx`
  (`0F B6/B7/BE/BF`) and REX.W `movsxd` (63), `sar`/`sal`/`shl`/`shr`; accepted folds for
  lea base/self/base+index*scale/no-base index and 32-bit zero-extension; movzx/movsx 8/16 to
  32/64 and movsxd; sar on non-negative values; sal/shl exact shifts; rejects for lea
  overflow/underflow/index*scale overflow/unknown source/32-bit wrap, movx unknown/high-byte/
  memory/stack-pointer sources and non-REX.W 63, sar negative/sign-bit-set and count>=width,
  sal shifted-out bits; 16-bit 66 forms decode without const metadata (shifts reject
  `unsupported_instr`); arithmetic wrap/underflow and partial writes still kill; fixture
  mir 12 `const_prop_chain` (frame bound 72, access pc claims 56/56) and mir 20
  `wrap_const_index_probe` rejected `indexed_stack_access` at 0x1771.
- `tests/test_constprop_round8.py` - 22 cases (2026-12-29 round 8): decode metadata,
  bitwise/not/neg/imul propagation, signed-overflow/min-int/unknown-source drops, partial
  and untracked killers, and combined-fixture mir 13 `bitwise_const_chain` (phi 72, access
  pc 0x16e2 claims 56/56) + probe mir 23 `imul_overflow_probe` @0x1800 -> 0x1811.
- `tests/test_round9_decoder.py` — 19 cases (2026-12-29 round 9): decode metadata for
  packed ps/pd arithmetic (`0F 58/59/5C/5E/51`), packed converts (`0F 5A` bare width 8,
  `66 0F 5A` width 16), packed bitwise logical (`0F 54/55/56/57` bare/66 and 66
  `0F DB/DF/EB/EF`), comiss/comisd (`0F 2F`/`66 0F 2F`), and cvtsd2si/cvtss2si
  (`F2/F3 0F 2D`, GPR dest kills, rsp/rbp destination classes); exact frame-bound and
  tampered-bound rejections for read width 16/8/4; indexed lea-provenance rejection,
  stack base+index `unsupported_operand`, non-stack/provenance resolution; bare MMX
  and prefix rejections. Fixtures and hashes unchanged.
- `tests/test_round10_decoder.py` — 43 cases (2026-12-30 round 10): rol/ror decode metadata
  (imm8/by-1/by-CL, 32/64 const metadata; byte/16 partial kills; rsp/rbp classes; memory
  RMW metadata; rcl/rcr and frozen 16-bit 66 shift rejections), rotate const propagation
  (32/64 imm8/by-1/by-CL incl. CL count masking 0x1F/0x3F/low byte, rcx destination old-CL
  semantics, unknown/high-width drops, partial kills, memory end-to-end), one-operand
  F7 /4-/7 mul/imul/div/idiv decode metadata (32/64 const metadata, 16/8 partial, memory
  read-class metadata, rsp/rbp and REX spl/bpl `unsupported_operand`, no-REX high-byte
  allowed), mul/imul/div/idiv exact rax/rdx folding (32/64 signed/unsigned, zero-extend,
  overflow/divide-zero drops and kill of old constants, aliasing implicit rax/rdx, wide
  operands low-32, memory kill-only), packed integer `66 0F 60-6D/74-76/71-73` decode
  and prefix/extension/truncation rejections, stack-bound end-to-end and indexed provenance
  rejection. Fixtures/hashes unchanged.
- `tests/test_elf_exec_static.py` — 12 cases (2026-12-29 checker25): strict static ET_EXEC
  positive parse/analyze/check/emit (jump-table RELRO slot, Rattle-shaped bodies, no-sections
  variant, non-zero 0x601000 base), ET_EXEC+PT_INTERP -> `interp`, ET_EXEC+PT_DYNAMIC
  (empty/inert/DT_NEEDED) -> `elf_header`, entry rebased/out-of-exec -> `elf_header`, wrong
  machine/type -> `elf_header`, writable text/overlap/out-of-file/misalignment rejections,
  RELRO-loss jump-table -> `unsupported_indirect`, and E7 script static policy/host-guard
  checks (no skips).
- `tests/test_round8_decoder.py` — 21 cases (2026-12-29 round 8): cmovcc/setcc, bare bsf/bsr
  vs F3 lzcnt/tzcnt, 0F BA bt* imm8, prefetch read-class metadata, xadd/cmpxchg RMW + extra
  writes, adc/sbb and accumulator forms, imul-imm rbp StackOp, movd/movq and packed SSE,
  constant-write kills/rejections and combined-fixture mir 14 `backend_ops_round8` (phi 72,
  98 B decode metadata). Tests that previously expected now-propagated `not`/`neg` to kill
  the constant were switched to still-killing unknown-source forms (`imul`/`movzx`).
- `tests/test_fuzz_round8.py` — 10 cases (2026-12-29 round 8): 192 seeded structured random
  programs (deterministic cert/manifest bytes, conservative frame-bound checks), 120 ELF +
  40 Rattle mutation fuzz, cert/manifest/job mutation and malformed blobs, CLI garbage-input
  subprocess checks, generated probe/dynamic summary consistency, 30-position manifest tamper
  detection.
- `tests/test_redteam_round9.py` — 18 cases (2026-12-29 red-team round 9): `F2/F3 0F 2D` and
  pre-existing transformed RIP-relative loads (F2/F3 0F 2C, popcnt/lzcnt/tzcnt, crc32, movbe,
  narrower loads) no longer establish pointer provenance (RT9-1), GPR destination writes kill
  stale `prov` (RT9-2), plus ET_EXEC adversarial cases (`e_entry` bounds/BSS/non-exec, PT_INTERP,
  PT_DYNAMIC, non-x86 `e_machine`, RELRO/symbol/slot edges), all round-9 SSE decodings'
  prefix/truncation/ModRM/SIB/width matrices, and ET_EXEC + `F2 48 0F 2D` exploit rejection.
- `tests/test_redteam_constprop.py` — 19 cases (red-team soundness): REX extension bits,
  SIB/no-base, high-byte register exclusions, 32-bit stack-base `lea` not stack provenance
  (Neutral/NonConstRsp/OtherRbpWrite), shifts/movsx/movsxd and const-kill interactions.
- `tests/test_redteam_elf_shapes.py` — 29 cases (red-team ELF): page-granular PT_GNU_RELRO
  (coverage, multiple RELROs, start rounding, overlaps), section/segment consistency and
  symbol/job edge cases.
- `tests/test_round7_elf_shapes.py` — 38+ cases (2026-12-29 round 7; page-granular RELRO
  updates from red team): `TestRelroJumpTableSlots`
  12 (`.data.rel.ro` RELA and `.data.rel.ro.local` raw/RELA slots accepted by analyzer
  and checker; no/partial PT_GNU_RELRO, exec/read-only/non-alloc/NOBITS section flags,
  non-RELRO section names, mid/out-of-range targets, wrong/IRELATIVE reloc types,
  overlapping relocations, invalid/missing section names or mismatched section bytes
  rejected; `.data.rel.ro` does not widen `ro_bytes` dynamic-witness sources),
  `TestDynamicTagPolicy` 11 (inert DT_STRTAB/SYMTAB/STRSZ/SYMENT/HASH/GNU_HASH/PLTGOT/
  SONAME/RPATH/RUNPATH/FLAGS/FLAGS_1/DEBUG/BIND_NOW/RELACOUNT/SYMBOLIC/PLTREL/VERSYM/
  VERDEF/VERNEED and zero DT_INIT/FINI/arrays accepted; DT_NEEDED still
  `dynamic_needed`; nonzero DT_INIT/FINI and any pointer/size on INIT/FINI/PREINIT
  arrays `init_code`; DT_TEXTREL and DT_FLAGS DF_TEXTREL `writable_text`; unknown,
  duplicate, bad RELAENT/SYMENT/PLTREL, REL/RELR metadata, unpaired RELA/JMPREL tags
  `elf_bounds`; nonzero JMPREL table still validated), `TestSymbolDerivedFunctions` 11
  (sorted `.symtab`/`.dynsym` discovery, auto prefers symtab, `discover_functions`
  names/specs, symbol-derived job parse/emit verified with root 0/1 and default auto,
  undefined/zero-size/out-of-section/overlap/non-exec/special-shndx/bad-entsize/bad-link/
  no-symbols/outside-PT_LOAD failures become analyzer_failed class `elf` manifests,
  schema rejections for functions+symbols/bad source/unknown keys, fixture without
  sections fails class `elf`), `TestLoadAlignment` 6 (p_align 0x200000 + nonzero first-load
  vaddr 0x200000 accepted and analyzed/checked, congruence violation mod 0x200000
  rejected, non-power-of-two rejected, p_align 0/1 uses 4096 congruence, frozen
  0x1000 fixture/misalignment rejection unchanged, first-load vaddr 0x400000 and
  p_align 0x2000 congruent offset accepted).
- `tests/test_hardening_round7.py` — 22 cases (2026-12-29 round 7): `TestFoldedSpilledRestore`
  12 (StackOp store + folded reload, folded store + folded reload, rbp-base folded slots,
  intervening static rsp-drift folded reload, tampered one-short frame bound rejected
  `interval_domain`, negatives: wrong depth, wrong base, rbp Top gap `fp_unknown`, clobbered
  origin value, clobbered index constant `indexed_stack_access`, folded store wrong register,
  overlapping folded store, StackOp/folded register mismatch), `TestWidenRound7` 5
  (component-wise rbp snapping keeps the stable endpoint; sound over-approximation and
  unchanged-component pins; fixed-point + 400 seeded random states; pinned ladder helpers;
  stable loop exact and growing loop rejected), `TestRejectCodeConsistencyRound7` 5
  (AST literal raise audit: tooling only `malformed`, canonical only `malformed`/
  `resource_limit`, checker/elf only frozen CODES, analyzer failures only frozen CODES or
  declared analyzer-only classes; runtime verdict/manifest/job reject codes in CODES).
- `tests/fixtures_elf/` — deterministic byte-built x86-64 ELF64 static PIE fixture:
  `rattle_pie.py` (builder, text span 0xA00), `build_fixtures.py` (regeneration script),
  `rattle_shapes_pie.elf` (16384 B, sha256
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`; 15 certified
  functions mir 0..14: 0..7 Rattle prologue/`lea` stack accesses/`leave`/matched restore/
  spilled slot/push-pop r/m64/raw+RELA jump tables/P3 probe drop, 8 `shld_shrd_forms` phi 40,
  9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop`
  phi 32, 11 `const_index_fold` @0x1640 phi 80 (`mov edx,2` + folded `mov rcx,[rax+rdx*8]`
  at disp `-0x10`, access depth 72, read bound 80), 12 `const_prop_chain` @0x1680 phi 72
  (`mov ecx,1`; `mov edx,ecx`; `add rdx,1`; `movzx eax,dl`; `lea rdx,[rax+1]`;
  `lea rax,[rsp-0x20]`; folded `mov rcx,[rax+rdx*8]` at disp `-8`, rsp depth 56, access
  depth 64, read bound 72), 13 `bitwise_const_chain` @0x16C0 phi 72 (`imul`/`and`/`or`/
  `xor`/`not`/`neg` chain), 14 `backend_ops_round8` @0x1780 phi 72 (98 B integer/SSE forms);
  plus 9 uncertified probe functions mir 15..23 (15 `panic_ud2` 0x1480, 16
  `unmatched_mov_rsp_reg` 0x1490, 17 `above_entry_non_save` 0x14a0, 18
  `misaligned_call` 0x14c0, 19 `indexed_stack_access_probe` 0x1700, 20
  `stack_ptr_escape_probe` 0x1720, 21 `killed_const_index_probe` 0x1740 ->
  `indexed_stack_access` at 0x1750, 22 `wrap_const_index_probe` 0x1760 ->
  `indexed_stack_access` at 0x1771 after 32-bit `add edx,1` wrap, 23
  `imul_overflow_probe` 0x1800 -> `indexed_stack_access` at 0x1811 after signed-overflow
  `imul edx,edx` drops the constant)),
  `rattle_shapes_pie.plan.json` (1681 B, sha256
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`; strict
  `rq1-stack-cert-job/1` job, 15 functions mir 0..14, policy `claim`), `README.md` (layout, expected
  results, remaining real-Rattle-ELF rejection points).
- `tests/test_e7_backend_forms.py` – 9 cases (2026-12-29 round 7 / E7): new fixture
  byte/hash parity with builder (rattle ELF/plan hashes asserted to match the round-8
  15-function fixture),
  decode coverage for rounds 1-6 forms in backend-shaped prologue/epilogue/SSE streams
  (SSE movsd/movups/movaps/addsd, movbe load/store/reg, crc32 8/4/4 byte sources,
  bswap/popcnt/lzcnt/tzcnt, lfence/mfence/sfence, clflush stack read, shld/shrd reg+memory,
  stable loop with call dip plus consecutive call, 32-bit imm folded const-index `mov` and
  folded `movbe` load, propagated `add`/`shl` const chain folded load, push/pop memory +
  leave), analyzer/cert/manifest byte determinism, job-driven emit parity for `claim` and
  `explicit`, two `emit_cli` subprocess emits byte-identical + `verify` under both policies
  + `verify-manifest` + tampered manifest rejection, probe functions outside certified
  regions rejecting `indexed_stack_access`/`unsupported_dynamic`/`unsupported_instr`, and
  script static/host-guard checks (bash syntax/run tests skip unless a working bash exists;
  end-to-end Linux x86-64 test skips elsewhere).
- `tests/fixtures_elf/backend_forms_pie.py` – builder for the separate deterministic
  backend_forms_pie fixture (own `tests/fixtures_elf/build_backend_forms.py` regeneration
  script, does not touch rattle_shapes_pie files); `backend_forms_pie.elf` (16384 B, sha256
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`; 7 certified functions
  mir 0..6 phi `{0:72,1:72,2:56,3:32,4:96,5:72,6:72}` + 3 probe functions mir 7..9 at
  0x1800/0x1820/0x1830), `backend_forms_pie.plan.json` (sha256
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`).
- `scripts/e7_real_elf_prepare.sh` – Linux x86-64 host only real-ELF preparation script
  (refuses non-Linux/non-x86_64 with exit 2): checks `uname -s`/`uname -m`, `python3>=3.8`,
  `gcc`/`clang`, `nm`; compiles a tiny C file with static-only policy: preferred
  `-fPIE -pie -static-pie` (ET_DYN static PIE), fallback `-fno-pie -no-pie -static`
  (strict static non-PIE ET_EXEC), **no dynamic PIE attempt** (PT_INTERP/DT_NEEDED cannot
  pass certcheck); base flags default `-O2 -fno-stack-protector
  -fno-asynchronous-unwind-tables -fno-omit-frame-pointer`, override with `E7_CFLAGS`,
  extra linker flags with `E7_LDFLAGS`; builds a deterministic strict
  `rq1-stack-cert-job/1` job with explicit `functions` entries from `nm -n -S` (default
  regex `^(main|add3|sel|mix)$`, override `E7_FUNC_REGEX`; `E7_CC`, `E7_POLICY` env);
  runs `python3 -m certcheck.emit_cli emit <job>` twice into `run1/`/`run2/`; runs
  `verify` (requested policy) and `verify-manifest --cert`; checks `cmp -s` byte
  equality of cert and manifest across the two emits; prints sha256s. Usage:
  `scripts/e7_real_elf_prepare.sh [OUT_DIR]`. Exit 0 verified+deterministic,
  1 verify/determinism failure, 2 host/prereq/compile/job failure (including both static
  compile attempts failing, with a message that certcheck requires static-pie / strict
  static non-PIE and rejects dynamic PIE), 3 emit non-verified. Not runnable on this
  Windows host; tested here only by static assertions (no unittest skips).
- `tests/last_run.txt` – exact verbose output of the last test run.

Run: `python -m unittest discover -s tests` from the repo `prototype/cert-checker`
(838 tests, OK, no skips; baseline 806 (round 10 + red-team round 10 + round 10b + round 10c)
+ 32 new in `tests/test_redteam_round10d.py`).

## Round 7 ELF shape policy

- **Section headers** remain optional: absent, truncated, zeroed or otherwise
  structurally invalid section tables are ignored (frozen P11 behaviour: garbage
  `e_shoff`/`e_shnum`/`e_shstrndx` still accepts). When a valid table with a valid
  `SHT_STRTAB` `.shstrtab` is present, sections are used only for the two
  conservative extensions below. Extended numbering (`e_shnum == 0` -> section 0
  `sh_size`, `e_shstrndx == SHN_XINDEX` -> section 0 `sh_link`) and index/name bounds
  are checked; malformed names become `None`.
- **`.data.rel.ro` / `.data.rel.ro.local` pointer slots**: an 8-byte jump-table slot
  in a PF_W PT_LOAD is readable (`ElfImage.pointer_slot`, `reloc_qword`,
  `checker._ro_pointer`; shared by analyzer and checker) only when the slot lies
  wholly inside a section with exact name `.data.rel.ro` or `.data.rel.ro.local`
  that is `SHT_PROGBITS`, `SHF_ALLOC | SHF_WRITE`, **not** `SHF_EXECINSTR`, fully
  covered by a `PT_GNU_RELRO` segment, mapped by PF_W PT_LOAD file bytes, and whose
  section file bytes equal those PT_LOAD bytes. `R_X86_64_RELATIVE` addend is used
  when a relocation covers the slot, otherwise the raw qword. `ro_bytes` (and thus
  `DynEntry` `rodata_const` witness sources) stays PF_W-clear-only: `.data.rel.ro`
  does not widen dynamic-witness reads. Sections not covered by RELRO, partial
  coverage, wrong flags/type, non-RELRO names, missing/invalid names, mismatched
  bytes, wrong relocation types, and overlapping relocations are not accepted
  (analyzer `unsupported_indirect` / parser `elf_bounds` / `ifunc`); mid-instruction
  or out-of-range targets stay `target_closure`.
- **Dynamic tags** (`PT_DYNAMIC`; duplicate tags reject `elf_bounds`):
  - reject `DT_NEEDED` (`dynamic_needed`); reject nonzero `DT_INIT`/`DT_FINI` and
    any nonzero pointer **or** size tag for `DT_INIT_ARRAY`/`DT_FINI_ARRAY`/
    `DT_PREINIT_ARRAY` (`init_code`); reject `DT_TEXTREL` and `DT_FLAGS` with
    `DF_TEXTREL` bit `0x4` (`writable_text`); reject `DT_REL`/`DT_RELSZ`/`DT_RELENT`
    and `DT_RELR`/`DT_RELRSZ`/`DT_RELRENT` (`elf_bounds`); reject unknown tags
    (`elf_bounds`).
  - accept inert tags that cannot add code or redirect certified text when the above
    are absent: `DT_STRTAB`, `DT_SYMTAB`, `DT_STRSZ`, `DT_SYMENT` (must be 24 if
    present), `DT_HASH`, `DT_GNU_HASH`, `DT_PLTGOT`, `DT_SONAME`, `DT_RPATH`,
    `DT_RUNPATH`, `DT_SYMBOLIC`, `DT_DEBUG`, `DT_BIND_NOW`, `DT_FLAGS`,
    `DT_FLAGS_1`, `DT_VERSYM`, `DT_RELACOUNT`, `DT_VERDEF(NUM)`, `DT_VERNEED(NUM)`,
    zero-valued `DT_INIT`/`DT_FINI`/array pointer+size tags, and the RELA bookkeeping
    tags. `DT_RELAENT` must be 24, `DT_PLTREL` must be `DT_RELA` (7), `DT_RELA`
    requires `DT_RELASZ` and vice versa, `DT_JMPREL` requires `DT_PLTRELSZ` and vice
    versa; a nonzero `DT_JMPREL` table is still parsed and validated. `DT_NEEDED`
    (dynamically linked PIE) remains rejected.
- **Symbol-derived functions**: `ElfImage.function_symbols(source)` and tooling
  `discover_functions(elf_bytes, source)` read `SHT_SYMTAB` (`.symtab`) or
  `SHT_DYNSYM` (`.dynsym`), `sh_entsize == 24`, `sh_size % 24 == 0`, linked
  `SHT_STRTAB`; `auto` prefers `.symtab` when present else `.dynsym`. Only
  `STT_FUNC` symbols are considered; each must be defined (`st_shndx != SHN_UNDEF`,
  not `SHN_LORESERVE+`/ABS/COMMON), in a `SHT_PROGBITS` `SHF_ALLOC|SHF_EXECINSTR`
  section with `st_value`/`st_size` inside that section, `st_size > 0`, fully inside
  one executable PT_LOAD file range, with a valid NUL-terminated name. Discovered
  symbols are sorted by `(entry, size, name, symbol index)` and assigned
  `mir_id` 0..N-1; any overlap, out-of-range/out-of-section, zero-size, undefined,
  or malformed symbol table rejects `elf_bounds`. Job schema `rq1-stack-cert-job/1`
  adds optional `"symbols": {"source": "auto"|"symtab"|"dynsym"}` mutually exclusive
  with `"functions"` (existing explicit jobs unchanged); `emit_job` discovers at
  emit time and turns discovery `Reject`s into `analyzer_failed` manifests with
  failure class `elf`. `root_id` indexes the sorted discovered list.
- **PT_LOAD alignment**: `p_align` must be `0`, `1`, or a power of two (else
  `elf_bounds`); file offset and vaddr must agree modulo `max(4096, p_align)`
  (always at least the host page 4096, and the ELF `p_align` congruence for larger
  alignments such as `0x200000`). First PT_LOAD may have a nonzero link-time vaddr
  offset (e.g. `offset 0, vaddr 0x200000` with `p_align 0x200000`); non-overlapping
  segments and existing `MAX_ADDR = 2^40` / no-writable-text / no-PT_INTERP checks
  are unchanged. `p_align` 0/1 still enforces 4096 congruence conservatively.

## ELF type policy and E7 script (2026-12-29, checker25)

### ELF type acceptance (`certcheck/elf.py`)

- **ET_DYN (3)**: accepted with the existing static-PIE/shared-object policy
  unchanged (PT_INTERP rejected `interp`; PT_DYNAMIC tag policy, RELA
  validation and RELRO sections as in round 7). Link-time base is treated as 0,
  i.e. all entries/symbols/slots are absolute link-time vaddrs and relative
  relocations supply addends.
- **ET_EXEC (2)**: now accepted **only as a strictly static non-PIE image**:
  - no `PT_INTERP` (still rejected with code `interp`, explicit winning PT_INTERP
    check comes first);
  - no `PT_DYNAMIC` segment at all (rejected with code `elf_header`, detail
    `ET_EXEC with PT_DYNAMIC is not supported (static non-PIE only)`). This
    rejects ET_EXEC with `DT_NEEDED`, `DT_INIT`/`DT_FINI`/init arrays,
    `DT_TEXTREL`, RELA/REL/RELR and even inert dynamic tags, so no dynamic
    linking, init/fini code or load-time relocation processing can affect an
    ET_EXEC certificate;
  - `e_entry` must lie inside the file-backed bytes of an executable `PT_LOAD`
    (`vaddr <= e_entry < vaddr + filesz`, rejected `elf_header` otherwise).
    This rejects a base-0/rebased entry on a non-zero-base executable and an
    entry pointing at headers, data or segment end.
  - all existing structural checks still apply and reject first as before:
    machine/version (`elf_header`), writable+exec text (`writable_text`),
    PT_LOAD bounds/wrap/address-range/alignment/overlap (`elf_bounds`),
    PT_DYNAMIC tag rules (`dynamic_needed`, `init_code`, etc.).
- **Soundness rationale for ET_EXEC**: a non-PIE ET_EXEC is loaded at its fixed
  link-time virtual addresses with no loader base. The parser, analyzer,
  checker and tooling already use absolute vaddrs everywhere (`exec_bytes`,
  `ro_bytes`, `load_file_range`, entry/`entry+size` maps, jump-table slot
  values, symbol `st_value`); nothing subtracts a base or assumes the first
  PT_LOAD starts at 0. Requiring no PT_INTERP and no PT_DYNAMIC removes the
  only sources of unmodeled code/relocations; with those gone, link-time bytes
  and addresses are the runtime ones. Non-zero first-PT_LOAD vaddr and
  non-zero text bases are handled by the same absolute-address paths (tested at
  0x401000 and 0x601000). `.data.rel.ro`/`.data.rel.ro.local` RELRO raw qword
  slots work for ET_EXEC because `pointer_slot` falls back to the raw qword
  when no RELA relocation covers the slot; without RELRO/section validation
  they remain unreadable (`unsupported_indirect`).
- **Baseline preservation**: existing rejection tests stay green unmodified.
  Synthetic `build_base5_elf` patched to `e_type=2` has `e_entry=0` (not in
  executable PT_LOAD), and `rattle_shapes_pie`/`realistic_pie_elf` patched to
  `e_type=2` have `PT_DYNAMIC`; all still reject `elf_header`. No baseline
  expectation was weakened; no test in `tests/test_certcheck.py` changed
  (sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
  Fixture hashes unchanged: rattle ELF
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`;
  `backend_forms_pie` ELF
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`, plan
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`.
- **New tests**: `tests/test_elf_exec_static.py` (12 cases): strict static
  ET_EXEC positive parse/analyze/check/emit with jump-table RELRO slot and
  Rattle-shaped stack bodies, no-sections variant, non-zero fixed base
  (0x601000) absolute addressing, ET_EXEC+PT_INTERP -> `interp`,
  ET_EXEC+PT_DYNAMIC (empty/inert/DT_NEEDED) -> `elf_header`, e_entry
  rebased/out-of-exec -> `elf_header`, wrong machine and other e_type ->
  `elf_header`, writable text/overlap/out-of-file/misalignment -> existing
  codes, RELRO-loss jump-table -> `unsupported_indirect`, and script static
  policy/host-guard checks.

### E7 prepare script policy (`scripts/e7_real_elf_prepare.sh`)

- Compile order is explicit and static-only: (1) `-fPIE -pie -static-pie`
  (ET_DYN static PIE, preferred); (2) fallback `-fno-pie -no-pie -static`
  (strict static non-PIE ET_EXEC, accepted by the policy above); (3) otherwise
  exit 2 with `certcheck requires a static ELF (preferred -static-pie ET_DYN,
  fallback -static -no-pie ET_EXEC); dynamic PIE/PT_INTERP/DT_NEEDED binaries
  are rejected by certcheck`. The old dynamic `-pie` and dynamic `-no-pie`
  attempts are removed.
- `E7_CFLAGS` overrides the base C flags (default `-O2 -fno-stack-protector
  -fno-asynchronous-unwind-tables -fno-omit-frame-pointer`); mode flags are
  appended after it. `E7_LDFLAGS` appends extra linker flags to each static
  attempt. `E7_CC`, `E7_POLICY`, `E7_FUNC_REGEX` remain.
- Deterministic `rq1-stack-cert-job/1` job generation from `LC_ALL=C nm -n -S`,
  two emits, `verify`, `verify-manifest --cert`, and `cmp -s` cert/manifest
  byte-determinism checks are unchanged; exit codes 0/1/2/3 unchanged.
- Static source tests assert: static-pie before static non-PIE, exact
  `-fno-pie -no-pie -static` fallback, no dynamic-pie attempt/log, override
  variables, explicit failure text, and retained job/verify/determinism tokens.

### Remaining real-ELF blockers and limits

- This Windows host has no Linux host, no WSL distribution, no usable
  gcc/clang/nm/bash (`bash.exe` is the WSL stub), so the E7 script was **not
  executed end-to-end**, only statically checked. Real compiler output has not
  been parsed; all fixtures remain deterministic synthetic byte-built ELFs.
- Rattle/shared real-ELF assumptions still in force: ET_DYN static PIE's
  PT_DYNAMIC must contain only the accepted inert tags plus RELA relative
  relocations (no `DT_NEEDED`, nonzero init/fini, `DT_TEXTREL`, `DT_REL`/
  `DT_RELR`, IRELATIVE or unknown tags); `PT_INTERP` and `PT_DYNAMIC`
  `DT_NEEDED` binaries are rejected; jump-table pointer slots in writable
  memory need exact `.data.rel.ro`/`.data.rel.ro.local` section names, section
  bytes matching the PF_W PT_LOAD, and full page-granular `PT_GNU_RELRO`
  coverage; symbol-derived jobs need valid `SHT_SYMTAB`/`SHT_DYNSYM` and strict
  STT_FUNC layout; only the decoder subset above is certified; Rattle function
  frame shapes and `nm` regex allowlist may still need adjustment on first
  real Linux run.
- ET_EXEC residual limit: section-header `SHT_RELA`/`IRELATIVE` relocations
  (e.g. glibc static ifunc resolver slots in `.rela.plt`) are informational
  and not parsed/modeled, same as section relocations for any image without
  PT_DYNAMIC. Executable text bytes are never relocated by the model; GOT
  slots named `.got`/`.got.plt` are not readable pointer slots, so an indirect
  call/jump through such a slot conservatively rejects. Section-based text
  relocations are not detected; a non-PIE static binary relying on them should
  not be treated as certified by this prototype.
- ET_EXEC static binaries with `.symtab` symbol discovery / non-zero first load
  beyond the tested 0x401000/0x601000 layouts, PIE dynamic linkers, real
  gcc/clang CRT/glibc startup code, and actual Linux `-static-pie` availability
  remain to be exercised on a Linux x86-64 host.

## Supported instruction subset (decoder)

Legacy prefixes are parsed before one optional REX prefix (`0x40–0x4F`). Supported prefix forms:
`66` on the 16-bit mov/ALU/test/group-1/group-3/FF inc-dec forms, on `90–99` xchg/cbw/cwd forms,
and on the SSE/SSE2 forms listed below; `F2`/`F3` on scalar float moves/arithmetic/converts,
`F3` on popcnt/lzcnt/tzcnt, bare `F3 90` pause (no REX prefix), `F3 0F 1E FA` endbr64; `F0`
(LOCK) only on `xchg` (`86/87`), `xadd` (`0F C0/C1`) and `cmpxchg` (`0F B0/B1`) with a memory
operand. Other prefix/opcode combinations reject `unsupported_instr`; `0x67`/segment prefixes
reject `unsupported_instr`.

| Encoding | Instruction | Class |
|---|---|---|
| `90` (no REX.B, optional REX/66), `F3 90` | nop / pause | Neutral |
| `90–97` with REX.B or `91–97` | xchg eax/rax, r32/r64 (and 66 16-bit forms) | Neutral (`dest_reg="rax"`, `extra_writes=(other,)`); `rsp` → NonConstRsp/`xchg_rsp` with `extra_writes=("rax",)`; `rbp` → OtherRbpWrite with `extra_writes=("rax",)` |
| `50–57` | push r64 | Push |
| `58–5F` | pop r64 (`5C` pop rsp → NonConstRsp/pop_rsp) | Pop (`pop rbp`: rbp := Top) |
| `68`, `6A` | push imm32 / imm8 | Push |
| `FF /6` | push r/m64 (register or memory; memory carries `base`/`disp`/`width=8`/`is_read`/`mem_kind`) | Push |
| `8F /0` | pop r/m64 (register or memory; `8F C4` pop rsp → NonConstRsp/pop_rsp; memory carries `base`/`disp`/`width=8`/`is_write`/`mem_kind`) | Pop |
| `E8` | call rel32 | CallRel |
| `E9`, `EB` | jmp rel32 / rel8 | JmpRel |
| `70–7F`, `0F 80–8F` | jcc rel8 / rel32 | Jcc |
| `C3` | ret (`C2` ret imm16 → unsupported_instr) | Ret |
| `C9` | leave (`mov rsp,rbp; pop rbp`) | Leave |
| `88`, `89`, `8A`, `8B` (+`66` 16-bit) | mov r/m,r / r,r/m (8/16/32/64) | Neutral / StackOp (loads record `dest_reg`) / MovRbpRsp / OtherRbpWrite / NonConstRsp / partial_rsp; 64-bit `mov GPR,rsp` and `mov GPR,rbp` → LeaStackAddr (`base=rsp`/`rbp, imm=0` copy origin); 32-bit `mov GPR,esp/ebp` → unsupported_operand; pure 64-bit reg-reg movs record `src_reg`; pure reg-reg movs w=4/8 carry additive `const_op="mov"`/`const_src`/`const_width` (round 6); non-stack GPR memory forms are Neutral carrying `base_reg`/`disp`/`width`/`is_read`/`is_write`/`dest_reg`/`store_reg`; RIP-relative/absolute forms carry `mem_kind="mem_rip"`/`"abs"` with `base_reg=None` |
| `C6 /0`, `C7 /0` (+`66` imm16) | mov r/m, imm8/imm16/imm32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp (mov rsp,imm) / partial_rsp; full-width `C7 /0` (mod=3) records `const_imm` (REX.W imm32 sign-extended; 32-bit imm32 zero-extended); 16-bit, rsp/rbp destinations and all other forms leave `const_imm=None` |
| `B0–B7` | mov r8, imm8 | Neutral (spl/bpl → NonConstRsp/OtherRbpWrite when REX) |
| `B8–BF` | mov r32/r64, imm32/imm64 | Neutral / OtherRbpWrite / NonConstRsp; `B8+rd` records `const_imm` (REX.W imm64; otherwise imm32 zero-extended); rsp/rbp destinations leave `const_imm=None` |
| `8D` | lea r, m | LeaRsp (`rsp←rsp+disp`), LeaRspRbp (`rsp←rbp+disp`), LeaRbp (`rbp←rsp+disp`), LeaStackAddr (GPR←`rsp/rbp+disp` stack-address computation), Neutral, OtherRbpWrite, NonConstRsp; 64-bit `lea reg,[reg+k]` is Neutral with exact self-adjustment metadata (`arith_op="lea"`, `arith_imm=k`); non-stack GPR-base and/or SIB-index Neutral lea forms carry additive `const_op="lea"`/`const_width` (4/8)/`const_arg=disp`/`const_src` (base GPR, or None)/`const_index` (index GPR, or None)/`const_scale` (1/2/4/8) (round 7); RIP-relative/absolute lea carry no const_op |
| `69/6B` | imul r, r/m, imm32/imm8 | Neutral / StackOp (read; dest rbp → `StackOp(..., writes_rbp=True)`) / OtherRbpWrite / NonConstRsp / unsupported_operand; mod=3 w=4/8 non-stack carries additive `const_op="imul3"`/`const_src`/`const_width`/signed imm in `const_arg` (round 8; 6B imm8 sign-extended) |
| `80/81/83` /0–/7 (+`66` 16-bit) | group-1 imm ALU (add,or,adc,sbb,and,sub,xor,cmp) | SubRspImm/AddRspImm for add/sub rsp with REX.W; Neutral/OtherRbpWrite/StackOp/NonConstRsp/partial_rsp otherwise; exact 64-bit `add/sub reg,imm` record `arith_op`/`arith_imm`; `81`/`83` reg,imm add/sub w=4/8 carry additive `const_op`/`const_width`/`const_arg` (round 6; 32-bit has `arith_op=None`); w=4/8 or/and/xor `/1 /4 /6` carry `const_op="or"/"and"/"xor"`/`const_width`/signed `const_arg` (round 8; 80 byte forms untracked) |
| `04/05 + grp`, `0C/0D`, `14/15`, `1C/1D`, `24/25`, `2C/2D`, `34/35`, `3C/3D` | ALU accumulator-immediate (al/ax/eax/rax; add/or/adc/sbb/and/sub/xor/cmp) | Neutral (`dest_reg="rax"` for non-cmp writes; byte/16-bit forms partial-write kill; cmp writes nothing); add/sub (`05`/`2D`) keep exact REX.W `arith_op`/`arith_imm` and additive `const_op="add"/"sub"`/`const_width`/`const_arg` (round 6); 0D/25/35 carry `const_op="or"/"and"/"xor"`/`const_width` 8 with REX.W else 4/`const_arg=signed imm32` (round 8); `adc`/`sbb` and other groups kill only |
| `00–3D` (r/m forms), `84/85` (+`66` 16-bit) | add/or/adc/sbb/and/sub/xor/cmp, test | Neutral / StackOp (read-only for cmp/test; read+write for ALU memory incl. `adc`/`sbb`) / OtherRbpWrite / NonConstRsp / partial_rsp / Guard (`cmp r,r15` either order, REX.W, `39`/`3B`; `reg` records the compared GPR); same-register `28/29/30/31` mod=3 dest==src w=4/8 (`sub`/`xor`) carry additive `const_op="zero"`/`const_width` (round 6); mod=3 w=4/8 non-stack and/or/xor reg,reg (`09/21/23/31/33`) carry `const_op="and"/"or"/"xor"`/`const_src`/`const_width` (round 8; opcode `0B` stays outside the frozen table) |
| `F6/F7` /0–/7 (+`66` 16-bit) | test/not/neg/mul/imul/div/idiv | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp; mod=3 w=4/8 non-stack `F7 /2` not and `F7 /3` neg carry additive `const_op="not"/"neg"`/`const_width` (round 8); mod=3 w=4/8 `F7 /4-/7` one-operand forms carry `dest_reg="rax"`, `extra_writes=("rdx",)`, `const_op="mul1"/"imul1"/"div"/"idiv"`, `const_src`, `const_width` (round 10; 16/8-bit forms kill both rax/rdx, no const metadata); register operand `rsp/rbp` for `/4-/7` non-byte (and `spl/bpl` under REX for byte) → unsupported_operand; memory forms keep read-class metadata and `extra_writes=("rax","rdx")` |
| `FE/FF` /0,/1 (+`66` 16-bit) | inc/dec r/m8 / r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp; 64-bit register `inc/dec reg` record `arith_op`/`arith_imm`; `FF /0 /1` reg w=4/8 carry additive `const_op="inc"/"dec"`/`const_width`/`const_arg=1` (round 6) |
| `FF /2`, `FF /4` | call/jmp r/m64 | CallInd / JmpInd (reg, [rip+disp], [rsp/rbp+disp], other-mem) |
| `86/87` (+`F0` LOCK) | xchg r/m,r | Neutral / StackOp (read+write) / OtherRbpWrite / NonConstRsp (`xchg_rsp`, `partial_rsp`) |
| `C0/C1/D0–D3` /0–/7 (+`66` on rotate `/0 /1`, 16-bit rotate and `66`+REX.W 64-bit shifts; `66` 16-bit shift `/4–/7` rejects) | rol/ror (`/0 /1`), shl/shr/sal/sar by imm8/1/CL (`/4–/7`), rcl/rcr reject | Neutral / StackOp / OtherRbpWrite / NonConstRsp / partial_rsp; `C1 /4–/7` and `D1 /4–/7` w=4/8 carry additive `const_op="shl"/"shr"/"sal"/"sar"`/`const_width`/`const_arg` (round 6 + 7); round-10 `C1/D1 /0 /1` w=4/8 carry `const_op="rol"/"ror"`/`const_width`/`const_arg`, `D3 /0 /1` w=4/8 carry `const_cl="rol"/"ror"`/`const_width` (`const_op=None`, folded when rcx is a tracked constant); byte forms, 16-bit rotate, by-CL shifts and all memory RMW forms carry no const metadata (kill only); `66` 16-bit shift `/4–/7` encodings reject `unsupported_instr`; `/2 /3` reject `unsupported_instr`; REX.R group extension outside 0–7 rejects `decode` |
| `0F A4/A5/AC/AD` | shld/shrd r/m,r,imm8/CL | Neutral (dest read+write, source reg read) / StackOp (read+write) / OtherRbpWrite / NonConstRsp; source rsp/rbp → unsupported_operand; LOCK/F2/F3 → unsupported_instr |
| `0F 38 F0/F1` | movbe r, r/m / r/m, r | Neutral / StackOp / OtherRbpWrite / NonConstRsp (no flags); reg-form source rsp/rbp → unsupported_operand |
| `F2 0F 38 F0/F1` (`66 F2 0F 38 F1` allowed) | crc32 r, r/m | Neutral / StackOp (read; width 1/2/4/8) / OtherRbpWrite / NonConstRsp; `66`+`F0` rejected; F3/F0 or other `0F 38` sub-opcodes → unsupported_instr |
| `63` | movsxd r, r/m32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp; REX.W mod=3 `movsxd r64,reg` carries additive `const_op="movsx"`/`const_src`/`const_width=8`/`const_arg=32` (round 7; non-REX.W and memory forms leave const_op absent) |
| `0F B6/B7/BE/BF`, `0F AF` | movzx/movsx, imul r,r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp; mod=3 `movzx`/`movsx` r32/r64 from a register source carries additive `const_op="movzx"/"movsx"`/`const_src`/`const_width` (4 without REX.W, 8 with REX.W)/`const_arg` (source bits 8 or 16) (round 7; memory forms, high-byte `ah/ch/dh/bh` sources and rsp/rbp sources leave const_op absent); mod=3 `0F AF` w=4/8 non-stack `imul r,r/m` carries additive `const_op="imul2"`/`const_src`/`const_width` (round 8) |
| `0F 40–4F` | cmovcc r, r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / unsupported_operand (conditional write: destination killed, never treated as unconditional copy) |
| `0F 90–9F` | setcc r/m8 | Neutral / StackOp (write) / OtherRbpWrite / NonConstRsp (partial_rsp); byte write kills full canonical GPR |
| `0F C8–CF` | bswap r32/r64 | Neutral / OtherRbpWrite / NonConstRsp |
| `0F AE E8` / `0F AE F0` / `0F AE F8` | lfence / mfence / sfence (exact bare encodings only: no legacy or REX prefix) | Neutral (no GPR write, no memory operand, no stack access); any other mod=3 `0F AE` byte or prefixed fence rejects `unsupported_instr` |
| `0F AE /7` (mod != 3, ModRM.reg = 7, REX.R = 0, REX.W rejected; REX.B/X allowed) | clflush m8 | read-class: `StackOp(base=rsp\|rbp, disp, width=1, is_read=True)` for stack bases, otherwise `_other_mem(..., width=1, is_read=True, is_write=False)` with base/`mem_rip`/`abs`/index metadata; provenance/`indexed_stack_access`/`stack_ptr_escape`/`fp_unknown`/`red_zone_call` rules apply; never writes a GPR or rsp; all other `0F AE` forms reject `unsupported_instr` |
| `0F 18 /0–/3` (mod != 3) | prefetchnta/t0/t1/t2 m8 | read-class like clflush: `StackOp(base=rsp\|rbp, disp, width=1, is_read=True)` for stack bases, otherwise `_other_mem(..., width=1, is_read=True, is_write=False)` with base/`mem_rip`/`abs`/index metadata; provenance/`indexed_stack_access`/bounds/red-zone rules apply; never GPR write; mod=3 or prefixes reject `unsupported_instr` (round 8) |
| `0F A3/AB/BB` | bt/bts/btc r/m,r | Neutral / StackOp (read or read+write) / OtherRbpWrite / NonConstRsp / partial_rsp |
| `0F BA /4–/7` | bt/bts/btr/btc r/m, imm8 | Neutral (bt `/4` read-only) / dynamic-write dest kill for bts/btr/btc `/5 /6 /7`; StackOp read (bt) or read+write (bts/btr/btc) width 2/4/8; OtherRbpWrite / NonConstRsp / partial_rsp; `/0–/3` reject `decode` (round 8) |
| `0F B0/B1`, `0F C0/C1` (+`F0` LOCK) | cmpxchg / xadd r/m,r | Neutral / StackOp (read+write) / OtherRbpWrite / NonConstRsp / partial_rsp; extra GPR write kills (xadd source, cmpxchg rax); LOCK on register forms rejects `decode` |
| `0F 10/11` (+`66`/`F2`/`F3`) | movups/movupd/movss/movsd xmm, xmm/m | Neutral / StackOp (read/write; width 16/4/8) |
| `0F 28/29` (+`66`) | non-VEX movaps/movapd xmm, xmm/m | Neutral / StackOp (read/write; width 16) |
| `66/F3 0F 6F/7F` | movdqa/movdqu xmm, xmm/m | Neutral / StackOp (read/write; width 16) |
| `66 0F 6E/7E` | movd/movq xmm, r/m and r/m, xmm | Neutral / StackOp (read/write; width 4/8 by REX.W) / OtherRbpWrite / NonConstRsp / unsupported_operand; GPR dest (66 0F 7E) writes dest_reg kill (full 32/64 write); source rsp/rbp into xmm rejects unsupported_operand |
| `F3 0F 7E` | movq xmm, xmm/m64 | Neutral (register) / StackOp read width 8 / Neutral memory read metadata width 8 (round 8) |
| `66 0F D6` | movq xmm/m64, xmm | Neutral (register) / StackOp write width 8 / Neutral memory write metadata width 8 (round 8) |
| `0F 2E/2F` (+`66`) | ucomiss/comiss / ucomisd/comisd xmm, xmm/m | Neutral / StackOp (read; width 4/8) |
| `0F 58/59/5C/5E/51` (bare / `66`) | addps/mulps/subps/divps/sqrtps (bare) and pd (`66`) | Neutral (register) / StackOp (read; width 16) / Neutral non-stack memory read width 16; XMM-only dest, no GPR write |
| `0F 5A` (bare / `66`) | cvtps2pd (bare, m64) / cvtpd2ps (`66`, m128) | Neutral / StackOp (read; width 8 bare / 16 with `66`) |
| `F2/F3 0F 58/59/5C/5E/51/5A` | scalar float arithmetic/converts | Neutral / StackOp (read; width 4/8) |
| `0F 54/55/56/57` (bare / `66`) | andps/andnps/orps/xorps (bare) and pd (`66`) | Neutral / StackOp (read; width 16) / Neutral non-stack memory read width 16; XMM-only dest, no GPR write |
| `66 0F DB/DF/EB/EF` | pand/pandn/por/pxor xmm, xmm/m128 | Neutral / StackOp (read; width 16) / Neutral non-stack memory read width 16; XMM-only dest, no GPR write; bare forms are MMX and reject `unsupported_instr` |
| `F2/F3 0F 2A/2C/2D` | int↔float converts, including rounded cvtsd2si/cvtss2si (`0F 2D`) | Neutral / StackOp (read; width 4/8) / OtherRbpWrite / NonConstRsp / unsupported_operand; `0F 2C/2D` write the GPR destination (`dest_reg` kill) |
| `F3 0F B8/BC/BD` | popcnt/lzcnt/tzcnt r, r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `0F BC/BD` (no F2/F3) | bsf/bsr r, r/m (`66` 16-bit allowed) | Neutral (GPR dest write kill; 16-bit partial kill) / StackOp read dest kill / OtherRbpWrite / NonConstRsp / partial_rsp / source rsp/rbp → unsupported_operand; `F2`/`F0`/`66+B8` reject (round 8) |
| `66 0F 70 /r ib` | pshufd xmm, xmm/m, imm8 | Neutral / StackOp (read; width 16) |
| `66 0F 60–6D`, `66 0F 74–76` | punpck*/pack*/pcmpgt* / pcmpeqb/w/d xmm, xmm/m128 | Neutral (register) / StackOp read width 16 / Neutral non-stack memory read width 16; XMM-only dest, no GPR write; bare MMX, F2/F3/LOCK, `REX.W` and other prefixes reject `unsupported_instr` (round 10) |
| `66 0F 71/72/73` | packed shift-by-imm8 groups (71/72 `/2 /4 /6`; 73 `/2 /3 /6 /7`) xmm, imm8 | Neutral (XMM-only, imm8 consumed; mod=3 required); bare MMX, F2/F3/LOCK, `REX.W` reject `unsupported_instr`; invalid extension/memory forms reject `decode` (round 10) |
| `66 0F 3A 0A/0B /r ib` | roundss/roundsd xmm, xmm/m, imm8 | Neutral / StackOp (read; width 4/8) |
| `C5/C4` VEX (maps 0F/0F38/0F3A) | vzeroupper, vmovups/upd/ss/sd, vmovaps/apd, vmovdqa/dqu, vmovq, packed/scalar float arith/converts, vucomis*, vpmovmskb/vmovmsk*, vpcmpeqq, vfmadd*, vpbroadcast*, rorx, mulx | Neutral / StackOp (read/write with VEX.L width 16/32 or scalar 4/8) / OtherRbpWrite / NonConstRsp / unsupported_operand |
| `0F 1F /0` (+`66`) | multi-byte nop | Neutral |
| `98` (+`66`/REX.W) | cbw/cwde/cdqe | Neutral (`dest_reg="rax"`) |
| `99` (+`66`/REX.W) | cwd/cdq/cqo | Neutral (`dest_reg="rdx"`; rax is read only) |
| `9F` | lahf | Neutral (`dest_reg="rax"`) |
| `9B`, `9E`, `F5/F8/F9/FC/FD` | wait/fwait, sahf, cmc/clc/stc/cld/std | Neutral (no GPR write) |
| `F3 0F 1E FA` | endbr64 | Neutral |

Non-stack GPR memory accesses (`[reg+k]`, no index register) decode as `Neutral` with
`base_reg=reg`, `disp=k`, `width`, `is_read`/`is_write`, `dest_reg`/`store_reg`; GPR-writing
instructions record `dest_reg` (and `extra_writes` for xchg/cmpxchg/xadd/mul/div/mulx) so
provenance invalidation is exact. RIP-relative and absolute non-branch memory accesses
(`[rip+disp]`, SIB no-base/no-index `[disp32]`) decode as `Neutral` with `base_reg=None`,
`mem_kind="mem_rip"` (plus `rip_disp` and `disp`) or `mem_kind="abs"` (plus `disp`), and the
same `width`/`is_read`/`is_write`/`dest_reg`/`store_reg` metadata; they are not stack accesses
so stack bounds are unaffected (branch `call/jmp [rip+disp]` handling is unchanged).
`cdqe/cwde/cbw` and `lahf` record `dest_reg="rax"`;
`cdq/cqo/cwd` record `dest_reg="rdx"`; `xchg eax/rax,reg` (90+rd, REX.B, 66 forms) records
`dest_reg="rax"` plus `extra_writes=(other,)` (both operands written). Pure 64-bit reg-reg movs
also record `src_reg` (provenance copy); exact 64-bit `add/sub reg,imm`, `lea reg,[reg+k]`,
`inc/dec reg` record `arith_op`/`arith_imm` (signed delta applied to `dest_reg`). 32-bit forms
and all other ALU operations carry no exact-adjustment metadata. Indexed operands
(`[base+index*scale]`, no-base SIB `[index*scale+disp]`) keep the frozen `base_reg=None`,
`mem_kind=None` shape and carry `index_reg`/`scale`/`sib_base_reg` metadata; an indexed
operand whose base or index GPR has active `LeaStackAddr` provenance (or whose index is not a
tracked constant) is rejected `indexed_stack_access` by the shared resolver, while
non-provenance indexed operands stay non-stack `Neutral` (stack base + index still rejects
`unsupported_operand` at decode). An indexed operand whose SIB base carries provenance and
whose index register holds a tracked full-width immediate constant folds `c * scale` into the
stack displacement (see "intra-block constant tracking and constant-index folding" below).
`shld`/`shrd` writing the provenance register invalidate provenance; `movbe`/`crc32` follow
the same rule (no invented adjustment metadata). Fences are GPR-free `Neutral` (no stack
access); `clflush` is read-class and never writes a GPR or the stack pointer: its stack-form
`StackOp` read is bound-accounted in `phi`, `red_zone_call` applies to negative displacement
in a function with a call, and `clflush` through a lea-provenance register is resolved like any
provenance read (indexed/provenance/`fp_unknown` rules apply). `66 0F AE /7` clflushopt and
`66 0F AE /6` clwb, fxsave/fxrstor/ldmxcsr/stmxcsr/xsave/xrstor/xsaveopt and all other `0F AE`
forms reject `unsupported_instr`; `clflush` is approximated as a 1-byte read (no cache-line
crossing modeled), and `clflush`/fences are decoded only in the exact byte patterns above
(redundant REX prefixes on fences reject).

`NonConstRsp` = a write to rsp that is not a static immediate add/sub/lea/push/pop: `mov rsp,reg`,
`mov rsp,[mem]`, `pop rsp`, `lea rsp,[other+disp]`, `mov rsp,imm` (literal DynEntry candidate),
partial `spl` writes, ALU/inc/shift/cmov/imul/xchg writing rsp. The checker rejects it
`unsupported_rsp` unless a `DynEntry` covers the pc (`tls` → `tls_charge`; witness verification →
`dynamic_witness`; hull `[lo, hi+max_delta]`) or the write is a matched frame restore. A matched
`mov rsp,reg` register definition is one of:
- a direct `lea reg,[rsp/rbp+disp]`, or 64-bit `mov reg,rsp` / `mov reg,rbp` (decoded as
  LeaStackAddr `base=rsp`/`rbp`, `imm=0`), plus `lea rbp,[rsp+disp]` / `mov rbp,rsp` when
  `reg == rbp`, optionally followed on the value chain by exact 64-bit self adjustments
  (`add/sub reg,imm`, `lea reg,[reg+k]`, `inc/dec reg`) and/or pure 64-bit reg-reg mov copies,
  on the same straight-line fall-through segment with no intervening clobber of the tracked
  register, no rsp/rbp change, no call, no incoming intra-function branch into `(origin, mov]`,
  lookback at most 64 instructions; adjustment deltas are folded into the origin displacement;
- a spilled stack-pointer value: `mov [B+d], reg` (width 8, pure write, `B` rsp or rbp) followed by
  `mov reg,[B+d']` (width 8, pure read into the same `reg`) and then `mov rsp,reg`. The store and
  reload may use rsp or rbp independently as long as their **canonical rsp-relative slot
  displacement** at the reload pc agrees and width is 8: a `[rbp+d]` access is translated by the
  tracked in-block rbp-rsp gap (`mov rbp,rsp` → 0, `lea rbp,[rsp+k]` → k, adjusted through exact
  rsp depth changes push +8, pop -8, sub +imm, add -imm, `lea rsp` -disp, `lea rsp,[rbp+disp]`
  → `-disp`; reset to unknown at incoming branch targets, rbp writes without a known gap, unknown
  rsp writes, calls, and control-transfer terminators). If either base is rbp, the gap must be
  known at the reload (otherwise unmatched; checker `fp_unknown` applies only to the access check
  itself), and no rbp write may occur between store and mov. Exact static rsp drift between store
  and reload is allowed (push/pop/sub/add/`lea rsp`, no pop clobber of `reg`, no other
  instruction classes), and the drift is folded into both the canonical comparison
  (`store_eff + drift == load_eff`) and the rsp-based restore displacement. The store and reload
  must agree on width 8 and register; no store overlapping the canonical slot, no overwrite of
  `reg`, no call, no incoming intra-function branch into `(origin, mov]`, and lookback at most 64
  instructions between store and reload. The store source `reg` must have a stack-pointer origin
  before the store (`mov reg,rsp` / `mov reg,rbp` / `lea reg,[rsp+d0]` / `lea reg,[rbp+d0]`);
  between origin and store only straight-line instructions that preserve the tracked value chain
  are allowed (including exact 64-bit self adjustments on the tracked register, whose deltas
  are folded into the effective displacement, and pure 64-bit reg-reg mov copies followed
  backward), with statically known rsp depth changes folded into the effective displacement
  `d0 + reg_adjustments + delta_origin_to_store + drift_store_to_mov` (rsp origin) or using the
  tracked rbp interval at the mov plus `reg_adjustments` (rbp origin, no rbp writes in between).
  Unprovable alias/drift, missing rbp relation, wrong canonical displacement or base-independent
  mismatch rejects as unmatched. `reg == rbp` or `reg == rsp` spilled forms are not matched.
  From round 7 the slot store and slot reload may each be a constant-index folded Neutral
  access (`mov [folded],reg` / `mov reg,[folded]` whose lea-resolver `LeaAccess` has base
  rsp/rbp, width 8, exact folded displacement); its canonical rsp-relative displacement is
  `_slot_eff_disp(la.base, la.disp, gap)` exactly like a StackOp slot, with the same
  width 8, pure write/read, `store_reg`/`dest_reg` == reg, provenance, rbp-gap and
  incoming-target rules. Pure register Neutral instructions that touch no memory and write
  none of `{reg, cur_reg, rsp, rbp}` (e.g. the constant-index setup `mov edx,0` or a
  pure-reg copy of another register) may lie between the spill store and reload for both
  `_match_spilled_origin` and `_match_slot_origin`; any other Neutral still aborts.
  Matched rsp-base restores type `rsp` as `[lo-disp, hi-disp]`; rbp-base restores use the tracked
  rbp interval, or when rbp is Top but the in-block rbp-rsp gap is known at the `mov rsp,reg` pc
  (from `_rbp_gap_map`) the effective rsp displacement `gap + disp` is used instead
  (`fp_unknown` only if both rbp and the gap are unknown); negative depth rejects
  `rsp_underflow`, and no `DynEntry` is needed. The P2 window delta for an rbp-base restore is
  `-(gap + disp)` (rsp-base: `-disp`).

`LeaStackAddr`-derived memory accesses: a `lea reg,[rsp+disp]`/`lea reg,[rbp+disp]` (or 64-bit
`mov reg,rsp` / `mov reg,rbp`, decoded as LeaStackAddr `base=rsp`/`rbp`, `imm=0`) establishes
`reg = base + disp` for the straight-line fall-through segment. Provenance survives exact 64-bit
self adjustments on `reg` (`add reg,imm` → disp `+imm`, `sub reg,imm` → disp `-imm`,
`lea reg,[reg+k]` → disp `+k`, `inc reg` → `+1`, `dec reg` → `-1`) and pure 64-bit
`mov reg2,reg` copies (dest inherits source provenance; overwriting dest from a register
without provenance clears dest; self move preserves). Provenance survives until `reg` is
written by any other GPR-writing instruction (dest_reg/extra_writes/pop), a call, `ret`/`jmp`;
for rbp-based provenance an rbp write ends it; for rsp-based provenance exact rsp changes
(push +8, pop -8, sub +imm, add -imm, `lea rsp` -disp) are tracked and unknown rsp writes
(`NonConstRsp`, `lea rsp,[rbp+d]`) end it; any incoming branch target clears all provenance at
that pc. Flags are not provenance state: `cmp`/`test` and jcc/guard keep fall-through provenance,
while their intra-function targets are incoming targets that clear provenance there. Unknown
arithmetic and all 32-bit/8-bit writes to `reg` end provenance. A `Neutral` memory access
`[reg+k]` with an active provenance is classified as a stack access: rsp-based computes
effective displacement `disp0 + rsp_delta + k` relative to current rsp; rbp-based computes
`disp0 + k` relative to current rbp. When rbp is Top but the in-block rbp-rsp gap is known at
the access pc (`lea rbp,[rsp+d]` / `mov rbp,rsp` origin on the same straight-line segment with
no resetting rbp write, unknown rsp write, call, or incoming branch target), the rbp-based
access is resolved to its rsp-relative effective displacement `gap + disp0 + k` and checked
like an rsp-based access (including `red_zone_call`); unmatched rbp Top still rejects
`fp_unknown` in both checker and analyzer. The same gap fallback applies to direct rbp-based
`StackOp` accesses, `call/jmp [rbp+disp]` memory operands, and probe-witness rbp touch stores.
The access then undergoes the normal `_check_access` bounds, above-entry store, frame_bound and
red-zone checks (checker and analyzer). Indexed operands (`index_reg`/`sib_base_reg`) whose
base or index GPR carries active provenance reject `indexed_stack_access` in the shared
resolver (checker and analyzer, at the operand pc), except when the index register holds a
tracked constant and the SIB base carries provenance (constant-index folding below).
Intra-block constant tracking and constant-index folding (2026-12-27 round 4): `Instr.const_imm`
records the exact value of full-width register-immediate moves (`REX.W C7 /0` imm32
sign-extended; `REX.W B8+rd` imm64; 32-bit `C7 /0`/`B8+rd` imm32 zero-extended; rsp/rbp
destinations, 16/8-bit partial moves, reg-reg copies, `lea`, loads/stores and all other forms
leave `const_imm=None`). The shared resolver carries `consts` (register -> exact unsigned
64-bit value) on the same straight-line segment beside provenance: cleared at every incoming
intra-function branch target and at `Ret`/`JmpRel`/`JmpInd`/`CallRel`/`CallInd`/`Leave`; any
register in `_written_gprs(ins)` (dest/pop/extra/implicit writer, including partial-width
writes to the canonical GPR) is killed; a `Neutral` with `const_imm` and no `extra_writes`
sets `consts[dest_reg]`; constants are never propagated through memory or `lea` (from round 6
they are propagated through pure reg-reg copies, the same-reg `xor`/`sub` zero idiom,
non-wrapping `add`/`sub`/`inc`/`dec` immediates and logical `shl`/`shr` by imm8/1 — see below).
Intra-block constant propagation (2026-12-27 round 6): `Instr` gains four additive defaulted
fields `const_op`, `const_src`, `const_width`, `const_arg`, attached only on pure register
`Neutral` forms (non-rsp/rbp dest, width 4/8, no extra reads/writes): reg-reg mov `89`/`8B`
w=4/8 (`"mov"`, `const_src`, `const_width`; existing 64-bit `src_reg` provenance copy
unchanged, 32-bit copies carry `const_width=4`); same-register `xor`/`sub` zero idiom
`28`/`29`/`30`/`31` mod=3 dest==src (`"zero"`, w=4/8); add/sub imm `81`/`83` reg,imm and
accumulator `05`/`2D` (`"add"`/`"sub"` with decoded signed imm8/imm32; 64-bit keeps existing
`arith_op`/`arith_imm`, 32-bit gets `const_op` only); `FF /0 /1` inc/dec reg (`"inc"`/`"dec"`,
arg 1); `C1 /4 /5 /6 /7` imm8 and `D1 /4 /5 /6 /7` by-1 (`"shl"`/`"shr"`/`"sal"`/`"sar"`,
w=4/8 only; byte/word and by-CL `D2/D3` shifts get no metadata and only kill; round 10 adds
`rol`/`ror` `C1/D1 /0 /1` metadata and `D3 /0 /1` `const_cl`; `66` on 16-bit shift opcodes
rejects `unsupported_instr`, while `66` rotate `/0 /1` is accepted; round 7 adds
`sal`/`sar`).
Round 7 constant propagation extensions (2026-12-29): `Instr` gains two more additive defaulted
fields `const_index`/`const_scale` (defaults None/1) for lea sources. Pure register `Neutral`
forms add:
  * `lea` `8D` over non-stack GPR base and/or SIB index: `const_op="lea"`, `const_width` 8
    (REX.W) or 4, `const_arg=disp` signed, `const_src=base GPR or None`, `const_index=index
    GPR or None`, `const_scale` 1/2/4/8; RIP-relative and absolute lea forms carry no const_op;
    64-bit self `lea reg,[reg+k]` keeps existing `arith_op="lea"`/`arith_imm=k` alongside the
    additive const metadata.
  * `movzx`/`movsx` `0F B6/B7/BE/BF` mod=3 with a register source: `const_op="movzx"` or
    `"movsx"`, `const_src`, `const_width` 4 (no REX.W) or 8 (REX.W), `const_arg` source bit
    width 8 or 16. High-byte sources (`ah/ch/dh/bh`, i.e. no REX and rm 4..7), rsp/rbp sources
    and memory forms carry no const_op.
  * `63` REX.W mod=3 `movsxd r64,reg`: `const_op="movsx"`, `const_src`, `const_width=8`,
    `const_arg=32`; non-REX.W and memory forms carry no const_op.
  * `C1 /4 /5 /6 /7` imm8 and `D1 /4 /5 /6 /7` by-1 w=4/8: `const_op="shl"/"shr"/"sal"/"sar"`,
    `const_width`, `const_arg` shift count; byte forms, by-CL shifts and memory RMW keep no
    metadata; round 10 adds `rol`/`ror` (`/0 /1`) metadata and `const_cl` for `D3 /0 /1`.
`certcheck/checker.py` adds the single shared helper `_const_result(ins, consts)` computing the
exact unsigned 64-bit result from the pre-instruction map: `"mov"` copies `src & mask` (32-bit
zero-extends), `"zero"` is 0, `"add"/"sub"/"inc"/"dec"` require the dest in `consts` and accept
only `0 <= result <= mask` (overflow/underflow/wrap incl. negative drops to unknown; 32-bit
results zero-extend); `"shl"`/`"sal"` require `0 <= count < 8*width` and no shifted-out bits;
`"shr"` is exact; `"sar"` propagates only bit patterns whose top bit in the operand width is
clear (non-negative) and drops sign-bit-set patterns to unknown; counts `>= width` (hardware
masking) stay unknown. Round 7 extends `_const_result` for lea, movx and sar. In
`_resolve_lea_accesses`, `new_const = _const_result(ins, consts)` is computed before the
`_written_gprs(ins)` kill loop (copies read the old source value), the kill loop still clears
every written canonical GPR, then existing `const_imm` or `new_const` sets `consts[dest_reg]`;
branch-target/call/jump/ret/leave clears and partial/unknown write kills are unchanged.
`certcheck/analyzer.py` consumes the shared resolver with no duplicated const logic (module
docstring only). Round 8 additions: `decode.py` adds `const_op="and"/"or"/"xor"` for
group-1/accumulator immediates and reg-reg bitwise forms, `"not"`/`"neg"` for `F7 /2 /3`,
`"imul3"` for `69/6B r,r/m,imm` (signed imm8/imm32) and `"imul2"` for `0F AF r,r/m`; all
only on pure register `Neutral` w=4/8 non-rsp/rbp forms (mem/stack/byte/16-bit/by-CL/xchg/
one-operand mul/div leave const_op absent and kill). `_const_result`:
`and`/`or`/`xor` mask both tracked operands (or the signed immediate `const_arg`) to the
operand width and return the bitwise result (32-bit zero-extends); `not` returns
`~a & mask`; `neg` returns `(-a) & mask` except min-int (`1 << (8*w-1)`), which drops to
unknown; `imul2`/`imul3` convert the masked operand(s)/immediate to signed values,
multiply, and keep the result only when the product fits the signed `8*w`-bit range
(overflow/wrap drops to unknown), then mask/zero-extend. Rejected/dropped ideas (round 8):
8/16-bit `80`/`66` partial-write bitwise/not/neg/imul forms stay untracked; `D2/D3`
shift-by-CL stays untracked; one-operand `F7 /4 /5` mul/imul and all division untouched;
`xchg` reg-reg not swapped in the single-dest const model; `0B` or r,r/m remains outside
the frozen decoder table.
Round 10 additions (2026-12-30, `work-checker27`): `Instr` gains additive defaulted
`const_cl` (by-CL rotate); `F7 /4-/7` register w=4/8 forms gain `const_op`
`"mul1"/"imul1"/"div"/"idiv"` with `dest_reg="rax"`, `extra_writes=("rdx",)`, `const_src` and
`const_width`. `_const_result` adds `"rol"/"ror"` (imm8/by-1 count masked 0x1F/0x3F then
modulo operand bits; zero count keeps value; 32-bit zero-extends; operand constant wider than
width drops). `_const_updates` wraps `_const_result` and adds `_const_cl_updates` (by-CL
rotate when `rcx` tracked: count = low byte of rcx masked 0x1F/0x3F then modulo bits; uses
pre-write rcx even when destination is rcx) and `_const_muldiv_updates` (mul1/imul1 exact
double-width rax/rdx products; div/idiv exact quotient/remainder for a tracked rdx:rax
dividend and nonzero divisor, quotient overflow or divide-by-zero drops to unknown; 32-bit
halves zero-extend and wide tracked operands only contribute their low 32 bits on 32-bit
forms). Updates are computed before the `_written_gprs` kill loop and installed after it, so
aliases (`mul rax`, `mul edx`, `div edx`) use pre-write constants and every written GPR is
cleared/replaced exactly. Frozen limits kept: 8/16-bit partial-width const folding, by-CL
shifts (`D2/D3 /4-/7`), `xchg` constant swap, 66-prefixed shifts stay kill-only; 16/8-bit
one-operand mul/div and all memory mul/div forms kill rax/rdx without folding. Round 7 `_const_result` rules: lea adds `base const + index const * scale +
disp` and accepts only a result within `[0, mask]` with each base/index/product also within
`[0, mask]` (64-bit exact; 32-bit requires the exact sum to fit 32 bits then zero-extends;
wrap, underflow and index*scale overflow drop to unknown; lea requires base and/or index
sources, both in `consts` and not rsp/rbp); `movzx` masks the source to 8/16 bits, `movsx`
sign-extends 8/16/32 bits to `const_width` and masks (32-bit result zero-extends). 16-bit
`66`-prefixed partial-write forms (mov/ALU/inc-dec) continue to decode with
`const_imm=None`/`const_op=None` and only kill, because a 16-bit write preserves the upper 48
bits of the canonical GPR and cannot be represented as a full exact 64-bit constant without
tracking the prior upper bits. Constants are still never tracked through memory/spills,
multi-register ALU, or RIP-relative/absolute lea. An indexed operand with `base_reg is None`,
`sib_base_reg != index_reg`, `sib_base_reg` carrying active provenance and `index_reg` holding
a tracked constant `c` folds
`off = disp0 + (rsp delta) + disp + c * scale` via signed 64-bit `_s64(off)` and is checked
like a non-indexed provenance access through `_check_access(depth_shift=...)` (folded `Push`
read validated at the resolved base/disp and folded `Pop` write against post-pop rsp: `disp -
8`, depth `-8`, rbp-Top gap `-8`, with the red-zone sign relative to post-pop rsp). The
analyzer mirrors the folded `Neutral`/`Push`/`Pop` phase-3 validation with the same post-pop
rsp rules. Non-constant index, provenance index, constant base without provenance and no-base
SIB `[index*scale+disp]` keep the existing `indexed_stack_access`/non-stack behavior.
Stack-pointer escape: after a stack-derived
pointer (active provenance) is stored to non-stack memory (Neutral write or non-stack `pop r/m`),
any later non-stack `Neutral` read (or non-stack `push r/m` read) in the same straight-line
segment rejects `stack_ptr_escape`; escape state resets at incoming targets, calls/jmps/rets
and `leave` (same segment scope as provenance). Storing `rsp`/`rbp` itself to non-stack
memory is not treated as escape, and non-indexed `push qword [reg]` through a provenance
register is still non-stack Neutral. If provenance is absent/ended, the access stays non-stack
`Neutral` as before.
`LeaRspRbp` (`lea rsp,[rbp+disp]`) is modeled with the tracked rbp interval: new depth =
`rbp_depth - disp`; rbp Top → `fp_unknown` unless a straight-line in-block rbp origin exists
(`lea rbp,[rsp+d]` or `mov rbp,rsp` within the same 64-instruction lookback, no intervening rsp/rbp
write, call, memory read, or incoming branch target), in which case the effective displacement is
`d + disp` (or `disp` for `mov rbp,rsp`) and new depth = `rsp_depth - (d + disp)`. Negative depth
→ `rsp_underflow`.

`Leave` (`C9`) is decoded as an explicit class and modeled as `mov rsp,rbp; pop rbp`. Under the
checker depth convention (`entry_rsp - rsp`; push `+8`, pop `-8`), `rsp := rbp` gives depth
`rbp_depth`, then `pop rbp` raises rsp by 8 so new depth = `rbp_depth - 8` (equivalently
`rsp = rbp + 8`; the return address is at `rbp + 8`), and rbp resets to Top. With a claimed rbp
interval `[rbp_lo, rbp_hi]`, new depth is the interval `[rbp_lo - 8, rbp_hi - 8]`; with rbp Top
and a known in-block rbp-rsp gap at the leave pc, `rbp_depth = rsp_depth - gap` so new depth is
`[lo - gap - 8, hi - gap - 8]`. rbp Top with no gap rejects `fp_unknown`. The saved-rbp read at
`[rbp]` requires `rbp_lo >= 8` (`rsp_underflow`) and `rbp_hi + 8 <= frame_bound` (`frame_bound`).
Leave resets the rbp gap map, clears all lea-derived provenance, aborts restore/spilled-slot
matching, and falls through. P2 window accounting uses the combined lowering `-(gap) - 8` when
the gap is known, or the conservative maximum `(rbp_hi - 8) - lo` when only the claimed rbp
interval is known. P3 explicit probes treat leave as a static lowering with the same drop amount:
a leave drop `>= 4096` requires a `ProbeWitness` at the leave pc (checker `probe_missing`), and
the analyzer synthesizes witnesses from consecutive preceding rsp-based stack stores like matched
restores.

`push r/m64` (`FF /6`) and `pop r/m64` (`8F /0`) support register and memory operands. Register
forms behave like the existing `push r64`/`pop r64` classes (`pop rsp` → NonConstRsp/pop_rsp;
`pop rbp` resets rbp Top; pop destination GPR writes invalidate provenance). Memory `push`
carries `base`/`disp`/`width=8`/`is_read`/`mem_kind`; a stack-based source (`[rsp+disp]` or
`[rbp+disp]`) is bounds-checked at the pre-push rsp/rbp state (loads above entry allowed,
`red_zone_call` for negative rsp displacement/effective rbp displacement in a function with a
call, `fp_unknown` for rbp Top without gap). Memory `pop` carries `base`/`disp`/`width=8`/
`is_write`/`mem_kind`; the pop read at `[rsp]` is checked like a normal pop, and a stack-based
destination is checked as an 8-byte store at the post-pop state (rsp-based operands use the
incremented rsp; rbp is unchanged) with the normal store rule (`access_above_entry`),
`frame_bound`, `red_zone_call`, and rbp Top gap fallback. Non-stack memory operands (register
base, RIP-relative, absolute) carry metadata but do not affect stack bounds. Memory `pop` aborts
spilled-slot/frame-restore matching conservatively.

Bounded threshold widening (analyzer dataflow only; phase-2 completion pass still requires a
post-fixpoint and the checker re-validates containment, so emitted certificates stay sound):
`WIDEN_AFTER = 64` with `_WIDEN_THRESHOLDS = (64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24,
1<<32, MAX_PHI)`; `updates[s]` counts only real state changes and resets after each escalation;
only the component that grew is snapped (rsp hi upward; rbp lo downward only when lo
decreased, rbp hi upward only when hi increased, component-wise — a stabilized endpoint
keeps its exact value; round 7 replaced snapping both rbp endpoints on any change). A
loop with stable depth converges to exact claims (no widening needed); a
loop that grows depth per lap escalates to `MAX_PHI` and is rejected (`interval` for `sub rsp`
growth, `rsp_not_exact` for `push` growth). Widening only accelerates dataflow; it adds no
accepted loop shape beyond an exact fixpoint.

Rejected as `unsupported_instr` (recognized x86 but outside the subset): `enter`, `ret imm16`,
far call/jmp/ret, string ops (`A4–AF`), `xlat`, `syscall`, `int`, `int3`, `ud2`, `hlt`, `pushfq/popfq`,
`loop*`, `jrcxz`, push/pop segment, `mov` to/from segment regs, `FF /3,/5,/7`
handled as decode, x87/MMX (including bare `0F DB/DF/EB/EF` MMX pand/pandn/por/pxor,
all `0F 12/13` movlps/movhps/movhlps/movlpd forms, shuffles and packed-integer
arithmetic outside the table (round 10 accepts `66 0F 60-6D/74-76` and `66 0F 71-73`),
unknown SSE/AVX/VEX forms, rcl/rcr (`C0/C1/D0-D3 /2 /3`) and 16-bit `66` shifts (`/4-/7`),
LOCK on unsupported opcodes, and `66`/`F2`/`F3` on forms outside the table
(including `F3` + REX + `90`, which is not treated as pause, `66` with `F2`/`F3` on
`0F 5x`, and `F2`/`F3`/`LOCK` on `0F 54-57` or the `66 0F DB/DF/EB/EF` logical forms).
For `0F AE`: only `0F AE E8/F0/F8`
(lfence/mfence/sfence, exact bare encodings, no prefixes/REX) and `0F AE /7` clflush m8
(`mod != 3`, `reg = 7`, `REX.R = 0`, `REX.W` rejected, `REX.B/X` allowed) are decoded; any other
`0F AE` form (fxsave/fxrstor/ldmxcsr/stmxcsr/xsave/xrstor/xsaveopt `/0..6`, other mod=3 bytes)
and prefixed fences reject; `66 0F AE /7` clflushopt and `66 0F AE /6` clwb reject via the `66`
gate. `in`/`out` (`E4–E7`), `rdtsc`
(`0F 31`), `cpuid` (`0F A2`) and other privileged/runtime forms remain rejected.
`ud2` (`0F 0B`) and `syscall` (`0F 05`) are explicitly runtime-only user-instruction exclusions:
they remain `unsupported_instr` and are never Neutral; certifying runtime/panic code needs a
separate runtime-only category outside this user-code subset.
`enter imm16, imm8` (`C8`) and `ret imm16` (`C2`) stay `unsupported_instr` with exact reasons:
for `imm8 > 0`, `enter` also copies `imm8` frame pointers (hidden multi-access semantics a
single `Instr` class cannot express; no Rattle/backend path emits it, and frozen tests require
`c8000000`/`c8` rejection); `ret imm16` leaves `rsp` at `entry_rsp + 8 + imm16` (depth
`-(8+imm16)`), outside the certificate's non-negative depth domain and the `Ret` exit
convention (`lo == hi == 0`, no post-state), and frozen tests require `unsupported_instr`.
Rejected as `decode`: unassigned long-mode opcodes (`06,07,0E,16,17,1E,1F,27,2F,37,3F,60,61,62,82,
9A,CE,D4,D5,D6,EA,F1`), bad ModRM extensions (`C6/C7 != /0`, `FE` not /0,/1, `FF /3,/5,/7`,
group-3 extension > 7), `lea` reg form, LOCK with register operand, instructions > 15 bytes.
Truncated end → `decode_overrun`.
`unsupported_operand`: `[rsp/rbp + index*scale]` memory operands;
`alu/cmov/imul/mulx GPR ← rsp/rbp`, `F7 /4-/7` one-operand mul/imul/div/idiv with an
`rsp/rbp` register operand (byte `spl/bpl` under REX too), and 32-bit `mov GPR ← esp/ebp` (truncation cannot carry a
64-bit stack pointer); 16-bit `mov` from rsp/rbp; byte `spl/bpl` copied into another GPR;
`rsp/rbp` copied into an XMM register. 64-bit `mov GPR,rsp` / `mov GPR,rbp` and
`lea GPR,[rsp/rbp+disp]` are accepted as LeaStackAddr stack-address origins (Neutral-like for
stack-pointer bounds; resolved as stack accesses / restore origins where provenance is active).

Guard / window: `cmp r,r15` (REX.W, both operand orders, `39`/`3B`, `r != r15`) decodes as `Guard`
with `reg = r`. In the window pass a `Guard` immediately followed (fall-through) by a `Jcc` whose
target is **outside** the function region is treated as a checked guard: that `Jcc` is allowed to
branch out (trap). For `cmp rsp,r15` the fall-through resets `s := 0`; for test-first LowerStack
`cmp reg,r15; jcc outside; mov rsp,reg` the checked `mov rsp,reg` resets `s := 0`. Any other `Jcc`
target outside the function rejects `decode_mid` (including `cmp reg,r15; jcc outside` without the
following `mov rsp,reg`). P2 window checks run under both `claim` and `explicit` policies; the
window pass follows resolved intra-function `jmp [rip+slot]` jump-table edges. P2 window
handling of calls: `CallRel`/`CallInd` is a **transient return-slot dip** — at a call pc with
incoming since-check lowering `s`, `call_peak = s + 8`, `delta = 0` and `out_s = s` is
propagated to the fall-through (the callee returns to the same `rsp`; the callee's own body is
accounted from its own entry/window in its own function certificate); `peak = max(out_s,
call_peak)` is checked against `RESERVE` (`window_exceeded` at `(mir_id, pc)` if `peak > 4112`),
and `w_max` records `max(s, call_peak, out_s)`, so the return-slot push still counts toward
`E_sig + W_max <= 4112`. Loops containing a call at stable depth now accept (e.g. `push rbp; L:
call leaf; inc rcx; cmp rcx,10; jl L; pop rbp` verifies with `w_max` 16); straight-line
consecutive calls no longer accumulate `+8` each into `w_max` (two calls at depth 8: `w_max`
16, not 24); any loop that lowers `rsp` itself (push / sub / lea) still grows `s` each lap,
widens to `MAX_PHI` and rejects as before. The window obligation remains per-function: callee
frames are covered by their own window + `frame_bound`/table-agree obligations, and the callee's
frame is not composed into the caller's `w_max`. Indirect calls still need resolvable targets.

## Checker notes / prototype interpretations

- Budget (corrected): `reserve == 4112`; `E_rt >= 16`; `threshold == B_root + E_rt + E_sig <= 2^63-1`;
  `E_rt` does not include reserve (`E_rt^A = 16 + X_rt`); `B_root <= MAX_B = 2^40` (prototype choice).
- `E_sig + W_max <= reserve` is checked at the end and rejects `window_exceeded` if violated
  (W_max returned in `Verdict.meta`).
- Access bounds follow design §2.4: `loD = lo - disp`, `hiD = hi - disp`, range
  `[loD, hiD+w)`, `max(0, hiD+w) <= frame_bound`, `rsp`-relative `disp < 0` in a function
  containing `CallRel/CallInd` → `red_zone_call`. Store rule (`_store_access_ok`): a store is
  admitted only if (a) `loD >= 8` (entirely below the entry return-address slot `[0,8)`), or
  (b) `hiD + w <= 0` and it is a single 8-byte pure store (`is_write and not is_read`,
  `w == 8`) of a callee-saved GPR (`rbp, rbx, r12–r15`), the above-entry frame save shape
  `mov [rsp+8],rbp`. Other writes overlapping depths `0..7` or above-entry non-save stores reject
  `access_above_entry`. Loads above entry remain allowed; loads never trigger this rule.
- Push requires `hi+8 <= phi` and `hi+16 <= phi`; pop requires `8 <= lo` and `hi+8 <= phi`;
  call requires exact depth, `lo % 16 == 8`, `lo+8 <= phi`. Memory push sources and memory pop
  destinations that use rsp/rbp are additionally checked with the normal access rules (see
  above).
- Indirect closure is checked for RIP-relative read-only pointer slots (`call/jmp [rip+disp]`):
  slot readable from a PF_W-clear PT_LOAD and effective value (RELATIVE addend or raw qword) must be
  an entry whose every alias id is listed in `targets`. Register-indirect `call rax` (and register
  `jmp` treated as indirect tail jump requiring depth 0) is well-formedness only; closure rests on
  `L2.dyn`/`Cover`. Intra-function `jmp [rip+slot]` pointers to decoded pcs are accepted as jump
  tables when `targets` contains the containing function id.
- P2 move-first window applies under both `claim` and `explicit` policies (the explicit policy adds
  P3 page-probe witnesses on top of P1+P2). `s` is the net lowering hull since the last guard reset
  (clamped at 0; push/sub/lea-lowering add, pop/add/lea-raising subtract, dynamic site adds
  `max_delta`, matched frame restore adds `-disp`, leave adds `-(gap) - 8` or the conservative
  `(rbp_hi - 8) - lo` when only the rbp interval is known; join = max). `CallRel`/`CallInd` is
  a transient return-slot dip: at a call pc with incoming `s`, `call_peak = s + 8`, `delta = 0`
  and `out_s = s` propagates to the fall-through; `peak = max(out_s, call_peak)` is checked
  against `RESERVE` (`window_exceeded` above 4112) and `w_max` records `max(s, call_peak,
  out_s)`. Stable-depth loops with calls accept; growing push/sub/lea loops still reject. For a non-rsp test-first guard
  (`cmp reg,r15; jcc outside`) the reset is placed at the legacy immediate `mov rsp,reg` or at a
  matched `mov rsp,reg` whose matched origin (`LeaStackAddr` copy/adjust chain) precedes the guard. `E_sig + W_max > reserve` rejects `window_exceeded`.
  Under `explicit`, every large static lowering requires a `ProbeWitness` at the lowering pc:
  `SubRspImm >= 4096`, `LeaRsp <= -4096`, a matched `mov rsp,reg` frame restore whose shared
  matcher delta `-disp >= 4096`, or a `Leave` whose combined drop `-(gap) - 8` (or conservative
  interval drop) is `>= 4096` (and no `DynEntry` covers the pc). The analyzer synthesizes such
  witnesses from consecutive preceding rsp-based stack stores for all four shapes.
- Dynamic entries (stage L1 interpretation): `DynEntry` pc must be a `NonConstRsp` instruction.
  `literal` verifies only `mov rsp, imm` with `0 <= imm <= max_delta` (negative immediates reject);
  `rodata_const` verifies only `mov rsp, [rip+disp]` whose effective address equals `source`, source
  readable from a PF_W-clear PT_LOAD word of the instruction's width (4 or 8 bytes) ≤ `max_delta`;
  hull `[lo, hi+max_delta]`. `scope`/`alloc` treat `max_delta` as the hull amount; `tls` rejects
  `tls_charge`. A matched `mov rsp,reg` frame restore needs no DynEntry; if a DynEntry is listed on
  it, normal DynEntry witness verification applies.
- Analyzer tracks rbp depth intervals alongside rsp: emits `rbp_lo/rbp_hi` while known and
  resets rbp to Top after `pop rbp`, `leave`, loads into rbp, or other rbp writes; `mov rbp,rsp` and
  `lea rbp,[rsp+disp]` establish the interval. `leave` transfers new depth = `rbp_depth - 8`
  (interval bounds when rbp is an interval, or the in-block gap fallback when rbp is Top) and
  resets rbp to Top; validation rejects `fp_unknown` (rbp Top without gap), `rsp_underflow`
  (`rbp_lo < 8`), and requires `rbp_hi + 8` in the frame bound. The analyzer shares the checker's
  spilled-slot matcher (including cross-base canonical slots, static rsp drift, exact 64-bit
  register self-adjustments and reg-reg mov copies), the rbp gap map and the lea-derived access
  resolver (including the same adjustments/copies and 64-bit `mov reg,rbp` copy origins);
  `mov rsp,rbp` matches an earlier `mov rbp,rsp` as an rsp-based restore of displacement 0
  (tolerates rbp Top claims in the checker). Lea-derived stack accesses are validated with the
  same `_store_access_ok`/bounds/red-zone rules, emitting `fp_unknown` for rbp Top and
  `access_above_entry`/`frame_bound`/`red_zone_call` failures; matched restores/spilled origins
  share `_match_frame_restore`, so arithmetic deltas participate in restore depth transfer and
  window deltas unchanged. When rbp is Top but the in-block rbp-rsp gap is known at the pc, the
  analyzer applies the same gap fallback to rbp-based lea accesses, direct rbp StackOps,
  `call [rbp+disp]` operands, memory `push`/`pop` stack operands, and matched rbp-based restores
  (dataflow transfer and validation); unmatched rbp Top still fails `fp_unknown`. Memory `push`
  reads and memory `pop` destination stores are validated with the same bounds/red-zone rules as
  the checker.
- Analyzer synthesizes intra-function CFG edges for `jmp [rip+slot]` when the PF_W-clear slot
  resolves (`_ro_pointer`) to a decoded instruction start in the same function (the pc's
  `targets` lists the containing function id); a resolved value that is not a certified entry or
  an in-function instruction start fails `target_closure`; external-entry tail jumps remain
  tail-validated (depth 0); unreadable/writable slots remain `unsupported_indirect` (the checker
  applies well-formedness only and adds no edge).
- Resource caps: image 1 GiB, cert 64 MiB, JSON depth 8, functions 2^20, pcs/instructions per
  function 2^20, total instructions 2^26, function size 64 MiB, addresses `MAX_ADDR = 2^40`,
  frame/interval `MAX_PHI = 2^40`, targets per site 65536, probes 65536, touch list 4096, dynamic 65536.
- All 52 rejection codes appear in the code (the 50 §2.10 codes plus `indexed_stack_access`
  and `stack_ptr_escape`). `missing_pc_invariant` is only a defensive
  branch (unreachable while pcs alignment is checked first); `window_exceeded` is reused for
  `E_sig + W_max > reserve`. Round-3 CODES audit: 52/52 frozen codes have literal raise sites
  (0 dead, 0 reserved); `decode` and `unsupported_operand` are raised only as `DecodeError` in
  `decode.py` and propagate into analyzer failure/checker verdicts; non-frozen analyzer-only
  failure classes (`elf`, `interval`, `probe`, `root`, `unsupported_dynamic`,
  `unsupported_indirect`) are pinned by the audit test.
- Round-3 limits (unchanged behavior otherwise): randomized differential testing is bounded
  (fixed seeds, straight-line programs, <= 10 body instructions, two `mir_id`s: main + leaf
  `ret`), covers only the frozen decoder subset, and does not explore branches, loops, jump
  tables, indirect calls, matched `mov rsp,reg` restore shapes beyond the generator's
  `mov rsp,rbp` variant, lea-derived memory accesses, `indexed_stack_access`/
  `stack_ptr_escape`, or `DynEntry` dynamic forms; `required_bound` is a simple independent
  walker that returns `None` (skips the bound assertion) on branches, non-stack base registers,
  indexed operands, `NonConstRsp`/unmatched restores, rbp Top gaps, and rbp-relative accesses
  after `pop rbp`, and only asserts `phi >= req` plus the downward tamper check; the CODES
  audit is static (AST literal raise sites), not a runtime proof that every one of the 52
  codes is reachable from `check()` on some input (two DecodeError-only codes get a runtime
  reachability assertion, the rest are exercised by the existing suite); CLI round-trip tests
  spawn subprocesses (~0.14 s each); the fixture remains synthetic (13 certified functions + 8
  probes as of round 7); no real Rattle ELF is exercised in this round; `tests/last_run.txt`
  and this README were not updated by the round-3 work-tree pass (README deltas applied in the
  docs pass).
- Round-6 notes and limits (unchanged behavior otherwise): 424/424 tests (392 existing + 32 new
  in `tests/test_index_constprop.py`; 3 stale no-propagation kill expectations updated in
  `tests/test_index_constfold.py` to non-propagated killers, 43 cases unchanged;
  `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`). Sound intra-block
  constant propagation: `decode.py` adds the four additive defaulted `Instr` fields
  (`const_op`/`const_src`/`const_width`/`const_arg`; any external consumer comparing the full
  field tuple sees them), `checker.py` adds the single `_const_result(ins, consts)` shared
  helper computed before the `_written_gprs` kill loop in `_resolve_lea_accesses`, and
  `analyzer.py` is docstring-only (the analyzer already calls the shared resolver). No ELF
  fixture changes: 12 certified functions mir 0..11 + probes mir 12..18, elf sha256
  `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256
  `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`, `TEXT_SPAN` 0x800.
  Limits: constants are only tracked within a single straight-line segment and cleared at
  every incoming branch target, call/jump/ret and `leave` (no loop-invariant or cross-block
  propagation); no constant tracking through memory (spill/reload), `lea` or multi-register
  arithmetic (only the same-register `xor`/`sub` zero idiom is propagated); wrap-exact
  modular add/sub/inc/dec and hardware shift-count masking (`count & 31/63`) are
  conservatively unknown; `shl` with shifted-out bits is unknown; `sal`/`sar`, rotate,
  by-CL shifts and 8/16-bit forms kill only; no-base SIB `[index*scale+disp]` is still never
  folded stack-relative (constant index stays ordinary non-stack; provenance index still
  rejects `indexed_stack_access`; escape-store/read tracking preserved); folded spilled-slot
  restore matching remains `unsupported_dynamic`; `_s64` far offsets >= 2^63 behave like
  directly encoded far offsets.
- Round-5 notes and limits (unchanged behavior otherwise): `certcheck/decode.py` at `01c2527`
  already tracked 32-bit `B8+rd` / `C7 /0` zero-extended and REX.W `C7 /0` sign-extended
  constants; round 5 pins them with tests (32-bit `mov edx,2` folding, high-bit zero-extension
  store rejecting `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64 with
  `frame_bound` 63 rejected, partial-width writes `mov dx,5`/`mov dl,5` and copies still
  killing and rejecting `indexed_stack_access`). No-base SIB `[index*scale+disp]` is never
  folded stack-relative: with a constant/no-provenance index it stays an ordinary non-stack
  access (escape-store/read tracking preserved; storing a stack pointer through a
  constant-index no-base SIB still arms `stack_ptr_escape`); a provenance index still rejects
  `indexed_stack_access`; the resolver docstring in `certcheck/checker.py` documents this
  (docstring-only edit; no transfer/folding semantic change). Fixture `TEXT_SPAN` stays 0x800
  (12 certified functions mir 0..11 + 7 probes mir 12..18; more functions will eventually
  require growing the text segment). Constants remain full-width immediate `mov` only in
  straight-line blocks; any write (full or partial, arithmetic, copies) kills; no copy/ALU/
  `xor-zero` propagation; folded spilled-slot restore matching remains unsupported
  (`unsupported_dynamic`); `_s64` far offsets >= 2^63 behave like directly encoded far offsets.
- Round-4 limits (unchanged behavior otherwise): constants are tracked only from full-width
  immediate `mov` (`B8+rd`/`C7 /0`) and only within a straight-line segment; any write (full or
  partial, including arithmetic and copies) kills the register, and every branch target / call
  / jump / ret / leave clears all constants (calls clear callee-saved constants too); no
  constant propagation through `mov reg,reg`, no arithmetic constant evaluation, no
  `xor reg,reg` zero idiom; no folding of no-base SIB `[index*scale+disp]` stack-derived
  accesses (a provenance index there still rejects `indexed_stack_access`; a constant index
  without a provenance base stays an ordinary non-stack access; a constant SIB base with a
  provenance index still rejects); folded spilled-slot restore matching is not supported (the
  frame-restore/spilled-origin matchers recognize only `StackOp` slot loads/stores, so a
  folded indexed slot reload remains `unsupported_dynamic`); `_s64` represents folded offsets
  as signed 64-bit values, so offsets crossing the 2^63 boundary behave like directly encoded
  far offsets under the existing model (far-above reads allowed, writes reject
  `access_above_entry`, far-below accesses exceed `frame_bound` and reject); pre-existing
  limits unchanged (`enter`/`ret imm16` rejected, escape/provenance straight-line scope,
  per-function window, synthetic fixture).
- Red-team round 9 (2026-12-29, final 708/708 tests green, `work-redteam-round9` onto
  round-9 690): two analyzer/provenance soundness bugs fixed — RT9-1: `F2/F3 0F 2D` (and
  pre-existing transformed RIP loads `F2/F3 0F 2C`, popcnt/lzcnt/tzcnt, crc32, movbe, narrower)
  no longer establish pointer provenance; `Instr.raw_load` restricts analyzer `prov` to plain
  64-bit mov RIP loads; RT9-2: `prov` popped via shared `_written_gprs(ins)` every instruction
  so GPR destination writes kill stale provenance; `tests/test_redteam_round9.py` 18 cases;
  ET_EXEC/SSE adversarial audit found no unsound accepts; open: checker-side register-indirect
  targets remain an L2 obligation (hand-written cert may claim targets; baseline contract),
  section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry
  unaligned/last-byte allowed but analysis requires decodable regions, script untested on
  Linux; fixture hashes unchanged.
- Round-10 self red-team notes and limits (2026-12-30, `work-checker27`): **751/751 tests
  green** with no skips (708 integrated round-9 baseline unchanged incl. `test_certcheck.py`
  sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035` + 43 new in
  `tests/test_round10_decoder.py`; fixtures/plans byte-identical: rattle ELF
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` / plan
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`, backend ELF
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` / plan
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`). New forms: rotate
  rol/ror (`C0/C1/D0/D1/D2/D3 /0 /1`, byte/16/32/64 incl. `66`; rcl/rcr `/2 /3` rejected;
  16-bit `66` shifts `/4-/7` still `unsupported_instr`), F7 `/4-/7` one-operand 32/64-bit
  register const metadata and exact rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76`
  (width-16 read-class memory / Neutral) and `66 0F 71-73` grouped imm8 shifts (XMM-only,
  imm8 consumed). Self red-team findings fixed before delivery: (RT10-1) initial by-CL
  rotate branch keyed on `D2` (byte) instead of `D3` (32/64), leaving 32/64 rotate by CL
  unfolded; fixed and covered by metadata/fold tests. (RT10-2) initial F7 rsp/rbp rejection
  also caught ext `/0 /1` TEST forms (`66 F7 C4 imm16`); restricted to `/4-/7` ext. (RT10-3)
  byte F6 `/4-/7` REX `spl/bpl` operand now rejects `unsupported_operand` while no-REX
  high-byte `ah/ch/dh/bh` stays accepted and REX.B-extended r12b/r13b decodes. (RT10-4)
  16-bit rotate to `rsp` now classifies `NonConstRsp/partial_rsp` (was
  `alu_rsp_reg`). Regression tests also cover alias sources (`mul edx`,
  `div edx`), wide tracked operands low-32 reads, 66+REX.W 64-bit mul, CL low-byte/width
  masking, quotient-overflow and divide-zero drop+kills, and partial-width kill-only.
  Remaining limits: 8/16-bit partial-width const folding (frozen kill tests), by-CL shifts
  `D2/D3 /4-/7`, `xchg` constant swap, 66-prefixed shifts stay kill-only; memory mul/div and
  16/8-bit one-operand ops kill rax/rdx without folding; no XMM value/provenance tracking;
  packed-integer SSE forms outside `66 0F 60-6D/74-76/71-73` remain rejected; rotate/mul/div
  flag effects not modeled (flags are outside the stack-cert model as before).
- Round-10b/10c/10d integrated notes and limits (2026-12-30, HEAD `e54370b`): **838/838 tests
  green** with no skips (806 tree incl. round 10 + red-team round 10 + red-team round 10b +
  red-team round 10c + 32 new in `tests/test_redteam_round10d.py`; `tests/test_certcheck.py`
  unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`;
  fixtures/plans byte-identical). Round-10d fixes: atomic ADC/SBB/XADD/CMPXCHG source taint and
  rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint propagation; GPR<->XMM and
  float-convert taint laundering (resolver `stack_tainted` guard); matched `mov rsp,reg`
  restore depth from source provenance; dropped rbp/rsp pointer copies kept tainted;
  LEAVE preserves active/tainted registers; literal rbp SIB/LEA index flagged; identity
  ALU/rotate/bswap operations on active provenance treated as zero adjustments. Three stale
  unsound expectations updated (`tests/test_pointer_arith.py`,
  `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`). Remaining limits:
  baseline non-identity arithmetic on an active-provenance destination still ends provenance
  with the result treated as non-stack (`test_pointer_arith.py` documented expectation);
  calls, jumps/rets and incoming branch targets clear active/tainted/slot state;
  matched restores through a spilled slot still leave resolver `depth=None` (protected by
  store-time `stack_tainted`); `xchg`/`xadd`/`cmpxchg` with active-provenance destination and
  clean source remain under the same baseline policy; taint preservation is conservative
  (may false-reject clean shapes); `movzx`/`movsx`/`movsxd`/32-bit overwrites drop taint;
  `slot_ranges` grows monotonically within a straight-line segment; `rbp_depth` cleared on
  rbp writes/targets/calls/jumps/rets/Leave; RT10 `CallInd`/`JmpInd` `mem_other` L2 baseline;
  RT10-9 legacy `-disp >= 4096` probe drop; 32-bit `lea dest,[active+index]` policy;
  cap-blocked L2Sim routes; no Linux host.
- Round-9 integrated notes and limits (2026-12-29, `work-integrate3`): 708/708 tests green
  with no skips (current 659 round-8 tree incl. red-team round-8 fixes + 12
  `test_elf_exec_static.py` + 19 `test_round9_decoder.py` + 18 `test_redteam_round9.py`; `tests/test_certcheck.py`
  unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`;
  rattle ELF/plan and backend ELF/plan hashes unchanged: rattle
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` /
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`, backend
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` /
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`). Round-9 decode
  additions (applied onto the 659 `decode.py`, preserving red-team round-8 fixes): packed
  ps/pd float arithmetic `0F 58/59/5C/5E/51` (bare ps / 66 pd, read width 16), `0F 5A`
  (bare cvtps2pd width 8, 66 cvtpd2ps width 16), packed bitwise logical `0F 54/55/56/57`
  and `66 0F DB/DF/EB/EF` (read width 16; bare MMX rejected), comiss/comisd `0F 2F`/`66`
  (read width 4/8), rounded float-to-GPR `F2/F3 0F 2D` merged into the existing 0F 2C path
  (GPR dest kill, rsp -> NonConstRsp, rbp -> OtherRbpWrite via `_other_rbp_mem` with read
  metadata). Red-team round-8 fixes retained: register-offset memory bit-test
  `0F A3/AB/BB` rejected `unsupported_operand`; `_other_rbp_mem` metadata on all
  OtherRbpWrite memory paths; VEX `mulx` destination-rbp/rsp `extra_writes` (plus
  `writes_rbp` on StackOp); checker/analyzer OtherRbpWrite access resolution/accounting;
  `tests/test_redteam_round8.py` 25 cases. Round-9 limits: no XMM value/provenance
  tracking (XMM registers ignored; only memory operands/stack bounds modeled);
  cvtsd2si/cvtss2si value not propagated, only GPR destination kill; no store-side packed
  forms (read-only memory); exact memory read widths 4/8/16 but no cache-line crossing;
  stack-base+index operands still reject `unsupported_operand`; indexed lea-provenance
  rejects `indexed_stack_access`; x87/MMX, `0F 12/13`, shuffles, packed-integer
  arithmetic, most SSE3/SSSE3/SSE4, EVEX/unknown AVX remain rejected. ET_EXEC/E7 limits as
  in the ELF type policy section below (no Linux host; E7 script statically checked only;
  synthetic fixtures only; section SHT_RELA/IRELATIVE and `.got`/`.got.plt` not modeled for
  ET_EXEC).
- Red-team round-8 fixes (2026-12-29, preserved from 659 baseline): 659/659 tests green
  (634 + 25 `tests/test_redteam_round8.py`). Fixes: `0F A3/AB/BB` memory bit-test with
  register bit offset rejects `unsupported_operand` (imm8 `0F BA /4-/7` stays modeled);
  `_other_rbp_mem` preserves base/disp/width/read/write/index metadata on all OtherRbpWrite
  memory paths (mov/movzx/movsx/movsxd, ALU, imul, cmov, bsf/bsr, xchg/xadd, float-to-GPR
  legacy/VEX, mulx) with checker `_resolve_lea_accesses` and analyzer accounting; VEX
  `mulx` destination-rbp/rsp keeps `extra_writes=(high, low)` and `writes_rbp` on StackOp.
  Remaining limits: `0F A3/AB/BB` memory forms conservatively rejected even with constant
  bit-offset; broadened OtherRbpWrite metadata may reject code loading/storing through
  lea-derived pointers into rbp (intentional); `mulx` rsp destination still
  `NonConstRsp` (not modeled as dynamic stack change).
- Round-8 integrated notes and limits (2026-12-29, `work-integrate2`): 634/634 tests green
  with no skips (533 round-7 integrated baseline + red-team fixes already in baseline
  (581) + 22 `test_constprop_round8.py` + 21 `test_round8_decoder.py` + 10
  `test_fuzz_round8.py`; `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`;
  `backend_forms_pie.*` unchanged ELF sha256
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`, plan sha256
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`). Combined round-8
  const/decoder additions: and/or/xor (81/83 /1 /4 /6, accumulator 0D/25/35, reg-reg
  09/21/23/31/33), not/neg (F7 /2 /3), imul r,r/m,imm (69/6B signed imm8/imm32) and
  imul r,r/m (0F AF), bare 0F BC/BD bsf/bsr, 0F BA /4-/7 bt*, accumulator ALU forms,
  F3 0F 7E / 66 0F D6 movq, prefetch read-class width-1 metadata. Soundness: bitwise exact
  modulo width (32-bit zero-extend); neg exact modulo width except min-int drops to unknown;
  imul signed with overflow drops to unknown then masks/zero-extends; `not`/`neg`/`imul`
  only track pure register w=4/8 forms, so unknown-source uses still kill constants;
  conditional cmov/bsf/bsr/setcc only kill destinations; decoder write-kill semantics are
  never weakened by const propagation (a `not`/`neg` of a known constant now propagates
  exactly; tests asserting old kill behavior were switched to unknown-source killers).
  Red-team fixes retained: 32-bit stack-base lea not stack provenance; high-byte
  canonicalization; page-granular multi-RELRO rejection. Combined fixture: 15 certified
  mir 0..14 (phi 64,24,72,40,40,48,56,4104,40,40,32,80,72,72,72) + 9 probes mir 15..23,
  text span 0xA00, rattle ELF sha256
  `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan (1681 B) sha256
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`. Limits: still
  straight-line intra-block constants; 8/16-bit bitwise/not/neg/imul and all 66 forms
  untracked; by-CL shifts, rotate, xchg, one-operand mul/imul, division untracked;
  memory/spill constants never tracked; imul signed-overflow and neg min-int conservative
  drops; opcode `0B` not added; no XMM state tracking; prefetch approximated 1 byte;
  synthetic fixture only; fuzz is deterministic seeded sampling, not exhaustive; manifest
  tamper sampling 30 positions.
- Round-7 integrated notes and limits (unchanged behavior otherwise): 533/533 tests green
  with no skips (433 checker20 baseline + 32 constprop round 7 + 38 ELF shapes + 22 hardening
  round 7 + 8 tooling round 7; `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
  Constprop additions: constant-address `lea` (`[base+disp]`, `[base+index*scale+disp]`,
  no-base `[index*scale+disp]` over known GPR base/index constants; `const_index`/`const_scale`
  fields), `movzx`/`movsx` (`0F B6/B7/BE/BF`) and REX.W `movsxd` (`63`) from register
  constants, `sar` on non-negative bit patterns and `sal` (`C1/D1 /6`, `/7`) / `shl`/`shr`
  with exact width rules; arithmetic-wrap/underflow/index*scale-overflow/shifted-out-bit
  cases and unknown/high-byte/memory/stack-pointer movx sources drop to unknown. Fixture now
  13 certified functions mir 0..12 + 8 probes mir 13..20: mir 12 `const_prop_chain` @0x1680
  phi 72, probe mir 20 `wrap_const_index_probe` @0x1760 rejects `indexed_stack_access` at
  0x1771; rattle ELF sha256 `d0f268a8c548dd8bdcce5255e52b4cabc1d09c09ab5d42ebba058b680066709f`,
  plan (1466 B) sha256 `3f3a148d80a1bdb23f94e2ae7efdbaffeb8a6f257b94758c13a44cf899d16463`.
  ELF shape additions: validated `.data.rel.ro`/`.data.rel.ro.local` jump-table slots, explicit
  dynamic-tag policy, `.symtab`/`.dynsym` STT_FUNC symbol discovery (`symbols` job form /
  `discover_functions`), PT_LOAD alignment validation; existing fixture hashes unchanged except
  rattle (round 7 extension). Hardening additions: folded const-index spilled-slot restore
  matching, component-wise rbp widening snapping, manifest canonical key-order and
  functions/analyzer-vs-certificate verification, verdict accepted/code consistency,
  non-empty/ascending-function manifest rules. Round-7 limits: constants only within a single
  straight-line segment (cleared at incoming branch targets, calls/jumps/rets and `leave`); no
  constant tracking through memory/spills or multi-register ALU; 16-bit `66`-prefixed
  partial-write forms and 8-bit/by-CL/rotate shifts stay untracked and kill; `sar` on
  sign-bit-set patterns unknown; lea RIP-relative/absolute not folded; hardware shift-count
  masking unknown; folded spilled-slot restore matching now accepts constant-index folded
  slot store/reload via shared lea resolver but still requires same straight-line constant
  index, width 8, same register and in-block stack-pointer origin; `.data.rel.ro` not accepted
  as a `ro_bytes` dynamic-witness source; dynamically linked PIE (`DT_NEEDED`), `PT_INTERP`,
  writable+exec PT_LOAD, `DT_TEXTREL`, nonzero init/fini code/arrays remain rejected; symbol
  discovery needs valid section headers and strict symtab/dynsym; `p_align` < 4096 still
  requires 4096 congruence.
- Round-7 / E7 notes and limits (checker20 standalone; integrated above): 433/433 tests (424
  existing unchanged + 9 new in `tests/test_e7_backend_forms.py`; 3 script tests skipped on
  this host). Host probe (2026-12-29, Windows NT 10.0.26200.0, AMD64, Python 3.13.14):
  `wsl -l -v` => "Windows Subsystem for Linux has no installed distributions. You can
  resolve this by installing a distribution with the instructions below: Use 'wsl.exe
  --list --online' to list available distributions and 'wsl.exe --install <Distro>' to
  install." (exit -1); `gcc`/`clang`/`cc`/`ld`/`sh`/`py` NOT FOUND; `bash` resolves to
  `C:\WINDOWS\system32\bash.exe` but `bash --version` prints the same "no installed
  distributions" stub output (exit 1); `python3` resolves to the WindowsApps python
  launcher alias. No real x86-64 ELF build can be attempted on this machine; the E7 script
  was not executed on Linux. Remaining limits: `backend_forms_pie` is synthetic (byte-built,
  not a compiler output), covers only the listed decoder forms; the E7 script's C target
  (`{4,5,6}` compound literal, call alignment, CRT symbols) and its `nm` regex allowlist may
  need adjustment once actually run on a Linux host; no real gcc/clang/CRT ELF has been
  analyzed; `certcheck/` untouched in round 7 (no bug found).
- Round-2 limits (unchanged behavior otherwise): the P2 window is per-function — the callee's
  frame is not composed into the caller's `w_max` (covered by `frame_bound`/call-stack budget/
  table agreement); indirect calls still need resolvable targets; `clflush` is modeled as a
  1-byte read (real cache-line granularity/neighbour crossing not represented); `clflushopt`/
  `clwb` and other cache-management forms stay `unsupported_instr`; fences decode only as bare
  exact encodings (redundant REX prefixes reject); the fixture is synthetic only (mir 15/16
  cover one indexed shape and one escape-store shape), and escape/provenance rules remain
  straight-line-segment scoped.
