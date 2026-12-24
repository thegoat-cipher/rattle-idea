# Status reconciliation — 2026-12-24

Scope: one consistency pass over the four status documents owned by this task
(`m1-status.md`, `STACK-BOUNDED.md`, `m1/README.md`, `README.md`), reconciled to the
repository state on 2026-12-24. No `antt` process was run; no `.antt` file was touched; no
`cipher-portfolio/` entry was touched; nothing was committed or pushed.

## Important timing note (round 3 landed during this pass)

The task brief specified the 279-declaration round-2 state with the checked drafts **not
merged**. While this reconciliation was in progress, commit `5d4a10b`
("Round 3: merge Term, Witness, Theorem1, Allow pile + split, L2 additions (457 decls)",
2026-12-24) landed on `main`: all four draft layers (`Term.antt` 70, `Witness.antt` 57 +
`Theorem1.antt` 13, the `Allow` ghost-cell pile with split/rejoin, and the L2 additions
`Check` +30 / `Toy` +4) were merged into `m1/rattle/logic/stack/src/`, moving the library
from 279 to **457 declarations in 9 modules**. The status documents were therefore finalized
against the current repository state **457 / merged** (using
[`merge-round3-2026-12-24.md`](merge-round3-2026-12-24.md), which was read but not re-run
with `antt` here). The pre-merge numbers 279, 349, 313, and 221 are retained as history in
the docs and in this report so the earlier checkpoints remain traceable. `m1-status.md` was
also externally updated to the 457/round-3 state during this pass; the other three docs and
this report were updated to match it.

## Sources read (and what was taken from each)

- [`merge-round3-2026-12-24.md`](merge-round3-2026-12-24.md) — 457-declaration verdict and
  exact 9-module output, per-module counts (Allow 6, Check 111, Lib 0, ResJudge 4,
  StackMachine 72, Toy 124, Term 70, Theorem1 13, Witness 57), 180 dependency modules, the
  roll-up 279 → 349 → 419 → 423 → 457, `d_call.spend` split form and `ResCtx`/`step_match_enter`
  consumption, open items.
- [`../audit/implementation-round-2-2026-12-23.md`](../audit/implementation-round-2-2026-12-23.md)
  — 279-declaration verdict, exact 8GiB command and output, per-module counts (Allow 2,
  Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 120), the 40 new `Toy.antt`
  declarations, O2/O5/O6/O7 statements, `InToy`/`ResMatch` field details.
- [`../audit/m1-library-audit-2026-12-22.md`](../audit/m1-library-audit-2026-12-22.md) —
  audit IDs, `HasRes`/`Allow`/`valid_sound` caveats, round-0 baseline 180, declaration
  counting convention.
- [`../research/README.md`](../research/README.md) — index; 2026-12-23 batch table;
  "Before any paper or harness work" order.
- [`termination-endings-draft-2026-12-23.md`](termination-endings-draft-2026-12-23.md) —
  `Term.antt` 70 declarations, isolated 349 (279 + 70), 7 modules; separate `RootFuel`, no
  `ToyRes`, no `rootfuel_P2`, ending classification/assembly open.
- [`theorem1-witness-draft-2026-12-23.md`](theorem1-witness-draft-2026-12-23.md) —
  `Witness.antt` 57 + `Theorem1.antt` 13, isolated 349 (279 + 57 + 13), 8 modules; named
  parameters; `T1Hyp.has_res` hypothesis; step-repertoire/projection-direction design note.
- [`l2-probe-valid-sound-2026-12-23.md`](l2-probe-valid-sound-2026-12-23.md) — isolated L2
  copy at 313 declarations (Check 111 = +30, Toy 124 = +4); `pages_covered`/
  `probe_pages_covered`, `Gaps_boundary_at_8193`, `valid_sound_strong`,
  `valid_sound_faulted_run`, four bridge interface lemmas; absolute-page gap.
- [`allow-h1-design-2026-12-23.md`](allow-h1-design-2026-12-23.md) — ghost-cell pile draft
  checked at 221 declarations on the round-1 tree (Allow.antt 3, 126 dependency modules);
  old restore term rejected; `d_call.spend` unconsumed at that time.
- [`runtime-handshake-impl-2026-12-23.md`](runtime-handshake-impl-2026-12-23.md) — private
  copy `D:\rq1-work\runtime-handshake` source-level edits, unbuilt/unproved, proof scripts
  stale; `H_FAIL = 125`, `E_SIG = 0`, `--main-stack-budget` default 8 MiB,
  `main_runtime_reserve` default `reserve + ENTRY_BYTES`.
- [`esig-probing-memo-2026-12-23.md`](esig-probing-memo-2026-12-23.md) — design memo only;
  no-user-handlers default `E_sig = 0`; corrected probe model (P1 per-PC in-span, P2
  fallback, P3 optional explicit); xstate-dependent signal frames.
- [`certificate-checker-design-2026-12-23.md`](certificate-checker-design-2026-12-23.md) —
  design only (`rq1-stack-cert/1`, checker/analyzer plan, no implementation/proof).
- [`no-residual-abort-design-2026-12-23.md`](no-residual-abort-design-2026-12-23.md) —
  design only; formal `NoResidualAbort(K,p)` proposal and residual ledger.
- [`p0-budget-prototype-2026-12-23.md`](p0-budget-prototype-2026-12-23.md) — prototype in
  `prototype/budget/`; 27/27 tests; not a P0 implementation.
- [`witness-reproduction-2026-12-23.md`](witness-reproduction-2026-12-23.md) and
  [`../witnesses/README.md`](../witnesses/README.md) — candidate witness sources; surface
  syntax verified only; no `rattle` binary; never compiled/proved/run.
- [`bibtex-verification-2026-12-23.md`](bibtex-verification-2026-12-23.md) — consolidated
  `references-2026-12-23.bib`, 81 entries (80 source + 1 supplementary), 7 metadata
  corrections.
- [`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md)
  §(g) — dependency-ordered next steps used as the ordering reference.

No AnTT proof was re-checked in this pass. The 457-declaration count and per-module counts
are taken from `research/merge-round3-2026-12-24.md`; the 279, 349, 313, 221 counts are from
the round-2/2026-12-23 reports listed above. The prototype tests were re-run locally:
`python -m unittest discover -s tests` from `prototype/budget/` reported `Ran 27 tests ...
OK` (exit 0). The four edited docs were checked bytewise for LF and BOM (all CR=0,
BOM=False). `git diff --stat` confirmed only the four docs changed; this report is the one
new file (plus the pre-existing untracked `dec15_17_interesting.txt`, left untouched).

## Files changed

1. [`../m1-status.md`](../m1-status.md) — updated to round 3 / 457 declarations / 9 modules:
   header, exact 8GiB check block and output, per-module counts, kill-gate items 1–6, item
   sections (including merged `Term.antt`, `Witness.antt`, `Theorem1.antt`, `Allow` 6,
   split `d_call.spend` consumed by `ResCtx`/`step_match_enter`, merged L2 additions),
   round-3 merge table (formerly drafts), remaining-work list and stop rule. (This file was
   updated externally during the pass; verified consistent with the 457 state.)
2. [`../STACK-BOUNDED.md`](../STACK-BOUNDED.md) — manifest refreshed to
   `stage: M1-toy-partial-round3`, 457 / 9 modules / 180 dependency modules, per-module map,
   merged-round-3 block, pre-merge isolated-check history; `proved_properties` adds merged L2
   results; residual channels, obligation table (`has_res`, `InToy`/match, `Term` fuel,
   `Witness`, `Theorem-1-statement`, `valid_sound_strong`/`pages_covered`, `Allow`/H1, L2
   bridge, `L2.probe`), handshake fields and "does not claim" updated for the merged layers
   and remaining open items (O2/O5/O6/O7, step repertoire/projection, no concrete
   `Resources`/`Table` instance, absolute-page `PageGapsOK`, L2 bridge, runtime unbuilt,
   witnesses uncompiled/unrun).
3. [`../m1/README.md`](../m1/README.md) — 457 declarations in 9 modules; round-3 merge
   summary; contents table updated with `Allow` (6), split `d_call.spend` in `ResJudge`,
   `Toy` 124, `Check` 111, `Term` (70), `Witness` (57), `Theorem1` (13), and `Lib` exports;
   8GiB check command and expected 457 output; history counts (279/239/220/180); draft
   history 349/349/221/313; environment note (8GiB, dependency modules 180); still-open list.
4. [`../README.md`](../README.md) — intro/status summary at 457/round 3; repository map
   rows (`research/`, `research/drafts/`, `audit/`, `prototype/budget/`, `witnesses/`);
   status bullets, open `[check]` obligations, M1 kill-gate items 1–6, stop rule and
   provenance updated (`main @ 5d4a10b` on top of `2e1044e`; reconciliation note records the
   mid-pass round 3 merge); no overclaiming (drafts merged, `has_res` O2/O5/O6/O7 still open,
   runtime unbuilt, witnesses not compiled/run, prototype 27/27).
5. [`status-reconciliation-2026-12-24.md`](status-reconciliation-2026-12-24.md) — this
   report (new file).

## Stale claims fixed (old → new)

### `m1-status.md`

| Stale claim (old) | New |
|---|---|
| Status date `(round 2)`; **279 declarations** | `(round 3)`; **457 declarations in 9 modules** (history 180 → 220 → 239 → 279 → 457) |
| Command old oversized `--memory-limit` value | `--memory-limit 8GiB` (the old value is not written or used) |
| 6 modules, `279 declaration(s) admitted`, 137 dependency modules, `8.83 s` | 9 modules, `457 declaration(s) admitted`, 180 dependency modules, `10.67 s`, exact 9 per-module lines (Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124, Term 70, Theorem1 13, Witness 57) |
| Round 2 was the latest state; drafts not merged | Round 3 (commit `5d4a10b`) merged `Term` (70), `Witness` (57) + `Theorem1` (13), `Allow` pile + split/rejoin (2 → 6), L2 additions (Check 81 → 111, Toy 120 → 124); `d_call.spend` split form consumed by `ResCtx`/`step_match_enter` |
| Item 2 `Allow`/H1 open, pile draft only | Pile + split/rejoin merged; `allow_spend` no longer uses `Ghost.change`, guard structural; `d_call.spend` consumed; residual H1 caveat is no concrete semantic `Resources`/`Table` instance; generic `Rule.Logic`/`Leads`/`Measure` not built |
| Item 3 `Term`/`Witness` draft only; `RootFuel` absent | `Term.antt` and `Witness.antt` merged; O2/O5/O6/O7 still open; `RootFuel` separate, `ToyRes` not mechanized, no `rootfuel_P2`, no concrete `Program` |
| Item 4 L2 additions only in isolated copy (313) | L2 additions merged (Check 111, Toy 124); `pages_covered`/`probe_pages_covered` frame-relative, `Gaps_boundary_at_8193`, `valid_sound_strong`, `valid_sound_faulted_run`, bridge lemmas in library; absolute-page `PageGapsOK` open; `valid_sound` still not linked to `Keep_B` |
| Item 5 Theorem 1 "draft only" | `Theorem1.antt` merged (13) with `Witness.antt` (57); checked statement `theorem1_restricted`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`; `T1Hyp.has_res` still hypothesis, named model lemmas, no completed-run elimination |
| Item 6 manifest refreshed with 279 round-2 check | Refreshed with 457 round-3 check and merged layers |
| "Drafts checked, not merged" section | "Round-3 merges (previously drafts; now in the main library)" table with 349/349/221/313 pre-merge checks and merged declaration counts |
| Remaining-work list included merging drafts | Remaining: `has_res` O2/O5/O6/O7; step repertoire/MIR→decorated replay; semantic `Resources`/`Table` model instance; L2 bridge/absolute-page coverage; discharge `Theorem1` hypotheses; re-run check/refresh artifacts |

### `STACK-BOUNDED.md`

| Stale claim (old) | New |
|---|---|
| `stage: M1-toy-partial-round2` | `stage: M1-toy-partial-round3` (reconciled 2026-12-24) |
| Command old oversized `--memory-limit` value | `--memory-limit 8GiB` |
| `6 modules, 279 declarations admitted`, 137 deps | `9 modules, 457 declarations admitted`, 180 deps |
| per-module `Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 120` | `Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124, Term 70, Theorem1 13, Witness 57` |
| `drafts_not_merged` block (349/349/221/313) | `merged_round3` block (commit `5d4a10b`; same layers merged) plus `pre_merge_isolated_checks` preserving 349/349/221/313 history |
| `certificate.status` said L2 additions isolated at 313, not merged | L2 additions merged; `proved_properties` adds `pages_covered`, `probe_pages_covered`, `valid_sound_strong`, `keep_no_faults_with_valid`; `valid_sound_faulted_run` counterexample in library; `valid_sound` still not linked; absolute-page `PageGapsOK` open |
| `proof.status` said Term/Witness/Theorem1/Allow/L2 drafts not merged; Theorem 1 remained | All merged at 457; `HasRes` still type; `has_res` O2/O5/O6/O7, step repertoire/projection, full RQ1 Theorem 1 and no concrete `Resources`/`Table` instance remain |
| Residual `stack_overflow` note called Term/Witness drafts; typo "O6/O7 assembly" | `Term`/`Witness` merged; `RootFuel` separate, no `rootfuel_P2`, `ToyRes` not mechanized; O7 spelled correctly; O2/O5/O6/O7 still open |
| `Allow.antt` "2 declarations, not merged" | `Allow.antt` 6 declarations: pile + `drop_cells` + `allow_spend` + `Top` + `allow_split` + `allow_rejoin`; old restore blocked; `d_call.spend` split form and consumed; residual is semantic `Resources`/`Table` instance |
| `ResJudge` `d_call.spend` was the `allow_spend` form only | Split `spend` with `Top`; `ResCtx` carries split/rejoin; `root_lm` uses `allow_split` |
| `Toy.antt` 120, `Check.antt` 81; `Term`/`Witness`/`Theorem1` absent | `Toy` 124 (adds 4 bridge lemmas), `Check` 111 (+30 L2), `Term` 70, `Witness` 57, `Theorem1` 13 with sections |
| "Not checked / not merged" listed `Term`/`Witness`/`Theorem1`/L2 drafts and `get` not merged | "Still not checked / open in the toy": `has_res` O2/O5/O6/O7, concrete Program, `valid_sound → Keep_B`, absolute-page `PageGapsOK`, L2 bridge lemmas statements not mechanized, step repertoire, semantic `Resources` instance |
| "Drafts checked, not merged" table | "Round-3 merge history" table with pre-merge checks 349/349/221/313 and merged counts; final 457 |
| Obligation rows `valid_sound_strong/pages_covered` `PROVED (draft)`, `Allow/H1` open, `Theorem-1-statement` draft only, `has_res` lacked merged Term/Witness | Updated to `PROVED (toy)` with residual model obligation for `Allow`/H1; `Theorem-1-statement` `PROVED (toy statement, conditional)`; `has_res` notes merged Term/Witness and remaining O2/O5/O6/O7; added `Term.antt` fuel, `Witness`, `InToy`/match rows |
| "What this manifest does not claim" said restricted Theorem 1/`Term`/`Witness` absent and listed `InToy`/`ResMatch` open | Updated: `Theorem1.antt`, `Term`, `Witness` are in the library at 457 but conditional on `T1Hyp.has_res`/named model lemmas; open items O2/O5/O6/O7, step repertoire, `valid_sound → Keep_B`, absolute-page coverage, semantic `Resources` instance |

### `m1/README.md`

| Stale claim (old) | New |
|---|---|
| "Round 2 (2026-12-23) admits **279 declarations**" | "Round 3 (2026-12-24, commit `5d4a10b`) admits **457 declarations in 9 modules**" with round-2/1/0 history |
| Links only to round-2/round-1 reports | Adds round-3 merge report; lists merged Term/Witness/Theorem1/Allow/L2 |
| `Lib.antt` re-exports five modules | Re-exports `Allow`, `Check`, `ResJudge`, `StackMachine`, `Term`, `Theorem1`, `Toy`, `Witness` |
| `Allow.antt` single variable cell, guard wrapper, pile "not in this directory" | 6 declarations: pile + `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`; restore blocked; no concrete `Resources`/`Table` instance |
| `ResJudge` `spend` `allow_spend`-built | Split `spend` with `Top`; consumed by `ResCtx`/`step_match_enter` |
| `Toy.antt` ended at round-2 120 declarations; `Check.antt` at 81 | `Toy` 124 (+4 bridge lemmas); `Check` 111 (+30 L2); `Term` 70, `Witness` 57, `Theorem1` 13 rows added |
| Check block 279, 6 modules, 137 deps, 8.83 s | 457, 9 modules, 180 deps, 10.67 s; per-module lines; history 279/239/220/180 |
| "Not in this directory yet" listed page coverage/L2, Allow pile, Term, Witness, Theorem1, restricted Theorem 1 as absent/draft | Lists remaining open items only: `has_res` O2/O5/O6/O7, concrete Program, `valid_sound → Keep_B`, absolute-page coverage, L2 bridge, step repertoire; notes merged layers |
| "Drafts checked, not merged" section | "Round-3 merge history (previously drafts; now in the library)" with counts 349/349/221/313 and final 457 |
| Environment note lacked dependency-count reason | Adds `RattleSep.Places.Runs` import reason for dependency modules 137 → 180 |

### `README.md`

| Stale claim (old) | New |
|---|---|
| Intro "at **279 declarations** after round 2"; "Allow/H1 guard (draft only), restricted Theorem 1 (draft only)" | "**457 declarations in 9 modules** after round 3 (2026-12-24, commit `5d4a10b`)"; round-3 merge summary; open O2/O5/O6/O7, step repertoire/projection, no concrete `Resources`/`Table` instance; `Theorem1.antt` checked but conditional |
| Repository map `research/drafts/` said "Checked draft `.antt` files **not merged**"; audit row 279 | `research/drafts/` historical isolated-check snapshots; audit row adds round-3 merge check at 457 |
| Status paragraph said round 2 / 279, `Allow`/H1 draft-only, Theorem 1 and L2 drafts not merged | Round 3 / 457; merged Term/Witness/Theorem1/Allow pile+split/L2; open `has_res`, step repertoire, no semantic model instance; `Theorem1.antt` conditional |
| M1 partial bullet: 6 modules, 279, 137 deps, per-module 2/81/0/4/72/120; open list included drafts | 9 modules, 457, 180 deps, per-module 6/111/0/4/72/124/70/13/57; adds merged Term/Witness/Theorem1/Allow/L2 description; open O2/O5/O6/O7, concrete Program, `valid_sound → Keep_B`, step repertoire, semantic `Resources` instance |
| "Not built yet" listed merging drafts and restricted Theorem 1/L2 in library as absent | Removes merged-draft items; lists `has_res` assembly, concrete Program, step repertoire, `valid_sound → Keep_B`, discharging `Theorem1` hypotheses, semantic model instance, real checker/analyzer, runtime unbuilt, harness, manifest generator, P0 (27/27 prototype only); witnesses uncompiled/unrun |
| Open `[check]` obligations said `Allow`/H1 pile draft only, `d_call.spend` unconsumed, L2 `pages_covered` draft | Says pile + structural `spend` merged and `d_call.spend` consumed; residual semantic `Resources`/`Table` instance; merged frame-relative `pages_covered` and `Gaps_boundary_at_8193`; absolute-page `PageGapsOK`, `PhiAgree`/`L2Sim`/`ValidNoCallFault`, policy split, `H_dynstack` open |
| Kill-gate items 1–6: item 1 lacked merged Term; item 2 said Allow/H1 draft only and `d_call.spend` unconsumed; item 3 said Witness draft only; item 4 said L2 additions isolated at 313 not merged; item 5 "draft only, not merged"; item 6 refreshed with 279 | Item 1 adds merged `Term` fuel/termination/first-move/ending layer; item 2 pile merged (6), restore blocked, split `spend` consumed, residual semantic model instance; item 3 Term/Witness merged, `has_res` still open O2/O5/O6/O7; item 4 L2 additions merged (Check 111, Toy 124), absolute-page open; item 5 checked statement in main library (`Theorem1.antt` 13 + `Witness` 57), `HasRes`/model lemmas hypotheses; item 6 refreshed with 457 |
| Stop rule said `Allow`/H1 caveat and Theorem 1 not discharged | Stop rule updated to item 3 O2/O5/O6/O7, step repertoire/projection, remaining semantic `Resources`/`Table` obligation |
| Provenance `main @ 2e1044e`; reconciliation "279-declaration round-2 state and checked-but-unmerged drafts" | `main @ 5d4a10b` on top of `2e1044e`; reconciliation note records round-3 landing mid-pass and final 457 state with 279/349/313/221 history |

## Unresolved inconsistencies (out of this task's edit scope)

These files still carry 220-era or pre-round-3 status text; they were not edited because only
the four status docs plus this report are owned here.

1. `paper-outline.md`: still says "220 declarations" / round-1 status at lines 11, 32, 100,
   185, 723, 738 (per `git grep`); it was revised 2026-12-23 before round 2/3. Needs a
   reconciliation pass.
2. `evaluation-plan.md`: still says 220 declarations at lines 7, 35, 1463; line 923 and 1463
   still contain the old oversized `--memory-limit` command; line 1463 has per-module
   StackMachine 56 / Toy 77 and references `STACK-BOUNDED.md:35` (line numbers shifted).
3. `research/README.md`: its final two lines still say the four status docs "still state
   220/239-era status and need a single reconciliation pass" (outdated after this pass);
   its 2026-12-23 batch table and round-2 status lines say `Term`/`Witness`/`Theorem1`/`Allow`
   drafts are "checked in private copies, not merged" — stale after round 3. The index
   otherwise points at the right reports. Not edited here.
4. Historical reports intentionally left as-is: `audit/implementation-round-1-2026-12-22.md`,
   `audit/implementation-round-2-2026-12-23.md` (279; baseline 239),
   `audit/doc-corrections-2026-12-23.md`, `audit/paper-eval-revision-2026-12-23.md`
   (220-era), `research/allow-h1-design-2026-12-23.md` (221 on round-1 tree; its recorded
   check output includes the old oversized memory-limit value),
   `research/evaluation-expansion-2026-12-22.md` (old command, 180 counts),
   `m1-killgate.md`, `p0-budget-interface.md` (220 historical mentions),
   `audit/m1-library-audit-2026-12-22.md` (round-0 180 counts, old command).
5. Draft `research/drafts/Allow.antt` is the 3-declaration pile snapshot (221 isolated
   check); the merged library `Allow.antt` adds `Top`/`allow_split`/`allow_rejoin` and is
   6 declarations. L2 additions were never a separate file in `research/drafts/`; the
   pre-merge copy was `D:\rq1-work\draft-l2` (313 isolated) and is now in the library.
6. The merge report `research/merge-round3-2026-12-24.md` table has an arithmetic label
   oddity: row `(c+)` already shows 457 while row `(d)` also shows 457; the final
   per-module counts (Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124,
   Term 70, Theorem1 13, Witness 57 = 457) and the step totals (279 → 349 → 419 → 423 →
   457) are consistent. Not edited (not owned).
7. The 457 check and all draft counts were not re-run here (no `antt` runs allowed in this
   task); they are taken from the cited reports. The pre-existing claim that the repo copy
   of the `.antt` files is byte-identical to the checker tree was not re-verified in this
   pass; no `.antt` file was modified by this task.
8. `README.md` and `m1-status.md` link `research/*-2026-12-23.md`; all listed files
   exist. The only missing draft artifact is the separate L2 draft file (see item 5).

## Notes on ordering / counts

- No file in the repository has a literal "NEXT STEPS" heading; the closest ordered lists
  are `research/README.md` "Before any paper or harness work" and
  `audit/implementation-round-1-2026-12-22.md` §(g) "Next dependency-ordered steps". The
  remaining-work list in `m1-status.md` follows the target-state dependency order: `has_res`
  (O2/O5/O6/O7) → `Keep_B` step repertoire and MIR→decorated replay → semantic `Resources`/
  `Table` instance for the merged `Allow` → L2 bridge/absolute-page coverage → discharge the
  restricted `Theorem1` hypotheses → artifacts/status re-check.
- Counts reconciled across the four docs: library **457** = Allow 6 + Check 111 + Lib 0 +
  ResJudge 4 + StackMachine 72 + Toy 124 + Term 70 + Theorem1 13 + Witness 57; 9 modules;
  180 dependency modules. Pre-merge checkpoints retained: 279 (round 2, per module 2/81/0/4/
  72/120, 137 deps), 239 (partial round-2), 220 (round 1), 180 (round 0); isolated draft
  checks `Term` 349 = 279 + 70 (7 modules), `Witness`+`Theorem1` 349 = 279 + 57 + 13 (8
  modules), `Allow` 221 on the round-1 tree (126 deps), L2 313 = 279 + 30 + 4 (Check 111,
  Toy 124); prototype 27/27 tests.
