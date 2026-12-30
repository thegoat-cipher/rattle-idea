# Closing the Escape Hatch

### Stack-bounded total correctness from contracts to machine code

Research working set for **Phase 3 / RQ1** in [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed verified systems language.

This repository is a design, proof-planning and M1-spike repository, not a full implementation.
Everything here is checked against the Rattle tree at commit `3237c14` (commit dated
2026-12-17; notes checked 2026-12-20); proposed definitions and lemmas are marked
**[proposed]** and unresolved points **[check]**. A partial M1 toy AnTT library now exists
and has been checked under AnTT ([`m1/rattle/logic/stack/`](m1/rattle/logic/stack/)) at
**1915 declarations in 41 modules** (round 0: 180; round 1: 220; partial round-2 baseline:
239; round 2: 279; round 3: 457; then L3 507, L2Sim 561, Replay 640, HasRes 729, Theorem1 16
+ Theorem1Closed 14 + Theorem1L3 7 → 753; then ToyProgram 35 + L2SimInhabit 47 → 835;
InToyFix 60 → 895; KeepBE 89 + Replay +6 + HasRes +1 + Theorem1Closed −2 → 989; then
ConcreteT1 87 → 1076; InToyFix 60 → 62 + PortR 171 → 1249; Vacuity 92 → 1341; then PortR2
124 → 1465; then LeafClose 80 → 1545; then ResourcesInst 17 → 1562; then L3Closure 49 →
1611; then P03Concrete 83 → 1694; then ResourcesInst +7 (17 → 24: `P1_model`/`P2_model`/
`P3_model`/`rowP0_model`–`rowP3_model`) → 1701; then H1Link.antt 33 (new module, `Lib` adds
`pub mod H1Link`) → 1734; then ResourcesInst.antt +1 (24 → 25: `P2_universal_model`) → 1735;
then ResK.antt 43 (new module, `Lib` adds `pub mod ResK`) → 1778; then H1StepMatch.antt 8 +
L2SimHalting.antt 17 (two new modules, `Lib` adds both) → 1803 at 31 modules; then
H1StepMatch.antt 9 (+`StepBMatchPossible`) and H1StepSound.antt 2 (new module, `Lib` adds
`pub mod H1StepSound`) → 1806 at 32 modules; then ResKModel.antt 14, ResKReplay.antt 5,
ResKLeaf.antt 1, L2SimBridge.antt 5, L2SimValidR.antt 1 and L2SimValidRLeaf.antt 1 (six new
modules, +27 declarations, `Lib` adds six `pub mod` lines) → **1833 at 38 modules**; then
TableWitness.antt 18 (new module, `Lib` adds `pub mod TableWitness`) → **1851 at 39
modules**; then LeafK.antt 25 (new module, `Lib` adds `pub mod LeafK`, 39 exports + `Lib` = 40
modules; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5) → **1876 at 40
modules**; then misc2 +9 (Term 70 → 75, L3Closure 49 → 52, H1Link 33 → 34; no new module,
`Lib.antt` unchanged) → **1885 at 40 modules**; then L2SimBudget.antt 2 (new module,
`Lib` adds `pub mod L2SimBudget` → 40 `pub mod` exports + `Lib` = 41 modules; visibility-only
`pub` mark on `L2SimBridge.brMirCallsStep`) → **1887 at 41 modules**; then 2026-12-29 additions
(all merged, verified): `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K` arbitrary-claim
constructor `(p)(main)(K)(B)(exec) → Handshake_code exec B → NoResidualAbort K p → KZeroOK K →
((tr) → MayHaveTrace p (main_call main) tr → K.always (calls_in tr)) → ((o)(tr) → MayEnd p
(main_call main) o tr → (o ≡ returned ret0v) ⊎ (tr ≡ [])) → MeetsClaim_I+ p main K B exec` and
`l3cMeetsClaim_always` projection; `l3cMeetsClaim_gen` unchanged); `LeafK` +1 (25 → 26:
`theorem1_leaf_K_erun_ok`); `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit` successful retry of
the earlier blocked route as cheaper direct tuple proof `(n, credit, hp)`), then proof6 adds
`AllowSoundSt_calls_used` (35 → 36: `(B) → {st st'} → {w} → st.used + w ≡ st'.used →
st.used + w ≤ B → AllowSoundSt B st → AllowSoundSt B st'`, the transfer rule for
`AllowSoundSt` across a call's stack-credit increment using `AllowSoundSt_calls` +
`AllowSoundSt_used`; report `research/proof6-2026-12-29.md`); `Term` visibility-only `pub`
marks on `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (0 new declarations, P2
termination exportable); `P03Concrete` +13 (83 → 96: formal blocker package for old
`codeP0`/`codeP1`–`codeP3` — top-level `toyA_call_const`, `codeP1_zero_shape`,
`codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`,
`codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`; section-private
`res_root_not_fault`, `res_at_call_next`; public `res_no_fault`, `res_no_handled_call`;
visibility-only `pub` on `pc_no_toyA_at_call`, and proof6 adds visibility-only pub on
`p0_not_intoy_nil` — old `codeP1`–`codeP3` structurally impossible to realize with concrete
MIR `Program` (extra `frame` wrapper + handled-call continuation + `Res` cannot derive
fault), P0 still blocked by `p0_not_intoy_nil`, `puInToy` non-empty `OneU8`
`InToyR`/`pu_keep_R` all `B`/`puHasRes` remains); `L2SimBridge` +1 (5 → 6:
`flatCallBudget_of_succ`, successor-state flat call-budget extraction using public
`Check.valid_used`, earlier blocked route now lands; visibility-only `pub` marks
`StackMachine.project_step`/`StackMachine.stepB_erased`/`StackMachine.project_run`/
`Replay.call_over_budget_rejected`/`Check.toy_pc`/`Check.toy_used`/`Check.valid_used`;
failed/reverted `L2SimBudget.project_calls_callFits` — `memory allocation of 4718592 bytes
failed`, peak 18429.4 MB, reverted byte-for-byte; still open: general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`,
`cdStepLeLive`/`cdStepLe`/`cdMoveLe`/`flatCallBudget_callRun` (cap blocked), `project_step` pub
mark now done) → **1906 at 41 modules** (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41); then 2026-12-30 `sw-lemmas` adds 3 public lemmas (`L2SimBridge` 6 → 8: `callFitsState_calls` elimination and `callFitsState_calls_of_le` introduction for `CallFitsState` at a canonical direct call step; `H1Link` 36 → 37: `AllowSoundSt_credit` projecting `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`; report `research/sw-lemmas-2026-12-30.md`) → **1909 at 41 modules**; then 2026-12-30 `sw-lemmas2` adds 3 public lemmas (`H1Link` 37 → 38: `AllowSoundSt_used_credit` transporting the credit equation along `st.used ≡ st'.used`; `H1StepSound` 2 → 4: `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` projecting the post-step credit equation; report `research/sw-lemmas2-2026-12-30.md`) → **1912 at 41 modules** (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41); then 2026-12-30 `sw-lemmas3` adds 3 public lemmas (`H1Link` 38 → 39: `AllowSoundSt_calls_credit` projecting `(n : ℕ) × ((st.used + w) + n ≡ B)` after a guarded spend; `H1StepSound` 4 → 6: `stepMatch_used_le`/`stepBMatch_used_le` post-step `st'.used ≤ B` bounds; report `research/sw-lemmas3-2026-12-30.md`) → **1915 at 41 modules** (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41; per-module `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8);
trimmed at `2f972ab` (890 unused import names in 29 files, `use` lines only, 0 declaration
changes, 0 warnings); canonical wrapper check on `rattle-src` exit 0, 41 modules / 1915
declarations admitted, 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings,
peak process/job **18431.2 MB** at the 18.0 GB cap; verified at HEAD `e54370b` (library
`942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on
`522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on
`25465b6` on `d5b4e30` on `ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`),
docs/artifact at `e54370b`, 2026-12-30;

New since the `docs-1906-round9` reconciliation (HEAD `e54370b`, library 1915/41 at `942249a`): `research/sw-lemmas-2026-12-30.md` adds 3 public lemmas → 1909 (`L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le`; `H1Link` 36 → 37 `AllowSoundSt_credit`); `research/sw-lemmas2-2026-12-30.md` adds 3 public lemmas → 1912 (`H1Link` 37 → 38 `AllowSoundSt_used_credit`; `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit`); then `research/sw-lemmas3-2026-12-30.md` adds 3 public lemmas → 1915 (`H1Link` 38 → 39 `AllowSoundSt_calls_credit`; `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le`), per-module `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; cert-checker round 10 (`research/checker-round10-2026-12-30.md`, +43 `tests/test_round10_decoder.py`: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups) → 751; red-team round 10 + integration (`research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, 9 soundness bug classes fixed RT10-1..RT10-9, +22 `tests/test_redteam_round10.py`) → 773; red-team round 10b (`research/redteam-round10b-2026-12-30.md`, 4 soundness bug classes fixed, +15 `tests/test_redteam_round10b.py`, one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`) → 788; red-team round 10c (`research/redteam-round10c-2026-12-30.md`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; +18 `tests/test_redteam_round10c.py`) → **838/838 tests, OK, no skips** (then red-team round 10d, `research/redteam-round10d-2026-12-30.md`, +32 `tests/test_redteam_round10d.py`, 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`); canonical wrapper check exit 0, 41 modules / 1915 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak process/job **18431.2 MB** at the 18.0 GB cap; eval 125 rows (69 pass / 0 fail / 56 blocked), E7-SUITE 838, tests_sha256=309f881f86bc, results sha256 `d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c`, manifest `8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8`, manifest.yaml `3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456`; artifact refreshed to `M1-toy-partial-1915` (**282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**, `RESULT: PASS`); budget 27/27 unchanged; no Linux host (runtime/real-ELF stay blocked, E11-TABLETOP stays blocked).

The 2026-12-29 batch increments the cert-checker from 424 to **708/708 tests, OK, no skips**
(pure Python reference model; `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): 424 baseline + 9 E7
(`tests/test_e7_backend_forms.py`, 433) + 32 constprop round 7 (`tests/test_constprop_round7.py`:
decoder `const_op` metadata for `lea` — `const_index`/`const_scale`, `movzx`/`movsx` 0F B6/B7/BE/BF,
REX.W `movsxd` 63, `sal`/`sar` C1/D1 /6 /7; checker `_const_result` exact `lea` folding/overflow
rules, movx mask/sign-extend, `sar` non-negative only, `shl`/`sal` no shifted-out bits, count <
width; 16-bit `66` forms left untracked/kill; 2 stale sar kill expectations updated) + 38
real-ELF shapes (`tests/test_round7_elf_shapes.py`: optional section parser, validated
`.data.rel.ro`/`.data.rel.ro.local` pointer slots, explicit dynamic tag policy, `.symtab`/`.dynsym`
STT_FUNC `function_symbols` discovery + job `symbols` form, PT_LOAD `p_align` and congruence,
shared `ElfImage.pointer_slot`) + 30 hardening round 7 (22 in
`tests/test_hardening_round7.py` + 8 in `tests/test_tooling.py`: folded const-index spilled-slot
restore matching, component-wise rbp widening snapping, manifest canonical key-order/cross-check/
verdict consistency, reject-code AST audit) = 533; + 19 red-team constprop
(`tests/test_redteam_constprop.py`) + 29 red-team ELF (`tests/test_redteam_elf_shapes.py`) =
581; + 22 constprop round 8 (`tests/test_constprop_round8.py`) + 21 decoder round 8
(`tests/test_round8_decoder.py`) + 10 fuzz round 8 (`tests/test_fuzz_round8.py`) = 708; + 43 round 10 (`tests/test_round10_decoder.py`) = 751; + 22 red-team round 10 (`tests/test_redteam_round10.py`) = 773; + 15 red-team round 10b (`tests/test_redteam_round10b.py`) = 788; + 18 red-team round 10c (`tests/test_redteam_round10c.py`) = 806. Round 10 (2026-12-30, `research/checker-round10-2026-12-30.md`, +43 in `tests/test_round10_decoder.py`): rol/ror constprop (imm8/by-1/by-CL masked counts), F7 /4-/7 32/64-bit one-operand mul/imul/div/idiv exact rax/rdx folding with overflow/divide-zero drops, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups. Red-team round 10 + integration (2026-12-30, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, +22 in `tests/test_redteam_round10.py`): 9 soundness bug classes fixed RT10-1..RT10-9 (REX.B mod=0 rm=5 r13 memory; push/pop lea-derived bases; lea provenance propagation + dynamic-index reject; OtherRbpWrite extra_writes in restore/spill matchers; direct/RMW stack_ptr_escape stores; stack spill/reload + push/pop pointer taint; DynEntry rodata witness only plain mov rsp/esp RIP loads; P2 rbp window interval fallback; P3 probe drop on rbp restore), then red-team round 10b (`research/redteam-round10b-2026-12-30.md`, +15 in `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed: xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint; one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`), then red-team round 10c (`research/redteam-round10c-2026-12-30.md`, +18 in `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation), then red-team round 10d (`research/redteam-round10d-2026-12-30.md`, +32 in `tests/test_redteam_round10d.py`, 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`) → **838/838 tests, OK, no skips**.
New since the `docs-1906` reconciliation (all at HEAD `393189d`, library unchanged 41/1906): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 `tests/test_redteam_round8.py`) rejects register-bit-offset memory BT/BTS/BTC (`0F A3/AB/BB` mod!=3) as `unsupported_operand` (address is base+disp+(offset/width)*width) and keeps imm8 `0F BA` CPU-verified sound; OtherRbpWrite memory metadata is preserved and checked in decoder/checker/analyzer for rbp-destination loads/rmw/VEX/round-8 forms (`mov rbp,[mem]`, cmovcc/imul/bsf/bsr/movzx/movsx/movsxd/mov bpl/xchg/xadd/VEX); VEX `mulx` rbp/rsp destinations preserve `extra_writes`; static ET_EXEC + E7 script (`research/checker-elf-exec-2026-12-29.md`, +12 `tests/test_elf_exec_static.py`) accepts strict static non-PIE ET_EXEC only when no PT_INTERP, no PT_DYNAMIC, and `e_entry` lies inside executable PT_LOAD file bytes (ET_DYN policy and structural rejects unchanged), and `scripts/e7_real_elf_prepare.sh` uses static-only policy (first `-fPIE -pie -static-pie`, fallback `-fno-pie -no-pie -static`, else exit 2 with static-ELF failure; deterministic job/emit/verify/verify-manifest/cmp flow unchanged; static-tested only, host still has no WSL distro/gcc/nm); round 9 decoder SSE coverage (`research/checker-round9-decoder-2026-12-29.md`, `research/checker-round9-2026-12-29.md`, +19 `tests/test_round9_decoder.py`) adds legacy non-VEX read-class or XMM-only forms: packed float arithmetic `0F 58/59/5C/5E/51` bare(ps)/66(pd) width 16, converts `0F 5A` bare cvtps2pd width 8 / `66` cvtpd2ps width 16 (F2/F3 scalar unchanged 8/4), packed logical `0F 54/55/56/57` bare/66 and `66 0F DB/DF/EB/EF` pand/pandn/por/pxor (bare MMX rejected), `0F 2F`/`66 0F 2F` comiss/comisd width 4/8 with existing `0F 2E`, and F2/F3 `0F 2D` rounded float->GPR merged with the existing `0F 2C` path (GPR dest kill, rsp NonConstRsp, rbp OtherRbpWrite, read width 8/4); limits: no XMM state tracking, no packed-int arithmetic/shuffles/movlps/movhps/streaming stores, MMX/x87 still rejected; red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 `tests/test_redteam_round9.py`, final 708) fixes two analyzer/provenance soundness bugs: `Instr.raw_load` restricts RIP-relative pointer provenance to plain 64-bit mov loads (transformed RIP loads F2/F3 0F 2C/2D, popcnt family, crc32, movbe, narrower loads kill provenance) and analyzer `prov` is popped via shared `_written_gprs` every instruction (GPR destination writes kill stale provenance); ET_EXEC and SSE adversarial audit found no unsound accepts; open notes: checker-side register-indirect targets remain an L2 obligation (hand-written cert can claim target lists; baseline contract), section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte policy allowed but analysis requires decodable regions, script untested on Linux; fixtures unchanged: rattle elf `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` plan `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d` (15 funcs mir0..14, 9 probes 15..23, text span 0xA00), backend elf `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` plan `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`. Red-team fixes (reports `research/redteam-constprop-2026-12-29.md`,
`research/redteam-elf-2026-12-29.md`): 32-bit stack-base `lea eax/esp/ebp,[rsp/rbp+...]` no longer
modeled as 64-bit stack address/provenance (`Neutral`/`NonConstRsp`/`OtherRbpWrite`); high-byte
regs `ah`/`ch`/`dh`/`bh` canonicalized for 8A loads, 88/8A stores and byte ALU memory-source
(partial writes kill real canonical GPR); ELF `PT_GNU_RELRO` must cover section pages at page
granularity with every RELRO segment covering (glibc `ALIGN_DOWN` end, last-RELRO semantics), and
page-overlapping `PT_LOAD` segments rejected. Round 8 integrated (report
`research/checker-round8-2026-12-29.md`): constprop bitwise and/or/xor (81/83 /1 /4 /6,
accumulators 0D/25/35, reg-reg 09/21/23/31/33), not/neg F7 /2 /3 exact width, imul3 69/6B and
imul2 0F AF signed with overflow/min-int drops; decoder forms cmovcc/setcc write-kill, bsf/bsr
0F BC/BD, bt* 0F BA /4-/7, prefetch read-class width-1, accumulator-immediate ALU forms,
F3 0F 7E / 66 0F D6 movq, imul-imm rbp StackOp; deterministic fuzz suite; combined synthetic
fixture `tests/fixtures_elf/rattle_shapes_pie.elf` sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` (16384 B, text span 0xA00,
15 certified functions mir 0..14 incl. 13 `bitwise_const_chain` @0x16C0 phi 72 and
14 `backend_ops_round8` @0x1780 phi 72 + 9 probes mir 15..23 incl. 23 `imul_overflow_probe`
@0x1800→0x1811), plan `rattle_shapes_pie.plan.json` sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d` (1681 B); E7 prep report
`research/checker-e7-prep-2026-12-29.md` adds `scripts/e7_real_elf_prepare.sh` (Linux
x86_64-only), backend fixture `tests/fixtures_elf/backend_forms_pie.elf` sha256
`78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` (16384 B, 7 certified mir
0..6) + plan sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`, and 9
tests in `tests/test_e7_backend_forms.py`; host probe: no WSL distro, no gcc/clang/nm, bash is
the WSL stub; real-ELF script static-tested only. Limits: straight-line only; 8/16-bit
bitwise/not/neg/imul and 66 forms untracked; by-CL shifts/rotate/xchg/one-operand mul/div
untracked; memory/spill constants never tracked; imul signed-overflow and neg min-int drop;
opcode 0B not in decoder; no XMM state/provenance/const tracking; prefetch approximated 1-byte
read; cmov/bsf/bsr/setcc only kill destinations; fixture synthetic; fuzz deterministic sampling;
real-ELF Linux host still unavailable. Eval refresh: 125 rows = 69 pass / 0 fail / 56
blocked; `run_eval.py` E7-SUITE expects `Ran 838 tests, OK (exit 0)` and `n == 838`, inputs
`tests_sha256=309f881f86bc`; results sha256
`d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c`, manifest sha256
`8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8`, manifest.yaml sha256
`3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456`; artifact refreshed to
`M1-toy-partial-1915` (41 modules / 1915 declarations, 838 cert tests, **282 checksum entries
now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**, `RESULT: PASS`). Reports:
`research/leafk2-2026-12-29.md`, `research/h1link2-2026-12-29.md`,
`research/aux-p2-2026-12-29.md`, `research/p03-realizability-2026-12-29.md`,
`research/l2sim4-2026-12-29.md`, `research/proof6-2026-12-29.md`,
`research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`,
`research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`,
`research/checker-e7-prep-2026-12-29.md`, `research/docs-1906-2026-12-29.md`, `research/redteam-round8-2026-12-29.md`, `research/checker-elf-exec-2026-12-29.md`, `research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, `research/redteam-round9-2026-12-29.md`, `research/docs-1906-round9-2026-12-29.md`, `research/sw-lemmas-2026-12-30.md`, `research/sw-lemmas2-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md`, `research/docs-1909-2026-12-30.md`, `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-838-2026-12-30.md`.

The 2026-12-26 third batch (library commit `ff924d5` on `fa9c8f9`) adds six new modules:
`ResKModel.antt` (14: `K_unit`/`k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`,
`leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`,
`leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`, and the four `modelT`
threshold negatives), `ResKReplay.antt` (5: old-step arbitrary-`K` `Keep_BE_R_old`,
`has_res_old_BE_K`, `has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R`;
old-step `RunBE` only, arbitrary `Keep_BE_R` stays false), `ResKLeaf.antt` (1:
`lcLeafReplay_unit` for `K_unit`), `L2SimBridge.antt` (5: `FlatCallBudget`/
`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/`flat_run_indirect_call_fits`
under explicit flat call-budget guards; guard derivation from a run reverted at the 18 GiB
cap), `L2SimValidR.antt` (1: `valid_sound_to_no_stack_fault_R`, `InToyR` B4 port) and
`L2SimValidRLeaf.antt` (1: `leaf_valid_sound_to_no_stack_fault_R`), with visibility-only `pub`
marks in `ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in `Lib.antt`
(774 bytes / 42 lines / 37 `pub mod` exports; 37 + `Lib` = 38 modules). The same commit
hardens `prototype/cert-checker` 97 → **125 tests** (`tests/test_rattle_frame.py` 16 cases,
`tests/test_analyzer_jumptable_probes.py` 12 cases, updated frozen assertions: Rattle frame
shape `LeaStackAddr`/non-VEX `movaps`/above-entry callee-saved frame saves/protected return
slot `[0,8)`/matched `mov rsp,reg` restores/analyzer rbp intervals, analyzer intra-function
jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit probe witnesses
for matched restore drops >= 4096; `ud2`/`syscall` explicit runtime-only rejections) and
refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` 125;
results sha256 `febaa63b133f37ca1f568fd1188230c163978ddf38c17d4095133900785f3f0f`, manifest
sha256 `ac09c46cea1294e7b660a78c53f903c6a760f1cd4d307d70f3f970461cd1158a`); the artifact
package is refreshed to 1833/38 (`M1-toy-partial-1833`, 38 modules / 1833 declarations, 125
cert tests, 175 checksum entries, `RESULT: PASS`). Reports:
`research/reskmodel-2026-12-26.md`, `research/reskreplay-2026-12-26.md`,
`research/reskleaf-2026-12-26.md`, `research/l2sim-generic-2026-12-26.md`,
`research/checker-rattleframe-2026-12-26.md`, `research/checker-analyzer-2026-12-26.md`,
`research/docs-1833-2026-12-26.md`.

The 2026-12-26 fourth batch (commit `061c136` on `9b2bfae` on `ff924d5`) leaves the library
unchanged at **1833 declarations in 38 modules** and advances `prototype/cert-checker`
125 → **145 tests** (`tests/test_frame_restore_provenance.py` 20 cases plus two updated
frozen assertions in `tests/test_certcheck.py`/`tests/test_hardening.py`): decoder 64-bit
`mov GPR,rsp` decodes as `LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` (32-bit
`mov GPR,esp` still `unsupported_operand`; pure stack loads record `StackOp.dest_reg`),
checker spilled stack-pointer restore provenance (`mov [slot],reg ... mov reg,[same slot]
... mov rsp,reg` on a straight-line segment within the 64-instruction lookback with exact
static rsp drift and strict rejects), and targeted rbp fallbacks (`mov rsp,rbp` from
`mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block `lea rbp,[rsp+d]`/`mov rbp,rsp` when rbp
Top, shared by checker and analyzer). It refreshes the dry-run eval outputs (125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 145 tests, OK (exit 0)` and
`n == 145`; results sha256
`e2057567c5880874c4267aebbb61788aeb5613589b97e2604018e97851d49ba4`, manifest sha256
`1fb8c356a2f616d398f396138a17d25238bfc3af8d18c4b33c48ee26bbcddc47`); the artifact package
is refreshed to 1833/38 (`M1-toy-partial-1833`, 38 modules / 1833 declarations, 145 cert
tests, 178 checksum entries, `RESULT: PASS`). Reports:
`research/checker-restoreprov-2026-12-26.md`, `research/docs-145-2026-12-26.md`.

The 2026-12-26 fifth batch (commit `71713cc` on `d29e743` on `d60dad8`) advances the library
to **1851 declarations in 39 modules** by adding `TableWitness.antt` (18 declarations;
`pub mod TableWitness` in `Lib.antt`, now 795 bytes / 43 lines / 38 exports): the concrete
`for_tables` reserve thread `twTablesSt`, actual `table_exhausts` step `twStep2 : StackStep
leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted
table_overflow) [])`, concrete `twRun : RunB leafProgramT port_zero_w 64 inv0`, `twRuns`,
`twEnds : Ends twRun (aborted table_overflow) []` and `twEndClause` for any `K` — a concrete
non-vacuous witness that `table_exhausts` is inhabited/reachable (generic table-overflow
inevitability/refutation not claimed; local tag lemmas because `ResK`'s
`ending_clause_tableK`/`may_end_as_tableK` remain private; no `Keep_BR`/Theorem1 statement
changed). It advances `prototype/cert-checker` 145 → **168 tests**
(`tests/test_lea_access_and_crossbase.py`, 23 cases; no existing test files changed): decoder
`base_reg`/`extra_writes` and access metadata for non-stack GPR memory forms, GPR-write
provenance invalidation, cross-base spilled restore slots canonicalized via the tracked
in-block rbp-rsp gap and exact static rsp drift, and `LeaStackAddr`-derived stack access
resolution; it refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked;
`E7-SUITE` expected `Ran 168 tests, OK (exit 0)` and `n == 168`; results sha256
`824f6fc624b155f6199dd6918b767f3e414382987eae9e90363888b0ae6f3871`, manifest sha256
`52edc9ab9f93e7615cc74d261702dfc7905a8befef2603f0c14e0fcd09c65c13`); the artifact package
is refreshed to 1851/39 (`M1-toy-partial-1851`, 39 modules / 1851 declarations, 168 cert
tests, 183 checksum entries, `RESULT: PASS`). Reports:
`research/table-witness-2026-12-26.md`, `research/checker-crossbase-lea-2026-12-26.md`,
`research/docs-1851-2026-12-26.md`.

The 2026-12-26 sixth batch (commit `7826f32` on `a908441` on `71713cc`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 168 ? **195 tests** (`tests/test_pointer_arith.py`, 27 cases;
minimal frozen assertions updated in `tests/test_hardening.py` and
`tests/test_frame_restore_provenance.py`, method counts unchanged; `tests/test_certcheck.py`
unchanged). New rules: 64-bit `mov GPR,rbp` decodes as a `LeaStackAddr(base="rbp", imm=0)`
copy origin (32-bit/16-bit forms still `unsupported_operand`); `Instr` gains
`src_reg`/`arith_op`/`arith_imm`; provenance-preserving pointer arithmetic for provenance
registers (exact 64-bit `add/sub reg,imm` including accumulator `05`/`2D`, `lea reg,[reg+k]`,
`inc/dec reg`, and pure 64-bit `mov reg2,reg` copies) feeds `LeaStackAddr`-derived accesses,
matched frame restores and spilled-slot origins; other writes/unknown arithmetic still
invalidate; rbp Top still rejects `fp_unknown`. It refreshes the dry-run eval outputs (125
rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 195 tests, OK (exit 0)` and
`n == 195`; results sha256
`818d170019e46e694030222a3915363ead2d2b9f895479963890c74d2174d12f`, manifest sha256
`7c99a8565d0ec9ac4e05d3974a22ed751dbc184291dbd20e767efe84ab16f332`). It adds
`research/checker-pointerarith-2026-12-26.md` and the documentary-only
`research/e11-tabletop-2026-12-26.md` (manual mapping of `E11-TABLETOP` and
`E11-H-1`..`E11-H-10` to toy/prototype/doc evidence; not execution evidence, not a pass row;
`E11-TABLETOP` stays blocked; eval rows unchanged); the artifact package is refreshed to
1851/39 (`M1-toy-partial-1851`, 39 modules / 1851 declarations, 195 cert tests, 187 checksum
entries, `RESULT: PASS`). Reports: `research/checker-pointerarith-2026-12-26.md`,
`research/e11-tabletop-2026-12-26.md`, `research/docs-195-2026-12-26.md`.

The 2026-12-26 seventh batch (commit `d5b4e30` on `ed3fd28` on `7826f32`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 195 → **218 tests** (`tests/test_rbp_fallback_ops.py`, 23 cases; one
frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap
fallback; `tests/test_certcheck.py` unchanged, sha256 `b7f8013c143d`). New rules: rbp-Top gap
fallback in checker+analyzer (`_rbp_gap_map` tracks the in-block gap `rbp - rsp` through
`mov rbp,rsp`, `lea rbp,[rsp+d]` and `lea rsp,[rbp+disp]` with exact rsp drift; when claimed
rbp is Top but the gap is known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s,
`call`/`jmp [rbp+disp]`, probe-witness rbp touches, matched restores and rbp-slot spilled
origins resolve via rsp depth `eff = gap + disp`, with P2 window delta `-(gap + disp)`;
unmatched rbp Top still rejects `fp_unknown`), and decoder neutral codegen forms (`xchg`
accumulator 90–97 with REX.B/66/REX.W and `dest_reg`/`extra_writes` metadata, `98`/`99`
cbw/cwde/cdqe and cwd/cdq/cqo GPR-write metadata, `9F` lahf, `9B` wait; `66` allowed on
90–99; bare `F3 90` pause only, REX-prefixed `F3 90` rejected; endbr64 and multi-byte nop
covered by tests; `leave` and privileged/runtime forms still rejected). It refreshes the
dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expected
`Ran 218 tests, OK (exit 0)` and `n == 218`; results sha256
`d0ab4336d8e341740bb66d895350d925727d7a655b19688bdf601b7072ce799b`, manifest sha256
`bac868b68c80702fe12ea75a8de319dd14681c3a7b9dd1a3d700136830772d94`); the artifact package is
refreshed to 1851/39 (`M1-toy-partial-1851`, 39 modules / 1851 declarations, 218 cert tests,
190 checksum entries, `RESULT: PASS`). Reports: `research/checker-rbpfallback-ops-2026-12-26.md`,
`research/docs-218-2026-12-26.md`.

The 2026-12-26 eighth batch (commit `7a793f8` on `25465b6` on `d5b4e30`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 218 → **248 tests** (`tests/test_leave_ripmem.py`, 30 cases; two
frozen `leave` assertions replaced in `tests/test_certcheck.py` by `c8 00 00 00` enter and
`c2 08 00` ret imm16, hash now `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
vs old `b7f8013c...`; one frozen `c9` rejection entry in `tests/test_rbp_fallback_ops.py`
replaced by `c8`). New rules: explicit `Leave` class for `C9` with checker/analyzer transfer
(`rsp := rbp; pop rbp`; under the checker depth convention the new depth is `rbp_depth - 8`,
rbp resets to Top; saved-rbp read bound `rbp_hi + 8`; rbp-Top in-block gap fallback;
non-singleton interval bounds; P2 window drop accounting; P3 explicit probe
requirement/synthesis via `_leave_drop_amount`); RIP-relative/absolute non-branch memory
metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store;
branch RIP handling unchanged); push r/m64 memory (`FF /6`) and pop r/m64 register/memory
(`8F /0`) forms with stack source/destination bounds, red-zone, `fp_unknown` gap fallback,
and spilled-restore matcher abort on memory pop. It refreshes the dry-run eval outputs (125
rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 248 tests, OK (exit 0)` and
`n == 248`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`f9a5cc9c0f4320290cd3331859fdc88d49f473d132ea48c2ec4b6d5675ee4c67`, manifest sha256
`39b1f977a5fb01361f6ab500d8a295fb4017e44177747054106e915d7250d3e3`). Remaining gaps: `enter`
(`C8`) and `ret imm16` rejected, privileged/runtime forms rejected, indexed forms,
non-exact/unknown pointer arithmetic, drift through unknown writes, crude widening, no proved
x86 checker. Reports: `research/checker-leave-ripmem-2026-12-26.md`,
`research/docs-248-2026-12-26.md`. The artifact package is refreshed to 1851/39
(`M1-toy-partial-1851`, 39 modules / 1851 declarations, 248 cert tests, 193 checksum entries,
`RESULT: PASS`).

The 2026-12-27 ninth batch (commit `0034605` on `66ca182`) leaves the library unchanged at
**1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 248 -> **268 tests** (all files new; no existing
`certcheck/` analyzer/decoder/checker file or `tests/test_certcheck.py` changed, sha256 stays
`1ea045d8b83c`): `certcheck/tooling.py` (strict `rq1-stack-cert-job/1` job parser, P2/P3 policy
wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1`
sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`), `certcheck/emit_cli.py`
(`python -m certcheck.emit_cli emit|verify|verify-manifest`), 20 new tests in
`tests/test_tooling.py`, and a deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`; `rattle_pie.py`,
`build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12 remaining
real-Rattle-ELF rejection points). It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expected `Ran 268 tests, OK (exit 0)` and `n == 268`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d60c1fe370518a2a7bb36cea41c84f5db07ececb36de8801abb1b228823c0134`, manifest sha256
`529ee2708d33badde9abcafd9fe9df745514d7478af7821354adaab8bfb39ff1`). Reports:
`research/checker-tooling-elf-2026-12-27.md`, `research/docs-268-2026-12-27.md`. The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 39 modules / 1851 declarations, 268 cert
tests, 204 checksum entries, `RESULT: PASS`).

The 2026-12-27 tenth batch lands in two commits: `07276ef` (on `1737bfa` on `0034605`) advances
the library from 1851/39 to **1876 declarations in 40 modules** by adding `LeafK.antt` (25
declarations; `pub mod LeafK` in `Lib.antt`, now 39 `pub mod` exports + `Lib` = 40 modules) with
visibility-only `pub` marks in `ResK` (`may_end_as_tableK`, `ending_clause_tableK`, 2) and
`TableWitness` (`twStarts`, `twRun`, `twFair`, `twRuns`, `twEnds`, 5; per-module counts unchanged
otherwise). `LeafK` content: `leafCoreK`, `leafWitnessRK`, `theorem1_leaf_K_core`,
`theorem1_leaf_unit_R_core`, `theorem1_leaf_toy_K_core`, `leafNoResidualK`, and
`theorem1_leaf_K_closed` (closed leaf theorem for arbitrary `K` under `KZeroOK K` and
`K.total ≡ some A`); private `twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`,
public `twRunBE`/`twRunsBE`/`twEndsBE` (embedding `TableWitness.twRun` into the extended
decorated machine); `twEndClauses_K` (`NoStackFaultBE × NoStackAbortBE × EndsAsK_E K twRunBE ×
EndsTotalE K twRunBE` for arbitrary `K` under `KZeroOK`), `tw_table_ends_K`, `tw_table_total_K`,
`tw_ends_table_K`, `tw_table_overflow_clause` (generic table-overflow ending clause for all `K`),
`tw_table_overflow_unit`/`tw_table_overflow_toy`, `twRun_keep_K`, and
`tw_table_total_unit`/`tw_table_total_toy`. Canonical wrapper check on `rattle-src`: exit 0,
40 modules / 1876 declarations admitted, 0 rejected, 0 holes, peak process/job **18431.3 MB**
at the 18.0 GB cap. Report `research/leafk-2026-12-27.md`; docs pass `1737bfa`
(`research/docs-268-2026-12-27.md`).

`6bd11dd` (on `07276ef`) advances `prototype/cert-checker` 268 → **313 tests** (+45 new tests in
`tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): bounded threshold widening
in the analyzer (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24,
1<<32, MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops
accepted, growing loops rejected); decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe`
(`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`); indexed operand metadata
(`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved); shared-resolver
conservative rejections `indexed_stack_access` and `stack_ptr_escape` (new reject codes in
`errors.py`, 52 codes total); `enter`/`ret imm16` still `unsupported_instr` with exact reasons;
Rattle end-to-end fixtures (leave prologue/lea, spilled restore + push/pop r/m, jump table +
leave, matched `mov rsp,reg` restore). It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expects `Ran 313 tests, OK (exit 0)` and `n == 313`; `E7-SUITE`
inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`579a57b4a344384909f2fdd3bda833bd6e1c7f0246bdc31fb4a367f50734ac9e`, manifest sha256
`b247fb14af1b7887ab4b77d43c07fc5d7c104f9c7e2876b8e49a6543f3f61bb5`, eval manifest.yaml sha256
`713c2c18d58ebe5c52704a4475912b0339af43265be98ef02181b428a85551ce`) and refreshes the artifact
to 40 modules / 1876 declarations (`M1-toy-partial-1876`, 313 cert tests, 208 checksum entries
before this docs pass, `RESULT: PASS`). Reports: `research/checker-widen-forms-2026-12-27.md`
and `research/docs-1876-2026-12-27.md`.

The 2026-12-27 eleventh batch (`7dedf3f` on `522bc86` on `6bd11dd`) advances
`prototype/cert-checker` 313 -> **335 tests** (22 new tests in `tests/test_forms_round2.py`;
`tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; existing methods in
`tests/test_tooling.py` extended in place for the expanded fixture): the P2 window pass treats
`CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and
included in `W_max`, `s` propagated unchanged; stable-depth loops with a call accept,
straight-line consecutive calls no longer accumulate, growing loops still reject); the decoder
adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no prefixes/REX) and
`0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata `Neutral`; provenance/
indexed/red-zone/rbp rules apply; all other `0F AE` forms reject); the deterministic ELF fixture
is expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9
`movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32)
plus probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text span
0x800) with fixture hashes elf sha256
`e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18` (16384 B) and plan
`6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1`. It refreshes the dry-run
eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 335 tests, OK
(exit 0)` and `n == 335`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d0cf4677eff5a8c9c0e6edacbd59ff98ddf545ca53fb36cf37201ebefc8a7e74`, manifest sha256
`16b3cef06d95adc1b46094447025a94d0d7a1eb3e6455f7faa1c9dceddd51ba1`, eval manifest.yaml sha256
`53a99a24d4eb1681a63be3c8bb50622afdd71b8efd7f26e91ee99fa3d1e63e2c`). Reports:
`research/checker-forms-round2-2026-12-27.md` and `research/docs-1885-2026-12-27.md`.

The 2026-12-27 twelfth batch (`f529373` on `7dedf3f`) advances the library from 1876/40 to
**1885 declarations in 40 modules** with `misc2` (+9 declarations in three existing modules; no
new module; `Lib.antt` unchanged; no visibility-only `pub` edits on existing definitions):
`Term.antt` 70 -> 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`,
`ends_exists_P2`; P2 root fuel at the universal threshold 8256 via `P2_universal`, completing
the P0–P3 `RootFuel` family; `Term.antt` adds `◌*◌` to the `Prim.Native.Nat` use line and
`P2_universal` to the `RattleStack.Toy` use line); `L3Closure.antt` 49 -> 52
(`abbrev pub l3cMeetsClaim_gen` — general `MeetsClaim_φ` constructor: `Handshake_code exec B →
NoResidualAbort K_toy p → ((o)(tr) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) × (tr
≡ [])) → MeetsClaim_φ p main K_toy B exec` — plus `abbrev pub l3cMeetsClaim_no_residual`
(`MeetsClaim_φ → NoResidualAbort K p`) and `abbrev pub l3cMeetsClaim_ends` (`MeetsClaim_φ →
MayEnd → MayEndAs K o tr`)); `H1Link.antt` 33 -> 34 (`abbrev pub AllowSoundSt_used : {B : ℕ} →
{st st' : StackThread} → st.used ≡ st'.used → AllowSoundSt B st → AllowSoundSt B st'`). Failed/
reverted routes (recorded in `research/misc2-2026-12-27.md`): the two-declaration H1Link batch
(`AllowSoundSt_used` + `AllowSoundSt_of_credit`) hit `memory allocation of 41664 bytes failed`
at 18431.9 MB; single `AllowSoundSt_of_credit` hit `memory allocation of 22528 bytes failed` at
18431.5 MB (reverted; exact blocked type in the report); kept `AllowSoundSt_used` alone.
Canonical wrapper check on `rattle-src`: exit 0, 40 modules / 1885 declarations admitted, 0
rejected, 0 holes, peak process/job **18431.3 MB** at the 18.0 GB cap (misc2 work-tree log
recorded 18431.5 MB). Report `research/misc2-2026-12-27.md`; docs pass
`research/docs-1885-2026-12-27.md`. The artifact package is refreshed to 40 modules / 1885
declarations (`M1-toy-partial-1885`, 335 cert tests, 212 checksum entries before that docs pass,
213 after `research/docs-1885-2026-12-27.md`, `RESULT: PASS`).

The 2026-12-27 thirteenth batch lands in two commits: `ca72f75` (on `518c805` docs-1885 on
`f529373`) adds the new module `L2SimBudget.antt` (2 declarations: `callFitsState_brMirCallsStep`
— the canonical scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world)`
× `NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` — single-step
`RunB` correspondence `MatchPossible T w code B (r.state t) ms → MatchPossible T w code B
(r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`), adds `pub mod
L2SimBudget` to `Lib.antt` (between `pub mod L2SimBridge` and `pub mod L2SimHalting`; now 40
`pub mod` exports + `Lib` = 41 modules) and marks existing `L2SimBridge.brMirCallsStep`
visibility-only `pub` (`abbrev` → `abbrev pub`; 5 declarations unchanged), reaching **1887
declarations in 41 modules**. Canonical wrapper check on `rattle-src`: exit 0, 41 modules /
1887 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, peak process/job
**18431.3 MB** at the 18.0 GB cap. Blocked/reverted routes at the cap (recorded in
`research/l2sim3-2026-12-27.md`): concrete-source 15-clause `cdStepLeLive` (`memory allocation of
1408 bytes failed`, peak 18432.0 MB); 14-clause `cdStepLe`/`cdMoveLe` and the 8-declaration
helper subset (`memory allocation of 45056 bytes failed`, 18431.5 MB); concrete
`flatCallBudget_callRun` (`memory allocation of 22528 bytes failed`, 18431.6 MB);
`flatCallBudget_of_succ` with `Check` pub marks (`memory allocation of 22528 bytes failed`,
18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at
`RunB` level and `StackMachine.project_step` pub mark remain open. Report
`research/l2sim3-2026-12-27.md` (its work-tree snapshot was 40/1876 + 2 = 41/1878 declarations;
the merged library is 41 modules / **1887** declarations because misc2's +9 landed in between).
`aa661f6` (on `ca72f75`) advances `prototype/cert-checker` 335 → **348 tests** (+13 new tests in
`tests/test_hardening_round3.py`; `certcheck/` untouched; `tests/test_certcheck.py` unchanged,
sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): fixed-seed
deterministic differential tests (structured 160 + unstructured 100 + 20 single-bit mutants:
no crashes, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted
certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected,
8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and
red-zone-with-call rejects); CODES audit 52/52 frozen codes have literal raise sites, 0
dead/reserved (`decode`/`unsupported_operand` DecodeError-only, runtime-asserted to reach
analyzer failure/checker verdicts; analyzer-only classes pinned: `elf`, `interval`, `probe`,
`root`, `unsupported_dynamic`, `unsupported_indirect`); CLI/manifest round trip (manifest+cert
byte determinism across two CLI emits for both policies on the 11-function fixture, manifest ids
0..10, sha bindings, single-byte raw tamper of cert, manifest, ELF detected via
verify/verify-manifest). No bugs found. It refreshes the dry-run eval outputs (125 rows = 69
pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 348 tests, OK (exit 0)` and `n == 348`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d64c875bac9e7c2411216b51b581f784a5fe8f5b7a908c13e080edcd8f8a8708`, manifest sha256
`620117f5e096c24bfd1ad0dbec418ac7db02d712045dce9d1d3f12ec7eca20ae`, eval manifest.yaml sha256
`bb4c3c83086b0224f24f6221174e885504aa94adf4f27697a8eb28a982583049`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries
before this docs pass, 218 after `research/docs-1887-2026-12-27.md`, `RESULT: PASS`). Reports:
`research/l2sim3-2026-12-27.md`, `research/checker-hardening-round3-2026-12-27.md`,
`research/docs-1887-2026-12-27.md`.

The 2026-12-27 fourteenth batch adds two commits on top of `a1679d9` (docs-1887):
`2f972ab` trims **890 wrapper-reported unused import names across 29 `logic/stack/src/*.antt`
files** (header `use` lines only; 0 declaration changes; `Lib.antt` untouched; per-module
counts unchanged, still 41 modules / 1887 declarations) and the canonical wrapper check on
`rattle-src` is exit 0, 41 modules / 1887 declarations admitted, 0 rejected, 0 holes, 229
dependency modules, **0 warnings** (previously unused-import only), peak process/job
**18431.8 MB** at the 18.0 GB cap. No memory headroom was recovered (trim1 work-tree peak
18431.9 MB vs baseline 18431.5 MB; canonical 18431.8 MB), so the cap-blocked L2Sim
call-budget route was not attempted and stays blocked: `flatCallBudget_callRun` (22528 B at
18431.6 MB), `flatCallBudget_of_succ` with `Check` pub marks (22528 B at 18431.5 MB),
`cdStepLeLive` (1408 B at 18432.0 MB), `cdStepLe`/`cdMoveLe` and the 8-declaration helper
subset (45056 B at 18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
`CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; misc2
reverted `AllowSoundSt_of_credit` at 18431.5–18431.9 MB and l2sim3 reverted routes at
18431.6–18432.0 MB (report `research/trim-imports-2026-12-27.md`). `01c2527` (on `2f972ab`)
advances `prototype/cert-checker` 348 → **384 tests** (+36 new tests in
`tests/test_index_constfold.py`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): round 4 constant-index
folding — `certcheck/decode.py` adds `Instr.const_imm` for full-width `B8`/`C7` reg-immediate
moves; `certcheck/checker.py` adds `_s64` and intra-block `consts` state in
`_resolve_lea_accesses` (kill on any write to the GPR/partial write, clear at branch
targets/calls/jumps/rets/leave), folding constant `c * scale` into exact stack displacement
via `_check_access(depth_shift=...)` and folded Push/Pop bounds (pop uses post-pop rsp);
`certcheck/analyzer.py` adds folded Push/Pop phase-3 validation with pop post-pop rsp
semantics; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay
green; limits: only full-width immediate movs tracked per straight-line segment (no
copy/arith/xor-zero propagation), no-base SIB `[index*scale+disp]` not folded, folded
spilled-slot restores not recognized (`unsupported_dynamic`), far offsets >= 2^63 behave like
directly encoded far offsets. It refreshes the dry-run eval outputs (125 rows = 69 pass / 0
fail / 56 blocked; `E7-SUITE` expects `Ran 384 tests, OK (exit 0)` and `n == 384`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`27f1b9430674c8319618b09e227ffe91c6565c98295c02e324d72f55e611b752`, manifest sha256
`bcba6f556504c7ed7c6b17da8c5ee2620f1b99745a9aabfbbefe1bd7dbc0f997`, eval manifest.yaml sha256
`8ef1c03470f9790d56bf74a47f01408610c71fed310ea53b5bbb6fe1cdcf7332`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 384 cert tests, 221 checksum entries
before this docs pass, 222 after `research/docs-384-2026-12-27.md`, `RESULT: PASS`). Reports:
`research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
`research/docs-384-2026-12-27.md`.

The 2026-12-27 fifteenth batch adds `4b4db4f` on top of `7a89308` (docs-384) on `01c2527`:
the library is unchanged at **1887 declarations in 41 modules** at `2f972ab` (zero warnings,
peak 18431.8 MB at the 18.0 GB cap; trim removed 890 unused import names across 29 files,
`use` lines only, 0 declaration changes; no memory headroom recovered, so the cap-blocked
L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`,
`cdStepLeLive`, `cdStepLe`/`cdMoveLe`, and the 8-declaration helper subset; general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark remain open). `4b4db4f` advances `prototype/cert-checker`
384 → **392 tests** (+8 new tests: 7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`
`test_fixture_const_index_fold_function`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): verified at `01c2527`
that `certcheck/decode.py` already tracks 32-bit `B8+rd` / `C7 /0` zero-extended and REX.W
`C7 /0` sign-extended `Instr.const_imm` — new tests pin 32-bit `mov edx,2` folding
(`lea rax,[rsp-0x10]` + `rdx*8` -> disp 0, frame bound 40), high-bit 32-bit immediates
zero-extending (`0xFFFFFFFF`/`0x80000000`; folded store rejects `access_above_entry`), REX.W
`C7 /0 rdx,-1` sign-extending (`0xFFFFFFFFFFFFFFFF`, disp -24, access depth 56, frame bound
64; `frame_bound` 63 rejects), and partial-width writes (`mov dx,5`, `mov dl,5`) plus copies
(`mov edx,ecx`, `mov ecx,edx; mov rdx,rcx`) still killing the constant and rejecting
`indexed_stack_access`; no-base SIB `[index*scale+disp]` with a constant/no-provenance index
stays an ordinary non-stack access (escape-store/read tracking preserved), provenance index
still rejects `indexed_stack_access`, storing a stack pointer through a constant-index
no-base SIB still arms `stack_ptr_escape` (`certcheck/checker.py` resolver docstring only;
no transfer/folding semantic change); the deterministic ELF fixture expands to **12 certified
functions mir 0..11** (new mir 11 `const_index_fold` @0x1640, frame bound 80: `mov edx,2` +
folded `mov rcx,[rax+rdx*8]` at disp -0x10, access depth 72, read bound 80) with extras
renumbered mir 12..17 and a new probe mir 18 `killed_const_index_probe` @0x1740 rejecting
`indexed_stack_access` at 0x1750 (`TEXT_SPAN` stays 0x800); fixture hashes elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` (16384 B), plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` (1681 B, 12 functions);
`tests/test_tooling.py` and `tests/test_hardening_round3.py` expectations updated (manifest
ids `range(11)` -> `range(12)`); remaining limits: constants only from full-width immediate
movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB
never folded stack-relative, folded spilled-slot restore matching `unsupported_dynamic`,
far offsets >= 2^63 like directly encoded far offsets. It refreshes the dry-run eval outputs
(125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 392 tests, OK (exit 0)`
and `n == 392`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256
`17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, eval manifest.yaml sha256
`3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`) and refreshes the
artifact to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 392 cert tests, 223
checksum entries before this docs pass, 224 after `research/docs-392-2026-12-27.md`,
`RESULT: PASS`). Reports: `research/checker-const-index-2026-12-27.md`,
`research/docs-392-2026-12-27.md`.

The 2026-12-27 sixteenth batch adds `64e5b2a` on top of `4b4db4f`: the library is unchanged
at **1887 declarations in 41 modules** at `2f972ab` (zero warnings, peak 18431.8 MB at the
18.0 GB cap; trim removed 890 unused import names across 29 files, `use` lines only, 0
declaration changes; no memory headroom recovered, so the cap-blocked L2Sim call-budget
route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`,
`cdStepLe`/`cdMoveLe`, and the 8-declaration helper subset; general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark remain open). `64e5b2a` advances `prototype/cert-checker`
392 -> **424 tests** (+32 new tests in `tests/test_index_constprop.py`: decode `const_op`
metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4,
kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; `tests/test_certcheck.py`
unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`):
round 6 sound intra-block constant propagation — `certcheck/decode.py` gains additive defaulted
`Instr` fields `const_op`/`const_src`/`const_width`/`const_arg`, attached only on pure register
`Neutral` forms (non-rsp/rbp dest, 32/64-bit, no extra reads/writes): reg-reg mov `89`/`8B`
w=4/8 (`"mov"` copy; 64-bit `src_reg` provenance unchanged, 32-bit copies carry
`const_width=4`); `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src
(`"zero"`); add/sub imm `81`/`83` reg,imm and accumulator `05`/`2D` w=4/8 (`"add"`/`"sub"`
with signed imm8/imm32; 64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only);
`FF /0 /1` inc/dec reg; `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/
by-CL/sal/sar/rotate kill only); existing `const_imm` handling unchanged. `certcheck/checker.py`
adds the single shared helper `_const_result(ins, consts)` computing the exact unsigned
64-bit result (mov copy mask; zero 0; add/sub/inc/dec accepted only if `0 <= result <= mask`;
shl only if `count < 8*width` and no shifted-out bits; shr exact; counts `>= width` unknown;
overflow/underflow/wrap drop to unknown), computed before the `_written_gprs(ins)` kill loop in
`_resolve_lea_accesses` (then `const_imm` or `new_const` sets the dest); branch-target/call/
jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py`
docstring-only (shared resolver). `tests/test_index_constfold.py` updates 3 stale
no-propagation expectations to non-propagated killers (`4883e201` and, `48f7da` neg, `4883ca01`
or; case count unchanged at 43); no ELF fixture changes (12 certified functions mir 0..11 +
probes mir 12..18, elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); remaining limits:
straight-line only; no memory/lea/multi-register (except same-reg zero idiom) propagation;
wrap-exact add/sub and hardware shift-count masking conservatively unknown; no-base SIB never
stack-folded; folded spilled-slot restores still `unsupported_dynamic`. It refreshes the
dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 424
tests, OK (exit 0)` and `n == 424`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results
sha256 `50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256
`8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, eval manifest.yaml sha256
`6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 424 cert tests, 226 checksum entries
before this docs pass, 227 after `research/docs-424-2026-12-27.md`, `RESULT: PASS`). Reports:
`research/checker-const-prop-2026-12-27.md`, `research/docs-424-2026-12-27.md`.

The 2026-12-26 first two batches add `ResK.antt` (43: `KZeroOK`, `resproof_ignore_K`, generic
`has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight leaf run, and the leaf
refutation `hasresR_leaf_K_bad_false` of unrestricted arbitrary-K `HasResR`),
`H1StepMatch.antt` (8 → 9: per-constructor lemmas + `StepMatchPossible` wrapper preserving
`MatchPossible` under `step_match_enter`, plus `StepBMatchPossible` at `fa9c8f9` for actual
and stutter), `H1StepSound.antt` (2, new module at `fa9c8f9`:
`stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt` threading model-level `AllowSoundSt`
through live-to-live `StepMatchPossible`/`StepBMatchPossible` steps), and `L2SimHalting.antt`
(17: non-degenerate
`l2simHalting` over halting `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call
`valid_phi_leaf_call_fits`, `haltingClosure`), with visibility-only `pub` marks in
`Check`/`ConcreteT1`/`L2SimInhabit` and `pub mod` lines in `Lib`; `e36a3c4` hardens
`prototype/cert-checker` to 97
tests and refreshes the dry-run eval outputs; the artifact package was refreshed to 1806/32
then to 1833/38 in the third batch (`M1-toy-partial-1806`, 160 checksum entries, then
`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`, and 178 entries in the fourth
batch with cert-checker 145). Reports:
`research/checker-hardening-2026-12-26.md`, `research/arbk-2026-12-26.md`,
`research/proof-closures-2026-12-26.md`, `research/runtime-integration-2026-12-26.md`
(33-file runtime patch on fresh `work-runtime2`, unbuilt, **do not merge yet**),
`research/real-elf-2026-12-26.md` (no genuine ELF produced; zero blocked eval rows are
ELF-only; P3.5 remains blocked), `research/h1-step-sound-2026-12-26.md`,
`research/docs-1803-2026-12-26.md`, `research/docs-1806-2026-12-26.md`.
**M1 is not green** —
`HasRes`/`Keep_BR` for arbitrary `K`: `ResK.antt` proves them for every claim satisfying
`KZeroOK K := (trace) → K.ensures zero (calls_in trace)` (`has_res_K`/`HasResR_K`, `K_toy`
by `k_toy_KZeroOK`), and refutes unrestricted arbitrary-K `HasResR` at the leaf
(`hasresR_leaf_K_bad_false`, `B = 64`, `K_bad` with `ensures = ⊥`), arbitrary-program
`L3ModelL3R`/`HypToyL3R` premises (refuted
at the leaf by `L3Closure.antt`), old
`codeP0`–`codeP3` `InToyR` inhabitants (`P03Concrete.antt` 96 at HEAD `942249a`; 83 at commit
`4c6d887`; proves P0 blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, now formally blocks old
`codeP1`–`codeP3` as structurally impossible to realize with a concrete MIR `Program` — extra
`frame` wrapper + handled-call continuation + `Res` cannot derive fault, via `toyA_call_const`,
`codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`,
`codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`,
`res_no_fault`/`res_no_handled_call` (plus private `res_root_not_fault`/`res_at_call_next`) —
and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
`puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations
for concrete programs remain unachieved), the generic all-step `Valid` +
`PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation (`L2SimHalting.antt`
proves the non-degenerate halting `l2simHalting` over `leafRun`/`callRun`,
`l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`;
`L2SimBridge` (8) adds `flatCallBudget_of_succ` plus `callFitsState_calls`/`callFitsState_calls_of_le` (canonical direct call-step `CallFitsState` iff the stack-credit guard `st.used + w callee.id ≤ B`), and the `StackMachine.project_step` pub mark
plus `stepB_erased`/`project_run`/`call_over_budget_rejected`/`Check.toy_pc`/`Check.toy_used`/
`Check.valid_used` are public at HEAD `942249a`, while `L2SimBudget.project_calls_callFits` was
reverted at `memory allocation of 4718592 bytes failed`/peak 18429.4 MB and general
`FlatCallBudget`/`RunB`-level `CallFitsRun`/`cdStepLe*`/`flatCallBudget_callRun` stay open), the
`NotStackExhaustStep` run hypothesis and executable/MIR correspondence are open; **legacy
`InToy` is proved uninhabited** (`intoy_uninhabited`) and legacy `Replay`/`KeepBE`/`Theorem1*`
still take it (the `InToyR` versions live in `PortR2.antt`); unrestricted `Keep_BE` is false
(`keep_BE_false`; `Vacuity.keepBE_leaf_false` for `leafProgram`); `T1Hyp`/`T1Hyp_toy`/
`HypL3`/`HypToyL3` are empty (`Vacuity`); the H1 "no concrete semantic `Resources`/`Table`
model instance" residual is closed by `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`: closed
`modelR : Resources`, `modelT : Table ⦃R = modelR⦄ ℕ` from trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/
`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–
`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`),
and `H1Link.antt` (37 at HEAD `942249a`; 33 at commit `76e1a9f`; adds `AllowSoundSt_of_credit`
on 2026-12-29 as a cheaper direct tuple proof `(n, credit, hp)`, and `AllowSoundSt_credit` on 2026-12-30 projecting `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`) adds concrete carrier semantics `AllowHolds n g` on
`modelR.Carrier`, `AllowPossible`/`allow_possible`, carrier moves `AllowHolds_drop`/
`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, the credit link
`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/
`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible` split/rejoin invariant
(`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`),
so the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B` is
proved; `H1StepMatch.antt` (9) proves the all-constructor `step_match_enter` wrapper
`StepMatchPossible` and `StepBMatchPossible` (actual + stutter), and `H1StepSound.antt` (2)
proves model-level `AllowSoundSt` threading through every live-to-live
`StepMatchPossible`/`StepBMatchPossible` step; still open: cell-level iff/countermodel for
the old restore (blocked
because trusted `RattleSep.Proofs.Model` exports only `build_model`; carrier
cells/`holds`/`table_at` private; exact needed trusted lemma in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and concrete-state
`AllowSound` (specific carrier state `g`) threading through `step_match_enter`, with universal P2 at 8256
added as `P2_universal_model` (`Toy.P2_universal` is now `pub`). `LeafClose.antt` (80, commit `8f8487a`) closes
the leaf hypotheses: `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via finite
reachability, refutation of the universal `is_built`/`handshake_code` fields
(`lcNotUniversalBuilt`/`lcNotUniversalHandshake`, exact obstruction
`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), concrete leaf
`lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, and the
fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining
hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R` and `theorem1_with_mir_keep_R` stay
unclosed because their universal fields are false over arbitrary `Exec`. `L3Closure.antt`
(54 at HEAD `942249a`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen_K` arbitrary-claim
constructor and `l3cMeetsClaim_always` projection on 2026-12-29) settles the leaf L3 premises: `HypToyL3R`/`HypL3R` refuted by the
empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`),
`L3ModelL3R` at the leaf refuted via the aborting run `l3cErunAbort` (`l3cNotL3ModelL3R`),
strongest inhabitable pointed variant `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/
`l3cLeafCore`), `SequentialSubset leafProgram` inhabited (`l3cSequential`; universal refuted
`l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` inhabited
(`l3cMeetsClaim`), returned-run-restricted witnesses `l3cModelR_returned`/
`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`, and `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/
`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`; unrestricted legacy `L3ModelL3` at the leaf
is not refuted. The 1694 batch (commit `4c6d887`) adds `P03Concrete.antt` (83: concrete P0 MIR
`Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation
values `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and `pc_Cfinal_ret0 : pc_Cfinal
ret0v ≡ ret0`; formal blockers `p0_no_codeP0` and `p0_not_intoy_nil : (code) (Admitted) →
Admitted [] → InToyR p0Program code Admitted → ⊥`; new concrete non-vacuous `InToyR`
inhabitant with non-empty arguments `puInToy : InToyR puProgram puBody OneU8` (`OneU8 args =
args ≡ (ret0v ∷ [])`), `puRequires : RequiresToyR OneU8 puInv`, `puResProof`, `pu_keep_R :
(B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` via `PortR.has_res`, `puHasRes` via
`PortR.has_res_HasRes`) plus visibility-only `pub wrap` in `InToyFix` (62 declarations
unchanged) and `pub mod P03Concrete` in `Lib`. Finding: old `codeP0`–`codeP3` cannot get
concrete `InToyR` inhabitants — a concrete MIR `Statement.call` denotation continues with
`finish_with` (returns `ret0` for `u8`, `node fault` for ill-typed values), while
`ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow constant continuations `call_tree g args
(λ _. t)`; P0 is formally blocked, P1–P3 blockers are documented, and P0–P3 threshold
realizations for concrete programs remain unachieved; `pu_keep_R`/`puHasRes` are non-vacuous
but their code is trivial `ret0` and no concrete `Runs_B`/fair run for `puProgram` is
supplied. No trusted file edited. The 1701 batch (commit `1270a29`) grows `ResourcesInst.antt`
17 → 24 with `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`,
`B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`) and `rowP0_model`–`rowP3_model` over
`modelR`/`modelT` (report [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md));
all four P-code tables now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`.
The 1734 batch (commit `76e1a9f`) adds the new module `H1Link.antt` (33) with one `pub mod H1Link` line in
`Lib` (27 re-exported modules; `Lib` is module 28): `drop_cells`/`allow_drop`/`fresh_supply_zero`/
`split_supply`/`split_fresh`, `Saved`/`CtxPossible` (`CtxPossible_allow`/`CtxPossible_nil`/
`CtxPossible_call` (split)/`CtxPossible_return` (rejoin)/`model_ctx_nil`), `AllowHolds n g` on
`modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) →
AllowPossible n`, `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/
`AllowHolds_spend_upd`, `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/
`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`,
`AllowPossible_drop`/`AllowPossible_drop_model`, `LivePossible`/`LivePossible_sound`/
`MatchPossible`. The 1734 batch proves the concrete carrier semantics and the
possibility-level credit link (`AllowSoundSt B st = (n) × (st.used + n ≡ B) × AllowPossible n`,
preserved under calls with `st.used + w ≤ B`), while the cell-level iff ("`Allow modelT n` iff
cells `0..n-1`") and semantic countermodel for the old restore (blocked: `RattleSep.Proofs.Model`
exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted
lemma in [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and the reverted
all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` hit kernel
`ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics checked as
`CtxPossible_call`/`CtxPossible_return`) remain open. The 1735 batch (commit `b3d0f13`) makes
`Toy.P2_universal` `pub` and grows `ResourcesInst.antt` 24 → 25 with `P2_universal_model :
(B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`= P2_universal
⦃R = modelR⦄ modelT`), so universal P2 at 8256 is added as `P2_universal_model`
(`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change, no trusted file
edited. Round 3 (commit `5d4a10b`) merged `Term.antt`
(70), `Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile with
`Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy
120 → 124). Four further modules landed on 2026-12-24: `L3.antt` (50, `7dc9e27`), `L2Sim.antt`
(54, `98f051d`), `Replay.antt` (79 → 85, `0409a1e`/`503de89`) and `HasRes.antt` (89 → 90,
`97877a3`/`503de89`). The late batch (`ba8b7c2`) grows `Theorem1.antt` 13 → 16 (`T1Hyp_toy`,
`T1Hyp_close`, `theorem1_restricted_closed`) and adds `Theorem1Closed.antt` (14 → 12:
`replay_keep_BE`, the old-only bridge, `has_res_old_keep_BE`, `replay_has_res_old`) and
`Theorem1L3.antt` (7: `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`). The 989 batch adds
`ToyProgram.antt` (35, `9e0d50b`: concrete leaf `Program` and `intoy_uninhabited`),
`L2SimInhabit.antt` (47, `9e0d50b`: degenerate `l2simCall`), `InToyFix.antt` (60, `503de89`:
inhabited wrapper-aware `InToyR`, `leafResProof`) and `KeepBE.antt` (89, `503de89`: toy
invariant, per-run `replay_has_res`/`replay_has_res_fair`, `IsFair` → `FairMIR` → `FairBE`
bridge, credit `CallFits`, `keep_BE_false`), with `Replay` 79 → 85 and `HasRes` 89 → 90. The
1341 batch (`ff8908f`/`a116825`/`d75d952`) adds `ConcreteT1.antt` (87: concrete 4-step leaf
run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete`, concrete leaf
`ResProof`s and L3 fields, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`,
`theorem1_leaf_toy`), `PortR.antt` (171: `InToyR` port of `step_match`/`run_match`/`root_lm`/
`HasRes`/`has_res` with concrete `leaf_keep_R`/`leaf_keep_tables_R`) with `InToyFix` 60 → 62
(`code_adm`/`ToyCodeA`/`CodeAdm`), and `Vacuity.antt` (92: emptiness/inhabitation audit). The
1465 batch (commit `1f3068e`) adds `PortR2.antt` (124: `InToyR` toy invariant
`ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/
`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` replaying a `for_tables`
exhaust as the old decorated `table_exhausts` step, literal `OldMIRStep` corollary
`toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`, `replay_run_res_R`/
`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, the `InToyR` fairness
bridge `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`,
`Keep_BE_R`/`keep_BE_R_false`, `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/
`theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/
`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`,
`theorem1_l3_R`/`theorem1_l3_toy_R`, concrete leaf `leaf_keep_toyw_R : (B) → 64 ≤ B →
Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`,
`leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all fields concrete except `NoResidualAbort
K_toy leafProgram`), `theorem1_leaf_toy_R` (also `is_built`/`handshake_code` universal over
`Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`, and
`witness_fails_keep_BR`/`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the
leaf; threshold sharp at 64)) with visibility-only `pub` marks in
`PortR`/`ConcreteT1`/`Theorem1L3`/`Witness` and `pub mod PortR2` in `Lib`; legacy
`KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` are intact and legacy-`InToy`
shaped. The 1545 batch (commit `8f8487a`) adds `LeafClose.antt` (80: `lcLeafNoResidual`,
refutation of the universal `is_built`/`handshake_code` fields, concrete leaf `lcMirRun`/
`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, fully closed
`theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`) plus `pub mod LeafClose` in
`Lib`; no other file changed. The 1562 batch (commit `30e077f`) adds `ResourcesInst.antt` (17:
concrete closed `modelR : Resources`/`modelT : Table ⦃R = modelR⦄ ℕ` from trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, `allowModel`/`allowModel_zero`/
`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves,
`res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`) with `pub mod ResourcesInst`
in `Lib`, dependency modules 180 → 229. The 1611 batch (commit `aaabd75`) adds `L3Closure.antt`
(49: leaf refutation of `HypToyL3R`/`HypL3R` and `L3ModelL3R` via `l3cNotHypToyL3R`/
`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R`, inhabitation of `LeafHypPointed`/
`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf, returned-run-restricted
witnesses, `l3cLeafConcl`) with `pub mod L3Closure` in `Lib` and visibility-only `pub` marks in
`ConcreteT1`/`LeafClose`/`PortR2`. The 1694 batch (commit `4c6d887`) adds `P03Concrete.antt`
(83: concrete P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`;
handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`; formal blockers `p0_no_codeP0`/
`p0_not_intoy_nil`; new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/
`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved) with
`pub mod P03Concrete` in `Lib` and visibility-only `pub wrap` in `InToyFix`; the 1734 batch
(commit `76e1a9f`) adds `H1Link.antt` (33: concrete carrier `AllowHolds`/`AllowPossible`/
`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/
`model_live_sound`, `Saved`/`CtxPossible` split/rejoin invariant; cell-level iff/countermodel
and concrete-state `AllowSound` threading open; the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2) with `pub mod H1Link` in `Lib`. Kill-gate items **1 and 4 are green** in the admitted library (`project_step`/
`project_run` as a local `ErasedRun`, the match/no-fault layer, the merged fuel/witness/L2
additions, `L2Sim`'s absolute-page coverage and conditional transfer, `Replay`'s extended
repertoire and replay, `Theorem1Closed`'s replay composition and old-only bridge,
`Valid`-level branch-jump rejection and positive probed-`sub` `Valid` fixture); item 2 is
largely green with the `Allow` pile merged, `d_call.spend` consumed, and `ResourcesInst.antt`
constructing the concrete semantic `Resources`/`Table` model instance and instantiating
`allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`,
`P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`,
`has_res_model` (closing the H1 "no concrete semantic model instance" residual; `H1Link.antt`
33 adds the concrete carrier semantics `AllowHolds`/`AllowPossible`/`allow_possible`, carrier
moves, `AllowCredit_calls`/`AllowSoundSt`/`model_live_sound` and the `Saved`/`CtxPossible`
split/rejoin invariant, proving the possibility-level stack-credit link to
`StackThread.used`/`B`; remaining: cell-level iff/countermodel (trusted `RattleSep.Proofs.Model`
exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`),
and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9, model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit`
at 18 and 20 GiB), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); generic `Rule.Logic`/`Leads`/`Measure` rules not built); item 3 is proved for
`K_toy` over `InToyR` (`PortR`/`PortR2`, concrete `leaf_keep_R`/
`leaf_keep_tables_R`/`leaf_keep_toyw_R`) and, vacuously, under legacy `InToy`; `LeafClose`
closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes the universal
`is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/
`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), supplies concrete
leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`
(no remaining hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R`
stay unclosed (universal fields false over arbitrary `Exec`); `Replay`/
`KeepBE`/`Theorem1*` still have legacy copies on legacy `InToy` alongside the `InToyR` ports;
old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete.antt` 83, commit
`4c6d887`, proves P0 blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers,
and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/
`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved);
`L3Closure.antt` refutes
`L3ModelL3R`/`HypToyL3R`/`HypL3R` at the leaf and inhabits `LeafHypPointed`/`T1CoreR`/
`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf, while arbitrary-program
`L3ModelL3R`/`HypToyL3R` and unrestricted legacy `L3ModelL3` at the leaf remain open;
`L2Sim` has the non-degenerate halting `l2simHalting` instance in `L2SimHalting.antt` (17; `L2SimInhabit.l2simCall` remains degenerate); `NotStackExhaustStep` and executable/MIR
correspondence remain open; item 5's restricted
Theorem 1 statement is checked in the library (`Theorem1.antt` 16, `Theorem1Closed.antt` 12,
`Theorem1L3.antt` 7, `ConcreteT1.antt` 87, `PortR2.antt` 124, `LeafClose.antt` 80,
`L3Closure.antt` 52, `P03Concrete.antt` 83, `H1Link.antt` 34, `LeafK.antt` 25) but
conditional on `HasRes`/`HasResR` (arbitrary `K`), named L2/L3 model lemmas and run
premises, with `L3.antt` defining the executable-side records and
`ConcreteT1`/`PortR2`/`LeafClose`/`L3Closure` giving concrete leaf instances and leaf theorems; item 6 is
a partial manifest plus manifest-generator prototype,
a Python `rq1-stack-cert/1` checker prototype, a **dry-run** evaluation harness
(`prototype/eval/`: 125 rows, 69 pass, 0 fail, 56 blocked; harness shape only, not paper
results; no `antt` run) and an [`artifact/`](artifact/) package skeleton (commit `9cc291f`;
`verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`, README; refreshed to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 424 cert tests, 227 checksum entries, `RESULT: PASS`)) — see [`m1-status.md`](m1-status.md). No proved
analyzer, real x86 checker or runtime preamble is built; the runtime handshake edits exist
only as unbuilt source-level work in private copies (`D:\rq1-work\runtime-handshake`, fixed
copy `D:\rq1-work\work-runtime`, plus the fresh `work-runtime2` with the full 33-file
patch, still unbuilt/unproved; **do not merge yet**), the witness candidates were not
compiled/run, the P0 budget prototype passes 27/27 tests, and the cert-checker prototype
passes 424/424 tests (2026-12-27 round 6: +32 tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata in `decode.py`, single `_const_result` shared helper before the `_written_gprs` kill loop in `checker.py` `_resolve_lea_accesses` (copies, same-reg xor/sub zero idiom, add/sub/inc/dec imm, shl/shr imm8/1; 32-bit zero-extend; overflow/underflow/wrap and out-of-width shifts unknown), `analyzer.py` docstring-only, 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged), no fixture changes (12 certified mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register (except same-reg zero idiom) propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: +8 tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (18 `killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids `range(11)` -> `range(12)`; 2026-12-27 round 4 constant-index folding: +36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`, folded spilled-slot restores stay `unsupported_dynamic`; limits: only full-width immediate movs per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, far offsets >= 2^63 like directly encoded far offsets; existing 348 tests stay green; 2026-12-27 round 3 hardening: +13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip — `CallRel`/`CallInd` peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged, stable-depth loops with call accept and growing loops still reject; decoder `0F AE E8/F0/F8` lfence/mfence/sfence exact bare `Neutral` and `0F AE /7` clflush m8 read-class, other `0F AE` forms reject; expanded ELF fixture 11 certified functions mir 0..10 + probes mir 11..16, text span 0x800; 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar + verification, `certcheck/emit_cli.py emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf` with 12 remaining real-Rattle-ELF rejection points; hardened 2026-12-26: cross-base spilled restore slot tracking, `LeaStackAddr`-derived stack access resolution, 64-bit `mov GPR,rbp` copy origins and provenance-preserving pointer arithmetic, rbp-Top gap fallback for rbp-based accesses/restores/spilled slots, neutral integer codegen forms, explicit `Leave` (`C9`) transfer/interval/window/probe semantics, RIP-relative/absolute non-branch memory metadata, and push/pop r/m64 memory forms).

---

## The problem

Rattle's current guarantee says a verified executable has no undefined behaviour, meets
`main`'s contract, and terminates if `main` is total — but it also admits a stack overflow at
any call, and a non-panic abort satisfies `ensures` vacuously:

```text
MayEndAs _ (aborted _) _ = Unit          -- stack, heap, table, type aborts are all accepted
```

So a `#[total]` program whose compiled frame exceeds the stack can end at its first call and
still count as correct. `total` currently means *every fair run halts*; an abort halts, and
nothing guarantees that a run ever returns. This is the **escape hatch**: the guarantee is
about safety on returns and abort-tolerant halting, not progress.

The formal witness, the exact MIR/executable distinction and the source evidence are in
[`first-actions.md`](first-actions.md) §2 and [`witness-notes.md`](witness-notes.md).

## The proposal in one page

RQ1 closes the stack-overflow channel for the sequential subset with three linked pieces:

1. **Logic proves a path sum.** A resource-extended judgment `⊢_res^w p : K@B` (symbolic in a
   weight table `w`) proves `Keep^B_K`: no `StackFault`, no explicit `aborted stack_overflow`,
   effects within `K`, and the contract's `ensures` on returning/exiting runs. A single-owner
   per-thread ghost cell `Allow(n)` tracks the remaining stack allowance; a call rule spends
   `m → m − w(g)` and restores the caller's `m` **only as its conclusion** (there is no free
   restore entailment). Recursion is closed by the existing termination `Measure`; constant
   per-function numerals cannot type unbounded recursion.
2. **A certificate on the final executable.** An untrusted analyzer proposes per-PC
   stack-offset intervals, function costs `φ(f)`, indirect-target sets and probe obligations
   for the **final ELF**. A small proved checker `V(φ, E, π, ρ)` validates them; the weight
   table is tied to the logic by `TableAgree(φ, w, p)`. The symbolic proof's side conditions
   `Side(w, B, params)` are instantiated at `φ` and checked under `∀ x ⊨ requires`.
3. **A runtime handshake.** Rattle's runtime already reads `getrlimit(RLIMIT_STACK)`, caps it
   by memory/swap, probes/claims stack via `rt_sigprocmask(3, rbx, 0, 8)` in `claim_stack`,
   sets `r15 = claimed_bottom + reserve` (`reserve = 4112`), and checks `rsp` against `r15`.
   RQ1 extends this with an explicit check of the **effective claimed room after
   `claim_stack`** against `B + E_rt + E_sig`, exiting with `exit_group(H_fail)` before
   `main` on failure. A refusal is a pre-main launch-failure outcome outside the claim
   (conditioned on `Handshake_ok`), not a vacuous success and not a reserved numeric status
   (`main` can return any `u8`).

**Theorem 1 (shape).** For a sequential MIR program (no reachable `spawn`), if
`⊢_res^w p : K@B` holds with side conditions checked at the certificate's `φ`,
`IsBuiltFrom_φ(p, E, w, B)` holds with `TableAgree(φ, w, p)` and `Handshake_code(E, B)`, and
the environment/resource ledger holds (effective claimed room, memory, probe obligations,
signal regime, no debugger/foreign code, fair non-killed run, handshake ok), then every fair
non-killed run of `E` matches a run in `Runs_B(p, x)`, never takes a `StackFault` or
`aborted stack_overflow`, and satisfies `ensures` on returns/exits. If `K.total = some A`
**and** `NoResidualAbort(K,p)` holds (no heap/table/type abort, no permitted panic) and a
fair non-killed run exists, every such run ends `exited` with `ensures`: **a completed run
exists**.

The precise ledger, L1/L2/L3 lemma decomposition, proof gaps and formal statements are in
[`proof-obligations.md`](proof-obligations.md) and [`first-actions.md`](first-actions.md) §4.3.

## Scope and residual channels

| Channel | Status for RQ1 |
|---|---|
| `stack_overflow` | Closed for the sequential subset and non-killed runs: `StackFault` and explicit `aborted stack_overflow` are forbidden by `Keep^B`. |
| `heap_overflow` | **OPEN** residual (P3.2): allocator abort still satisfies `ensures`. |
| `table_overflow` | **OPEN** residual: generic entries, `with_witness`, generic `dyn` methods emit `reserve for_tables`. `TableWitness` (18) gives a concrete `table_exhausts` step/run at `leafProgramT`; generic table-overflow obligations remain open. |
| `type_overflow` | **OPEN** residual: layout/type too large or too deep. |
| `user_abort` | Permitted only when `K.may_panic = true`; excluded from progress by `NoResidualAbort`. |
| Externally fatal signals | Handled per `MeetsClaim` only: `always` + `limit` + `has_not_crashed` + an `Explanation`, no `ensures`/stack claim. |
| Threads / `spawn` | Out of scope for RQ1 (P3.4). |
| Foreign code / FFI | Out of scope for RQ1 (P3.3). |

**Non-vacuity scope.** Progress is claimed only with satisfiable `requires`, `K.total = some A`,
`NoResidualAbort(K,p)`, a feasible environment (effective claimed room, memory, signals,
handshake ok), and a fair non-killed run. Specification consistency (`requires { ⊥ }`) is out
of scope. Do not read the result as "all vacuity removed" or as a claim about generic,
allocating, panicking, multithreaded, or FFI code.

## Repository map

| Document | What is inside |
|---|---|
| [first-actions.md](first-actions.md) | Grounded read of the Rattle tree, formal counterexample, instrumented MIR semantics (`Runs_B`, `Keep^B_K`), `IsBuiltFrom_φ`, restated Theorem 1, `total` ≠ progress note (§9). **Start here.** |
| [design-decisions.md](design-decisions.md) | D1–D6: residual-abort treatment, handshake refusal semantics (H1), root-budget config, allowance-indexed contracts, symbolic weight table `w` and checked side conditions, P0 interface. |
| [proof-obligations.md](proof-obligations.md) | L1/L2/L3 proof obligations (`L1.sim`, `L1.credit`, `L1.sound`, `L1.instantiate`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `L3.cert`, `L3.handshake`, …), the E1–E25 precondition ledger, trusted/proved/assumed inventory, falsification risks. |
| [m1-killgate.md](m1-killgate.md) | The M1 kill-gate: toy subset, `StackMachine`, `Allow`/`ResRow`/`ResProof` rules, P0–P3 positives and N1–N2 negatives, toy certificate checker, hard exit criteria and stop triggers. |
| [m1-status.md](m1-status.md) | Current M1 kill-gate status: items 1–6 against §6, what typechecks/proved, what remains, toy deviations and `[check]`s, stop-trigger assessment (a–f), stored N2 evidence, verified check command/result. **M1 is not green.** |
| [STACK-BOUNDED.md](STACK-BOUNDED.md) | M1 partial design-stage `STACK-BOUNDED` manifest (adapts evaluation-plan §11): exact toy checked/defined declarations, residual channels, assumptions/obligations, proposed handshake fields. Not a generated build output. |
| [p0-budget-interface.md](p0-budget-interface.md) | Proposed P0 canonical budget grammar, weight symbols `w(f)`, table/side-condition hashing, `need_f(params)` vs allowance-indexed clause, reconciled with D6 and the AnTT toy (`[check]` against actual P0). |
| [m1/](m1/README.md) | Verified partial M1 AnTT toy library at `m1/rattle/logic/stack/` (LF, byte-identical to the checked copy; 1915 declarations in 41 modules at HEAD `e54370b` — library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 (peak 18431.2 MB at the 18.0 GB cap) on `0773c1c` docs on `393189d` on `2f972ab` (trim, zero warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on `ed3fd28` on `7826f32` on `a908441` (on `71713cc` on `d29e743`), docs/artifact at `e54370b`, 2026-12-30): drop-in instructions, exact check commands/result, environment note. |
| [evaluation-plan.md](evaluation-plan.md) | E1–E10 procedures/metrics/pass conditions and the `STACK-BOUNDED` manifest schema (P3.5). |
| [paper-outline.md](paper-outline.md) | §1–§9 paper outline, abstract draft, claim wording/hedges, must/must-not claims checklist, closest-prior framing. |
| [related-work-notes.md](related-work-notes.md) | Primary-source capability table (CompCert, Quantitative CompCert, Stack-Aware CompCert, CompCertELF, CakeML space cost, CerCo, Atmosphere, verifier/resource systems, stack analyzers), novelty framing, BibTeX. |
| [runtime-notes.md](runtime-notes.md) | Grounded Rattle runtime startup trace (`run_program`, `claim_stack`, `r15`, `main_thunk`), handshake placement, exit statuses, `RuntimeConfig` field/test wiring. |
| [witness-notes.md](witness-notes.md) | Exact surface syntax, 16 MiB local-array and recursion candidate witnesses, `tests/programs` scan and anchors. |
| [research/](research/README.md) | 2026-12-30 `sw-lemmas` + `sw-lemmas2` batch (`sw-lemmas-2026-12-30.md` + `sw-lemmas2-2026-12-30.md`: 41/1915, H1Link 39, H1StepSound 6, L2SimBridge 8, peak 18431.2 MB; artifact `M1-toy-partial-1915`, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`; `sw-lemmas3-2026-12-30.md`, `checker-round10-2026-12-30.md`, `redteam-round10-2026-12-30.md`, `integrate4-round10-2026-12-30.md`, `docs-773-2026-12-30.md`, `docs-1912-2026-12-30.md`, `redteam-round10b-2026-12-30.md`, `docs-788-2026-12-30.md`, `redteam-round10c-2026-12-30.md`, `docs-806-2026-12-30.md`, `redteam-round10d-2026-12-30.md`, `docs-838-2026-12-30.md`), 2026-12-29 batch (`leafk2`, `h1link2`, `aux-p2`, `p03-realizability`, `l2sim4`: 41/1906, peak 18431.5 MB; `checker-round7`, `checker-e7-prep`: cert-checker 708 tests; `docs-1906`: artifact 263 checksums), 2026-12-27 batch 7 (`cert-checker 424` round 6 constant propagation, `checker-const-prop`, `docs-424`), batch 6 (`cert-checker 392` round 5 fixture + 32-bit consts, `checker-const-index`, `docs-392`), batch 5 (`trim-imports` 41/1887 zero warnings peak 18431.8 MB, cert-checker 384 constant-index folding, `checker-index-constfold`, `docs-384`), batch 4 (`l2sim3` 41/1887, cert-checker 348, `checker-hardening-round3`, `docs-1887`) and batch 3 (`misc2` 40/1885, cert-checker 335, `checker-forms-round2`, `docs-1885`) added on top of the 2026-12-22 expansion (related-work audit, hostile review, evaluation design, Rattle source verification), the 2026-12-23 batch (draft reports, certificate-checker, `NoResidualAbort`, `E_sig`/probing, runtime handshake, P0 prototype, witness reproduction, bibliography) and the 2026-12-24 batch (`merge-round3`, `status-reconciliation`, `l3`, `l2sim`, `replay`, `hasres`, `thm1-wire`, `runtime-fixes`, `cert-checker`, `docs-729`, `docs-753`, `l2sim-inhabit`, `intoy-fix`, `keepbe`, `eval-harness`, `docs-989`, `concrete-t1`, `port-intoyr`, `vacuity-audit`, `docs-1341`, `portr2`, `artifact`, `docs-1465`, `leaf-close`, `docs-1545`, `artifact-refresh-2026-12-24`, `artifact-refresh-1545-2026-12-25`, `final-audit-2026-12-25`, `docs-cleanup-2026-12-25`, `resources-instance-2026-12-25`, `l3model-2026-12-25`, `docs-1611-2026-12-25`, `p03-intoyr-2026-12-25`, `artifact-refresh-1611-2026-12-25`, `docs-1694-2026-12-25`, `modelp-2026-12-25`, `docs-1701-2026-12-25`, `h1-link-2026-12-25`, `docs-1734-2026-12-25`, `docs-1735-2026-12-25`, `checker-hardening-2026-12-26`, `arbk-2026-12-26`, `proof-closures-2026-12-26`, `runtime-integration-2026-12-26`, `real-elf-2026-12-26`, `h1-step-sound-2026-12-26`, `docs-1803-2026-12-26`, `docs-1806-2026-12-26`, `reskmodel-2026-12-26`, `reskreplay-2026-12-26`, `reskleaf-2026-12-26`, `l2sim-generic-2026-12-26`, `checker-rattleframe-2026-12-26`, `checker-analyzer-2026-12-26`, `docs-1833-2026-12-26`, `checker-restoreprov-2026-12-26`, `docs-145-2026-12-26`, `table-witness-2026-12-26`, `checker-crossbase-lea-2026-12-26`, `docs-1851-2026-12-26`, `checker-pointerarith-2026-12-26`, `e11-tabletop-2026-12-26`, `docs-195-2026-12-26`, `checker-rbpfallback-ops-2026-12-26`, `docs-218-2026-12-26`, `checker-leave-ripmem-2026-12-26`, `docs-248-2026-12-26`, `checker-tooling-elf-2026-12-27`, `docs-268-2026-12-27`, `leafk-2026-12-27`, `checker-widen-forms-2026-12-27`, `docs-1876-2026-12-27`, `checker-forms-round2-2026-12-27`, `misc2-2026-12-27`, `docs-1885-2026-12-27`, `l2sim3-2026-12-27`, `checker-hardening-round3-2026-12-27`, `docs-1887-2026-12-27`, `trim-imports-2026-12-27`, `checker-index-constfold-2026-12-27`, `docs-384-2026-12-27`, `checker-const-index-2026-12-27`, `docs-392-2026-12-27`, `checker-const-prop-2026-12-27`, `docs-424-2026-12-27`). Index in `research/README.md`. |
| [research/drafts/](research/drafts/) | Historical isolated-check snapshots of the layers merged in round 3 (`Term.antt` 70, `Witness.antt` 57 + `Theorem1.antt` 13, `Allow.antt` pile); the checked library is under `m1/rattle/logic/stack/src/` at 1915 declarations in 41 modules. L2 additions were never a separate draft file. |
| [audit/](audit/) | 2026-12-22 audits (consistency, deep M1 library audit, implementation round 1) and 2026-12-23 reports (`doc-corrections`, `paper-eval-revision`, `implementation-round-2`); round-3 merge check in `research/merge-round3-2026-12-24.md` (457 declarations), the 2026-12-24 module reports in `research/` (729 → 753 declarations), the 989 batch reports (`l2sim-inhabit`, `intoy-fix`, `keepbe`, `eval-harness`; 989 declarations) the 1341 batch reports (`concrete-t1`, `port-intoyr`, `vacuity-audit`; 1341 declarations), the 1465 batch (`portr2`, `artifact`, `docs-1465`; 1465 declarations in 23 modules), the 1545 batch (`leaf-close`, `docs-1545`; 1545 declarations in 24 modules), the 1562 batch (`resources-instance`; 1562 declarations in 25 modules), the 1611 batch (`l3model`, `docs-1611`; 1611 declarations in 26 modules), the 1694 batch (`p03-intoyr`, `docs-1694`; 1694 declarations in 27 modules), the 1701 batch (`modelp`, `docs-1701`; 1701 declarations in 27 modules), the 1734 batch (`h1-link`, `docs-1734`; 1734 declarations in 28 modules), the 1735 batch (`docs-1735`; 1735 declarations in 28 modules), the 2026-12-26 first two batches (`checker-hardening`, `arbk`, `proof-closures`, `runtime-integration`, `real-elf`, `h1-step-sound`, `docs-1803`, `docs-1806`; 1806 declarations in 32 modules), the 2026-12-26 third batch (`reskmodel`, `reskreplay`, `reskleaf`, `l2sim-generic`, `checker-rattleframe`, `checker-analyzer`, `docs-1833`; 1833 declarations in 38 modules), the 2026-12-26 fourth batch (`checker-restoreprov`, `docs-145`; cert-checker 145), the 2026-12-26 fifth batch (`table-witness`; 39 modules, 1851 declarations, cert-checker 168; `checker-crossbase-lea`, `docs-1851`), the 2026-12-26 sixth batch (`checker-pointerarith`; cert-checker 195; E11 `e11-tabletop` documentary mapping; `docs-195`), the 2026-12-26 seventh batch (`checker-rbpfallback-ops`; cert-checker 218; rbp-Top gap fallback + neutral integer codegen forms; `docs-218`), and the 2026-12-26 eighth batch (`checker-leave-ripmem`; cert-checker 248; explicit Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms; `docs-248`), and the 2026-12-27 ninth batch (`checker-tooling-elf`; cert-checker 268; tooling layer `certcheck/tooling.py`/`certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/`; `docs-268`), the 2026-12-27 tenth batch (`leafk`; 40 modules, 1876 declarations, `LeafK` 25; cert-checker 313; bounded widening, `shld`/`shrd`/`movbe`/`crc32`, `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures; `checker-widen-forms`, `docs-1876`), the 2026-12-27 eleventh batch (`checker-forms-round2`; cert-checker 335; P2 window transient call dip, `0F AE` fences/clflush, 11-function fixture + probes 11..16; `docs-1885`), and the 2026-12-27 twelfth batch (`misc2`; 40 modules, 1885 declarations; `Term` 75 P2 root fuel, `L3Closure` 52 `l3cMeetsClaim_gen` + projections, `H1Link` 34 `AllowSoundSt_used`; `docs-1885`), and the 2026-12-27 thirteenth batch (`l2sim3`; 41 modules, 1887 declarations; `L2SimBudget` 2 `callFitsState_brMirCallsStep`/`runB_step_match`, `L2SimBridge.brMirCallsStep` pub, `Lib` 40 exports + `Lib` = 41 modules; cert-checker 348 with `checker-hardening-round3` 13 tests; `docs-1887`), and the 2026-12-27 fourteenth batch (`trim-imports`; 41 modules, 1887 declarations, 0 warnings, peak 18431.8 MB; cert-checker 384 constant-index folding; `checker-index-constfold`, `docs-384`), and the 2026-12-27 fifteenth batch (library unchanged 41/1887 zero warnings peak 18431.8 MB; cert-checker 392 round 5 32-bit/sign-extended const forms + no-base SIB note + fixture 12 certified mir 0..11 / probe 18; `checker-const-index`, `docs-392`), and the 2026-12-27 sixteenth batch (library unchanged 41/1887 zero warnings peak 18431.8 MB at `2f972ab`; cert-checker 424 round 6 constant propagation: `decode.py` additive `const_op`/`const_src`/`const_width`/`const_arg`, `checker.py` `_const_result` shared helper, 32 tests in `tests/test_index_constprop.py`, 3 updated expectations in `tests/test_index_constfold.py`, no fixture changes; eval 424; artifact 227 checksum entries; `checker-const-prop`, `docs-424`), and the 2026-12-29 batch (41 modules / **1906 declarations admitted**, 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.5 MB at the 18.0 GB cap; `L3Closure` 54 `l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` 26 `theorem1_leaf_K_erun_ok`, `H1Link` 36 `AllowSoundSt_of_credit`, `Term` pub marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` 96 formal blocker package `toyA_call_const`/`codeP1_zero_shape`/`codeP2_zero_shape`/`codeP2_base_shape`/`codeP2_rec_shape`/`codeP3_zero_shape`/`codeP1_enter_required`/`codeP2_enter_required`/`codeP3_enter_required`/`res_no_fault`/`res_no_handled_call`, `L2SimBridge` 6 `flatCallBudget_of_succ` + visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`, `L2SimBudget.project_calls_callFits` reverted at 4718592 bytes/18429.4 MB; cert-checker 708/708 tests round 7 constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` + real-ELF shapes RELRO/dynamic/symbol/PT_LOAD alignment + hardening folded restore/widening/manifest/CODES audit + E7 prep Linux script + `backend_forms_pie` fixture; eval 125 rows E7-SUITE 708; artifact `M1-toy-partial-1906`, 263 checksums; `leafk2`, `h1link2`, `aux-p2`, `p03-realizability`, `l2sim4`, `checker-round7`, `checker-e7-prep`, `docs-1906`). |
| [artifact/](artifact/README.md) | Artifact package skeleton (commit `9cc291f`): `verify.py` (static 41-module/1915 toy-library scan, 27/27 budget and 838/838 cert-checker tests, dry-run eval harness, manifest generator, hashes; never invokes `antt`), `reproduce.ps1`, `manifest.json`, `checksums.sha256`, `verify-output.txt`, README; current stage `M1-toy-partial-1915`, `RESULT: PASS`; refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`; `RESULT: PASS`); not the P3.5 build output and not paper results. See [`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md). |
| [prototype/budget/](prototype/budget/README.md) | P0 canonical budget Python stdlib prototype: parser, normalizer, hashing, evaluator, CLI, 27/27 passing tests; not a P0 implementation. |
| [prototype/manifest/](prototype/manifest/) | Manifest-generator prototype (`gen_manifest.py`, README, sample check log and sample manifest; Python stdlib); sample output only, not the P3.5 generated manifest. |
| [prototype/eval/](prototype/eval/) | Dry-run E1'–E12' evaluation harness skeleton: runner, manifest generator/verifier, static preregistration tables, captured 753/15 toy check log; 125 rows (69 pass, 0 fail, 56 blocked); deterministic manifest; parses a captured log and never invokes `antt`; harness-shape checks only, not paper results and not an E1–E10 execution. |
| [prototype/cert-checker/](prototype/cert-checker/README.md) | Python 3 stdlib `rq1-stack-cert/1` checker prototype: canonical JSON, ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget arithmetic (`reserve == 4112`, `E_rt >= 16`, `threshold = B_root + E_rt + E_sig`), interval post-fixpoint, probe policies, 52 codes, reference analyzer for small fixtures; **838/838 tests pass, no skips** (`python -m unittest discover -s tests`; 2026-12-30 round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d integrated: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups, +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9 → 773; red-team round 10b (+15 `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed; one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`) → 788; red-team round 10c (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation) → 806; red-team round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed: atomic ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`) → 838; 2026-12-29 round 7 integrated: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded restore/widening/manifest/CODES audit +30, E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture +9; 424 baseline + 9 + 32 + 38 + 30 = 708; + 25 red-team round 8 + 12 ET_EXEC + 19 decoder round 9 + 18 red-team round 9 = 708; + 43 round 10 (`tests/test_round10_decoder.py`) = 751; + 22 red-team round 10 (`tests/test_redteam_round10.py`) = 773; + 15 red-team round 10b (`tests/test_redteam_round10b.py`) = 788; + 18 red-team round 10c (`tests/test_redteam_round10c.py`) = 806; + 32 red-team round 10d (`tests/test_redteam_round10d.py`) = 838); 2026-12-27 round 6 (+32 tests in `tests/test_index_constprop.py`: decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit; 32-bit zero-extend; overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers, 43 cases unchanged; no fixture changes: 12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`; limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`), 2026-12-27 round 5 (+8 tests: 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, partial-width/copy writes still kill, no-base SIB `[index*scale+disp]` constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 incl. 11 `const_index_fold` @0x1640 phi 80 + probes mir 12..18 incl. 18 `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750; elf sha256 `48819adf...`, plan `bc978e60...`, TEXT_SPAN 0x800; `tests/test_hardening_round3.py` manifest ids 0..11), 2026-12-27 round 4 constant-index folding (36 tests in `tests/test_index_constfold.py`: `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves; intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave; `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)` and folded Push/Pop bounds with pop post-pop rsp; folded Push/Pop phase-3 validation in the analyzer; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay green; limits: only full-width immediate movs per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB `[index*scale+disp]` not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), 2026-12-27 round 3 hardening (13 tests in `tests/test_hardening_round3.py`: fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; `tests/test_certcheck.py` unchanged `1ea045d8b83c`), 2026-12-27 round 2 (P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip: peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject; decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (`Neutral`, no GPR/memory, no prefixes/REX) and `0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata `Neutral`; provenance/indexed/red-zone/rbp rules apply; other `0F AE` forms reject); ELF fixture expanded to 12 certified functions mir 0..11 (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32, 11 `const_index_fold` phi 80) + probes mir 12..18 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, 18 `killed_const_index_probe`, text span 0x800); elf sha256 `48819adf...` (16384 B), plan `bc978e60...`; 22 new tests in `tests/test_forms_round2.py`; `tests/test_certcheck.py` unchanged `1ea045d8b83c`), 2026-12-27 widening/forms round (bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand metadata `index_reg`/`scale`/`sib_base_reg` with `indexed_stack_access`/`stack_ptr_escape` reject codes; `enter`/`ret imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures; 45 new tests in `tests/test_widen_and_forms.py`), 2026-12-27 tooling round (`certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`; `certcheck/emit_cli.py emit|verify|verify-manifest`; 20 new tests in `tests/test_tooling.py`; deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`, 16384 B, sha256 `e6f85991...`; 12 remaining real-Rattle-ELF rejection points), hardened 2026-12-26 (decoder forms, P2 window in claim/explicit policies, dynamic-edge tightening, realistic PIE/backend ELF fixtures, Rattle frame shape with `LeaStackAddr`/non-VEX `movaps`/above-entry callee-saved frame saves/protected return slot `[0,8)`/matched `mov rsp,reg` restores/analyzer rbp intervals, analyzer intra-function jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit probe witnesses for matched restore drops >= 4096, 64-bit `mov GPR,rsp` copy origins, spilled stack-pointer restore provenance with exact static rsp drift, targeted rbp fallbacks, cross-base spilled restore slots canonicalized via the tracked in-block rbp-rsp gap and exact static rsp drift, `LeaStackAddr`-derived stack access resolution (`[reg+k]` accesses mapped to stack depth with rsp drift tracking; overwrite/branch/call/rbp-write ends provenance; rbp Top rejects `fp_unknown`, except via the tracked in-block rbp-rsp gap fallback), 64-bit `mov GPR,rbp` copy origins, provenance-preserving pointer arithmetic (exact 64-bit `add/sub reg,imm` incl. accumulator `05`/`2D`, `lea reg,[reg+k]`, `inc/dec reg`, pure 64-bit `mov reg,reg` copies) feeding accesses, matched restores and spilled-slot origins, rbp-Top gap fallback for rbp-based `LeaStackAddr` accesses/direct rbp `StackOp`s/call-jmp `[rbp+disp]`/probe touches/matched restores/rbp-slot spilled origins (checker+analyzer; unmatched rbp Top still `fp_unknown`), decoder neutral integer codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W, `98`/`99` cbw/cwde/cdqe/cwd/cdq/cqo, `9F` lahf, `9B` wait, endbr64, multi-byte nop), explicit `Leave` class for `C9` (transfer `rsp := rbp; pop rbp` with depth `rbp_depth - 8`, rbp Top, saved-rbp read bound `rbp_hi + 8`, rbp-Top gap fallback, non-singleton interval bounds, P2 window drop accounting, P3 explicit probe requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory (`FF /6`) / pop r/m64 register-memory (`8F /0`) forms with stack source/destination bounds, red-zone, `fp_unknown` gap fallback, and spilled-restore matcher abort on memory pop; remaining gaps: `enter` (`C8`) and `ret imm16` rejected, privileged/runtime forms rejected, non-constant indexed stack-derived accesses rejected `indexed_stack_access` (constant-index folding for full-width immediate movs in round 4), post-escape non-stack reads rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]` through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown pointer arithmetic, drift through unknown writes, no proved x86 checker; reference model only, not the proved checker. |
| [witnesses/](witnesses/README.md) | Candidate witness sources `w_frame_16m.rt`, `w_frame_5m.rt`, `w_rec.rt`, `w_heap.rt`; surface-syntax verified only, never compiled/proved/run (no `rattle` binary). |

**Reading order:** `first-actions.md` → `design-decisions.md` → `proof-obligations.md` →
`m1-killgate.md` → `m1-status.md` / `m1/README.md` → `STACK-BOUNDED.md` /
`p0-budget-interface.md` → `evaluation-plan.md` / `paper-outline.md` →
`related-work-notes.md` → `runtime-notes.md` / `witness-notes.md`.

## Facts that drive the design

- `MayEndAs _ (aborted _) _ = Unit` (`Guarantee.antt:69–71`) accepts every non-panic abort;
  `total` quantifies `Terminates` over fair runs (`:127–128`) and has no existence claim.
- `Machine.runs_out` has four stack-exhaust sites (`for_frame`, `for_scope`,
  `allocate_stack`, `find_thread_local`) plus `for_tables → table_overflow`; `Limit.DoesOnly`
  covers requests/panic/heap only and `Fold.Allows`/`MayAbort` leave stack/table/type
  unrestricted.
- `RuntimeConfig.stack_size` is the thread default (and a fallback/floor in the main claim
  path), not the root budget; the new `main_stack_budget`/`main_runtime_reserve` fields are
  proposed. Runtime `reserve = 4112` already covers the vDSO page and helpers below `r15`, so
  `E_rt` counts it once.
- Optimization levels available at the commit are `Dev`, `-O3`, `--baseline`, and
  `-O3 --whole-program` (not O0–O2 or LTO); symbolic weights make certificates/rechecks
  per-image rather than per-proof rewriting.
- Closest prior work already covers individual pieces (Quantitative CompCert PLDI'14,
  Stack-Aware CompCert POPL'19, CompCertELF OOPSLA'20, CakeML OOPSLA'20, CerCo, Atmosphere
  KISV'23/SOSP'25). The novelty claim is the **conjunction**: a stack-abort-forbidding
  judgment in a total-contract logic, a weight table bound to a decidable certificate over
  the final ELF bytes, and a checked runtime stack-claim handshake — "to our knowledge".
  See [`related-work-notes.md`](related-work-notes.md).

## Status

**2026-12-23 batch, round 3, 2026-12-24 modules, 989 batch, 1341 batch, 1465 batch, 1545 batch, 1562 batch, 1611 batch, 1694 batch, 1701 batch, 1734 batch, artifact package and status reconciliation (read first):**
six independent audits/research passes from 2026-12-22 plus the 2026-12-23 and 2026-12-24
batches are indexed in [`research/README.md`](research/README.md). Implementation round 1 is
reported in
[`audit/implementation-round-1-2026-12-22.md`](audit/implementation-round-1-2026-12-22.md),
round 2 in
[`audit/implementation-round-2-2026-12-23.md`](audit/implementation-round-2-2026-12-23.md),
round 3 (the draft merge, 2026-12-24, commit `5d4a10b`) in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md), the
2026-12-24 modules in [`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md),
[`research/replay-2026-12-24.md`](research/replay-2026-12-24.md) and
[`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md), and the late batch in
[`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md),
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md),
[`research/cert-checker-2026-12-24.md`](research/cert-checker-2026-12-24.md), and the 989
batch in
[`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md),
[`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md),
[`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md),
[`research/eval-harness-2026-12-24.md`](research/eval-harness-2026-12-24.md), and the 1341
batch in
[`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md),
[`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md) and
[`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md), and the 1465
batch in [`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md),
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md) and
[`research/docs-1465-2026-12-24.md`](research/docs-1465-2026-12-24.md), and the 1545 batch in
[`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md) and
[`research/docs-1545-2026-12-25.md`](research/docs-1545-2026-12-25.md), the 1562 batch in
[`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md), and the
1611 batch in [`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md), the 1694
batch in [`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md), the 1701
batch in [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md), the 1734 batch in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md), plus the
docs passes [`research/docs-cleanup-2026-12-25.md`](research/docs-cleanup-2026-12-25.md),
[`research/docs-1611-2026-12-25.md`](research/docs-1611-2026-12-25.md),
[`research/docs-1694-2026-12-25.md`](research/docs-1694-2026-12-25.md),
[`research/docs-1701-2026-12-25.md`](research/docs-1701-2026-12-25.md) and
[`research/docs-1734-2026-12-25.md`](research/docs-1734-2026-12-25.md) and
[`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md). The audits found that
`has_res` was **false as stated** (one `ResProof.args` could not cover a universal `Keep_B`;
P2 at `B = 96` admitted a failing `x = 1` run). Round 1 fixed that design: `ResProof` is now
a family over an admitted-arguments predicate, `no_P2_at_96` is checked, and the tree was
green at 220 declarations. Round 2 added 40 declarations in `Toy.antt` (`InToy`,
`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven `StackStep`
constructors, `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`,
`no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`), bringing the
library to 279. Round 3 merged all four checked draft layers: `Term.antt` (70),
`Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell pile with
`Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy
120 → 124), plus the split `d_call.spend` consumed by `ResCtx`/`step_match_enter`; the
library was then 457 declarations in 9 modules. On 2026-12-24 four further modules landed:
`L3.antt` (50, `7dc9e27`), `L2Sim.antt` (54, `98f051d`), `Replay.antt` (79, `0409a1e`) and
`HasRes.antt` (89, `97877a3`), bringing the library to **729 declarations in 13 modules**.
`HasRes.antt` proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w
K_toy B` for `K_toy` (O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2`
with no `RootFuel` hypothesis, O6 `ending_toy`, O7 `has_res_toy`/`has_res_HasRes`). The late
batch (commit `ba8b7c2`) grows `Theorem1.antt` 13 → 16 (`T1Hyp_toy`, `T1Hyp_close`,
`theorem1_restricted_closed`; `has_res` derived from `HasRes.has_res_HasRes` for `K_toy`) and
adds `Theorem1Closed.antt` (14: `replay_keep_BE`, the old-only bridge `OldStepE`/`OldStepBE`/
`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`,
`replay_has_res_old`) and `Theorem1L3.antt` (7: `l2model_l3`, `theorem1_l3`,
`theorem1_l3_toy`), bringing the library to **753 declarations in 15 modules**. The 989 batch
(commits `9e0d50b`/`503de89`) adds `ToyProgram.antt` (35: concrete `leafDecls`/`leafFunction`/
`leafCode`/`leafProgram` and `intoy_uninhabited : (p) (code) → InToy p code → ⊥`),
`L2SimInhabit.antt` (47: `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/
`validNoCallFaultCall`, `stutterRun`, `callR`, `l2simCall`, `l2simCallNoStackFault`,
`concreteFlatCallFits`), `InToyFix.antt` (60: repaired wrapper-aware `InToyR` with
`leafInToy`/`leafInToyTables`/`leafResProof`/`wrap_res`, `ToyCodeW`/`toycode_to_W`) and
`KeepBE.antt` (89: `ToyStateInv`, `toy_step_inv`/`toy_run_inv`/`toy_run_old`, `old_to_nse`/
`toy_nse_to_old`, credit `CallFits`, per-run `replay_run_res`/`replay_has_res`/
`replay_has_res_fair`, `IsFair` → `FairMIR` → `FairBE` bridge, `keep_BE_false`), with
`Replay` 79 → 85 (+`OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/
`replay_step_old`), `HasRes` 89 → 90, `Theorem1Closed` 14 → 12, reaching **989 declarations
in 19 modules**. The 1341 batch (commits `ff8908f`/`a116825`/`d75d952`) adds `ConcreteT1.antt`
(87: concrete 4-step leaf run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete`,
concrete leaf `ResProof`s `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`, concrete
L3 fields `leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/
`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafWitness`/`leafExplains`, `LeafT1Concrete`/
`leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`,
`theorem1_leaf_toy`), `PortR.antt` (171: wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/
`LiveMatchR`/`MatchStateR`, `step_match`/`stepB_match`/`run_match`/`root_lm`/`init_match`/
`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/
`has_res_no_faults`, `theightR`/`step_toy_enter`/`run_terminates_toy2`/`ending_toy`,
`has_res`/`has_res_HasRes` for `InToyR`, concrete `leaf_keep_R`/`leaf_keep_tables_R` for
`Keep_BR PortNilArgs`) with `InToyFix` 60 → 62 (`ToyCodeA`/`CodeAdm`/`InToyR.code_adm`), and
`Vacuity.antt` (92: `t1hyp_empty`/`t1hyp_toy_empty`, `keepBE_leaf_false` for all `K`/`B`,
`keepB_leaf_zero_false`, `enter_leaf_never_abortTree`, vacuous `theorem1Statement_witness`/
`hasRes_witness`/`hasResNoFaults_witness`, inhabited `Starts_B`/`RunB`/`FairB`/`Runs_B`/
`Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/
`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`/L3 records/`Term` fuel records), reaching
**1341 declarations in 22 modules**. The 1465 batch (commit `1f3068e`) adds `PortR2.antt` (124:
`InToyR` toy invariant, old-only replay/`Keep_BR`/fairness bridge, Theorem 1 over `InToyR`,
concrete `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining,
sharp `B = 64` `Keep_BR` threshold at the leaf) with visibility-only `pub` marks in
`PortR`/`ConcreteT1`/`Theorem1L3`/`Witness` and `pub mod PortR2` in `Lib`; legacy
`KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` are intact and legacy-`InToy`
shaped, reaching **1465 declarations in 23 modules**. The 1545 batch (commit `8f8487a`) adds
`LeafClose.antt` (80: finite-reachability `lcLeafNoResidual : NoResidualAbort K_toy
leafProgram`; refutation of the universal `is_built`/`handshake_code` fields with exact
obstruction `lcEmptyPreambleNoHandshake` and strongest variant `lcIsBuiltToHandshake`;
concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`;
`lcLeafReplay`; fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`)
with `pub mod LeafClose` in `Lib`; no other file changed; reaching **1545 declarations in 24
modules**. The 1562 batch (commit `30e077f`) adds `ResourcesInst.antt` (17: concrete closed
`modelR : Resources`/`modelT : Table ⦃R = modelR⦄ ℕ` via trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, `allowModel`/`allowModel_zero`,
`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves,
`res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`) with `pub mod ResourcesInst`
in `Lib`, dependency modules 180 → 229, reaching **1562 declarations in 25 modules**;
the 1611 batch (commit `aaabd75`) adds `L3Closure.antt` (49: leaf refutation of
`HypToyL3R`/`HypL3R` and `L3ModelL3R`, inhabitation of `LeafHypPointed`/`T1CoreR`/
`SequentialSubset leafProgram`/`MeetsClaim_φ`, returned-run-restricted witnesses,
`l3cLeafConcl`) with `pub mod L3Closure` in `Lib` and visibility-only `pub` marks in
`ConcreteT1`/`LeafClose`/`PortR2`, reaching **1611 declarations in 26 modules**; the 1694
batch (commit `4c6d887`) adds `P03Concrete.antt` (83: concrete P0 MIR `Program` `p0Program`
with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values
`pc_Cfinal_bool`/`pc_Cfinal_ret0`; formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`; new
non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R`
for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved) with `pub mod P03Concrete`
in `Lib` and visibility-only `pub wrap` in `InToyFix`, reaching **1694 declarations in 27
modules**; the 1701 batch (commit `1270a29`) grows `ResourcesInst.antt` 17 → 24 with
`P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`),
`P3_model` (all `B ≥ 104`) and `rowP0_model`–`rowP3_model` over `modelR`/`modelT` (all four
P-code tables now have concrete `ResProof`/`ResRow` instances), reaching **1701 declarations in 27
modules**; the 1734 batch (commit `76e1a9f`) adds `H1Link.antt` (33: concrete carrier
semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`,
`allow_possible : (n) → AllowPossible n`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/
`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSound`/
`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`,
missing-cell weakening `AllowPossible_drop`/`AllowPossible_drop_model`, and the `Saved`/
`CtxPossible` split/rejoin context invariant `CtxPossible_nil`/`CtxPossible_call`/
`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`) with `pub mod H1Link` in `Lib`
(27 re-exported modules; `Lib` is module 28), reaching **1734 declarations in 28 modules**
(only `H1Link.antt` (new) and one `Lib.antt` line differ from the 1701 tree; no trusted edit);
the 1735 batch (commit `b3d0f13`) makes `Toy.P2_universal` `pub` and grows `ResourcesInst.antt`
24 → 25 with `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w
codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`), so universal P2 at 8256 is
added as `P2_universal_model` (`Toy.P2_universal` is now `pub`), reaching **1735 declarations
in 28 modules**; the 2026-12-26 batch adds `ResK.antt` (43: `KZeroOK`, `resproof_ignore_K`,
generic `has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight leaf run,
`hasresR_leaf_K_bad_false` refuting unrestricted arbitrary-K `HasResR`), `H1StepMatch.antt`
(8 → 9: all-constructor `StepMatchPossible` wrapper, plus `StepBMatchPossible` at `fa9c8f9`),
`H1StepSound.antt` (2, new module at `fa9c8f9`: `stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt`
threading model-level `AllowSoundSt` through live-to-live steps), `L2SimHalting.antt` (17: non-degenerate
`l2simHalting` over `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call
`valid_phi_leaf_call_fits`, `haltingClosure`) and visibility-only `pub` marks in
`Check`/`ConcreteT1`/`L2SimInhabit`, reaching **1806 declarations in 32 modules**; the
third batch (`ff924d5`) adds `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `L2SimBridge` 5,
`L2SimValidR` 1 and `L2SimValidRLeaf` 1 (six new modules, +27 declarations; `Lib` adds six
`pub mod` lines, 774 bytes / 42 lines / 37 exports), reaching **1833 declarations in 38
modules**, and hardens the cert-checker 97 → **125 tests** (Rattle frame shape, analyzer
jump-table CFG edges, explicit probes for matched restore drops); `e36a3c4` had hardened the
cert-checker to 97 tests and refreshed the dry-run eval outputs (results sha256
`3b70664a...`, manifest `1b4d8bd7...`), and `ff924d5` refreshes them again (results sha256
`febaa63b...`, manifest `ac09c46c...`; 125 rows = 69/0/56); the fourth batch (`061c136`)
advances the cert-checker 125 → **145 tests** (spilled stack-pointer restore provenance,
64-bit `mov GPR,rsp` copy origins, targeted rbp fallbacks) and refreshes the eval outputs
again (results sha256 `e2057567...`, manifest `1fb8c356...`; 125 rows = 69/0/56); the fifth
batch (`71713cc` on `d29e743`) adds `TableWitness` 18 (39 modules / 1851 declarations) and
advances the cert-checker 145 → **168 tests** (cross-base spilled restore slots,
`LeaStackAddr`-derived stack accesses), refreshing eval outputs again (results sha256
`818d1700...`, manifest `7c99a856...`; 125 rows = 69/0/56, cert-checker 195), then the seventh batch (`d5b4e30`) advances the cert-checker 195 → **218 tests** (rbp-Top gap fallback, neutral integer codegen forms) and refreshes eval outputs to results sha256 `d0ab4336...`, manifest `bac868b6...` (125 rows = 69/0/56, cert-checker 218), then the eighth batch (`7a793f8`) advances the cert-checker 218 → **248 tests** (explicit Leave C9 semantics, RIP-relative/absolute memory metadata, push/pop r/m64 memory forms) and refreshes eval outputs to results sha256 `f9a5cc9c...`, manifest `39b1f977...` (125 rows = 69/0/56, cert-checker 248), then the ninth batch (`0034605`) advances the cert-checker 248 → **268 tests** (2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar, `emit_cli`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/`) and refreshes eval outputs to results sha256 `d60c1fe3...`, manifest `529ee270...` (125 rows = 69/0/56, cert-checker 268), then `07276ef` adds `LeafK.antt` 25 (arbitrary-`K` closed leaf theorem, `TableWitness` `twRun` embedding and arbitrary-`K` table-ending corollaries; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5; `Lib` 39 exports + `Lib` = 40 modules) reaching **1876 declarations in 40 modules**, and `6bd11dd` advances the cert-checker 268 → **313 tests** (bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` rejection codes, Rattle end-to-end fixtures; 45 new tests in `tests/test_widen_and_forms.py`) and refreshes eval outputs to results sha256 `579a57b4...`, manifest `b247fb14...` (125 rows = 69/0/56, cert-checker 313), then `7dedf3f` advances the cert-checker 313 → **335 tests** (2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences and `0F AE /7` clflush, expanded 11-function ELF fixture + probes mir 11..16, 22 new tests in `tests/test_forms_round2.py`) and refreshes eval outputs to results sha256 `d0cf4677...`, manifest `16b3cef0...`, manifest.yaml `53a99a24...` (125 rows = 69/0/56, cert-checker 335), then `f529373` adds misc2 (+9 declarations: `Term` 70 → 75 with `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the P0–P3 `RootFuel` family, `L3Closure` 49 → 52 with `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`, `H1Link` 33 → 34 with `AllowSoundSt_used`; `Lib.antt` unchanged; `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) reaching **1885 declarations in 40 modules**, with artifact refreshed to `M1-toy-partial-1885` (335 cert tests, 213 checksums after `docs-1885`), then `ca72f75` adds `L2SimBudget` (+2 declarations: `callFitsState_brMirCallsStep`, `runB_step_match`; `Lib.antt` adds `pub mod L2SimBudget`, 40 `pub mod` exports + `Lib` = 41 modules; visibility-only `pub` mark on `L2SimBridge.brMirCallsStep`) reaching **1887 declarations in 41 modules**, and `aa661f6` advances the cert-checker 335 → **348 tests** (2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found) and refreshes eval outputs to results sha256 `d64c875b...`, manifest `620117f5...`, manifest.yaml `bb4c3c83...` (125 rows = 69/0/56, cert-checker 348), with artifact refreshed to `M1-toy-partial-1887` (348 cert tests, 217 checksums before `docs-1887`, 218 after); then `2f972ab` trims 890 wrapper-reported unused import names across 29 `logic/stack/src/*.antt` files (header `use` lines only, 0 declaration changes, `Lib.antt` untouched, still 41 modules / 1887 declarations) with canonical wrapper check exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap (no memory headroom recovered: trim work-tree 18431.9 MB vs baseline 18431.5 MB, so the cap-blocked L2Sim call-budget routes `flatCallBudget_callRun`/`flatCallBudget_of_succ`/`cdStepLeLive`/`cdStepLe`/`cdMoveLe` stay blocked, nothing reverted; misc2 reverted `AllowSoundSt_of_credit` at 18431.5–18431.9 MB; l2sim3 reverted routes at 18431.6–18432.0 MB), and `01c2527` advances the cert-checker 348 → **384 tests** (2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; `tests/test_certcheck.py` unchanged) and refreshes eval outputs to results sha256 `27f1b943...`, manifest `bcba6f55...`, manifest.yaml `8ef1c034...` (125 rows = 69/0/56, cert-checker 384), with artifact refreshed to `M1-toy-partial-1887` (384 cert tests, 221 checksums before `docs-384`, 222 after), then `4b4db4f` advances the cert-checker 384 → **392 tests** (2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned (already tracked in `decode.py`), high-bit zero-extension store rejects, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject `indexed_stack_access`; no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved, provenance index still `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (18 `killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids `range(11)` -> `range(12)`) and refreshes eval outputs to results sha256 `df41e828...`, manifest `17361a33...`, manifest.yaml `3736da83...` (125 rows = 69/0/56, cert-checker 392), with artifact refreshed to `M1-toy-partial-1887` (392 cert tests, 223 checksums before `docs-392`, 224 after), then `64e5b2a` advances the cert-checker 392 -> **424 tests** (2026-12-27 round 6 sound intra-block constant propagation: `decode.py` additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 32 new tests in `tests/test_index_constprop.py`, 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers; no fixture changes (12 certified mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`) and refreshes eval outputs to results sha256 `50f1b276...`, manifest `8e819e1d...`, manifest.yaml `6e66b924...` (125 rows = 69/0/56, cert-checker 424), with artifact refreshed to `M1-toy-partial-1887` (424 cert tests, 226 checksums before `docs-424`, 227 after); the runtime report records the
33-file patch in `work-runtime2` (**do not merge yet**), and the real-ELF report records no
ELF produced and zero rows blocked solely on an ELF (P3.5 blocked). An
[`artifact/`](artifact/) package
skeleton (commit `9cc291f`: `verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`,
README; refreshed to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 424 cert tests, 227 checksum entries, `RESULT: PASS`)) landed alongside. Key
findings: legacy `InToy` is provably **uninhabited**, so legacy-`InToy` theorems
(`HasRes.has_res`, `Toy.step_match`/`run_match`, `Witness`, `T1Hyp.in_toy`) are vacuous;
`InToyR` is inhabited and the toy match/HasRes layer is ported to it in `PortR.antt` (`has_res`
for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`), and the old-only replay/`Keep_BR`/
fairness/Theorem 1 wiring in `PortR2.antt` (`replay_run_res_R`/`replay_has_res_R`/
`replay_has_res_fair_R`, `T1HypR`/`T1CoreR`/`T1HypR_close`/`theorem1_restricted_R`,
`leaf_keep_toyw_R` for `64 ≤ B`, `theorem1_leaf_toy_R_core`, `witness_fails_keep_BR_leaf` for
`B < 64`), while legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; `T1Hyp`/
`T1Hyp_toy`/`HypL3`/`HypToyL3` are empty (`Vacuity`); `L2Sim` was inhabited only degenerately by `L2SimInhabit.l2simCall`
(constant `callR`, pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`) and `L2SimHalting.antt` (17) adds the non-degenerate halting `l2simHalting` over `leafRun`/`callRun`; per-run
`Keep_BE` clauses, the `IsFair` fairness bridge and credit-based `CallFits` are proved
(including the `R` versions), while unrestricted `Keep_BE` is false (`keep_BE_false`;
`Vacuity.keepBE_leaf_false` for `leafProgram`; `keep_BE_R_false` for `Keep_BE_R`) and
`NotStackExhaustStep` remains the exact run hypothesis (not derivable from `InToy`/`ToyCode`
alone). `LeafClose` closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes
the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/
`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the
fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining
hypotheses beyond `R`, `T`, `it`). `L3Closure` (52: at `f529373` it adds the general
`MeetsClaim_φ` constructor `l3cMeetsClaim_gen` plus `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`
projections on top of the 49-declaration 1611 batch) refutes `HypToyL3R`/`HypL3R` and
`L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/
`l3cNotL3ModelL3R` via `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/
`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted
`l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`
(`l3cMeetsClaim`), supplies returned-run-restricted witnesses (`l3cModelR_returned`/
`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), and re-exports the closed conclusion
(`l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`,
`l3cLeafFromL3_empty`). `ResourcesInst` (25) constructs the concrete `Resources`/`Table`
model instance (`modelR`/`modelT` from `build_model (a_table ℕ zero)`) and instantiates
`allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32
moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model`, `has_res_model`, closing the "no concrete semantic `Resources`/`Table`
model instance" residual, with the 1735 `P2_universal_model` addition; `H1Link.antt` (33, commit `76e1a9f`) adds concrete carrier semantics
`AllowHolds n g`, `AllowPossible`/`allow_possible`, carrier moves, the credit link
`AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, and
the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit
link from `Allow modelT n` to `StackThread.used`/`B`; still open: cell-level iff/countermodel
for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
cells/`holds`/`table_at` private; exact needed trusted lemma in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and concrete-state
`AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible`
are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in
`H1StepSound.antt` 2; the single-term route hit kernel `ResourceLimit` unfolding `each_below`
at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`).
Still open and outranking the notes below: `HasRes`/
`Keep_BR` for arbitrary `K` (`ResK.antt` proves them for every `K` with `KZeroOK K` and
refutes unrestricted arbitrary-K `HasResR` at the leaf via `hasresR_leaf_K_bad_false`;
`Theorem1.antt` and `T1HypR` still take `HasRes`/`HasResR` as a hypothesis),
`theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over
arbitrary `Exec`), arbitrary-program `L3ModelL3R`/`HypToyL3R` (leaf refuted; unrestricted
legacy `L3ModelL3` at the leaf not refuted), legacy `Replay`/`KeepBE`/`Theorem1*`
still on legacy `InToy`, old `codeP0`–`codeP3` with no concrete `InToyR` inhabitants
(`P03Concrete` proves P0 blocked, documents P1–P3 blockers, and supplies a new
non-empty-argument `puInToy`; P0–P3 threshold realizations unachieved),
the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree
simulation (`L2SimHalting` proves `l2simHalting`/`l2simHaltingNoStackFault`/root-call
`valid_phi_leaf_call_fits`/`haltingClosure`), executable/MIR correspondence
(`RunOf`/`Explanation` → `MIRRun`), `NotStackExhaustStep`, the remaining H1 residuals
(cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`)
threading; `H1StepMatch` 9 proves the all-constructor `StepMatchPossible` wrapper and
`StepBMatchPossible`; model-level `AllowSoundSt` threading is proved in `H1StepSound.antt` 2;
possibility-level link proved in `H1Link.antt` 34, with `AllowSoundSt_used` at `f529373`), and the restricted Theorem 1
(`Theorem1.antt`/`Theorem1Closed.antt`/`Theorem1L3.antt`/`ConcreteT1.antt`/`PortR2.antt`/
`LeafClose.antt`/`L3Closure.antt`/`P03Concrete.antt`/`H1Link.antt`)
being conditional on `HasRes`/`HasResR`, named L2/L3 model lemmas and run premises. The root
notes were reconciled to the 1735 state on 2026-12-25, to the 1803 state on 2026-12-26, to
the 1806 state in the second 2026-12-26 pass, to the 1833 state in the third 2026-12-26
pass, to the 1851 state in the fifth 2026-12-26 pass, to cert-checker 195 with the E11
tabletop documentary report in the sixth 2026-12-26 pass, and to cert-checker 218 (rbp-Top gap
fallback + neutral integer codegen forms) in the seventh 2026-12-26 pass, to cert-checker 248
(explicit Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64
memory forms) in the eighth 2026-12-26 pass, and to cert-checker 268 (2026-12-27 tooling round:
strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job`
analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar, `certcheck/emit_cli.py`,
20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture
`tests/fixtures_elf/`) in the ninth pass on 2026-12-27, and to the 1876/40 library state
(`LeafK` 25) with cert-checker 313 (bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`,
indexed operand metadata and `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle
end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`) in the tenth pass on
2026-12-27, and to cert-checker 348 (2026-12-27 round 3 hardening: 13 tests in
`tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured +
100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism,
claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative
frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random
large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52
frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism and
single-byte raw tamper detection; `certcheck/` untouched, no bugs found) with the 1887/41 library
state (`L2SimBudget` 2 `callFitsState_brMirCallsStep`/`runB_step_match`, `L2SimBridge.brMirCallsStep`
pub, `Lib` 40 `pub mod` exports + `Lib` = 41 modules; `Term` 75 P2 root fuel completing the P0–P3
`RootFuel` family, `L3Closure` 52 `l3cMeetsClaim_gen` + projections, `H1Link` 34
`AllowSoundSt_used`) in the thirteenth 2026-12-27 pass, and to the 1887/41 library state with
zero warnings (peak 18431.8 MB; `2f972ab` trims 890 unused import names across 29 files, `use`
lines only, 0 declaration changes; no headroom recovered, L2Sim call-budget route stays
blocked) and cert-checker 384 (2026-12-27 round 4 constant-index folding: 36 tests in
`tests/test_index_constfold.py`, `Instr.const_imm`, intra-block `consts`, `_s64`-reduced
folded accesses and Push/Pop bounds, pop post-pop rsp semantics; limits: full-width immediate
movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not
folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly
encoded far offsets) in the fourteenth 2026-12-27 pass, and to cert-checker 392 (2026-12-27
round 5: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned,
no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking
preserved (provenance index still `indexed_stack_access`), checker.py docstring-only, fixture
12 certified functions mir 0..11 (`const_index_fold` phi 80) + probes mir 12..18
(`killed_const_index_probe` @0x1740), elf sha256 `48819adf...`, plan `bc978e60...`,
`tests/test_hardening_round3.py` manifest ids 0..11; limits: full-width immediate movs only
in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never
folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, TEXT_SPAN 0x800)
in the fifteenth 2026-12-27 pass, and to cert-checker 424 (2026-12-27 round 6 sound intra-block
constant propagation: `decode.py` additive `const_op`/`const_src`/`const_width`/`const_arg`
metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr
imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop
in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap
and out-of-width shifts unknown); `analyzer.py` docstring-only; 32 tests in
`tests/test_index_constprop.py`; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`,
plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register (except same-reg
zero idiom) propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base
SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`) in the sixteenth
2026-12-27 pass; the reports hold the full
corrections and repair order.

- **Complete (design):** grounded source reading, formal counterexample, instrumented
  semantics definitions, theorem statement + precondition ledger, L1/L2/L3 proof-obligation
  split, M1 kill-gate design, evaluation plan, related-work capability audit, runtime/witness
  evidence notes.
- **M1 partial (verified under AnTT, M1 NOT green):** the toy library at
  [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) (`antt-project.json`; `Lib`,
  `StackMachine`, `Allow`, `ResJudge`, `Toy`, `Check`, `Term`, `Theorem1`, `Theorem1Closed`,
  `Theorem1L3`, `Witness`, `L3`, `L2Sim`, `Replay`, `HasRes`, `ToyProgram`, `L2SimInhabit`,
  `InToyFix`, `KeepBE`, `ConcreteT1`, `PortR`, `PortR2`, `LeafClose`, `ResourcesInst`,
  `L3Closure`, `P03Concrete`, `H1Link`, `ResK`, `ResKModel`, `ResKReplay`, `ResKLeaf`,
  `H1StepMatch`, `H1StepSound`, `L2SimBridge`, `L2SimBudget`, `L2SimValidR`, `L2SimValidRLeaf`,
  `L2SimHalting`, `TableWitness`, `LeafK`, `Vacuity`)
  typechecks under Rattle @
  `3237c14` with no new `axiom`/trusted primitive: `RattleStack`: 41 modules, **1887
  declarations admitted**, 0 rejected, 0 holes; 229 dependency modules elaborated (per
  module: `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 34, `H1StepMatch` 9, `H1StepSound` 6, `HasRes` 90,
  `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 5, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47,
  `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50,
  `L3Closure` 52, `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171, `PortR2` 124,
  `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75,
  `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92,
  `Witness` 57; sum 1887;
  round 3 was 457 = 6/111/0/4/72/124/70/13/57;
  round 2 was 279 = 2/81/0/4/72/120; round 1 was 220 with 2/81/0/4/56/77; round 0 was 180
  with 2/80/0/4/33/61; partial round-2 baseline was 239 with 2/81/0/4/72/80). The fresh
  check uses `--arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1` (the old larger
  memory-limit value caused host commit spikes and is stale; the safe wrapper
  `D:\rq1-work\check-stack.ps1` defaults to an 18 GiB Job Object cap because a 16 GiB cap
  OOMs at this size). Proved: `project_step`,
  `project_run`/`project_run_of_runs` (local `ErasedRun` `state`/`step` shape; no fairness or
  goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` yet), the P0–P3 derivations
  (P0/P1/P3 universal over `ToyArgs` at 96 / 112 / 104; P2 per `x` at `64+(x+1)·32` plus
  `P2_universal` at 8256), threshold necessity for P0/P1/P3, `P2_need`, per-`x`
  `P2_threshold_args` and universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`,
  stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`,
  `no_P3_at_103`, `no_P2_x1_at_96`, `rec_need_eq`, root-credit lemmas (`root_step_calls`,
  `entry_le_is_root_guard`, …), the `used_eq` credit invariant (`used_eq_step`, …), strict
  `GapsOK` plus `no_gaps_desc`, toy L2 `valid_sound : Valid code table cert → (r : ToyRun
  code table cert B) →` over `ToyState`/`ToyRun` (live states only: `δ`/depth bound, `used ≤
  B`, indirect-target containment; no `NoCallFault` premise — faulted states are vacuous and
  `toy_stop` is terminal), `N1_rejected`, `target_closure`, `not_in_5_4`, `drop_rejected`,
  `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level), Valid-level branch-jump
  rejection `jump_valid_rejected`/`jump_valid_rejected_all`, and the positive probed-`sub`
  `Valid` fixture `fixtValid : Valid codePosFixt [] fixtCert` (`fixt_probe_witness`,
  `fixtCheck`). Round 2 (40 declarations in `Toy.antt`) added `InToy` (record over
  `Program`/`CodeTable`, including `enter_all`), `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`,
  `step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`,
  `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`
  and `has_res_no_faults : ... → NoStackFault r × NoStackAbort r` (the two no-fault conjuncts
  of `Keep_B`). Round 3 merged: `Term.antt` (70; fuel mirror `FDeriv`/`FCtx`/`LiveFuel`/
  `FuelState`, `step_fuel_enter`/`run_fuel`, `fair_no_infinite_stutter`, `run_terminates`,
  `ends_exists`, `first_actual`/`first_actual_root`, separate `RootFuel`, `rootfuel_P0/P1/P3`
  and at `f529373` `rootfuel_P2` with `p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2`
  at the universal threshold 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family,
  ending witnesses `may_end_as_ret0`/`ending_clause_*`); `Witness.antt`
  (57; `witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`,
  `codeW_resproof_iff`, `witness_abort_*`, `no_resproof_abort`, conditional on
  `Starts_B`/`henter`); `Theorem1.antt` (13; `T1Hyp`, `L2Model`/`L3Model`, `T1Guarantee`,
  `Theorem1Statement`, `theorem1_restricted`, `theorem1_no_faults`, `T1Hyp_no_faults`,
  `T1Hyp_no_res_below`); the `Allow` pile `Allow`/`drop_cells`/`allow_spend`/`Top`/
  `allow_split`/`allow_rejoin` (Allow 2 → 6) with split `d_call.spend` consumed by
  `ResCtx`/`step_match_enter`; and the L2 additions (`Check` 81 → 111 with frame-relative
  `pages_covered`/`probe_pages_covered`, `Gaps_boundary_at_8193`, `valid_frame_at`/
  `valid_touch_frame`/`valid_probe_at`/`valid_probe_pages_at`/`valid_sound_strong`, the
  `valid_sound_faulted_run` counterexample; `Toy` +4 bridge lemmas `keep_B_no_stack_fault`/
  `keep_B_no_stack_abort`/`keep_no_faults_with_valid`/`keep_faults_of_res_and_valid`). The
  2026-12-24 modules add: `L3.antt` (50; record-based `Input`, handshake arithmetic
  `r15`/`main_entry_rsp`/`E_rt_A`/`E_rt_B`/`RoomA`/`RoomB`, `PreambleInstr`, `Exec`,
  `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`,
  spawn-free scanners + `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`,
  `NoResidualAbort`, `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`;
  `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`);
  `L2Sim.antt` (54; absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`, `L2Sim`,
  `ValidNoCallFault`, `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault`
  conditional on `L2Sim`, `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`);
  `Replay.antt` (79; `StackStepE` with `performs`/`violates`/`calls_platform`/
  `misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`, `project_stepE`,
  `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FramesMirror`/`MIRRun`/`FairMIR`/
  `ReplayResult`, `replay_step`/`replay_run`, `for_frame_exhaust_rejected`/
  `call_over_budget_rejected`/`p0_replay_of_run`/`small_replay_example`); `HasRes.antt` (89;
  O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`ToyCtx`/`LiveToy`/`ToyState`/
  `step_toy_enter`/`run_terminates_toy2` with no `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/
  `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`/
  `has_res_HasRes`). The late batch adds `Theorem1.antt` 16 (`T1Hyp_toy`, `T1Hyp_close`,
  `theorem1_restricted_closed`), `Theorem1Closed.antt` 14 → 12 (`replay_keep_BE`, old-only
  bridge `old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`
  [`OldStepE`/`OldStepBE` moved to `Replay`], `has_res_old_keep_BE`, `replay_has_res_old`) and
  `Theorem1L3.antt` 7 (`l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`). The 989 batch adds
  `ToyProgram.antt` (35: concrete `leafDecls`/`leafFunction`/`leafCode`/`leafProgram`,
  **`intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code → ⊥`** — legacy
  `InToy` is uninhabitable), `L2SimInhabit.antt` (47: `flatCert`/`callCode`/`callRun`/
  `validCall`/`phiAgreeCall`/`validNoCallFaultCall`, `stutterRun`, `callR`, `l2simCall` all
  eight `L2Sim` fields, `l2simCallNoStackFault`, `l2simCallBundle`, `flatCallFitsMir`/
  `concreteFlatCallFits`; degenerate: constant `callR`, pure stutter, no `Starts_B`/`Runs_B`/
  `FairB`), `InToyFix.antt` (60: wrapper-aware `InToyR` parameterised by `Admitted`, `wrap`/
  `ToyCodeW`/`toycode_to_W`/`enter_agreement`/`enter_code_toy`, `leafInToy` (`builds_tables =
  false`) and `leafInToyTables` (`builds_tables = true`), `leafResProof` for `NilArgs` at all
  `B`, `wrap_res`/`leaf_wrapped_res(_tables)`) and `KeepBE.antt` (89: `ToyStateInv`/
  `toy_step_inv`/`toy_run_inv`/`toy_run_old`, `old_to_nse`/`toy_nse_to_old`,
  `live_match_call_fits`/`match_call_fits` (CallFits from credit), `replay_run_res`/
  `replay_has_res` (four `Keep_BE` clauses with no old-only premise/`CallFitsRun`/`NoSpawnStep`,
  conditional on `NotStackExhaustStep`), `fair_to_fairMIR` (`IsFair` → `FairMIR`)/
  `fairMIR_to_fairBE`/`fair_to_fairBE`/`may_block_toy`/`replay_has_res_fair`, and
  `keep_BE_false` showing unrestricted `Keep_BE` is false — a toy frame node is a
  `stack_overflow` exhaust site); with `Replay` 79 → 85 (+`OldBy`/`OldMIRStep`/`OldStepE`/
  `OldStepBE`/`replay_by_old`/`replay_step_old`), `HasRes` 89 → 90 (+`toycode_root_call_eq`),
  `Theorem1Closed` 14 → 12. The 1341 batch adds `ConcreteT1.antt` (87: concrete 4-step leaf
  run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete`, concrete leaf
  `ResProof`s `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`, concrete L3 fields
  `leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/
  `leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafWitness`/`leafExplains`, `LeafT1Concrete`/
  `leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`,
  `theorem1_leaf_toy`), `PortR.antt` (171: wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/
  `LiveMatchR`/`MatchStateR`, `resmatchR_of_res_codeA`/`toy_res_of_codeA`, `step_match`/
  `stepB_match`/`run_match`/`root_lm`/`init_match`/`starts_match`, `no_calls_fault`/
  `no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`, `theightR`/
  `step_toy_enter`/`run_terminates_toy2`/`ending_toy`, `has_res`/`has_res_HasRes` for `InToyR`,
  concrete `leaf_keep_R`/`leaf_keep_tables_R` for `Keep_BR PortNilArgs`, `leafInvR`/
  `leafRequiresR`) with `InToyFix` 60 → 62 (`ToyCodeA`/`CodeAdm`/`InToyR.code_adm`), and
  `Vacuity.antt` (92: `t1hyp_empty`/`t1hyp_toy_empty`, `keepBE_leaf_false` for all `K`/`B`,
  `keepB_leaf_zero_false`, `enter_leaf_never_abortTree`, vacuous `theorem1Statement_witness`/
  `hasRes_witness`/`hasResNoFaults_witness`, inhabited `Starts_B`/`RunB`/`FairB`/`Runs_B`/
  `Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/
  `ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`/L3 records/`Term` fuel records). The 1465 batch
  adds `PortR2.antt` (124: `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/
  `toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `TableExhaustStep`/
  `ToyOldStep`/`replay_step_R` (a `for_tables` exhaust replayed as the old decorated
  `table_exhausts` step), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`,
  `live_match_call_fitsR`/`match_call_fitsR`, `replay_run_res_R`/`replay_has_res_R`/
  `has_res_old_keep_BE_R`, `Keep_BE_R`/`keep_BE_R_false`, fairness `runOfR`/`fair_to_fairMIR_R`/
  `fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`may_block_toy_R`/`fair_to_fairBE_may_block_R`/
  `replay_has_res_fair_R`, Theorem 1 over `InToyR` (`T1HypR`/`T1HypR_toy`/`T1CoreR`/
  `T1HypR_close`, `theorem1_restricted_R`/`theorem1_restricted_closed_R`/
  `theorem1_at_witness_R`/`_core_R`/`_toy_R`, `theorem1_with_mir_keep_R`, `HypL3R`/
  `HypToyL3R`/`L3ModelL3R`/`ConclL3R`, `theorem1_l3_R`/`theorem1_l3_toy_R`), concrete leaf
  `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`,
  `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all
  fields concrete except `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also
  exposing universal `is_built`/`handshake_code`), `leaf_concl_inv_R`/`leaf_concl_run_R`
  (`refl`), `theorem1_leaf_toy_R_from_L3`, and `witness_fails_keep_BR`/
  `witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the leaf; threshold sharp at
  64)). The 1545 batch adds `LeafClose.antt` (80: `lcLeafNoResidual : NoResidualAbort K_toy
  leafProgram` via finite `LcReach`; refutation of the universal `is_built`/`handshake_code`
  fields `lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest
  variant `lcIsBuiltToHandshake`; concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/
  `lcMirNoStackExhaust`; `lcLeafReplay`; fully closed `theorem1_leaf_toy_R_closed`/
  `theorem1_leaf_toy_R_closed_keep` with no remaining hypotheses beyond `R`, `T`, `it`) with
  `pub mod LeafClose` in `Lib`. The 1562 batch adds `ResourcesInst.antt` (17: `modelW = a_table
  ℕ zero`, `model = build_model modelW`, closed `modelR : Resources`, `modelResources`,
  `modelT : Table ⦃R = modelR⦄ ℕ`; `allowModel`/`allowModel_zero`; `allow_spend_model`/
  `allow_split_model`/`allow_rejoin_model` and ground 96/32 moves; `res_ret_model`,
  `P0_model`, `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64`,
  `has_res_model`) with `pub mod ResourcesInst` in `Lib` (dependency modules 180 → 229),
  closing H1's "no concrete semantic `Resources`/`Table` model instance" residual while
  leaving the semantic link `Allow modelT n` ↔ `StackThread.used`/`B`/`w` open; the 1701
  batch grows `ResourcesInst.antt` 17 → 24 with `P1_model` (all `B ≥ 112`), `P2_model`
  (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`) and
  `rowP0_model`–`rowP3_model` over `modelR`/`modelT` (all four P-code tables now have
  concrete `ResProof`/`ResRow` instances)). The 1734 batch adds `H1Link.antt` (33: concrete
  carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`,
  carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/
  `AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/
  `AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, missing-cell weakening
  `AllowPossible_drop`/`AllowPossible_drop_model`, `Saved`/`CtxPossible` split/rejoin
  invariant `CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
  `model_ctx_nil`, `LivePossible`/`MatchPossible`) with `pub mod H1Link` in `Lib` (27
  re-exported modules; `Lib` is module 28), proving the possibility-level stack-credit link
  from `Allow modelT n` to `StackThread.used`/`B`. The 1611 batch adds `L3Closure.antt` (49: leaf
  refutation of `HypToyL3R`/`HypL3R` via the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/
  `l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and of `L3ModelL3R` via the aborting run
  `l3cErunAbort` (`l3cNotL3ModelL3R`); inhabitation of `LeafHypPointed`/`T1CoreR`
  (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`;
  universal refuted `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64
  leafExec` (`l3cMeetsClaim`); returned-run-restricted `l3cModelR_returned`/
  `l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/
  `l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`) with `pub mod L3Closure` in `Lib` and
  visibility-only `pub` marks in `ConcreteT1`/`LeafClose`/`PortR2`; unrestricted legacy
  `L3ModelL3` at the leaf is not refuted. The 1694 batch adds `P03Concrete.antt` (83: concrete
  P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`;
  handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`; formal blockers
  `p0_no_codeP0`/`p0_not_intoy_nil`; new non-empty-argument `InToyR` inhabitant `puInToy`
  with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold
  realizations unachieved) with `pub mod P03Concrete` in `Lib` and visibility-only `pub wrap`
  in `InToyFix`; the 1701 batch grows `ResourcesInst.antt` 17 → 24 with `P1_model`–`P3_model`
  (P2 per-`x`) and `rowP0_model`–`rowP3_model` over `modelR`/`modelT`). `Keep_B`/`ErasedRun` are defined. `has_res` is proved for `K_toy` over `InToyR`
  (`PortR.antt`, concrete `leaf_keep_R`/`leaf_keep_tables_R`) and, vacuously, under legacy
  `InToy`; `HasRes`/`Keep_BR` for arbitrary `K` is proved for every `K` with `KZeroOK K`
  (`ResK.has_res_K`/`HasResR_K`) and refuted without a K-side `ensures` assumption at the
  leaf (`hasresR_leaf_K_bad_false`; `Theorem1.antt`/`T1HypR` still take it as a hypothesis);
  legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`
  while `PortR2` supplies the `InToyR` versions. `LeafClose` closes `NoResidualAbort K_toy
  leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields
  (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest
  variant `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
  `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
  `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
  beyond `R`, `T`, `it`); `ResourcesInst` constructs the concrete `Resources`/`Table` model
  instance and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/
  `allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2
  per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`; `H1Link.antt` (33, `76e1a9f`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link to `StackThread.used`/`B`; `L3Closure` refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf,
  inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the
  leaf and re-exports `l3cLeafConcl`. Also open: `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay
  unclosed (universal fields false over arbitrary `Exec`); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted; unrestricted legacy `L3ModelL3` at the leaf not
  refuted); old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete`
  proves P0 blocked, documents P1–P3 blockers, and supplies a new non-empty-argument
  `puInToy`; P0–P3 threshold realizations unachieved); a concrete
  `Theorem1` witness beyond the leaf;
  `NotStackExhaustStep` (exact run hypothesis, not derivable from `InToy`/`ToyCode` alone);
  executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`); the generic all-step
  `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation
  (`L2SimHalting` proves the non-degenerate halting `l2simHalting`); the `valid_sound` → `Keep_B` link; `Term.antt`'s `RootFuel` is now complete for P0–P3 (`rootfuel_P2` with `p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2` at 8256 via `P2_universal`) but is still a separate certificate not tied to `ResProof`, unused by `HasRes`, and vacuous over legacy `InToy`; `table_exhausts` classified as `aborted table_overflow` with a concrete `leafProgramT` witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`), generic table-overflow obligations open;
  general `MeetsClaim_φ`/`L3Model` unknown beyond the leaf instances; no concrete inhabitants for `Exec`/
  `Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`NoResidualAbort` in
  `Theorem1L3` itself (`ConcreteT1`/`Vacuity`/`PortR2`/`LeafClose`/`L3Closure` give leaf instances; `P03Concrete` gives the concrete non-empty-argument `InToyR` inhabitant `puInToy` with `puResProof`/`pu_keep_R`/`puHasRes`); and the
  H1 residuals (cell-level iff/countermodel for the old restore — blocked: `RattleSep.Proofs.Model`
  exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted
  lemma in `research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific
  carrier state `g`) threading; `H1StepMatch` 9 proves the all-constructor `StepMatchPossible`
  wrapper and `StepBMatchPossible`; model-level `AllowSoundSt` is threaded through both by
  `H1StepSound.antt` 2;
  call/return semantics are `CtxPossible_call`/`CtxPossible_return`; `d_call.spend` is
  consumed; the restore term is blocked; the model instance itself is constructed, and all
  four P-code tables now have concrete `ResProof`/`ResRow` instances at `modelT`:
  `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)). The historical draft counts were `Term` 349 (279 +
  70), `Witness`+`Theorem1` 349 (279 + 57 + 13), `Allow` 221 on the round-1 tree, and L2 313
  (279 + 30 + 4); all are merged at round 3 (457), the 2026-12-24 modules bring the total to
  729 → 753, the 989 batch brings it to 989 in 19 modules, the 1341 batch brings it to
  1341 in 22 modules, the 1465 batch brings it to 1465 in 23 modules, the 1545 batch
  brings it to 1545 in 24 modules, the 1562 batch to 1562 in 25 modules, the 1611 batch
  to 1611 in 26 modules, the 1694 batch to 1694 in 27 modules, the 1701 batch to 1701 in 27
  modules, the 1734 batch to 1734 in 28 modules, the 1735 batch to 1735 in 28 modules
  (`P2_universal_model` added to `ResourcesInst.antt`), the 2026-12-26 batch to 1803 in 31
  modules (`ResK` 43, `H1StepMatch` 8, `L2SimHalting` 17), then the second 2026-12-26 batch
  to 1806 in 32 modules (`H1StepMatch` 9, `H1StepSound` 6; `fa9c8f9`), then the third
  2026-12-26 batch to 1833 in 38 modules (`ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1; `ff924d5`), then the fourth/fifth
  2026-12-26 batches to 1851 in 39 modules (`TableWitness` 18; `d29e743`; cert-checker 168 at
  `71713cc`; cert-checker 195 at `7826f32`, with `checker-pointerarith` and `e11-tabletop`; cert-checker 218 at `d5b4e30`, with `checker-rbpfallback-ops` and `docs-218`; cert-checker 248 at `7a793f8`, with `checker-leave-ripmem` and `docs-248`; cert-checker 268 at `0034605`, with `checker-tooling-elf` and `docs-268`), then the tenth 2026-12-27 batch to **1876 in 40 modules** (`LeafK` 25 at `07276ef`, with `leafk-2026-12-27.md`; cert-checker 313 at `6bd11dd`, with `checker-widen-forms-2026-12-27.md` and `docs-1876-2026-12-27.md`), then the eleventh 2026-12-27 batch to cert-checker **335 tests** at `7dedf3f` (P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 11-function fixture + probes 11..16, 22 tests in `tests/test_forms_round2.py`; `checker-forms-round2-2026-12-27.md`, `docs-1885-2026-12-27.md`), then the twelfth 2026-12-27 batch to **1885 in 40 modules** at `f529373` (`Term` 70 → 75 P2 root fuel completing P0–P3 `RootFuel`, `L3Closure` 49 → 52 `l3cMeetsClaim_gen` + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`, `H1Link` 33 → 34 `AllowSoundSt_used`; `misc2-2026-12-27.md`, `docs-1885-2026-12-27.md`), then the thirteenth 2026-12-27 batch to **1887 in 41 modules** at `ca72f75` (`L2SimBudget.antt` new module 2: `callFitsState_brMirCallsStep`, `runB_step_match`; `L2SimBridge.brMirCallsStep` visibility-only `pub`; `Lib` adds `pub mod L2SimBudget`, 40 `pub mod` exports + `Lib` = 41 modules; failed routes at the 18 GiB cap recorded in `l2sim3-2026-12-27.md`) and cert-checker **348 tests** at `aa661f6` (round 3 hardening: 13 tests in `tests/test_hardening_round3.py`; `checker-hardening-round3-2026-12-27.md`, `docs-1887-2026-12-27.md`), then the fourteenth 2026-12-27 batch keeps **1887 in 41 modules** with `2f972ab` trimming 890 unused import names across 29 files (`use` lines only, 0 declaration changes, 0 warnings, peak 18431.8 MB, no headroom recovered so the L2Sim call-budget route stays blocked; `trim-imports-2026-12-27.md`) and reaches cert-checker **384 tests** at `01c2527` (round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py`, `Instr.const_imm`, intra-block `consts`, `_s64`-reduced folded accesses/Push/Pop bounds, pop post-pop rsp; `checker-index-constfold-2026-12-27.md`, `docs-384-2026-12-27.md`), then the fifteenth 2026-12-27 batch keeps **1887 in 41 modules** at `2f972ab` (0 warnings, peak 18431.8 MB; no headroom recovered, L2Sim call-budget route stays blocked) and reaches cert-checker **392 tests** at `4b4db4f` (round 5: 8 new tests — 7 in `tests/test_index_constfold.py`, 1 in `tests/test_tooling.py`; 32-bit/sign-extended const forms pinned, no-base SIB constant index stays non-stack with escape tracking preserved, fixture 12 certified functions mir 0..11 + probes mir 12..18 incl. 18 `killed_const_index_probe`; `checker-const-index-2026-12-27.md`, `docs-392-2026-12-27.md`), then the sixteenth 2026-12-27
batch keeps **1887 in 41 modules** at `2f972ab` (0 warnings, peak 18431.8 MB; no headroom
recovered, L2Sim call-budget route stays blocked) and reaches cert-checker **424 tests** at
`64e5b2a` (round 6 sound intra-block constant propagation: `decode.py` additive `const_op`
metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr
imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop
in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap
and out-of-width shifts unknown); `analyzer.py` docstring-only; 32 new tests in
`tests/test_index_constprop.py`, 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes; limits: straight-line only, no memory/lea/multi-register except same-reg zero
idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB
never stack-folded, folded spilled-slot restores `unsupported_dynamic`;
`checker-const-prop-2026-12-27.md`, `docs-424-2026-12-27.md`). `project_run` is a
  local `ErasedRun` only. See
  [`m1-status.md`](m1-status.md), [`m1/README.md`](m1/README.md),
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
- **Not built yet:** `HasRes`/`Keep_BR` for arbitrary `K` without a K-side `ensures`
  assumption (with `KZeroOK K`, `ResK.has_res_K`/`HasResR_K` prove them; unrestricted
  arbitrary-K `HasResR` is refuted at the leaf by `hasresR_leaf_K_bad_false`),
  `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (their universal
  `is_built`/`handshake_code` fields are false over arbitrary `Exec`; the closed route is
  `LeafClose.theorem1_leaf_toy_R_closed`/`_closed_keep`),
  arbitrary-program `L3ModelL3R`/`HypToyL3R` (at the leaf refuted/inhabited as `L3Closure` records; the legacy
  `InToy` is proved uninhabited; the toy match/HasRes layer is ported in `PortR.antt` and the
  old-only replay/`Keep_BR`/fairness/Theorem 1 wiring in `PortR2.antt`; unrestricted legacy
  `L3ModelL3` at the leaf is not refuted), old `codeP0`–`codeP3`
  concrete `InToyR` inhabitants (P0 blocked by `P03Concrete`; P1–P3 blockers documented; new
  non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved), a concrete
  `Theorem1` witness
  beyond the leaf, the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and
  compiled flat/tree simulation (`L2SimHalting` proves the non-degenerate halting
  `l2simHalting`, root-call `valid_phi_leaf_call_fits`, `haltingClosure`),
  `NotStackExhaustStep` and executable/MIR correspondence, unrestricted `Keep_BE` (false:
  `keep_BE_false`; `Vacuity.keepBE_leaf_false` for `leafProgram`), the `valid_sound` →
  `Keep_B` bridge, full discharge of the restricted `Theorem1.antt`/`Theorem1Closed.antt`/
  `Theorem1L3.antt`/`ConcreteT1.antt`/`PortR2.antt`/`LeafClose.antt`/`L3Closure.antt`/
  `P03Concrete.antt` hypotheses
  (`HasRes`/`HasResR`, old-only
  premise, `L2Model`/`L3Model`/`L2ModelR`/`L3ModelR`, `IsBuiltFrom_φ`, `TableAgree`,
  `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, and for the L3/leaf theorems
  `L3ModelL3`/`HypToyL3`/`L3ModelL3R`/`HypToyL3R`/run premises; `L3.antt` defines the
  records, `ConcreteT1`/`PortR2`/`LeafClose`/`L3Closure` give concrete leaf instances and leaf
  theorems — `L3Closure` refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf and
  inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ`,
  supplying returned-run-restricted witnesses — `Vacuity` proves
  `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `NoResidualAbort` is closed
  at the leaf by `lcLeafNoResidual`, general `MeetsClaim_φ`/`L3Model` unknown), the H1
  residuals (cell-level iff/countermodel for the old restore — blocked because
  `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
  `research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier state
  `g`) threading; `H1StepMatch.antt` 9 proves the all-constructor `StepMatchPossible` wrapper
  and `StepBMatchPossible`, `H1StepSound.antt` 2 threads model-level `AllowSoundSt` through both;
  `H1Link.antt` 34 at `f529373` (33 at `76e1a9f`; adds `AllowSoundSt_used`) proves the concrete carrier semantics
  `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, credit
  `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the
  `Saved`/`CtxPossible` split/rejoin invariant, i.e. the possibility-level credit link from
  `Allow modelT n` to `StackThread.used`/`B`; `ResourcesInst.antt`
  constructs the concrete `modelR`/`modelT` instance and instantiates `allowModel`/
  `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves,
  `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
  `leaf_keep_R_model`, `has_res_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `ResK` 43 adds the `KZeroOK` arbitrary-K layer and leaf refutation; `H1StepMatch` 9 adds `StepMatchPossible`/`StepBMatchPossible`; `H1StepSound` 6 adds model-level `AllowSoundSt` threading; `L2SimHalting` 17 adds the non-degenerate halting `l2simHalting`), the proved
  x86 checker/analyzer; runtime preamble and `RuntimeConfig`
  fields `main_stack_budget`/`main_runtime_reserve` (source-level edits in the private copies
  `D:\rq1-work\runtime-handshake`, `D:\rq1-work\work-runtime` and the fresh
  `D:\rq1-work\work-runtime2` are unbuilt and unproved; `work-runtime2` carries the full
  33-file runtime patch on fresh `rattle-src` plus 5 comment-only markers and still needs the
  Linux/Bazel rebuild, exit-125 `Prepares` case, `TheConstants` listing copy, proof
  regeneration and refusal-path test before merge; **do not merge yet**; main repo
  unchanged); executable evaluation harness (only a dry-run harness at `prototype/eval/`:
  E1'–E12' 125 rows, 69 pass, 0 fail, 56 blocked; manifest generator; deterministic; parses a
  captured 753/15 log, never invokes `antt`; harness shape only, not paper results); the
  generated `STACK-BOUNDED` manifest (the current
  [`STACK-BOUNDED.md`](STACK-BOUNDED.md) is a design-stage partial manifest; a Python stdlib
  manifest-generator prototype is at [`prototype/manifest/`](prototype/manifest/)); a
  refreshed artifact package (the [`artifact/`](artifact/) skeleton is refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now (283 after `docs-838`), `RESULT: PASS`); report
  [`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md) and
  [`research/artifact-refresh-1545-2026-12-25.md`](research/artifact-refresh-1545-2026-12-25.md)); a P0
  implementation of [`p0-budget-interface.md`](p0-budget-interface.md) (the
  `prototype/budget/` Python prototype passes 27/27 tests but is not P0). The
  `prototype/cert-checker/` Python 3 stdlib `rq1-stack-cert/1` checker prototype (838/838
  tests; 2026-12-27 round 6: 32 new tests in `tests/test_index_constprop.py` — decode additive
  `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg
  xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result`
  shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact
  unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts
  unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in
  `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
  fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256
  `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register
  except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking
  unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`;
  2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py`
  `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7`
  zero-extended and REX.W `C7` sign-extended const-index folds pinned (`decode.py` already
  tracked them), high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1`
  disp -24/depth 56/bound 64, partial/copy writes still kill and reject
  `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
  with escape tracking preserved while provenance index still rejects
  `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11
  (new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18
  `killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN stays
  0x800, `tests/test_hardening_round3.py`
  manifest ids 0..11; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` —
  `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` (kill on any write/partial write, clear at branch targets/calls/
  jumps/rets/leave), `_s64`-reduced folding of `c*scale` into exact stack displacement via
  `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation
  with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`,
  existing 348 tests stay green; limits: only full-width immediate movs per straight-line
  segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot
  restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets;
  2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` —
  fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20
  single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report`
  agreement, accepted certs re-verify, independent conservative frame bound and
  `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large
  negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52
  frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across
  two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF;
  `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip,
  `0F AE E8/F0/F8` fences + `0F AE /7` clflush, expanded 12-function ELF fixture + probes mir
  12..18, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening in the analyzer
  (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32,
  MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops
  accepted, growing loops rejected), decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe`
  (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand
  metadata (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved),
  shared-resolver conservative rejections `indexed_stack_access` and `stack_ptr_escape` (new
  reject codes, 52 total), `enter`/`ret imm16` still `unsupported_instr` with exact reasons,
  Rattle end-to-end fixtures, 45 new tests in `tests/test_widen_and_forms.py`; earlier
  2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy
  wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1`
  sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`, `certcheck/emit_cli.py
  emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built
  x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf` (16384 B, sha256
  `76b8090c...`; 8 certified + 4 uncertified probe functions; 12 remaining real-Rattle-ELF
  rejection points); canonical JSON, ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget
  arithmetic `reserve == 4112`/`E_rt >= 16`/`threshold = B_root + E_rt + E_sig`, interval
  post-fixpoint, probe policies, 52 codes, reference analyzer for small fixtures;
  hardened 2026-12-26 with decoder forms, P2 window in claim/explicit, dynamic-edge tests,
  synthesized realistic PIE/backend-shaped ELF fixtures, Rattle frame shape (`LeaStackAddr`,
  non-VEX `movaps`/`movapd`, above-entry callee-saved frame saves protecting return slot
  `[0,8)`, matched `mov rsp,reg` restores, analyzer rbp intervals), analyzer intra-function
  jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit probe
  witnesses for matched restore drops >= 4096, 64-bit `mov GPR,rsp` copy origins, spilled
  stack-pointer restore provenance with exact static rsp drift, targeted rbp fallbacks,
  cross-base spilled restore slots canonicalized via the tracked in-block rbp-rsp gap and
  exact static rsp drift, `LeaStackAddr`-derived stack access resolution ([reg+k]
  accesses mapped to stack depth with rsp drift tracking; overwrite/branch/call/rbp-write
  ends provenance; rbp Top rejects fp_unknown), 64-bit `mov GPR,rbp` copy origins, and
  provenance-preserving pointer arithmetic (exact 64-bit add/sub reg,imm incl. accumulator
  05/2D, lea reg,[reg+k], inc/dec, pure 64-bit mov reg,reg copies) feeding accesses, matched
  restores and spilled-slot origins, rbp-Top gap fallback for rbp-based accesses/restores/spilled slots with P2 window delta `-(gap + disp)` (unmatched rbp Top still `fp_unknown`), decoder neutral integer codegen forms (xchg accumulator 90–97, cbw/cwde/cdqe, cwd/cdq/cqo, lahf, wait, endbr64, multi-byte nop), explicit `Leave` for C9 (transfer `rsp := rbp; pop rbp`, depth `rbp_depth - 8`, rbp Top, saved-rbp read bound `rbp_hi + 8`, rbp-Top gap fallback, non-singleton interval bounds, P2 window drop accounting, P3 explicit probe requirement/synthesis), RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory / pop r/m64 register-memory forms with stack bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory pop; 2026-12-27 tooling round: `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`, `certcheck/emit_cli.py emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`, 8 certified + 4 uncertified probe functions, 12 remaining real-Rattle-ELF rejection points); 2026-12-27 widening/forms round: bounded threshold widening (`WIDEN_AFTER = 64`, ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint unchanged), `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved), shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape` (52 codes), Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py` (`tests/test_certcheck.py` unchanged) is a behavioral reference model
  only; gaps: `enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected, non-constant indexed stack-derived accesses rejected `indexed_stack_access` (constant-index folding for full-width immediate movs in round 4) and post-escape non-stack reads `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]` through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown pointer arithmetic, drift
  through unknown writes, no proved x86 checker.
  The four `witnesses/` candidate sources are surface-syntax verified only; they were never
  compiled, proved or run (no `rattle` binary). The `Term`/`Witness`/`Theorem1`/`Allow`/L2
  layers are merged in round 3, `L3`/`L2Sim`/`Replay`/`HasRes`/`ToyProgram`/`L2SimInhabit`/
  `InToyFix`/`KeepBE` are in the main library, the 989 batch adds the legacy-`InToy`
  uninhabited theorem, inhabited `InToyR` with concrete `leafResProof`, the degenerate
  `L2Sim` inhabitant, per-run `Keep_BE` clauses with the `IsFair` bridge and credit
  `CallFits`, and `keep_BE_false`, and the 1341 batch adds `ConcreteT1` (concrete leaf run,
  `leafKeepConcrete`, concrete leaf `ResProof`s and L3 fields, `T1HypR_toy`, `theorem1_leaf_toy`),
  `PortR` (`InToyR` port of `step_match`/`run_match`/`root_lm`/`HasRes`/`has_res` with concrete
  `leaf_keep_R`/`leaf_keep_tables_R`) with `InToyFix` 60 → 62 (`code_adm`/`ToyCodeA`/`CodeAdm`),
  and `Vacuity` (emptiness/inhabitation audit); the 1465 batch adds `PortR2` (`InToyR`
  replay/`Keep_BR`/fairness/Theorem 1R, `theorem1_leaf_toy_R_core` with only `NoResidualAbort
  K_toy leafProgram` left, sharp `B = 64` leaf threshold); the 1545 batch adds `LeafClose`
  (`lcLeafNoResidual`, refutation of the universal `is_built`/`handshake_code` fields,
  concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`,
  `lcLeafReplay`, fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep`); the 1562 batch
  adds `ResourcesInst` (concrete `modelR`/`modelT` from `build_model (a_table ℕ zero)`,
  `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32
  moves, `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`); the 1611 batch
  adds `L3Closure` (leaf refutations of `HypToyL3R`/`HypL3R` and `L3ModelL3R`, inhabitation of
  `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ`, returned-run
  witnesses, `l3cLeafConcl`); the 1694 batch adds `P03Concrete` (concrete P0 MIR `Program`
  `p0Program` with exact denotation, `pc_Cfinal_bool`/`pc_Cfinal_ret0`, formal blockers
  `p0_no_codeP0`/`p0_not_intoy_nil`, new non-empty-argument `InToyR` inhabitant `puInToy`
  with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold
  realizations unachieved); the 1701 batch adds `ResourcesInst` +7 (17 → 24: `P1_model`,
  `P2_model` per-`x`, `P3_model`, `rowP0_model`–`rowP3_model` over `modelR`/`modelT`); the 1734
  batch adds `H1Link` (33, `76e1a9f`: concrete carrier `AllowHolds`/`AllowPossible`/
  `allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/
  `model_live_sound`, `Saved`/`CtxPossible` split/rejoin invariant; cell-level iff/countermodel
  and concrete-state `AllowSound` threading open; the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2) with `pub mod H1Link` in `Lib`; the 1735
  batch adds `ResourcesInst` +1 (24 → 25: `P2_universal_model`, with `Toy.P2_universal` made
  `pub`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now
  `pub`)). The 2026-12-26 batches add `ResK` 43, `H1StepMatch` 9, `H1StepSound` 6 and
  `L2SimHalting` 17 (`fa9c8f9` on `394d91a` on `90bc832` on `e36a3c4`; 1806 declarations in
  32 modules), then `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `L2SimBridge` 5,
  `L2SimValidR` 1 and `L2SimValidRLeaf` 1 (`ff924d5`; `Lib` adds six `pub mod` lines, 37
  exports / 42 lines / 774 bytes; 1833 declarations in 38 modules), then `TableWitness` 18
  (`d29e743`; `Lib` adds `pub mod TableWitness`, 38 exports / 43 lines / 795 bytes;
  **1851 declarations in 39 modules**), then `LeafK` 25 (`07276ef`; `Lib` adds
  `pub mod LeafK`, 39 exports; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5;
  **1876 declarations in 40 modules**), then misc2 +9 (`f529373`: `Term` 70 → 75 with
  `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the
  P0–P3 `RootFuel` family, `L3Closure` 49 → 52 with `l3cMeetsClaim_gen` (general
  `MeetsClaim_φ` constructor) + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections,
  `H1Link` 33 → 34 with `AllowSoundSt_used`; no new module, `Lib.antt` unchanged, no
  visibility-only `pub` edits; **1885 declarations in 40 modules**), then L2SimBudget 2
  (`ca72f75`: new module `L2SimBudget.antt` with `callFitsState_brMirCallsStep` (`brMirCallsStep`
  satisfies `CallFitsState w B (live st world)` × `NotStackExhaustStep` under `st.used + w
  callee.id ≤ B`) and `runB_step_match` (single-step `RunB` `MatchPossible` → `StepBMatchPossible`
  at `r.step t`); `Lib` adds `pub mod L2SimBudget` between `L2SimBridge` and `L2SimHalting`, now
  40 `pub mod` exports + `Lib` = 41 modules; `L2SimBridge.brMirCallsStep` visibility-only `pub`;
  blocked at the 18 GiB cap: `cdStepLeLive`, `cdStepLe`/`cdMoveLe`, the 8-decl helper subset,
  `flatCallBudget_callRun`, `flatCallBudget_of_succ`; general `FlatCallBudget`/
  `FlatCallBudgetIndirect` derivation, `CallFitsRun` and `StackMachine.project_step` pub mark
  remain open; **1915 declarations in 41 modules**; 2026-12-29 adds `L3Closure` 54,
  `LeafK` 26, `H1Link` 36, `Term` pub marks, `P03Concrete` 96 formal blocker package and
  `L2SimBridge` 6 `flatCallBudget_of_succ` with visibility-only pub marks; 2026-12-30
  `sw-lemmas` adds `L2SimBridge` 8 `callFitsState_calls`/`callFitsState_calls_of_le` and `H1Link` 37
  `AllowSoundSt_credit` (`sw-lemmas-2026-12-30.md`), then `sw-lemmas2` adds `H1Link` 39
  `AllowSoundSt_used_credit` and `H1StepSound` 6
  `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` (`sw-lemmas2-2026-12-30.md`), with
  visibility-only pub marks
  `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/
  `Check.toy_pc`/`toy_used`/`valid_used`), with the cert-checker at
  **838/838 tests** at HEAD `e54370b` (2026-12-30 round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups (+43 `tests/test_round10_decoder.py`), 9 soundness bug classes fixed RT10-1..RT10-9 (+22 `tests/test_redteam_round10.py`), red-team round 10b (+15 `tests/test_redteam_round10b.py`, xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint; one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`), red-team round 10c (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; red-team round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`)); 2026-12-29 round 7: constprop `lea`/`movzx`/`movsx`/
  `movsxd`/`sal`/`sar` +32, real-ELF shapes +38, hardening +30, E7 prep +9; 424 at `64e5b2a` on `4b4db4f` on `01c2527` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75`: 2026-12-27
  round 6 — sound intra-block constant propagation, 32 new tests in
  `tests/test_index_constprop.py`: decode additive `const_op`/`const_src`/`const_width`/`const_arg`
  metadata for reg-reg mov copies (`89`/`8B` w=4/8), same-reg xor/sub zero idiom
  (`28`/`29`/`30`/`31` mod=3 dest==src), add/sub imm (`81`/`83`, accumulator `05`/`2D`),
  inc/dec reg (`FF /0 /1`), shl/shr imm8 (`C1 /4 /5`) and by-1 (`D1 /4 /5`) w=4/8 only;
  `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in
  `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap
  and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation
  expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases
  unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf
  sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/
  multi-register (except same-reg zero idiom) propagation, wrap-exact add/sub and hardware
  shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores
  `unsupported_dynamic`; earlier round 5 — 8 new tests (7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`,
  1 in `tests/test_tooling.py`): 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
  const-index folds pinned (`decode.py` already tracked them), high-bit zero-extension store
  rejects, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject
  `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
  with escape tracking preserved (provenance index still rejects `indexed_stack_access`),
  checker.py docstring-only, fixture 12 certified functions mir 0..11 (`const_index_fold`
  @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 ->
  `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, `tests/test_hardening_round3.py`
  manifest ids `range(11)` -> `range(12)`;
  earlier round 4 constant-index folding — 36 tests in `tests/test_index_constfold.py`: `Instr.const_imm`
  for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/
  calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement
  via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3
  validation with pop post-pop rsp semantics, non-constant index still rejects
  `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; limits: only
  full-width immediate movs per straight-line segment, no copy/arith/xor-zero propagation,
  no-base SIB `[index*scale+disp]` not folded, far offsets >= 2^63 like directly encoded far
  offsets; earlier `aa661f6`: 2026-12-27 round 3 hardening — 13 tests in
  `tests/test_hardening_round3.py`: fixed-seed deterministic differential on 160 structured +
  100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism,
  claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative
  frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random
  large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit
  52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism
  across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF;
  `certcheck/` untouched, no bugs found; earlier 2026-12-27 round 2 — P2 window pass
  treats `CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the
  reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call
  accept, straight-line consecutive calls no longer accumulate, growing loops reject);
  decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (`Neutral`, no GPR/memory, no
  prefixes/REX) and `0F AE /7` clflush m8 (read-class; provenance/indexed/red-zone/rbp rules
  apply; other `0F AE` forms reject); ELF fixture expanded to 12 certified functions mir 0..11
  (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/
  fences/clflush, 10 `call_loop` phi 32, 11 `const_index_fold` phi 80) + probes mir 12..18
  (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, 18 `killed_const_index_probe`,
  text span 0x800), elf sha256 `48819adf...`, plan `bc978e60...`;
  22 tests in `tests/test_forms_round2.py`, `tests/test_certcheck.py` unchanged; earlier
  2026-12-27 widening/forms round — bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`,
  indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes,
  Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; earlier
  2026-12-27 tooling round at `0034605`: strict `rq1-stack-cert-job/1` job parser, P2/P3
  policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
  `rq1-stack-cert-manifest/1` sidecar, `emit_cli emit|verify|verify-manifest`, 20 tests in
  `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture
  `tests/fixtures_elf/`; earlier 248-test hardening at `7a793f8`: explicit `Leave` (`C9`)
  transfer/interval/window/probe semantics, RIP-relative/absolute non-branch memory metadata,
  push/pop r/m64 memory forms; `research/leafk-2026-12-27.md`,
  `research/checker-widen-forms-2026-12-27.md`, `research/checker-forms-round2-2026-12-27.md`,
  `research/misc2-2026-12-27.md`, `research/checker-tooling-elf-2026-12-27.md`,
  `research/l2sim3-2026-12-27.md`, `research/checker-hardening-round3-2026-12-27.md`,
  `research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
  `research/checker-leave-ripmem-2026-12-26.md`, `research/docs-1887-2026-12-27.md`,
  `research/docs-384-2026-12-27.md`, `research/checker-const-index-2026-12-27.md`,
  `research/docs-392-2026-12-27.md`, `research/checker-const-prop-2026-12-27.md`,
  `research/docs-424-2026-12-27.md`).
- **Open `[check]` research obligations:** model-vs-runtime effective-room lemma (design
  algebra in `research/runtime-handshake-impl-2026-12-23.md`,
  `research/esig-probing-memo-2026-12-23.md` and `research/l3-2026-12-24.md`; `L3.antt`
  proves `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b` for the record arithmetic); the remaining H1 residuals: the
  possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B` is
  proved in `H1Link.antt` (33, `76e1a9f`: `AllowHolds`/`AllowPossible`/`allow_possible`,
  carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`,
  `Saved`/`CtxPossible` call/return invariant), while the cell-level iff/countermodel for the
  old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed
  trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound`
  (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are
  proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in
  `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` unfolding
  `each_below` at 18 and 20 GiB)
  remain open (the `Allow` pile and structural `spend`
  are merged; `d_call.spend` is consumed by `step_match_enter`/`ResCtx`; `ResourcesInst.antt`
  (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs
  the concrete `Resources`/`Table` model instance — `modelR`/`modelT` from
  `build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/`allow_split_model`/
  `allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2
  per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model` — closing the
  "no semantic model instance" residual; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)) and
  `Leading.Leads`/`Measure` instantiation in AnTT; the legacy copies of
  `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy` (proved uninhabited), while `PortR` ports
  the match/HasRes layer and `PortR2` the old-only replay/`Keep_BR`/fairness/Theorem 1 wiring
  to `InToyR` (`leaf_keep_R`/`leaf_keep_tables_R`, `leaf_keep_toyw_R` for `64 ≤ B`,
  `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram`, `witness_fails_keep_BR_leaf`
  for `B < 64`), and `LeafClose` closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`),
  refutes the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/
  `lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the
  fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; still open:
  `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over
  arbitrary `Exec`), arbitrary-program `L3ModelL3R`/`HypToyL3R` (leaf refuted/inhabited by
  `L3Closure`; unrestricted legacy `L3ModelL3` at the leaf not refuted), old `codeP0`–`codeP3`
  concrete `InToyR` inhabitants (P0 blocked by `P03Concrete`; P1–P3 blockers documented; new
  non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved)); `L2Sim`
  inhabitation is degenerate (`l2simCall`: constant `callR`,
  pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`), so a genuine halting flat/tree
  simulation is open (`PhiAgree`/`L2Sim`/`ValidNoCallFault`/`valid_sound_to_no_stack_fault`
  are mechanized; `Valid`/`PhiAgree` are unused in the B4 proof and in `flatCallFitsMir`; the
  `valid_sound_faulted_run` counterexample shows `Valid` alone does not imply `NoCallFault`;
  `Vacuity` records inhabited witnesses for `Valid`/`ToyRun`/`NoCallFault`/`ProbeWitness`/
  `L2Sim`/`PhiAgree`/`ValidNoCallFault`, and `ConcreteT1` adds `leafSequential`/`leafRunOf`);
  `NotStackExhaustStep` (exact run hypothesis, not derivable from `InToy`/`ToyCode` alone),
  executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`) and the old-only replay
  bridge premise; unrestricted `Keep_BE` is false (`keep_BE_false`; `Vacuity.keepBE_leaf_false`
  for `leafProgram`), while per-run `replay_has_res(_fair)`/`replay_has_res_R`/`replay_has_res_fair_R` and
  `IsFair → FairMIR → FairBE` and credit `CallFits` are proved; `NoResidualAbort` is closed at
  the leaf (`LeafClose.lcLeafNoResidual`), `MeetsClaim_φ` is inhabited at the leaf by
  `L3Closure.l3cMeetsClaim`, `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram` are
  inhabited and `HypToyL3R`/`HypL3R`/`L3ModelL3R` refuted at the leaf (`L3Closure`), while
  general `MeetsClaim_φ`/`L3Model` are unknown (`L3Closure.l3cLegacyModel_returned` supplies the
  returned-run-restricted legacy witness); `allocate_stack`/`find_thread_local` per-call charges; toy-to-real refinement (return-slot
  bytes, interval rsp); `Valid.probe`/`ProbeOK` policy split; M2 cumulative dynamic stack
  obligation `H_dynstack`; reconciliation of P0's actual format with the proposed
  [`p0-budget-interface.md`](p0-budget-interface.md). Design memos:
  `research/certificate-checker-design-2026-12-23.md`,
  `research/no-residual-abort-design-2026-12-23.md`,
  `research/esig-probing-memo-2026-12-23.md`.

### M1 kill-gate (status)

**M1 is NOT green.** Green requires all of the following in AnTT with no new
`axiom`/trusted primitive; current state from [`m1-status.md`](m1-status.md):

1. `StackMachine` (`StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, projection)
   typechecks — **GREEN, plus round-2 match layer, round-3 fuel layer and `Replay.antt`
   (79 → 85): all listed types including `project_run` typecheck; `project_step` and
   `project_run`/`project_run_of_runs` proved; `InToy`, `ResMatch`/`ResCtx`/`LiveMatch`/
   `MatchState`, `step_match` for all seven `StackStep` constructors, `stepB_match`,
   `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`,
   `HasResNoFaults`, `has_res_no_faults` checked; `Term.antt` (70) proves the fuel/
   termination/first-actual-move/ending layer (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`,
   `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3`,
   and at `f529373` `rootfuel_P2` with `p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2`
   completing the P0–P3 `RootFuel` family at thresholds 96/112/8256/104); `Replay.antt` adds `StackStepE`/`StepBE`/`RunBE` (old 7 +
   `performs`/`violates`/`calls_platform`/`misuses_platform`/`cleans_up`/`wakes_up`/
   `exhausts_any`), `project_stepE`, `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/
   `FramesMirror`/`MIRRun`/`FairMIR`/`ReplayResult`, and proves `replay_step`/`replay_run`
   (erasure, move/non-pause, `FramesMirror`, `FairMIR → FairBE`), `for_frame_exhaust_rejected`,
   `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`, and (989 batch)
   `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/`replay_step_old`;
   `KeepBE.antt` (89) proves `ToyStateInv`/`toy_step_inv`/`toy_run_inv`/`toy_run_old`,
   `old_to_nse`/`toy_nse_to_old`, credit `live_match_call_fits`/`match_call_fits`,
   per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair` (four `Keep_BE` clauses, no
   old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`), the
   fairness bridge `runOf`/`fair_to_fairMIR` (`IsFair` → `FairMIR`)/`fairMIR_to_fairBE`/
   `fair_to_fairBE`/`may_block_toy`/`fair_to_fairBE_may_block`, and `keep_BE_false`
   (unrestricted `Keep_BE` over arbitrary `RunBE` is false: a toy frame node is a stack-exhaust
   site); `Theorem1Closed.antt` (12) proves `replay_keep_BE` (MIR replay + `Keep_BE` premise →
   `RunBE`/`Runs_BE` + four guarantee clauses) and the old-only bridge `old_to_stepB`/
   `old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`/`has_res_old_keep_BE`/
   `replay_has_res_old`; no trusted edits/axioms. `project_run` yields a local `ErasedRun`
   (`state`/`step` shape); trusted `IsFair → FairMIR → FairBE` is proved under the toy
   invariant/`may_block`, while goal transfer into `Keep_B` remains open;
   `NotStackExhaustStep` is the exact run hypothesis (not derivable from `InToy`/`ToyCode`
   alone), executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`) is open, legacy
   `InToy` is uninhabited (`intoy_uninhabited`), and no concrete P0 `Program`/`InToy` run
   exists; the root-frame link to `ResProof.entry_le` is checked (`root_step_calls`,
   `entry_le_is_root_guard`). 1341 batch: `PortR.antt` (171) ports `step_match`/`stepB_match`/
   `run_match`/`root_lm`/`init_match`/`starts_match`/`no_calls_fault`/`no_stack_fault`/
   `no_stack_abort`/`keep_no_faults`/`has_res_no_faults`/`theightR`/`run_terminates_toy2`/
   `ending_toy`/`has_res`/`has_res_HasRes` to `InToyR` (wrapper-aware `ToyResR`/`ResMatchR`/
   `ResCtxR`/`LiveMatchR`/`MatchStateR`, concrete `leaf_keep_R`/`leaf_keep_tables_R`);
   `ConcreteT1.antt` (87) gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/
   `leafRuns`) and `leafKeepConcrete`; `Vacuity.antt` (92) proves `Keep_BE` for `leafProgram`
   empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty
   (`keepB_leaf_zero_false`), leaf `henter` empty, and inhabits `Starts_B`/`RunB`/`FairB`/
   `Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`; 1465 batch: `PortR2.antt` (124) proves
   `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/
   `toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` (table
   exhaust replayed as old `table_exhausts`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under
   `¬ TableExhaustStep`, `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/
   `replay_has_res_fair_R`, the `InToyR` fairness bridge (`runOfR`/`fair_to_fairMIR_R`/
   `fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`), `Keep_BE_R`/
   `keep_BE_R_false`, `T1HypR`/`T1CoreR`/`T1HypR_close`, `theorem1_restricted_R`/
   `theorem1_restricted_closed_R`/`theorem1_with_mir_keep_R`, `leaf_keep_toyw_R` for
   `64 ≤ B`, `theorem1_leaf_toy_R_core` (only `NoResidualAbort K_toy leafProgram` left),
   `theorem1_leaf_toy_R`, `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`),
   `witness_fails_keep_BR_leaf` for `B < 64`; legacy `Replay`/`KeepBE`/`Theorem1*` still
   take legacy `InToy` while `PortR2` supplies the `InToyR` versions; 1545 batch:
   `LeafClose.antt` (80) proves `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (finite
   `LcReach`), refutes the universal `is_built`/`handshake_code` fields
   (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest
   variant `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
   `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
   `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
   beyond `R`, `T`, `it`); 1562 batch: `ResourcesInst.antt` (17) constructs concrete
   `modelR`/`modelT` from `build_model (a_table ℕ zero)` and instantiates `allowModel`/
   `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves,
   `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`; 1701 batch:
   `ResourcesInst.antt` 17 → 24 adds `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`,
   `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`) and `rowP0_model`–
   `rowP3_model` over `modelR`/`modelT` (universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); 1611 batch:
   `L3Closure.antt` (49) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf
   (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via
   `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`),
   and 1694 batch: `P03Concrete.antt` (83) proves old `codeP0`–`codeP3` blocked (P0 by
   `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a new
   non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
   `pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations unachieved),
   `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`)
   and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), and supplies
   returned-run-restricted `l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`
   plus `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/
   `l3cLeafFromL3_empty`; 1734 batch: `H1Link.antt` (33) adds concrete carrier semantics
   `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, carrier moves,
   `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`,
   `AllowPossible_drop(_model)`, and the `Saved`/`CtxPossible` split/rejoin invariant
   (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
   `model_ctx_nil`), proving the possibility-level stack-credit link from `Allow modelT n` to
   `StackThread.used`/`B`; open: `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay
   unclosed (universal fields false over arbitrary `Exec`), arbitrary-program
   `L3ModelL3R`/`HypToyL3R` (unrestricted legacy `L3ModelL3` at the leaf not refuted),
   arbitrary-`K` `Keep_B`/`HasRes` without a K-side `ensures` assumption (`ResK` proves it
   under `KZeroOK` and refutes the unrestricted form at the leaf), the generic all-step
   `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation
   (`L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`), H1 residuals
   (cell-level iff/countermodel for the old restore — blocked: `RattleSep.Proofs.Model`
   exports only `build_model`; exact needed trusted lemma in
   `research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier
   state `g`) threading; `H1StepMatch` 9 proves the all-constructor `StepMatchPossible`
   wrapper and `StepBMatchPossible`, and `H1StepSound` 6 threads model-level `AllowSoundSt`
   through both; the single-term attempt hit kernel `ResourceLimit` unfolding `each_below`
   at 18 and 20 GiB; call/return
   semantics are `CtxPossible_call`/`CtxPossible_return`).**
2. `Allow` + `⊢_res^w` rules check P0–P3 with thresholds 96 / 112 / `64+(x+1)·32` / 104;
   negatives N2 fail; no free restore entailment — **largely green: `ResProof` is a family
   over `Admitted` arguments; P0/P1/P3 positives are universal over `ToyArgs`; P2 is per-`x`
   plus universal at `B ≥ 8256`, with unconditional `P2_threshold`; stored negatives
   N2a/N2b and below-threshold fixtures are checked; `GapsOK` is strict. Round 3 merged the
   ghost-cell pile `Allow.antt` (6 declarations: `Allow`, `drop_cells`, `allow_spend`, `Top`,
   `allow_split`, `allow_rejoin`), which blocks the old restore term and consumes the guard
   structurally; `d_call.spend` has the split form and is consumed by
   `step_match_enter`/`ResCtx`; `ResourcesInst.antt` (25) constructs the concrete
   semantic `Resources`/`Table` model instance (`modelR`/`modelT` from trusted
   `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`) and instantiates `allowModel`/
   `allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground
   96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–
   `rowP3_model`, `leaf_keep_R_model`, `has_res_model` (the 1735 batch also adds `P2_universal_model`, so universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)), closing H1's
   "no concrete semantic model instance" residual; `H1Link.antt` (33, `76e1a9f`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link: `Allow modelT n`
   ↔ `StackThread.used`/`B`; residual: cell-level iff/countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`); generic `Rule.Logic`/`Leads`/`Measure` rules;
   subtraction guards are separate explicit `≤` premises (strict wording caveat).**
3. `Keep^B` defined and `has_res : ResProof → Keep^B` proved for the toy subset —
   **proved for `K_toy` over the repaired `InToyR` (`PortR.antt` 171): `has_res : InToyR p
   code Admitted → ResProof T w code K_toy Admitted B → Keep_BR Admitted p w K_toy B`,
   `has_res_toy`, `HasResR`, `has_res_HasRes`, with wrapper-aware `ToyResR`/`ResMatchR`/
   `ResCtxR`/`LiveMatchR`/`MatchStateR`, `step_match`/`stepB_match`/`run_match`, `root_lm`/
   `init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/
   `keep_no_faults`/`has_res_no_faults`, `theightR`/`step_toy_enter`/`run_terminates_toy2`
   (no `RootFuel`), `ending_toy`, and concrete non-vacuous `leaf_keep_R : (B) → Keep_BR
   PortNilArgs leafProgram port_zero_w K_toy B` and `leaf_keep_tables_R` for `leafProgramT`
   (`leafInvR`/`leafRequiresR`).** The legacy `HasRes.antt` (90) `has_res : InToy p code →
   ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B` remains checked but is vacuous:
   `ToyProgram.antt` (35) proves `intoy_uninhabited : (p) (code) → InToy p code → ⊥`;
   `InToyFix.antt` (62) defines the inhabited wrapper-aware `InToyR` (`leafInToy`,
   `leafInToyTables`, `leafResProof`, `wrap_res`, `code_adm`/`ToyCodeA`/`CodeAdm`).
   `ConcreteT1.antt` (87) gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/
   `leafRuns`), `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending clauses),
   concrete leaf `ResProof`s and L3 fields, `T1HypR_toy`/`leafHypR_from`,
   `leafHypToyL3_uninhabited` and `theorem1_leaf_toy`. `Vacuity.antt` (92) proves `T1Hyp`/
   `T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B`
   (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter`
   empty, and `HasRes`/`HasResNoFaults` inhabited only vacuously. `Theorem1.antt` (16)
   `T1Hyp_close`/`theorem1_restricted_closed` derive `has_res` from `has_res_HasRes` for
   `K_toy`; `Theorem1Closed.antt` (12) proves `replay_keep_BE` and the old-only bridge
   (`has_res_old_keep_BE`/`replay_has_res_old`). `L2SimInhabit.antt` (47) inhabits `L2Sim`
   only degenerately (`l2simCall`; constant `callR`, pure-stutter `stutterRun`, no
   `Starts_B`/`Runs_B`/`FairB`), while `L2SimHalting.antt` (17) adds the non-degenerate
   halting `l2simHalting` over `leafRun`/`callRun`; `KeepBE.antt` (89) proves per-run `replay_run_res`/
   `replay_has_res`/`replay_has_res_fair` (four `Keep_BE` clauses, no old-only
   premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`), the `IsFair` →
   `FairMIR` → `FairBE` bridge, credit `CallFits`, and `keep_BE_false` (unrestricted
   `Keep_BE` is false as stated). `PortR2.antt` (124) ports the old-only replay/`Keep_BE`/
   fairness/Theorem 1 wiring to `InToyR`: `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`,
   `toy_step_inv_R`/`toy_run_inv_R`/`toy_run_old_R`, `ToyOldStep`/`replay_step_R`,
   `replay_run_res_R`/`replay_has_res_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/
   `fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/
   `keep_BE_R_false`, `T1HypR`/`T1CoreR`/`T1HypR_close`/`theorem1_restricted_R`/
   `theorem1_restricted_closed_R`/`theorem1_with_mir_keep_R`, `theorem1_l3_toy_R`,
   `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`,
   `leafWitnessR`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (only `NoResidualAbort
   K_toy leafProgram` left), `theorem1_leaf_toy_R`, `leaf_concl_inv_R`/`leaf_concl_run_R`
   (`refl`), `witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64`; threshold sharp at
   64). `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`),
   refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/
   `lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), supplies
   concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and
   `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep` (no
   remaining hypotheses beyond `R`, `T`, `it`); `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)
   constructs concrete `modelR`/`modelT` and instantiates `allowModel`/`allow_spend_model`/
   `allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2
   per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`;
   `L3Closure.antt` (49, `aaabd75`) refutes `HypToyL3R`/`HypL3R` and
   `L3ModelL3R` at the leaf, inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/
   `MeetsClaim_φ` at the leaf, supplies returned-run-restricted witnesses and re-exports
   `l3cLeafConcl`; `H1Link.antt` (33, `76e1a9f`) adds the concrete carrier semantics
   `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/
   `AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible`
   split/rejoin invariant, proving the possibility-level stack-credit link. `ResK` (43) proves
   `ResProof` is K-agnostic (`resproof_ignore_K`), `has_res_K`/`HasResR_K`/`has_res_HasRes_K`
   for every claim with `KZeroOK K`, and refutes unrestricted arbitrary-K `HasResR` at the
   leaf (`hasresR_leaf_K_bad_false`); `H1StepMatch` (9) proves the all-constructor
   `StepMatchPossible` wrapper and `StepBMatchPossible`; `H1StepSound` (2) threads
   model-level `AllowSoundSt` through every live-to-live step; `L2SimHalting` (17) proves the non-degenerate halting
   `l2simHalting` over `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call
   `valid_phi_leaf_call_fits` and `haltingClosure`. Open: `HasRes`/`Keep_BR` for arbitrary `K`
   without a K-side `ensures` assumption (refuted; `Theorem1.antt`/`T1HypR` still take
   `HasRes`/`HasResR` as a hypothesis);
   `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false
   over arbitrary `Exec`); arbitrary-program `L3ModelL3R`/`HypToyL3R` (unrestricted legacy
   `L3ModelL3` at the leaf not refuted); legacy
   `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`; old `codeP0`–`codeP3` have no
   concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked, documents P1–P3 blockers,
   and supplies a new non-empty-argument `puInToy`; P0–P3 threshold realizations
   unachieved); concrete `Theorem1` witness
   beyond the leaf; `NotStackExhaustStep` and executable/MIR correspondence; `Term.antt`'s `RootFuel` is now complete for P0–P3 (`rootfuel_P2` at 8256 via `P2_universal`) but is still a separate certificate not tied to `ResProof`, unused by `HasRes`, and vacuous over legacy `InToy`; `table_exhausts` classified as `aborted table_overflow` with a concrete
   `leafProgramT` witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`), generic
   table-overflow obligations open; the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled
   flat/tree simulation; H1 residuals (cell-level iff/countermodel for the old restore —
   blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma
   in `research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier
   state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` are proved in
   `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2;
   `P1_model`–`P3_model`/`rowP0_model`–`rowP3_model` are
   instantiated at `modelT`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)).**
4. Toy L2 `Valid`/`valid_sound` check, N1 fixtures and probe-predecessor/negative-target
   rejections pass — **GREEN, with round-3 L2 additions, `L2Sim.antt` (54) and
   `L2SimInhabit.antt` (47): `Valid`,
   `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected_d`/
   `jump_probe_rejected`, Valid-level branch-jump rejection (`jump_valid_rejected`,
   `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid`),
   `ToyState`/`ToyRun`/`NoCallFault`, `valid_sound` and `no_gaps_desc` proved. Round-3
   additions (`Check` +30 → 111, `Toy` +4 → 124): `pages_covered`/`probe_pages_covered`
   (frame-relative), `Gaps_boundary_at_8193`, `valid_frame_at`/`valid_touch_frame`/
   `valid_probe_at`/`valid_probe_pages_at`/`valid_sound_strong`, the
   `valid_sound_faulted_run` counterexample, and the `keep_B_no_stack_fault`/
   `keep_B_no_stack_abort`/`keep_no_faults_with_valid`/`keep_faults_of_res_and_valid` bridge
   interface lemmas (the `Valid` premise is unused). `L2Sim.antt`: absolute-page
   `PageGapsOK`/`pages_covered_abs` proved; `PhiAgree`, `L2Sim`, `ValidNoCallFault` defined;
   `l2sim_no_call_fault_to_no_stack_fault` and `valid_sound_to_no_stack_fault` proved
   (conditional on `L2Sim`; `Valid`/`PhiAgree` carried but unused in the B4 proof);
   `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run` path-level touch history
   proved. `L2SimInhabit.antt` (47): concrete `flatCert`/`callCode`/`callRun`/`validCall`/
   `phiAgreeCall`/`validNoCallFaultCall`, `stutterRun`, `callR`, `l2simCall` (all eight
   `L2Sim` fields), `l2simCallNoStackFault`, `l2simCallBundle`, `phiCallBudget`/
   `flatCallFitsMir`/`concreteFlatCallFits`. Note: the original `L2Sim` inhabitant is
   degenerate (constant `callR`, pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`);
   the 2026-12-26 `L2SimHalting` (17) adds the non-degenerate halting `l2simHalting` over
   `leafRun`/`callRun` (phases change, `Runs_B`, all 8 fields), `l2simHaltingNoStackFault`,
   root-call `valid_phi_leaf_call_fits` and `haltingClosure`, while the generic all-step
   bridge and compiled flat/tree simulation remain open; `valid_sound`/`valid_sound_strong`
   still do not connect to
   `Keep_B`; `Valid`/`PhiAgree` are carried but unused in the B4 proof and `flatCallFitsMir`.
   `Vacuity.antt` (92) records inhabited witnesses for `Valid`/`ToyRun`/`NoCallFault`/
   `ProbeWitness`/`L2Sim`/`PhiAgree`/`ValidNoCallFault`; `ConcreteT1.antt` (87) adds
   `leafSequential : SequentialSubset leafProgram` and `leafRunOf : RunOf leafExec leafInput
   leafErun`; `PageGapsOK`/`GapsOK`/`ProbeOK` are private in `Check`/`L2Sim`.**
5. Restricted Theorem 1 statement with `IsBuiltFrom_φ`, handshake and ledger as named
   parameters typechecks — **checked statement plus wiring in the main library:
   `Theorem1.antt` (16) with `Witness.antt` (57), `Theorem1Closed.antt` (12) and
   `Theorem1L3.antt` (7); `T1Hyp`, `T1Hyp_toy`, `T1Hyp_close`, `L2Model`/`L3Model` named
   parameters, `T1Guarantee`, `Theorem1Statement`, `theorem1_restricted`,
   `theorem1_restricted_closed`, `theorem1_no_faults`, `T1Hyp_no_faults`,
   `T1Hyp_no_res_below`; `T1Hyp_close` derives `has_res` from `HasRes.has_res_HasRes` for
   `K_toy`; `Theorem1Closed.antt` proves `replay_keep_BE` and the old-only bridge
   (`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`,
   `has_res_old_keep_BE`, `replay_has_res_old`); `Theorem1L3.antt` proves `l2model_l3`,
   `theorem1_l3`, `theorem1_l3_toy` (conditional on `L3ModelL3`/`HypToyL3` and the run
   premises). `L3.antt` (50) defines concrete record-based versions of the
   executable-side predicates (`Input`, handshake arithmetic, `PreambleInstr`, `Exec`,
   `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`,
   spawn-free scanners + `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`,
   `NoResidualAbort`, `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual`,
   `MeetsClaim_φ`) and proves `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/
   `main_entry_slack`/`handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/
   `manifest_no_residual_ok`; `T1Hyp.has_res : HasRes ...` remains a hypothesis for
   arbitrary `K`; `T1Hyp.in_toy` takes legacy `InToy` (uninhabited: `intoy_uninhabited`);
   `KeepBE` (89) adds per-run `replay_has_res(_fair)` and `keep_BE_false`; L3 records lack
   real `Program`/ELF/run inhabitants; `ConcreteT1.antt` (87) adds concrete leaf instances
   (`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/
   `leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafWitness`/`leafExplains`),
   `LeafT1Concrete`/`leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`
   and `theorem1_leaf_toy` (all run/process premises concrete; conditional on `L3m :
   L3ModelL3` and `H : HypToyL3`). `PortR2.antt` (124) adds the `InToyR` Theorem 1:
   `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/`T1GuaranteeR`/`T1ConclusionR`,
   `theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/
   `theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`,
   `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`/`theorem1_l3_R`/`theorem1_l3_toy_R`,
   `leaf_keep_toyw_R` (`64 ≤ B`), `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`,
   `theorem1_leaf_toy_R_core` (all fields concrete except `NoResidualAbort K_toy
   leafProgram`), `theorem1_leaf_toy_R` (also exposes universal `is_built`/`handshake_code`),
   `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl` that the conclusion's invocation/run are
   `leafInvR`/`leafRun`), `theorem1_leaf_toy_R_from_L3`; `LeafClose.antt` (80) proves
   `lcLeafNoResidual : NoResidualAbort K_toy leafProgram`, refutes the universal
   `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/
   `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), supplies concrete
   leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
   and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`
   (no remaining hypotheses beyond `R`, `T`, `it`) with `pub mod LeafClose` in `Lib`;
   `L3Closure.antt` (49) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf
   (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via
   `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`),
   `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`)
   and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies
   returned-run-restricted `l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`,
   and re-exports `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/
   `l3cLeafFromL3_empty`; `Vacuity.antt` (92) proves `T1Hyp`/
   `T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Theorem1Statement` inhabited vacuously, and inhabits
   `Exec`/`Handshake_code`/`Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/`Requires`/`Side`/
   `EnvLedger`/`FairNonKilled`/`ResidualLedger`/`ManifestNoResidual`; open:
   `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false
   over arbitrary `Exec`); arbitrary-program `L3ModelL3R`/`HypToyL3R` (unrestricted legacy
   `L3ModelL3` at the leaf not refuted); general `MeetsClaim_φ`/`L3Model` unknown (leaf
   `MeetsClaim_φ` inhabited, returned-run `L3Model` witnesses supplied);
   no completed-run elimination beyond `Keep_B`'s witness.**
6. `STACK-BOUNDED.md` checked-versus-assumed manifest — **delivered as design-stage partial
   manifest, not generated build output; refreshed 2026-12-30 twenty-fifth pass with the 1915-declaration
   check, 0 warnings, peak 18431.2 MB, the 41 modules and checker 838 (round 10 + red-team round 10 + round 10b + round 10c + round 10d); a Python stdlib manifest-generator prototype is at
   [`prototype/manifest/`](prototype/manifest/) (sample only); a Python 3 stdlib
   `rq1-stack-cert/1` checker prototype is at [`prototype/cert-checker/`](prototype/cert-checker/)
   (**838/838 tests** at HEAD `e54370b`, no skips; reference model only, not the proved checker; 2026-12-30 round 10 + red-team round 10: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups, +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9, red-team round 10b (+15 `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed: xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint), red-team round 10c (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; red-team round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`)); reports `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/docs-838-2026-12-30.md`; 2026-12-29 round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32 in `tests/test_constprop_round7.py`, real-ELF RELRO/dynamic/symbol shapes +38 in `tests/test_round7_elf_shapes.py`, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30 in `tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29 (`tests/test_redteam_constprop.py`, `tests/test_redteam_elf_shapes.py`), round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz +22+21+10 (`tests/test_constprop_round8.py`, `tests/test_round8_decoder.py`, `tests/test_fuzz_round8.py`), E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture +9 in `tests/test_e7_backend_forms.py`; reports `research/checker-round7-2026-12-29.md`, `research/checker-e7-prep-2026-12-29.md`; limits: straight-line const scope, `.data.rel.ro` not a `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/TEXTREL/writable+exec PT_LOAD/nonzero init-fini still rejected, symbol discovery needs section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64 host; 2026-12-27 round 6: 32 new tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, `tests/test_hardening_round3.py` manifest ids 0..11; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; limits: only full-width immediate movs per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism and single-byte raw tamper detection; `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, expanded 11-function ELF fixture + probes mir 11..16, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; earlier 2026-12-27 tooling round: `certcheck/tooling.py`, `certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`; earlier explicit Leave C9, RIP-relative/absolute memory metadata, push/pop r/m64 memory forms); a dry-run evaluation harness
   is at [`prototype/eval/`](prototype/eval/) (125 rows: 69 pass, 0 fail, 56 blocked; harness
   shape only, not paper results); an [`artifact/`](artifact/) package skeleton exists
   (commit `9cc291f`: `verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`,
   README; refreshed to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 424 cert tests, 227 checksum entries, `RESULT: PASS`)).**

If those fail inside the time box, stop and rescope before building the analyzer. Per the
stop rule, do not build the analyzer, real x86 checker, runtime preamble or E1–E10 harness
until the remaining item-3 gaps (arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures`
assumption — with `KZeroOK K` proved in `ResK`, without it refuted at the leaf; arbitrary-program
`L3ModelL3R`/`HypToyL3R` — refuted at the leaf by `L3Closure` with unrestricted legacy
`L3ModelL3` at the leaf not refuted — `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R`
unclosed because their universal fields are
false over arbitrary `Exec`, old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked
by `P03Concrete`; P1–P3 blockers documented; new non-empty-argument `puInToy` supplied;
P0–P3 threshold realizations unachieved), legacy
`Replay`/`KeepBE`/`Theorem1*` copies on legacy `InToy` alongside the `InToyR` ports in
`PortR`/`PortR2`, the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and
compiled flat/tree simulation (`L2SimHalting` proves the non-degenerate halting
`l2simHalting`), `NotStackExhaustStep` and executable/MIR correspondence; unrestricted
`Keep_BE`/`Keep_BE_R` false), the
`allocate_stack`/`find_thread_local` repertoire gap and the remaining item-2 H1 residuals
(the concrete `Resources`/`Table` model instance is constructed by `ResourcesInst.antt` from
`build_model (a_table ℕ zero)`; `H1Link.antt` (33, `76e1a9f`) adds concrete carrier
`AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/
`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible`
split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n`
to `StackThread.used`/`B`; still open: cell-level iff/countermodel for the old restore —
blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier state
`g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch` 9;
model-level `AllowSoundSt` is threaded through both by `H1StepSound` 6;
`P1_model`–`P3_model` (P2 per-`x`)/`rowP0_model`–`rowP3_model` are instantiated at `modelT`;
the 1735 batch adds universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`))
are discharged and criteria 1–4 are green. Details and
the 32-week (~7.5-month) breakdown are in [`m1-killgate.md`](m1-killgate.md) §6.

## Provenance

- Base Rattle tree: [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c14`
  (2026-12-20). Line numbers in the notes refer to that commit unless stated otherwise.
- M1 AnTT library verified on Windows with a locally built `antt` from the `antt/` directory
  at `3237c14`; environment notes and check commands are in [`m1/README.md`](m1/README.md).
- This repository is a standalone research working set; it does not modify the Rattle tree.
- Commit identity for this repository: `cipher <counterintelligenceoffice@gmail.com>`. The
  2026-12-30 twenty-fifth docs pass (HEAD `e54370b`; 41 modules / **1915 declarations**, 0
  warnings, peak 18431.2 MB at the 18.0 GB cap; `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8;
  cert-checker **838/838** tests (round 10 + red-team round 10/10b/10c/10d); eval 125 rows
  E7-SUITE 838; artifact `M1-toy-partial-1915` with **282 checksum entries now including
  `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and
  `research/redteam-round10d-2026-12-30.md`, 283 after `research/docs-838-2026-12-30.md`**; report
  `research/docs-838-2026-12-30.md`) reconciles docs-806 to the 838 tree. The
  2026-12-30 twenty-fourth docs pass (HEAD `5838c3c`; 41 modules / **1915 declarations**, 0
  warnings, peak 18431.7 MB at the 18.0 GB cap; `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8;
  cert-checker **806/806** tests (round 10 + red-team round 10/10b/10c); eval 125 rows E7-SUITE
  806; artifact `M1-toy-partial-1915` with **280 checksum entries now including
  `research/redteam-round10c-2026-12-30.md`, 280 after `research/docs-806-2026-12-30.md`**; report
  `research/docs-806-2026-12-30.md`) reconciles docs-788 to the 806 tree. The
  2026-12-30 twenty-second docs pass (HEAD `4d9d880`; 41 modules / **1915 declarations**, 0
  warnings, peak 18431.7 MB at the 18.0 GB cap; `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8
  from `sw-lemmas` + `sw-lemmas2`; cert-checker **773/773** tests; eval 125 rows E7-SUITE 773;
  artifact `M1-toy-partial-1915` with **272 checksum entries now including
  `research/docs-773-2026-12-30.md`, 273 after `research/docs-1912-2026-12-30.md`**; report
  `research/docs-1912-2026-12-30.md`) reconciles the merged `docs-773` pass with the
  `sw-lemmas2` library commit. The
  2026-12-30 twenty-first docs pass (HEAD `4fec834`; 41 modules / **1915 declarations**, 0
  warnings, peak 18431.7 MB at the 18.0 GB cap; cert-checker **773/773** tests (round 10 +
  red-team round 10); eval 125 rows E7-SUITE 773; artifact `M1-toy-partial-1915` with **270
  checksum entries before `research/docs-773-2026-12-30.md`, 272 after**; report
  `research/docs-773-2026-12-30.md`) was written against `4fec834` (the 2026-12-30 state
  carrying cert-checker 773, eval refresh 773, artifact 272 checksums). The
  2026-12-30 twentieth docs pass (HEAD `942249a`; 41 modules / **1915 declarations**, 0
  warnings, peak 18431.7 MB at the 18.0 GB cap; cert-checker **708/708** tests; eval 125 rows
  E7-SUITE 708; artifact `M1-toy-partial-1915` with **264 checksum entries before
  `research/docs-1909-2026-12-30.md`, 265 after**; report `research/docs-1909-2026-12-30.md`)
  was written against `942249a` (the 2026-12-30 state carrying `H1Link` 39,
  `L2SimBridge` 8, `sw-lemmas` 3 public lemmas, artifact `M1-toy-partial-1915`, 264
  checksum entries); stale `393189d`/1906 live references were reconciled. The
  2026-12-29 nineteenth docs pass (HEAD `393189d`; 41 modules / **1906 declarations**, 0
  warnings, peak 18431.5 MB at the 18.0 GB cap; cert-checker **708/708** tests; eval 125 rows
  E7-SUITE 708; artifact `M1-toy-partial-1906` with **263 checksum entries** after
  `research/docs-1906-2026-12-29.md`; report `research/docs-1906-2026-12-29.md`) was written
  against `393189d` (the 2026-12-29 state carrying `L3Closure` 54, `LeafK` 26,
  `H1Link` 36, `Term` pub marks, `P03Concrete` 96, `L2SimBridge` 6, cert-checker round 7 +
  E7 prep 708 tests, eval refresh, artifact `M1-toy-partial-1906`); stale `64e5b2a`/`4b4db4f`
  live references were reconciled. The
  2026-12-27 sixteenth docs pass (41 modules / 1887 declarations, 0 warnings, peak 18431.8 MB;
  library unchanged at `2f972ab`; cert-checker 424 with 2026-12-27 round 6: 32 new tests in
  `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/
  `const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm,
  inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the
  `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit
  zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py`
  docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py`
  updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified
  functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`);
  limits: straight-line only, no memory/lea/multi-register (except same-reg zero idiom)
  propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never
  stack-folded, folded spilled-slot restores `unsupported_dynamic`; eval refresh 424:
  E7-SUITE expects `Ran 424 tests, OK (exit 0)`, `n == 424`, tests_sha256 `1ea045d8b83c`,
  results sha256 `50f1b276...`, manifest sha256 `8e819e1d...`, manifest.yaml sha256
  `6e66b924...`; artifact 41/1887, 424 cert tests, 226 checksums before `docs-424`, 227 after)
  was written against `64e5b2a` ("Cert-checker 424 round 6: sound intra-block constant
  propagation; eval refresh (E7-SUITE 424); artifact 41/1887, 424 cert tests, 226 checksums")
  on `4b4db4f` (docs-392), 2026-12-27; the
  2026-12-27 fifteenth docs pass (41 modules / 1887 declarations, 0 warnings, peak 18431.8 MB;
  library unchanged at `2f972ab`; cert-checker 392 with 2026-12-27 round 5: 8 new tests — 7 in
  `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`;
  32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, no-base
  SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved
  (provenance index still `indexed_stack_access`), checker.py docstring-only, fixture 12
  certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18
  (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800,
  elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids
  0..11; limits: constants only from full-width immediate movs in straight-line blocks, any
  write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative,
  folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded
  far offsets) was written against `4b4db4f` ("Cert-checker 392 round 5: 32-bit/sign-extended
  const-index tests, no-base SIB docstring, 12-function fixture + probe 18; eval refresh
  (E7-SUITE 392); artifact 41/1887, 392 cert tests, 223 checksums") on `7a89308` (docs-384) on
  `01c2527`, 2026-12-27; the
  2026-12-27 fourteenth docs pass (41 modules / 1887 declarations, 0 warnings, peak 18431.8 MB;
  `2f972ab` trims 890 unused import names across 29 files, `use` lines only, 0 declaration
  changes, no headroom recovered so the L2Sim call-budget route stays blocked; cert-checker 384
  with 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py`,
  `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact
  stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer
  phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects
  `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; limits: full-width
  immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB
  not folded, far offsets >= 2^63 like directly encoded far offsets) was written against
  `01c2527` ("Cert-checker 384 round 4 constant-index folding: Instr.const_imm, intra-block
  consts, folded accesses, folded Push/Pop bounds, analyzer pop post-pop rsp; eval refresh
  (E7-SUITE 384); artifact 41/1887, 384 cert tests, 221 checksums") on `2f972ab` ("Trim
  imports: 890 unused names across 29 files, use lines only, 0 declaration changes; wrapper 0
  warnings, peak 18431.8 MB; artifact 41/1887, 348 cert tests, 218 checksums") on `a1679d9`
  (docs-1887) on `aa661f6`, 2026-12-27; the
  2026-12-27 thirteenth docs pass (41 modules / 1887 declarations with `L2SimBudget` 2
  `callFitsState_brMirCallsStep`/`runB_step_match`, `L2SimBridge.brMirCallsStep` pub, `Lib` 40
  `pub mod` exports + `Lib` = 41 modules; misc2 `Term` 75, `L3Closure` 52, `H1Link` 34;
  cert-checker 348 with 2026-12-27 round 3 hardening: 13 tests in
  `tests/test_hardening_round3.py`, fixed-seed deterministic differential, CODES audit 52/52,
  CLI/manifest determinism and tamper detection) was written against `aa661f6` ("Cert-checker
  348 round 3 hardening: differential, CODES audit, CLI/manifest determinism; eval refresh
  (E7-SUITE 348); artifact 41/1887, 348 cert tests, 217 checksums") on `ca72f75` ("L2SimBudget:
  callFitsState_brMirCallsStep, runB_step_match (41 modules, 1887 decls); L2SimBridge.brMirCallsStep
  pub; Lib 40 exports") on `518c805` (docs-1885) on `f529373`, 2026-12-27; the 2026-12-27
  eleventh/twelfth docs pass (40 modules / 1885 declarations with misc2 `Term` 75,
  `L3Closure` 52, `H1Link` 34, cert-checker 335 with 2026-12-27 round 2: P2 window transient
  call dip, `0F AE E8/F0/F8` fences and `0F AE /7` clflush, 11-function ELF fixture + probes
  mir 11..16, 22 tests in `tests/test_forms_round2.py`) was written against `f529373`
  ("misc2: 40 modules / 1885 declarations; Term P2 root fuel; L3Closure l3cMeetsClaim_gen;
  H1Link AllowSoundSt_used; artifact 1885/40, 335 cert tests, 212 checksums") on `7dedf3f`
  ("Cert-checker 335 round 2: P2 call dip, 0F AE fences/clflush, 11-function fixture; eval
  refresh (E7-SUITE 335)") on `522bc86` (docs-1876) on `6bd11dd` on `07276ef`, 2026-12-27;
  the 2026-12-27 tenth docs pass (40 modules / 1876 declarations with `LeafK` 25, cert-checker 313,
  2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`,
  indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle
  end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`) was written against
  `6bd11dd` ("Cert-checker 313: widening/forms; artifact 1876/40, 208 checksums") on `07276ef`
  ("LeafK: arbitrary-K closed leaf theorem, TableWitness embedding, table-ending corollaries
  (40 modules, 1876 decls)") on `1737bfa` (docs-268) on `0034605`, 2026-12-27; the ninth 2026-12-27 docs pass (39 modules / 1851 declarations, cert-checker 268, 2026-12-27
  tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring,
  `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar,
  `certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64
  static PIE fixture `tests/fixtures_elf/`) was written against `0034605` on `66ca182`
  (library unchanged; docs/artifact commit, 2026-12-27); the eighth 2026-12-26 docs pass
  (39 modules / 1851 declarations, cert-checker 248, explicit Leave
  C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms)
  was written against `7a793f8` ("Cert-checker 248: leave C9 semantics, RIP-relative/absolute
  non-branch memory metadata, push/pop r/m64 memory forms; eval refresh (E7-SUITE 248);
  artifact 1851/39 (192 checksums)", 2026-12-26) on `25465b6` ("Docs: reconcile to cert-checker
  218 (rbp-Top gap fallback, neutral codegen forms); artifact 1851/39 (190 checksums)",
  2026-12-26); the seventh 2026-12-26 docs pass (39 modules / 1851 declarations, cert-checker 218, rbp-Top gap
  fallback + neutral integer codegen forms) was written against `d5b4e30` ("Cert-checker 218:
  rbp-Top gap fallback for rbp accesses/restores/spilled slots + neutral integer codegen forms;
  eval refresh (E7-SUITE 218); artifact 1851/39 (189 checksums)", 2026-12-26) on `ed3fd28`
  ("Docs: reconcile to cert-checker 195 (mov reg,rbp origins, pointer arithmetic) and
  E11-TABLETOP documentary report; artifact 1851/39 (187 checksums)", 2026-12-26); the
  sixth 2026-12-26 docs pass (39 modules / 1851 declarations, cert-checker 195, E11 tabletop
  documentary report) was written against `7826f32` ("Cert-checker 195: mov reg,rbp origins
  + provenance-preserving pointer arithmetic; E11-tabletop documentary report; eval refresh
  (E7-SUITE 195); artifact 1851/39 (186 checksums)", 2026-12-26) on `a908441` ("Docs:
  reconcile to 1851-declaration/39-module library (TableWitness) and cert-checker 168
  (cross-base restores, lea accesses); artifact 1851/39 (183 checksums)", 2026-12-26); the
  fifth 2026-12-26 docs pass (39 modules / 1851 declarations, cert-checker 168) was written
  against `71713cc` ("Cert-checker 168: cross-base spilled restore slots + LeaStackAddr-derived
  stack accesses; eval refresh (E7-SUITE 168); artifact 1851/39 checker 168 (182 checksums)",
  2026-12-26) on `d29e743` ("TableWitness: concrete table_exhausts step/run at leafProgramT
  (39 modules, 1851 decls); artifact 1851/39 (180 checksums)", 2026-12-26) on `d60dad8`; the
  fourth 2026-12-26 docs pass (cert-checker 145) was written against `061c136` ("Cert-checker
  145: spilled stack-pointer restore provenance, mov reg,rsp origins, rbp fallbacks; eval
  refresh (E7-SUITE 145); artifact 1833/38 checker 145 (177 checksums)", 2026-12-26) on
  `9b2bfae` ("Docs: reconcile to 1833-declaration/38-module library and cert-checker 125
  (ResKModel/Replay/Leaf, L2Sim bridge/B4_R, frame/jump-table/probe checker); artifact
  1833/38 (175 checksums)", 2026-12-26); the
  third 1833/38 docs pass was written against `ff924d5` ("Library 38/1833: ResKModel,
  ResKReplay, ResKLeaf, L2SimBridge/ValidR/ValidRLeaf; cert-checker 125 (Rattle frame, jump
  tables, explicit probes); eval refresh; artifact 1833/38", 2026-12-26); the first 1803/31
  docs pass was written against `394d91a` ("Proof closures: H1StepMatch
  StepMatchPossible wrapper + L2SimHalting non-degenerate halting L2Sim (31 modules, 1803
  decls); reports; refresh artifact", 2026-12-26); the second 1806/32 docs pass was written
  against `fa9c8f9` ("H1StepSound: StepBMatchPossible (stutter) and model AllowSoundSt
  threading (32 modules, 1806 decls)", 2026-12-26) on `394d91a`, `90bc832` ("ResK: arbitrary-K HasRes under
  KZeroOK and leaf refutation (29 modules, 1778 decls); refresh artifact", 2026-12-26),
  `e36a3c4` ("Cert-checker: decoder/P2/dynamic-site hardening (97 tests), realistic ELF
  fixtures, refresh eval/artifact", 2026-12-26), `13d7fa4` ("Artifact: regenerate
  checksums/manifest after docs-1735 reconcile", 2026-12-25), `b3d0f13` ("ResourcesInst:
  P2_universal_model (Toy.P2_universal pub), 1735 decls", 2026-12-25), `a7efc79` ("Artifact:
  advance to 1735/28 (P2_universal_model), verify PASS", 2026-12-25), `76e1a9f` ("H1Link: concrete AllowHolds/AllowPossible, credit
  link AllowSoundSt, CtxPossible call/return (1734 decls, 28 modules)", 2026-12-25), `cb1ef8a`
  ("Docs: reconcile to 1701-declaration library (ResourcesInst model proofs); artifact
  1701/27", 2026-12-25), `29ca193` ("Docs: reconcile to 1694-declaration library
  (P03Concrete) and reports", 2026-12-25), `1270a29` ("ResourcesInst: P1_model/P2_model/
  P3_model/rowP0-3_model over modelR/modelT (1701 decls)", 2026-12-25) and `4c6d887`
  ("P03Concrete: P0-P3 codeP0-3 blocked by handled-call continuation; concrete
  puProgram/puInToy/pu_keep_R for all B (1694 decls)", 2026-12-25), on top of `e1da0cb`
  ("Docs: reconcile to 1611-declaration library (ResourcesInst, L3Closure) and reports",
  2026-12-25), `9d71b1f` ("Artifact: advance verify/manifest/checksums to 1694-declaration
  library (P03Concrete)", 2026-12-25), `350bd44`
  ("Docs cleanup: paper-outline/evaluation-plan to 1545, fix broken links and stale artifact
  text", 2026-12-25) and `aaabd75` ("L3Closure:
  refute universal HypToyL3R/L3ModelL3R/SequentialSubset at leaf, inhabit pointed variants,
  MeetsClaim, sequential (1611 decls)", 2026-12-25) on top of `30e077f` ("ResourcesInst:
  concrete modelR/modelT instance, ground P0_model/leaf_keep_R_model/has_res_model (1562
  decls)", 2026-12-25), `904c267` ("Docs: reconcile to 1545-declaration library;
  artifact refreshed to 1545/24", 2026-12-25), `a43e8fd` (artifact refresh to
  1545/24: verify, manifest, 129 checksum entries), `8f8487a` ("LeafClose: NoResidualAbort
  leaf, concrete MIRRun/IsFair/Starts_B, fully closed theorem1_leaf_toy_R_closed (1545
  decls)", 2026-12-25) and `1f3068e`
  ("PortR2: InToyR replay/Keep_BR/fairness/Theorem1R/witness layer,
  concrete leaf theorem (1465 decls)", 2026-12-24), `9cc291f` (artifact package:
  `artifact/` skeleton), `d75d952` ("Vacuity audit", 1341 decls), `a116825`
  (PortR: `InToyR` port, 1249 decls),
  `ff8908f` (ConcreteT1, 1076 decls), `503de89` ("KeepBE old-only replay/Keep_BE/fairness;
  InToyFix repaired inhabited InToyR (989 decls)", 2026-12-24), `9e0d50b` (ToyProgram/L2SimInhabit, 835 decls),
  `1de322e` (evaluation harness, 125 dry-run rows), `2ad7852` (docs to 753), `fbf4cf1`
  (certificate checker prototype, 79 tests), `ba8b7c2` (Theorem1 closed corollaries, replay
  composition, L3 instantiation; runtime fix report; 753 decls), `172e306` (docs to 729),
  `97877a3` (HasRes, 729), `0409a1e` (Replay, 640), `98f051d` (L2Sim, 561), `7dc9e27` (L3,
  507), `c7a12d1` (status reconciliation), `5d4a10b` (round 3, 457) and `2e1044e` (round 2);
  remotes `origin = rattle-rq1`, `idea = rattle-idea`.
- 2026-12-24 status reconciliation: the four status docs (`m1-status.md`,
  `STACK-BOUNDED.md`, `m1/README.md`, `README.md`) were reconciled to the **1341-declaration,
  22-module** state (verified at commit `d75d952`), the 1341 batch (`ConcreteT1` 87, `PortR`
  171, `InToyFix` 60 → 62, `Vacuity` 92), the `InToyR` port of the toy match/HasRes layer
  (`has_res` for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`), the concrete leaf run
  and `theorem1_leaf_toy` (`ConcreteT1`), and the vacuity audit (`T1Hyp`/`T1Hyp_toy`/`HypL3`/
  `HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B`, `Keep_B` at `B = 0`
  empty, leaf `henter` empty, inhabited witnesses); the earlier 989 pass (verified at
  `503de89`: `ToyProgram` 35, `L2SimInhabit` 47, `InToyFix` 60, `KeepBE` 89; `Replay` 79 → 85,
  `HasRes` 89 → 90, `Theorem1Closed` 14 → 12; legacy-`InToy` uninhabited finding; `KeepBE`
  per-run `Keep_BE`/fairness/`CallFits`/`keep_BE_false`; dry-run `prototype/eval/` harness,
  125 rows: 69 pass, 0 fail, 56 blocked; manifest-generator and cert-checker prototypes;
  runtime-fix report) is in
  [`research/docs-989-2026-12-24.md`](research/docs-989-2026-12-24.md); the round-3
  reconciliation (457) is recorded in
  [`research/status-reconciliation-2026-12-24.md`](research/status-reconciliation-2026-12-24.md),
  the 729 pass in [`research/docs-729-2026-12-24.md`](research/docs-729-2026-12-24.md),
  the 753 pass in [`research/docs-753-2026-12-24.md`](research/docs-753-2026-12-24.md), and
  the 1341 pass in [`research/docs-1341-2026-12-24.md`](research/docs-1341-2026-12-24.md), and
  the 1465 pass (verified at `1f3068e`: 1465 declarations / 23 modules; `PortR2` 124 adds
  `InToyR` replay/`Keep_BR`/fairness/Theorem 1R and `theorem1_leaf_toy_R_core`; artifact
  package commit `9cc291f`) in [`research/docs-1465-2026-12-24.md`](research/docs-1465-2026-12-24.md),
  and this 1545 pass (verified at `8f8487a`: 1545 declarations / 24 modules; `LeafClose` 80
  adds `lcLeafNoResidual`, refutation of the universal `is_built`/`handshake_code` fields,
  concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`,
  `lcLeafReplay`, and fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep`) in
  [`research/docs-1545-2026-12-25.md`](research/docs-1545-2026-12-25.md); the artifact
  refreshes are reported in
  [`research/artifact-refresh-2026-12-24.md`](research/artifact-refresh-2026-12-24.md) and
  [`research/artifact-refresh-1545-2026-12-25.md`](research/artifact-refresh-1545-2026-12-25.md),
  and the consistency audit in
  [`research/final-audit-2026-12-25.md`](research/final-audit-2026-12-25.md). The 1562 batch
  (`30e077f`: `ResourcesInst` 17, concrete `modelR`/`modelT` instance, 1562 declarations in 25
  modules) is reported in [`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md),
  the 1611 batch (`aaabd75`: `L3Closure` 49, leaf L3 refutations/inhabitations, 1611
  declarations in 26 modules) in [`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md),
  the 1694 batch (`4c6d887`: `P03Concrete` 83, concrete P0 MIR `Program`/exact denotation,
  `p0_not_intoy_nil`, new non-empty-argument `InToyR` inhabitant `puInToy`, 1694 declarations
  in 27 modules) in [`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md),
  the 1701 batch (`1270a29`: `ResourcesInst` 17 → 24, `P1_model`/`P2_model` (per-`x`)/
  `P3_model`/`rowP0_model`–`rowP3_model` over `modelR`/`modelT`, 1701 declarations in 27
  modules) in [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md),
  the 1734 batch (`76e1a9f`: `H1Link` 33, concrete carrier `AllowHolds`/`AllowPossible`/
  `allow_possible`, credit `AllowSoundSt`/`model_live_sound`, `Saved`/`CtxPossible`
  split/rejoin invariant; 1734 declarations in 28 modules) in
  [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md),
  the 1735 batch (`b3d0f13`: `ResourcesInst` 24 → 25, `P2_universal_model`, `Toy.P2_universal`
  now `pub`; 1735 declarations in 28 modules) in
  [`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md),
  the artifact refresh to 1694/27 (139 checksum entries, `RESULT: PASS`) in
  [`research/artifact-refresh-1611-2026-12-25.md`](research/artifact-refresh-1611-2026-12-25.md),
  the post-`904c267` cleanup in [`research/docs-cleanup-2026-12-25.md`](research/docs-cleanup-2026-12-25.md),
  the 1611/26 pass in [`research/docs-1611-2026-12-25.md`](research/docs-1611-2026-12-25.md),
  the 1694/27 pass in [`research/docs-1694-2026-12-25.md`](research/docs-1694-2026-12-25.md),
  the 1701/27 pass in [`research/docs-1701-2026-12-25.md`](research/docs-1701-2026-12-25.md),
  the 1734/28 pass in [`research/docs-1734-2026-12-25.md`](research/docs-1734-2026-12-25.md),
  and this 1735/28 pass in [`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md).
  The 2026-12-26 batch is reported in
  [`research/checker-hardening-2026-12-26.md`](research/checker-hardening-2026-12-26.md),
  [`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md),
  [`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md),
  [`research/runtime-integration-2026-12-26.md`](research/runtime-integration-2026-12-26.md),
  [`research/real-elf-2026-12-26.md`](research/real-elf-2026-12-26.md),
  [`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md),
  [`research/docs-1803-2026-12-26.md`](research/docs-1803-2026-12-26.md) and
  [`research/docs-1806-2026-12-26.md`](research/docs-1806-2026-12-26.md) passes, and the
  third 2026-12-26 batch in
  [`research/reskmodel-2026-12-26.md`](research/reskmodel-2026-12-26.md),
  [`research/reskreplay-2026-12-26.md`](research/reskreplay-2026-12-26.md),
  [`research/reskleaf-2026-12-26.md`](research/reskleaf-2026-12-26.md),
  [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md),
  [`research/checker-rattleframe-2026-12-26.md`](research/checker-rattleframe-2026-12-26.md),
  [`research/checker-analyzer-2026-12-26.md`](research/checker-analyzer-2026-12-26.md),
  [`research/docs-1833-2026-12-26.md`](research/docs-1833-2026-12-26.md), and the fourth
  2026-12-26 batch in
  [`research/checker-restoreprov-2026-12-26.md`](research/checker-restoreprov-2026-12-26.md)
  and [`research/docs-145-2026-12-26.md`](research/docs-145-2026-12-26.md), and the fifth
  2026-12-26 batch in
  [`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md),
  [`research/checker-crossbase-lea-2026-12-26.md`](research/checker-crossbase-lea-2026-12-26.md)
  [`research/docs-1851-2026-12-26.md`](research/docs-1851-2026-12-26.md), and the sixth
  2026-12-26 batch in
  [`research/checker-pointerarith-2026-12-26.md`](research/checker-pointerarith-2026-12-26.md),
  [`research/e11-tabletop-2026-12-26.md`](research/e11-tabletop-2026-12-26.md) and
  [`research/docs-195-2026-12-26.md`](research/docs-195-2026-12-26.md), and the seventh
  2026-12-26 batch in
  [`research/checker-rbpfallback-ops-2026-12-26.md`](research/checker-rbpfallback-ops-2026-12-26.md)
  and [`research/docs-218-2026-12-26.md`](research/docs-218-2026-12-26.md), and the eighth
  2026-12-26 batch in
  [`research/checker-leave-ripmem-2026-12-26.md`](research/checker-leave-ripmem-2026-12-26.md)
  and [`research/docs-248-2026-12-26.md`](research/docs-248-2026-12-26.md), and the 2026-12-27
  ninth batch in
  [`research/checker-tooling-elf-2026-12-27.md`](research/checker-tooling-elf-2026-12-27.md)
  and [`research/docs-268-2026-12-27.md`](research/docs-268-2026-12-27.md), and the tenth
  2026-12-27 batch in
  [`research/leafk-2026-12-27.md`](research/leafk-2026-12-27.md),
  [`research/checker-widen-forms-2026-12-27.md`](research/checker-widen-forms-2026-12-27.md)
  and [`research/docs-1876-2026-12-27.md`](research/docs-1876-2026-12-27.md), and the eleventh/
  twelfth 2026-12-27 batch in
  [`research/checker-forms-round2-2026-12-27.md`](research/checker-forms-round2-2026-12-27.md),
  [`research/misc2-2026-12-27.md`](research/misc2-2026-12-27.md) and
  [`research/docs-1885-2026-12-27.md`](research/docs-1885-2026-12-27.md), and the thirteenth
  2026-12-27 batch in
  [`research/l2sim3-2026-12-27.md`](research/l2sim3-2026-12-27.md),
  [`research/checker-hardening-round3-2026-12-27.md`](research/checker-hardening-round3-2026-12-27.md)
  and [`research/docs-1887-2026-12-27.md`](research/docs-1887-2026-12-27.md), and the fourteenth
  2026-12-27 batch in
  [`research/trim-imports-2026-12-27.md`](research/trim-imports-2026-12-27.md),
  [`research/checker-index-constfold-2026-12-27.md`](research/checker-index-constfold-2026-12-27.md)
  and [`research/docs-384-2026-12-27.md`](research/docs-384-2026-12-27.md), and the fifteenth
  2026-12-27 batch in
  [`research/checker-const-index-2026-12-27.md`](research/checker-const-index-2026-12-27.md)
  and [`research/docs-392-2026-12-27.md`](research/docs-392-2026-12-27.md), and the sixteenth
  2026-12-27 batch in
  [`research/checker-const-prop-2026-12-27.md`](research/checker-const-prop-2026-12-27.md)
  and [`research/docs-424-2026-12-27.md`](research/docs-424-2026-12-27.md). The `artifact/`
  package is refreshed to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules
  including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1,
  `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
  `L2SimHalting` 17; 2026-12-27 pass, zero warnings, peak 18431.8 MB, 424 cert tests, 227 checksum entries, `RESULT: PASS`; earlier 2026-12-27 passes:
  fifteenth pass `M1-toy-partial-1887`, 392 cert tests, 224 entries;
  fourteenth pass `M1-toy-partial-1887`, 384 cert tests, 222 entries;
  thirteenth pass `M1-toy-partial-1887`, 348 cert tests, 218 entries;
  twelfth pass `M1-toy-partial-1885`, 335 cert tests, 213 entries;
  tenth pass `M1-toy-partial-1876`, 313 cert tests, 209 entries;
  ninth pass `M1-toy-partial-1851`, 268 cert tests, 204 entries; earlier 2026-12-26 passes:
  eighth pass `M1-toy-partial-1851`, 248 cert tests, 193 entries; seventh pass `M1-toy-partial-1851`, 218 cert tests, 190 entries; sixth pass
  `M1-toy-partial-1851`, 195 cert tests, 187 entries; 1806/32 `M1-toy-partial-1806`, 160 entries, and 1803/31 `M1-toy-partial-1803`, 157
  entries); earlier refreshes: 1735/28 in `a7efc79` (145 entries), 1701/27 in `5e22a45` (`M1-toy-partial-1701`,
  1701 declarations / 27 modules including `P03Concrete` 83 and `ResourcesInst` 24; 141
  checksum entries, `RESULT: PASS`), 1734/28 in `e212334` (144 checksum entries); it never
  invokes `antt`.
