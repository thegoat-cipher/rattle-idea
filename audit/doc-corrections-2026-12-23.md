# Documentation corrections applied — 2026-12-23

Follow-up to `audit/consistency-audit-2026-12-22.md` (IDs F-01…F-22) and
`research/rattle-source-verification-2026-12-22.md` (IDs D1…D17, §d/f).
Scope: owned root notes only — `first-actions.md`, `proof-obligations.md`,
`design-decisions.md`, `p0-budget-interface.md`, `m1-killgate.md`, `runtime-notes.md`,
`witness-notes.md`, `related-work-notes.md`. No protected file was edited
(`README.md`, `m1-status.md`, `STACK-BOUNDED.md`, `m1/README.md`, `paper-outline.md`,
`evaluation-plan.md`, `m1/**`, `prototype/**`, `research/**` untouched).

The partial run's edits to `first-actions.md` and `proof-obligations.md` were reviewed:
all substantive ones were correct and are retained (commit identity/date, §1.3–§1.12
headings, `E_rt`/TLS/probe/new-sites corrections, `Claim.antt`/`Program.antt` ranges,
`?`-corruption repair, `φ(f)` definition, `P2` conditional wording, `§5.1` supersession
note). Missing follow-ups were then applied below.

---

## first-actions.md

| Location | Before → after | Source |
|---|---|---|
| top (lines 3–9) | Added full commit hash, commit date 2026-12-17 vs read date 2026-12-20, checkout/`x86-model` note (retained from partial run). | F-15, D11, D12/f.14 |
| §0 table / §1.1 / §3.1 (`runs_out` refs) | `Machine.antt:57–64` → `:58–64` (declaration `:58`, equations `:59–63`, catch-all `:64`). | D10 |
| §1.1 items + `§1.3`…`§1.12` headings | Dangling `§1.3–§1.12` refs resolved by headings; follow-up refs `§1.2 item 7/8` → `§1.7`/`§1.8` (3 places). | F-08 |
| §1.2 item 7 / §4.1 probe bullet / §8 | Page-touch rule replaced by (i) in-span access and (ii) pre-check signal window (`MakeRoom`, `OpenFrame`); new stack sites listed; §8 wording aligned. | D3, f.3, f.13 |
| §1.2 item 8 / §2.3 / §4.3 / §6 | `E_rt` double-count corrected: `S0 − r15 ≥ B + 16 + E_sig` ≡ `S0 − C ≥ B + reserve + 16 + E_sig`; `ENTRY_BYTES=16` includes thunk `Sub rsp,8`; `reserve` below `r15` counted once; `reserve=4112` qualified verified `Starter::Linux`; `stack_size` wording refined. | D1, D13, D16, F-05 (P2 row) |
| §1.2 item 6 / table / §1.9 | `CLAIM.md` L13 sentence at `:264` (header `:262`); child unmap/no-handler window added to `E_sig`. | D6, d.7 |
| §1.2 item 8 (`find_thread_local`) / §3.1 | TLS is startup/`locals_size`, not per-call `φ(f)` charge. | D2 |
| §2.2 | `Observe.antt:301–307`; `Claim.antt:52–57` (`KeepsClaim`), `:59–97` (`RunsWell`), `:102–116` (`MeetsClaim`). (retained) | D4, D10 |
| §4.1 / §5.3 | `Program.antt:78–88`; item 6 manifest path root `STACK-BOUNDED.md` (design target `rattle/docs/STACK-BOUNDED.md`). (retained) | D5, F-22 |
| §5.1 | Superseded pre-M1 sketch note (six ids, 11 `Instr` constructors, no `mov`). (retained) | F-12 |
| §5.4 | Gate clarified: green = items 1–4; items 5–6 reviewed artifacts, matching `m1-killgate.md` §6. | F-01 |
| §6 table / §7 | "M2" → "post-gate M2"; `Frames.antt:15–29` reusable carrier for `H_dynstack`. | F-13, f.13 |

## proof-obligations.md

| Location | Before → after | Source |
|---|---|---|
| top line 3 | Added commit checkout note (`rattle/` subtree, `x86-model` from git store); commit dated 2026-12-17 retained. | D12, F-15 |
| line 27 / 133 / 134 / 193 / 201 / 221 / addendum | Literal `?` corruption repaired (`≥`, `¬`, `φ`, `—`); corrected handshake algebra in all places; `ENTRY_BYTES=16` whole entry overhead; `reserve` below `r15` counted once; `reserve` verified `Starter::Linux`. (retained) | F-06, D1, D16 |
| §2.1 line 47 | `runs_out` lines `57–64` → declaration `:58`, equations `:59–63`, catch-all `:64`. | D10 |
| §2.2 line 56 / §2.3 / §6.2 item 5 | `find_thread_local` removed from per-call certificate charge; TLS charged to `locals_size`/`thread_overhead`; dynamic sites (`with_storage`, open-type locals, witness pools, `Frames.antt` carrier) named. | D2, D14, f.13 |
| §3(a)–(f), lines 98–104 | `CLAIM.md` L13 citation `line 262` → `line 264; header 262`; new `L2.probe` (in-span + pre-check window); `with_id` moved to `codegen/lemmas/Theorem.antt:58, 131–140`; new sites paragraph; child unmap/16-byte helpers added. | D3, D6, D8, d.1–d.9 |
| §4.1 line 125 / §4.3 line 158 | `locals_size` clarified as per-thread locals room, folded into `thread_overhead` for spawned threads; `main` uses static copy. | D14 |
| §5.2 E8 | "program must touch every page" duty removed → E9's in-span access + pre-check window. | D3 |
| §5.2 E11 | Child unmap/no-handler window (`thread.rt:314–338`) added to `E_sig` scope. | d.7 |
| §5.2 E12 / E17 | `DETAILS.md:60–64` assumptions vs sentence at `:68`; E17 policy citation `DETAILS.md:44`. (retained) | D9, D7 |
| §5.2 E5/E6/E9/E10/E14/E15/E22 etc. | Retained partial-run corrections (L13 line, corrected algebra, probe duty, entry bytes, D13/D17). | D1, D3, D6, D13, D17 |

## design-decisions.md

| Location | Before → after | Source |
|---|---|---|
| D1 line 13 | `Guarantee.antt:69–71` → `:71` (comments `:69–70`). | D10 |
| D2 recommendation | Added corrected handshake algebra `S0 − r15 ≥ B_root + ENTRY_BYTES + E_sig` / `S0 − C ≥ B_root + reserve + ENTRY_BYTES + E_sig`; `ENTRY_BYTES=16` includes thunk `Sub rsp,8`; `reserve` below `r15` once. | D1 |
| D3 facts | `DETAILS.md:98` = nothing bounds stack/overflow at first TLS/table request; `:99` = guard-page crash/backend check; `CLAIM.md` L13 sentence at `:264`, header `:262`. | F-11, D6 |
| D3 startup facts / placement / `E_rt` components | `reserve.rt` `:9–13` literal `:12`; verified `Starter::Linux` qualifier; preamble check rewritten with `S0/C/r15`; removed "thunk 8 bytes" separate charge; count `reserve` once in form (A)/(B); helpers `report.rt`/`futex.rt` named. | D1, D10, D16, d.9 |
| D3 config wiring / summary | `stack_size` wording per D13; `thread_overhead` also read by model `Budget.thread_size`/`asks` (D17); D4 rule `find_thread_local` corrected (static copy for `main`, `locals_size` for children). | D2, D13, D17 |
| Summary D3 row | Updated with corrected algebra and sizing wording. | D1, D13 |

## p0-budget-interface.md

| Location | Before → after | Source |
|---|---|---|
| §1/§6 | "M2" → "post-gate M2" (2 places). | F-13 |
| §4 root/entry convention | `entry_need` now pointwise `(row args h).need ≤ B - w 0` (round-1 `ResProof`). | consistency with current library / D4 |
| §5 heading + `ResProof` bullets | Added 2026-12-23 note on round 1 (2026-12-22, 220 declarations): `ResProof` indexed by `Admitted : List Value → Type 0`, row family `row : (args) → Admitted args → ResRow w code 0 args`, pointwise `entry_need`; round-0 single `args`/`row0` removed. | code/doc consistency with `m1-status.md` / `audit/implementation-round-1-2026-12-22.md` |
| §5 concrete thresholds | P0/P1/P3 over `ToyArgs`; P2 per-`x` under `P2Args x` plus universal `P2_universal`/`P2_threshold` at `B ≥ 8256` (round 1; status count unchanged). | same |

## m1-killgate.md

| Location | Before → after | Source |
|---|---|---|
| top lines 3–6 | Full commit hash/date and checkout/`x86-model` note added. | F-15, D12 |
| §2 `runs_out` sites | `Machine.antt:58–64`; `for_scope`/`allocate_stack` cumulative obligation; `find_thread_local` corrected to startup/`locals_size` (not per-call `φ(f)`); `reserve for_tables` row notes delivered `StackStep.reserves` also accepts any `Room` (F-07 code-doc note; only owned-doc side changed). | D2, D10, F-07, d.8 |
| §3 Fold/Leading citations | `CanCall`/`Includes`/`Falls` → `Fold.antt:77–81`, `:100–101`, `:111–112`; `Leads` `46–70` → `46–71` (2 places). | F-10, F-21 |
| §5 P2 verdict | Qualified to stored `p.args`; 2026-12-23 correction: pre-round-1 only conditional `P2_threshold_args`, round 1 per-`x` + universal `P2_threshold` at `B ≥ 8256`; status counts unchanged. | F-05 |
| §4 probe rule | Added 2026-12-23 clarification: toy page-touch rule is toy-only; real `L2.probe` is in-span + move-first signal window (`MakeRoom`, `OpenFrame`). | D3 |
| §4/§6 wording | "M2" in toy/real design references → "post-gate M2". | F-13 |
| §6 gate criteria | Heading "Hard green criteria (all required)" → gate clarification: green = items 1–4 (required); items 5–6 explicitly "Reviewed artifact (not part of green)". | F-01 |
| §6 criterion 4 | "fixed `static_table`" → program-supplied `table : List FunctionId` parameter (`static_table` design name; delivered toy has no `static_table` identifier). | F-16 |
| §6 criterion 6 | `docs/STACK-BOUNDED.md` → root `STACK-BOUNDED.md` (design target `rattle/docs/STACK-BOUNDED.md`). | F-22 |
| §6 layout | Marked historical pre-M1 sketch; added delivered layout `antt-project.json` + six `src/*.antt`, no `BUILD.bazel`/`tests/src`; `Keep_B`/`has_res` in `StackMachine.antt`/`Toy.antt`, rules in `ResJudge.antt`. | F-09 |
| §6 timeline | Plan milestones renamed K0–K5 to disambiguate from Stage M1/post-gate M2; hand-off now "post-gate M2". | F-13 |
| §7 rows | Row 6 `Leading.antt:46–71`; row 7 "decide in K2, not K5"; row 8 updated to effective-claimed-room-after-`claim_stack` wording (runtime already emits `getrlimit`/`claim_stack`/`exit_group`; new piece is the budget check); toy-L2 row post-gate M2 + D3 note. | F-19, F-21, F-13, D3 |
| Addendum | Kept as history; `reserve=4112` qualified `Starter::Linux`; corrected algebra referenced; note that row 8 is already updated. | D1, D16, F-19 |

## runtime-notes.md

| Location | Before → after | Source |
|---|---|---|
| top | Full commit hash/date (2026-12-17, read 2026-12-20) and checkout/`x86-model` note. | F-15, D12/f.14 |
| §1.1 step 6 | `claim_stack` arithmetic fixed to `rsi = round_down(r12)`; `rbx = rbp − rsi`; `rbx += 4096`; `r13 = rbx`; probe grows VMA to lowest claimed page; real residual move-first window. | D15, D3 |
| §1.2 | `claimed_bottom` arithmetic names fixed; `reserve.rt:9–13` (literal `:12`); verified `Starter::Linux` + hosted `--foreign-stack` qualifier. | D15, D10, D16 |
| §1.3 | `Budget.antt:26–31` (comment `:24–25`); `stack_size` D13 wording (`config_at`/`pick_most`/`pick_sizes`); `thread_overhead` read by `CountsReserve` and model `Budget.thread_size`/`asks` (D17); added `locals_size`/child-region/`end_child` no-handler bullet (D14, d.7, d.8). | D10, D13, D14, D17 |
| §2 insertion point | `E_rt` double-count corrected: room `S0 − r15 = S0 − C − reserve`; form (A) `S0 − r15 ≥ B_root + 16 + E_sig` vs form (B) `S0 − C ≥ B_root + reserve + 16 + E_sig`; `ENTRY_BYTES=16` whole entry overhead; must run before `run_main`. | D1 |
| §2 handshake stack use | Removed separate "thunk 8"; `reserve=4112` verified `Starter::Linux`, counted once (omitted in A, included in B); vDSO 4088 covered by `reserve`; helpers `report.rt:27–31`, `futex.rt:71–73`; child unmap window in `E_sig`; `probe` checks `reserve+16`. | D1, D16, d.7, d.9 |
| §4.1 | `RuntimeConfig` struct described as four data fields + ghost (`inputs` model-only in `Budget.antt:26–31`); `main_runtime_reserve` defaults noted for forms (A)/(B); D14 locals room note. | F-17, D1, D14 |
| §4.2 | `arguments.rt` help `:137–138` (was `:136–138`). | D10/R24 |
| §4.3 | `Returning.antt:64–68` fields of literal `:62–69`. | D10 |
| §4.4 | `reserve=4112` qualified verified `Starter::Linux`; hosted may be larger. | D16 |

## witness-notes.md

| Location | Before → after | Source |
|---|---|---|
| line 3 | Replaced mutable `HEAD` + bare temp path with pinned commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` (`3237c14`; committed 2026-12-17, read 2026-12-20), repo-relative paths, temp store marked environment-only. | F-14, D11, D12 |

## related-work-notes.md

| Location | Before → after | Source |
|---|---|---|
| line 189 bibliography caveats | Removed undefined checklist IDs `B1–B5` and `S6/S1/S2/S3`; states what was checked/fixed and remaining PDF checks. | F-18 |

---

## Verification performed

- Literal `?` scan over all eight owned files: zero literal question marks except
  legitimate punctuation (D1 heading in `design-decisions.md`; "Stack bound?" table header
  and "dessert?" paper title in `related-work-notes.md`). U+FFFD scan: zero.
- Markdown links: only `p0-budget-interface.md` links `design-decisions.md` and
  `STACK-BOUNDED.md`; both resolve.
- Section references: all `§` references in owned files resolve to existing headings or
  named companion sections; `first-actions.md` §1.3–§1.12 headings present.
- `git diff --check` clean for all eight files.
- Protected paths remain untouched by this pass.

## Left for other owners (must-not-touch files)

- **F-01** — `README.md` §M1 kill-gate (lines ~191–226) still defines green as all six
  items "in AnTT"; `m1-status.md` stop rule/§status must be aligned with the authoritative
  gate reading (green = items 1–4; items 5–6 reviewed artifacts). `first-actions.md` §5.4
  and `m1-killgate.md` §6 now state that reading.
- **F-02** — `STACK-BOUNDED.md` lines 113–116/408–410 and `m1-status.md` stack-channel
  status (`CLOSED_FOR_TOY_SUBSET_ONLY` while `has_res` unproved): rename/add `proof_status`.
- **F-03** — `m1-status.md` "102 declarations" earlier-check sentence and `m1/README.md:73`
  wording (both arena sizes now 220; earlier was round-0 180).
- **F-04** — `paper-outline.md:111` still has `φ(f) = max hi(pc)`; replace with local
  maximum excursion including access/touch bounds and return slot.
- **F-05** — Check remaining `README.md`/`m1-status.md` status surface wording against the
  round-1 universal P2 threshold at 8256 / conditional history (owned notes updated).
- **F-07** — `m1-status.md:80–81` still says `for_tables` "is represented only by
  `table_exhausts`"; either reword there or restrict `StackMachine.StackStep.reserves` to
  non-table rooms (code file untouched here per ownership). Owned `m1-killgate.md` §2
  carries the 2026-12-23 code-doc note.
- **F-20** — Label the AnTT summary as normalized or paste exact program lines in
  `m1-status.md`, `STACK-BOUNDED.md`, `m1/README.md`.
- `m1/rattle/logic/stack/src/{StackMachine,Toy}.antt` retain pre-existing uncommitted
  edits from the other session; not touched by this pass.
