# Consistency audit — RQ1 / M1 working set

Audit date: 2026-12-22. Scope: root docs `README.md`, `first-actions.md`,
`design-decisions.md`, `proof-obligations.md`, `m1-killgate.md`, `m1-status.md`,
`STACK-BOUNDED.md`, `p0-budget-interface.md`, `evaluation-plan.md`, `paper-outline.md`,
`related-work-notes.md`, `runtime-notes.md`, `witness-notes.md`, plus `m1/README.md`;
partial AnTT library `m1/rattle/logic/stack/src/*.antt`; Rattle checkout
`D:\rq1-work\rattle-src\rattle`; commit store
`C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git` (HEAD `3237c1496...`).

## (a) Verdict summary

**No blocker found.** The central numeric claim is reproducible: the shipped `RattleStack`
library admits **6 modules, 180 declarations, 0 rejected, 0 holes, 137 dependency modules
elaborated**, with per-module counts **Allow 2, Check 80, Lib 0, ResJudge 4, StackMachine 33,
Toy 61**. Both the fresh no-cache command and the cached command exit 0; the per-module counts
sum to 180. All threshold occurrences (96 / 112 / `64+(x+1)*32` / 104) agree across documents,
and the four M1 status surfaces agree that **M1 is not green**.

Five substantive inconsistencies remain:

1. The **gate definition itself diverges**: `README.md` includes all six items and says they
   must hold "in AnTT", while `m1-killgate.md` says green requires only items 1–4 and treats
   5–6 as reviewed artifacts. The stop rule inherits both readings.
2. `STACK-BOUNDED.md` labels the stack channel `CLOSED_FOR_TOY_SUBSET_ONLY` while the same
   document says closure "even ... awaits `has_res`", which is unproved.
3. `m1-status.md` reports "102 declarations" at `--arena-nodes 16777216`, a number not
   reproducible with the shipped library at either arena size (both give 180).
4. `paper-outline.md` defines `φ(f) = max hi(pc)`, contradicting the load-bearing definition in
   `first-actions.md` and `proof-obligations.md` (frame bound includes accesses/touches/return
   slot, not merely `max hi`).
5. `m1-killgate.md` (and `first-actions.md` §5.2) assert the unconditional P2 verdict
   "any smaller `B` rejected"; only the conditional `P2_threshold_args` exists.

Remaining findings are minor/nit: one corrupted formal paragraph (`?` replacing `≥`, `¬`, `φ`,
`—`), stale design/layout text, several off-by-one or wrong line ranges, one code/doc mismatch
for `for_tables`, and provenance/prose inconsistencies. Details and exact evidence follow.

## (b) Findings (severity-ranked)

| ID | Severity | Location(s) | Issue | Evidence (file:line) | Suggested fix |
|---|---|---|---|---|---|
| F-01 | major | `README.md`; `m1-killgate.md`; `m1-status.md` | M1 gate is defined two ways. README: green requires all six items, "in AnTT"; item 5 (Theorem 1 statement) and item 6 (manifest) are included. m1-killgate: green requires items 1–4; 5–6 are "reviewed artifacts", and item 5 may remain a plan. m1-status/README also require item 5 before lifting the stop rule. This changes both the exit criteria and the stop-rule trigger. | `README.md:191` ("Green requires all of the following in AnTT"); `README.md:218-221` (items 5 and 6); `README.md:225-226` (stop rule includes Theorem 1); `m1-killgate.md:352-360` ("Green requires all 1–4; 5–6 are reviewed artifacts"); `m1-killgate.md:357` (item 5 may remain a plan); `m1-status.md:14-16`, `m1-status.md:468-472` | Choose one gate. If the m1-killgate reading is authoritative: green = 1–4, 5–6 reviewed artifacts; rewrite README §M1 kill-gate and m1-status stop rule accordingly. If 1–6 is authoritative: update m1-killgate:360 and say item 6 is not "in AnTT". Remove the redundant "item 3 ... and criteria 1–4" construction. |
| F-02 | major | `STACK-BOUNDED.md`; `m1-status.md` | Stack channel is marked closed for the toy subset although no theorem links `ResProof` to `Keep_B`. The same manifest says closure "even ... awaits `has_res` and the `valid_sound` → `Keep_B` link"; `has_res` is unproved, and `valid_sound` is only about `ToyRun`/`Valid`, not `Keep_B`. A status enum is load-bearing in a manifest. | `STACK-BOUNDED.md:113-116` (`status: CLOSED_FOR_TOY_SUBSET_ONLY`; note `has_res not yet proved`); `STACK-BOUNDED.md:408-410` ("even that awaits `has_res` and the `valid_sound` → `Keep_B` link"); `m1-status.md:204-236` (`has_res` not proved) | Rename the status, e.g. `DEFINED_ONLY_UNLINKED` or `TOY_DEFINITION_ONLY`, and add `proof_status: NOT_LINKED`. State explicitly that no toy program is yet proved to satisfy `Keep_B`; keep `blocks_progress: false` only as a definitional remark. |
| F-03 | major | `m1-status.md`; `m1/README.md` | "An earlier check at `--arena-nodes 16777216` admitted 102 declarations" is not reproducible with the shipped library; both arena sizes admit 180. As written it implies the arena flag changes the declaration count, and it conflicts with m1/README's "16777216 worked on an earlier check". | `m1-status.md:37-38`; `m1/README.md:73-74`; `m1-status.md:33` and `m1/README.md:58` both report 180. Rerun 2026-12-22: `antt.exe check --arena-nodes 16777216 --memory-limit 32GiB --no-cache -j 1 logic\stack\src` and the same with `33554432` both exit 0 with `6 module(s), 180 declaration(s) admitted, 0 not`; cached run also 180. | If the 102 refers to an earlier revision, say "an earlier revision of the library (before <date/commit>) admitted 102"; otherwise delete the number and the implication. Align m1/README:73 to the same wording. |
| F-04 | major | `paper-outline.md`; `first-actions.md`; `proof-obligations.md` | `φ(f) = max hi(pc)` is too weak and contradicts the definition used in the proof plan. The two other documents explicitly say `φ(f)` covers all `[rsp±disp]`/red-zone accesses, touched bytes and the return-address slot, not just the maximum interval endpoint. | `paper-outline.md:111` ("function cost `φ(f) = max hi(pc)`"); `first-actions.md:394-395` ("not merely `max hi` of an interval"); `proof-obligations.md:94` ("not `max hi` of an interval alone without access bounds"); `proof-obligations.md:247` (`φ(f)` from `lo` and access bounds including the return slot) | Replace with "local maximum excursion including access/touch bounds and the return slot; `max hi` is only an input to it." Keep the interval-hull language for `L2.rsp`. |
| F-05 | major | `m1-killgate.md`; `first-actions.md`; `m1-status.md`; `Toy.antt` | Design text asserts a P2 verdict stronger than the implementation: "derived iff `B ≥ 64+(x+1)*32`; any smaller `B` rejected." The implemented theorem is only `P2_threshold_args`, conditional on `p.args ≡ [int u8 (pos x)]`; no unconditional `P2_threshold` over arbitrary `ResProof.args` exists. m1-status records the limitation, but the design docs were not updated. | `m1-killgate.md:322` ("any smaller `B` rejected"); `first-actions.md:558` ("smaller rejected"); `m1-status.md:177-184` (unconditional P2 not provable); `m1-status.md:167-168` (`P2_threshold_args` conditional); `m1/rattle/logic/stack/src/Toy.antt:489-514` (conditional proof only) | Add "conditional on stored `p.args`" in m1-killgate §5 and first-actions §5.2, or redesign `ResProof` to constrain/index `args` and prove the unconditional theorem. |
| F-06 | minor | `proof-obligations.md` | Literal ASCII `?` has replaced formal symbols in the load-bearing handshake paragraph: `room_after_claim ... ? B + E_rt + E_sig` (lost `≥`), `On ?Handshake_ok` (lost `¬`), `MeetsClaim_?` twice (lost `φ`), `uncertified ? L2` (lost `—`), and `B ? these falsify` (lost `—`). `MeetsClaim_φ` is the name used everywhere else. | `proof-obligations.md:133` (five `?`); `proof-obligations.md:261` (one `?`) | Restore `≥`, `¬`, `φ`, `—`; run a Unicode/replacement-character check over all root docs. |
| F-07 | minor | `m1-status.md`; `m1/rattle/logic/stack/src/StackMachine.antt` | m1-status says `for_tables` "is represented only by `table_exhausts`". The relation's `reserves` constructor accepts any `Room`, including `reserve for_tables`, so a `for_tables` node can take `reserves` and `table_exhausts` is not the only representation. The toy trees have no `for_tables` node, so this is a characterization/robustness issue, not a current soundness break. | `m1-status.md:80-81`; `StackMachine.antt:69-75` (`reserves` takes `(room : Room)`); `StackMachine.antt:127-131` (`table_exhausts`) | Either restrict `reserves` to non-table rooms (add a premise such as `room ≠ for_tables` and the corresponding constructor cases), or reword to "`table_exhausts` is retained as an option; `reserves` also admits any `Room`." |
| F-08 | minor | `first-actions.md`; `m1-killgate.md`; `proof-obligations.md` | References to §1.3–§1.12 do not resolve. `first-actions.md` only has headings 1.1 and 1.2; the intended targets are the numbered items 3–12 inside §1.2. | `first-actions.md:39` (`### 1.1`), `first-actions.md:84` (`### 1.2`); dangling refs at `first-actions.md:465` (`§1.3–1.6`), `first-actions.md:522` (`§1.4–1.5`), `first-actions.md:612-614` (`§1.4–1.5`, `§1.8`, `§1.11`); `m1-killgate.md:209` (`§1.11`); `proof-obligations.md:100` (`§1.9`), `:194` (`§1.7`), `:207` (`§1.8`) | Add `### 1.3` … `### 1.12` subsection headings around the numbered items, or rewrite refs as "§1.2 item 7" etc. |
| F-09 | minor | `m1-killgate.md`; actual `m1/rattle/logic/stack/` | The proposed file layout is stale and still says "none of these files exist". It also puts `Keep_B`/`has_res` in `ResJudge.antt`, proposes `BUILD.bazel` and `tests/src/*.antt`; the delivered library has only `antt-project.json` + `src/`, and `Keep_B` is in `StackMachine.antt`. | `m1-killgate.md:362-372`; `Keep_B` at `m1/rattle/logic/stack/src/StackMachine.antt:285`; actual layout: `m1/rattle/logic/stack/antt-project.json` and `src/{Allow,Check,Lib,ResJudge,StackMachine,Toy}.antt` | Mark the layout as historical/pre-M1, or update it: move `Keep_B`/`has_res` to StackMachine/ResJudge as delivered, drop `BUILD.bazel`/tests or mark them deferred. |
| F-10 | minor | `m1-killgate.md` | Cites `CanCall`/`Includes`/`Falls` as `Fold.antt:104–112`. The range actually covers `MayCall`, `CanFall`, `CanCall`; `Includes` is 77–81 and `Falls` is 100–101. | `m1-killgate.md:169`; `Fold.antt:77-81`, `Fold.antt:100-101`, `Fold.antt:111-112` | Cite `Fold.antt:77–81, 100–112` or list each name with its own range. |
| F-11 | minor | `design-decisions.md`; `proof-obligations.md` | Two `DETAILS.md` citations are off by one in opposite directions: design-decisions assigns the "first use of a thread local or table request" overflow sentence to line 99, but it is on line 98; proof-obligations assigns "a backend has to check the stack" to line 98, but it is on line 99. | `design-decisions.md:122`; `proof-obligations.md:194`; `DETAILS.md:98` ("Nothing bounds the stack ... first use of a thread local or request for tables ..."); `DETAILS.md:99` ("Hitting a guard page counts as a crash, so a backend has to check the stack.") | Use `DETAILS.md:98` for the overflow sentence and `DETAILS.md:99` for the guard-page/check sentence; m1-killgate's `:98–99` range is already correct. |
| F-12 | minor | `first-actions.md` | §5.1 is a stale pre-M1 sketch: it specifies "three concrete functions" (`main`, `loop`, `rec`) and a "15–25 instruction mini-assembly" with `mov [rsp+off]`. P0–P3 need six ids (`main`, `f`, `loop`, `rec`, `g1`, `g2`), and the delivered `Instr` has 11 constructors with no `mov`. | `first-actions.md:544-549`; `m1-killgate.md:37-44` (six ids); `Check.antt:17-28` (11 constructors: `nop`, `push`, `pop`, `sub`, `add`, `touch`, `call_direct`, `call_indirect`, `jmp`, `jcc`, `ret`) | Mark §5.1 "superseded by m1-killgate §1/§4" or update counts/ISA. |
| F-13 | minor | `m1-killgate.md`; `STACK-BOUNDED.md`; `m1-status.md` | "M2" is overloaded. In m1-killgate's 32-week plan, M2 = weeks 9–14 (full `⊢_res` rules) and M4 = weeks 21–26 (toy L2); in STACK-BOUNDED/m1-status, "M2" means post-M1 real x86 work (`L2.rsp`, `L2.dyn`, `L2.probe`, `Leads`). "Deferred to M2" is ambiguous, and the same label points at different work. | `m1-killgate.md:377-380` (M2 weeks 9–14; M4 weeks 21–26); `STACK-BOUNDED.md:319-323` (L2.decode/rsp/abi/dyn/probe "M2"); `m1-status.md:408` ("deferred to M2") | Rename the internal milestones (e.g. K0–K5) or always write "post-gate M2" for the real-system phase and "plan M2" for weeks 9–14. |
| F-14 | minor | `witness-notes.md`; `README.md` | Provenance is pinned to an absolute temp path and `HEAD`, while the root README pins line numbers to commit `3237c14`. The temp repo currently has HEAD `3237c1496...`, so the content happens to match, but a mutable `HEAD` and a machine-local path are not a reproducible pin. | `witness-notes.md:3` ("`C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git` at `HEAD`"); `README.md:232` ("Line numbers in the notes refer to that commit unless stated otherwise"); `git -C C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git rev-parse HEAD` → `3237c1496...` | Write `3237c1496bb7566637d2bacf51c67d8c984d4e56` (or `3237c14`) and repo-relative `rattle/...` paths; note the temp checkout is environment-only. |
| F-15 | minor | `README.md`; `first-actions.md`; `m1/README.md` | Commit `3237c14` is labeled 2026-12-20, but its author and committer dates are 2026-12-17 10:59:25 −0800. If 2026-12-20 is the date the tree was read/checked, the text should say so; as written it is a commit-date claim and is wrong. | `README.md:9`, `README.md:231-232`; `first-actions.md:3-4`; `m1/README.md:4`; `git show -s --format='%H%n%ai%n%ci%n%s' HEAD` in the commit store → `3237c1496...`, `2026-12-17 10:59:25 -0800` (both author and committer), `Initial release` | Say "commit `3237c14` (committed 2026-12-17; read 2026-12-20)" or separate the commit date from the audit date. |
| F-16 | nit | `m1-status.md`; `Check.antt`; `m1-killgate.md` | Criterion 4 says `Valid` has a "fixed `static_table`". No `static_table` identifier exists in the toy; `Valid` and `ToyStep` take a `table : List FunctionId` parameter. Semantically it is the fixed program table at each use, but the name mismatch can send a reader looking for a declaration that does not exist. | `m1-status.md:57`; `Check.antt:105-106` (`Valid (code) (table) (cert)`), `Check.antt:287-288` (`ToyStep ... table`); `m1-killgate.md:238` (design comment says `static_table` is not a certificate field) | Write "program-supplied `table` parameter (`static_table` in the design)" in criterion 4 and the deviations table. |
| F-17 | nit | `runtime-notes.md` | Says the `RuntimeConfig` struct has "five fields + ghost". The runtime struct has four data fields (`stack_size`, `thread_overhead`, `table_space`, `uses_avx512`) plus the ghost invariant; `inputs` exists only in the model (`Budget.antt`), and runtime-notes' own `Model` description lists four lambda arguments. | `runtime-notes.md:61`; `config.rt:16-24`; `Budget.antt:26-31`; `runtime-notes.md:61-62` (Model `:29-37` with four lambda args) | Write "four runtime fields + ghost; `inputs` is model-only". |
| F-18 | nit | `related-work-notes.md` | The bibliography caveat references checklist IDs `B1–B5` and `S6/S1/S2/S3` that are not defined anywhere in the document; a leftover from an earlier review note. | `related-work-notes.md:189`; no other occurrence of `B1`–`B5` or `S1`–`S6` in the file | Remove the IDs or add the checklist that defines them. |
| F-19 | nit | `m1-killgate.md` | The addendum says §7 row 8 "still describe[s] the handshake as starting with `getrlimit`/`exit_group`", but leaves the stale row in place at line 398. A reader who stops before the addendum gets the superseded description. | `m1-killgate.md:405-415` (addendum); `m1-killgate.md:398` (stale row 8) | Edit row 8 to the effective-claimed-room-after-`claim_stack` wording; keep the addendum as history. |
| F-20 | nit | `m1-status.md`; `STACK-BOUNDED.md`; `m1/README.md` | The AnTT result is quoted as if literal, but it is normalized. Actual library line: "library `RattleStack`: 6 module(s), 180 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated)"; per-module lines say `N declaration(s) admitted, 0 rejected, 0 with holes`. The quoted "0 rejected, 0 holes" is semantically right but not the program's library-level wording. | `m1-status.md:30-34`; `STACK-BOUNDED.md:36`; `m1/README.md:55-59`; actual output of the commands at `m1-status.md:27` and `m1/README.md:52` | Label the block "normalized summary" or paste the exact lines. The counts are correct; this is presentation only. |
| F-21 | nit | `m1-killgate.md` | Cites `Leading.antt:46–70`; the `Leads` data block runs through `by_jumping` at line 71. | `m1-killgate.md:197`; `Leading.antt:46-71` | Cite `Leading.antt:46–71`. |
| F-22 | nit | `m1-killgate.md` | Criterion 6 and the proposed layout name `docs/STACK-BOUNDED.md` (a Rattle-tree path), while the delivered artifact is `STACK-BOUNDED.md` at this repository root and there is no `docs/` directory. A reader checking the criterion literally finds no file. | `m1-killgate.md:358`, `m1-killgate.md:372`; actual root `STACK-BOUNDED.md`; `first-actions.md:575` says "`docs/STACK-BOUNDED`-style" | Say "the root `STACK-BOUNDED.md` (design target was `rattle/docs/STACK-BOUNDED.md`)", or add a `docs/` pointer. |

## (c) Claim-state matrix

Legend: `G` = green/proved; `P` = partial/partly; `N` = not proved/not written; `—` = not
addressed; `M` = missing. "Agree" means the four status surfaces say the same thing at the
level of the claim; divergences cite the finding above.

### C1. Kill-gate items

| Item | m1-killgate criterion | README.md | m1-status.md | m1/README.md | STACK-BOUNDED.md | State |
|---|---|---|---|---|---|---|
| 1 — `StackMachine` + projection | types/`Runs_B`/`NoStackFault`/`NoStackAbort`/`erase`/`project_step`/`project_run` typecheck; trusted files unchanged; no new axiom | **GREEN** (195-199) | **GREEN** (54, 63, 84-107) | proved (18) | PROVED (toy) (169-182, 306) | agree |
| 2 — `Allow` + `⊢_res`, P0–P3, negatives, no restore | rules typecheck; P0–P3 at 96/112/`64+(x+1)*32`/104; below-threshold negatives fail; no free restore; no unguarded `m−w` | **partly** (200-207) | **partly** (55, 112-202) | positives proved; negatives missing (19-26) | PROVED positives; obligation/limitation elsewhere (209-219, 311-312) | agree on "partial"; F-05 on P2 |
| 3 — `Keep_B` + `has_res` | `Keep_B` defined; `has_res` proved for `InToy p`; witness reaches `stack_fault`; explicit abort excluded | **N** (208-210) | **N** (56, 204-236) | `Keep_B` yes, `has_res` missing (27-31) | `Keep_B` yes; `has_res` OBLIGATION (305) | agree; see F-02 for label |
| 4 — Toy L2 | `Instr`/`Cert`/`δ`/`Valid`/`valid_sound` typecheck; N1 false; target closure; negative target; branch into probe rejected | **GREEN** (211-217) | **GREEN** (57, 238-355) | proved (22) | proved (221-249) | agree |
| 5 — Restricted Theorem 1 | statement typechecks with `IsBuiltFrom_φ`, handshake, ledger; proof or explicit plan | **N** (218-219) | **N** (58, 357-363) | missing (27) | OBLIGATION (313) | agree; F-01 gate wording |
| 6 — `STACK-BOUNDED` manifest | checked-vs-assumed manifest; residual channels; no `IsBuiltFrom` theorem | **P** (220-221) | **P** (59, 365-371) | — | design-stage partial (3-13) | agree; F-01 gate wording |

### C2. Lemmas and status-bearing properties

| Claim | README.md | m1-status.md | m1/README.md | STACK-BOUNDED.md | State |
|---|---|---|---|---|---|
| `project_step` | proved (154) | proved (63, 84) | proved (18) | proved (179) | agree |
| `project_run` / `project_run_of_runs` | proved, local `ErasedRun` (155-156, 196-199) | proved, local `ErasedRun` (98-102) | proved, local shape (18) | PROVED (toy) (180, 306) | agree |
| `Keep_B` defined | yes (167) | yes (206-219) | yes (28) | yes (169-182) | agree |
| `has_res` | not proved (168, 208-210) | not proved (228-236) | missing (27) | OBLIGATION (305) | agree |
| `InToy` / concrete toy `Program` | missing (168) | missing (229-230) | missing (27) | missing (253-254) | agree |
| witness mechanization | missing (171) | missing (233-236) | missing (27) | missing (254) | agree |
| `P0`/`P1`/`P3` positive derivations | proved (157) | proved (144-157) | proved (21) | PROVED (209-210) | agree |
| `P0_need`/`P1_need`/`P3_need` and thresholds | proved (158) | proved (158-164) | proved (21) | PROVED (210-211) | agree |
| P2 `P2_need` | proved (158) | proved (165-166) | proved (21) | PROVED (212-213) | agree |
| P2 conditional `P2_threshold_args` | proved (159) | proved (167-168) | proved (21) | PROVED (213-215) | agree |
| unconditional `P2_threshold` | missing/design limitation (169-170) | missing/design limitation (177-184) | missing/design limitation (25-27) | OBLIGATION/limitation (311) | agree in status; design text F-05 |
| stored N2/below-threshold negatives | missing (169, 175) | missing (185-190) | missing (24-26) | OBLIGATION (312) | agree |
| `N1_rejected` | proved (163) | proved (289-291) | proved (22) | proved (236) | agree |
| `target_closure` | proved (163) | proved (292) | proved (22) | proved (236) | agree |
| `not_in_5_4` / `drop_rejected` | proved (164) | proved (293-295) | proved (22) | proved (236) | agree |
| `jump_probe_rejected_d`/`jump_probe_rejected` | proved at `ProbeWitness` (164-165) | proved (296-299) | proved (22) | proved (236-238) | agree |
| `jump_valid_rejected`/`_all` | proved (165-166) | proved (300-305) | proved (22) | proved (238-239) | agree |
| `fixtValid` | proved (166) | proved (306-311) | proved (22) | PROVED (240-241, 309) | agree |
| `valid_sound` | proved (160, 215) | proved (242-243, 323-328) | proved (22) | PROVED (toy) (307) | agree |
| `valid_sound → Keep_B` | missing (172) | missing (231, 335-339) | missing (29) | OBLIGATION (308) | agree |
| `used_eq` credit theorem | — (not listed) | missing (231) | — | OBLIGATION (314) | minor omission only; no contradiction |
| `project_run` fairness/goal transfer | missing (172) | missing (100-102) | missing (30-31) | missing (306) | agree |
| Item 5 Theorem 1 statement | not written (219) | not written (357-363) | missing (27) | OBLIGATION (313) | agree |
| `stack_overflow` channel | closed for sequential subset (83) | `Keep_B` forbids, `has_res` pending (56, 204-236) | — | `CLOSED_FOR_TOY_SUBSET_ONLY` (113-116) but "awaits has_res" (408-410) | **diverges: F-02** |
| `for_tables` representation | residual (85) | "only `table_exhausts`" (80-81) | — | `table_exhausts` retained (124) | **code mismatch: F-07** |
| gate definition | all 1–6 "in AnTT" (191-221) | item 5 + criteria 1–4 (14-16, 468-472) | — | — | **diverges: F-01** |
| P2 design verdict | — | conditional only (177-184) | — | — | **design overclaim: F-05** |

## (d) Verified-correct (and checked suspicions)

### Numeric and provenance

- **180 declarations / 0 rejected / 0 holes / 137 dependency modules** — verified by rerunning
  the documented fresh command on 2026-12-22:
  `antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src`
  (exit 0). Actual summary: `6 module(s), 180 declaration(s) admitted, 0 not, with 137
  module(s) of its dependencies (137 elaborated)`. Cached command with
  `ANTT_CACHE_DIR=D:\rq1-work\antt-cache2` also exit 0, 180. Fresh run at
  `--arena-nodes 16777216` also exit 0, 180 (see F-03).
- **Per-module counts** — actual: `Allow` 2, `Check` 80, `Lib` 0, `ResJudge` 4,
  `StackMachine` 33, `Toy` 61; they sum to 180. All four docs that state them
  (`README.md:153-154`, `m1-status.md:36-37`, `STACK-BOUNDED.md:38`, `m1/README.md:61-62`)
  agree exactly.
- **Thresholds** — `96`, `112`, `64+(x+1)*32`, `104` agree in `README.md:157-159`,
  `m1-status.md:148-151`, `m1/README.md:21`, `STACK-BOUNDED.md:58-66`, `m1-killgate.md:301,
  311, 322, 333`, `p0-budget-interface.md:89-92`, and `Toy.antt:143, 172, 217, 254`.
  `toy_w` is exactly 0→64, 1→32, 2→48, 3→32, 4→40, 5→24, other→0 (`Toy.antt:50-57`).
- **Per-case arithmetic** — P0 `64+32=96`; P1 `64+48=112`; P2 `64+(x+1)*32`; P3
  `64+max(40,24)=104`; `rec_need x = 32*x` (`rec_need_eq`, `Toy.antt:186-188`).
- **Dates** — the M1 status date `2026-12-21` matches `m1-status.md:3`,
  `m1-status.md:59`, and the file mtimes (`m1-status.md`, `STACK-BOUNDED.md`, `README.md` all
  21-12-2026). The only date problem is the commit-date label (F-15).
- **Commit identity** — `3237c1496bb7566637d2bacf51c67d8c984d4e56`, subject
  `Initial release`, in the commit store. The short hash `3237c14` is unambiguous and matches
  the checkout content. The commit date is 2026-12-17 (F-15).
- **No trusted edits** — for `logic/semantics`, `logic/triples`, `logic/guarantees`,
  `logic/sep`, all regular files hash-identically to `HEAD`; the 13 files that differ as raw
  bytes are symlinks in `HEAD` (`mode 120000`), and their dereferenced contents in the
  checkout match the symlink-target blobs. `Machine.antt`, `Thread.antt`, `Fold.antt`,
  `Guarantee.antt`, `Limit.antt` all match exactly. This supports the "no trusted edits"
  claim in `m1-status.md:41-42`, `m1/README.md:5-6`, and `m1-status.md:407`.

### M1 library and declarations

- **LF-only** — every file under `m1/rattle/logic/stack/` has 0 CR bytes and 0 CRLF pairs:
  `antt-project.json` (0 CR), `Allow.antt` (0), `Check.antt` (0), `Lib.antt` (0),
  `ResJudge.antt` (0), `StackMachine.antt` (0), `Toy.antt` (0). Two files have no final
  newline (`Check.antt` ends `}`, `StackMachine.antt` ends `f`), but they are LF-only.
- **Byte-identical copy** — SHA-256 of every file in `m1/rattle/logic/stack/` matches the
  corresponding file in `D:\rq1-work\rattle-src\rattle\logic\stack\` exactly.
- **m1/README declaration spot-check** — every declaration I spot-checked exists with the
  claimed shape: `ActiveFrame`, `frame_sum`, `StackThread`, `used_eq`, `stack_new` (`StackState`),
  `StackStep` 7 constructors each with `awake`, `erase`, `StepB`, `IsMove`, `RunB`, `Live`,
  `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `Ends`, `RequiresToy`,
  `Keep_B`, `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased`, `ErasedRun`,
  `project_step`, `project_run`, `project_run_of_runs`; `Allow`/`allow_spend`;
  `CodeTable`/`Res`/`ResRow`/`ResProof`/`d_ret`/`d_reserve`/`d_choose`/`d_call`;
  `toy_w`, `K_toy`, `codeP0`–`codeP3`, `P0`–`P3`, `rec_need`, `rec_need_eq`, `rec_body`,
  `rec_row`, `rowP2`, `p3_branch_res`, `rowP3`, `P0_need`/`P0_threshold`,
  `P1_need`/`P1_threshold`, `P3_need`/`P3_threshold`, `P2_need`, `P2_threshold_args`;
  `Instr` 11 constructors, `Cert`, `In`, `TouchSeq`, `GapsOK`, `Avoids`/`AvoidsOne`,
  `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; `N1_rejected`, `target_closure`,
  `not_in_5_4`, `drop_rejected`, `jump_probe_rejected_d`/`jump_probe_rejected`,
  `jump_valid_rejected`/`jump_valid_rejected_all`, `fixtDelta`, `fixtProbes`, `fixtCert`,
  `codePosFixt`, `FixtCheck`, `fixt_probe_witness`, `fixtCheck4`/`3`/`2`/`1`, `fixtCheck`,
  `fixtValid`; `ToyCaller`, `ToyState`, `ToyStep` 14 constructors, `ToyMove`, `ToyRun`,
  `toy_start`, `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`, and the
  soundness chain ending in `valid_sound`.
- **No axiom/hole/sorry** — grep over the library finds no `axiom`, `trusted`, `hole`, `sorry`,
  or `admit` declarations (only the word "trusted" in comments); the AnTT run reports 0
  rejected and 0 holes.
- **No `Neg.antt`** — the only ad hoc negative-evidence file is absent from
  `m1/rattle/logic/stack/`; `m1-status.md:430` says it was deleted, and the directory scan
  confirms it.

### Rattle source facts

- `Guarantee.antt`: `MayEndAs` definition 59–72; `MayEndAs _ (aborted _) _ = Unit` at line 71;
  `IsCorrect` at 116; `starts` at 119; `terminates` at 127–128; `main_call` at 112–114;
  `usual_assumptions` at 137–139. All doc anchors checked are accurate.
- `Machine.antt`: `ending` 51–55 (`:53` gives `aborted kind`); `runs_out` 58–64 with five
  equations (`for_frame`, `for_scope`, `for_tables`, `allocate_stack`, `find_thread_local`);
  `exhausts` 125–127. The README's "four stack sites plus `for_tables → table_overflow`" is
  exact.
- `Fold.antt`: `Fold` record 19–27; `Allows` 55–68 with catch-all at 68; `MayAbort` 84–87 with
  catch-all at 87; `Includes` 77–81; `Falls` 100–101; `CanCall` 111–112. Doc claims about
  stack/table/type `Unit` equations are accurate; only the range in F-10 is off.
- `Limit.antt`: `DoesOnly` 45–54, comment 44 exactly says it may still run out of stack/tables
  or use a type with no layout; `Limit` has no stack row.
- `Reserve.antt`: `stack_bytes` 16–17; `stack_reserve` 21–22 = 4112; comment 19–20 exactly
  matches "two words + the vDSO page" accounting.
- Runtime: `thread.rt:153-154` sets `r15 = r13 + reserve`; `r13` is the claimed bottom from
  `claim_stack` (`launch.rt:172-173`); `claim_stack` probes via `rt_sigprocmask` with
  `NO_SUCH_OPERATION=3` (`launch.rt:35, 197-200`), `SIGPROCMASK=14` (`linux.rt:21`), and
  `-EINVAL` handling at `launch.rt:164-165`; `probe` checks `rbx + reserve + 16 <= rsp`
  (`launch.rt:192-195`); `BYTES_ABOVE_PATH=9216` at `launch.rt:40`; `ENTRY_BYTES=16` at
  `thread.rt:33-34`; `main_thunk.rt:37-44` does `Sub 8`, `Cmp rsp,r15`, `JumpIf Less`,
  `Add 8`, `Jump main`; `run_main` does `Mov rdi, rax; exit_group` at `thread.rt:163-164`.
- `RuntimeConfig`: `Budget.antt:26-31` has five model fields (`stack_size`, `thread_overhead`,
  `table_space`, `uses_avx512`, `inputs`); `config.rt:16-24` has four data fields plus the
  ghost invariant; `config.rt:42-52` `new(reserve)`; `thread_overhead = reserve + ENTRY_BYTES`;
  `config.rt:54-58` `is_for` checks that equality. The docs' `stack_size`-is-not-the-root-budget
  claim is accurate; see F-17 for the field-count wording.
- `Settings.antt:24-27` `stack_size_at` = `cond (leb limit largest_stack) limit (min default
  largest_stack)`; `:37-42` `config_at` rewrites `stack_size`, `thread_overhead`, `inputs`.
- CLAIM.md: L11 at 258, `Settings.usual.vdsoStack = 256` at `X86User/Linux/Settings.antt:65`
  with `vdsoStack + 8 ≤ pageBytes` at `:54`; L13 heading at 262 and the stack sentence at 264;
  L18 at 280; U7 at 200; fairness at 299–314. The paper-outline's "line 264" and
  proof-obligations' "line 262" are both within L13; this is not a contradiction (the former
  cites the sentence, the latter the heading).
- `DETAILS.md`: line 11 quote, line 46 4088, line 98 "Nothing bounds the stack ... overflow at
  any call ... first use of a thread local or request for tables", line 99 guard-page/check,
  line 105 `ulimit -v`/overcommit, line 113 killed-process `ensures`, line 115 "An exit looks
  like a return", line 117 untraced `sysinfo`/`getrlimit` — all present and quoted accurately
  except the two off-by-one citations in F-11.
- `THREAT_MODEL.md:15` and `:38`, `THREAT_MODEL_DETAILS.md:21, 23, 27, 385` — quotes are
  present and accurate in the checkout.
- `semantics/README.md:76-79` — stack/table/type operation list and the five `AbortKind`s
  match; `:77` is the `with_witness`/generic `dyn` table-emission sentence; `:109` is the
  future-stack-bounds paragraph. All doc anchors checked are accurate.
- `Syntax.antt:259-264` — five `AbortKind` constructors, exact.
- `Program.antt:78-88` — `IsBuiltFrom` is `Type 1`, with `meets` 82–84 and `is_compiled`
  86–88; `file_of bytes` at 84 and 88. The docs' `IsBuiltFrom` shape is accurate.
- `Thread.antt:15-20, 23-27, 29-47` — `Computation`/`Caller`, `Thread`/`new_thread`,
  `ThreadStep` four constructors; exact.
- `Fairness.antt:90-100` — `NeverHalts` and universal `Terminates`; exact.
- `Leading.antt:32-34, 46-71` — `ghostly`/`mint` and the `Leads` constructors; exact.
- `Rule.antt:65-74` `Logic`, `:217-220` `calls`, `:256` reserve, `:326` choose `for_any`;
  exact.
- `Measure.antt:28-33, 56-58, 61-62`; `Milestones.antt:44-45`; `Ghost` `variable` 59–60 and
  `exclusive` 91–96; exact.

### Cross-references and formatting

- **Markdown links** — every `](...)` link in the audited root docs and `m1/README.md`
  resolves on disk; no broken relative links, no renamed-file links.
- **Section references** — all `§N`/`§N.M` references resolve except the `§1.3–§1.12` family
  in F-08. `§11` in `evaluation-plan.md` exists; `§6` in `m1-killgate.md` exists; `§4.3`,
  `§5.3`, `§9` in `first-actions.md` exist; `§7`, `§8`, `§9` in `paper-outline.md` exist;
  `DETAILS.md §From a contract to the process` exists at line 109.
- **Not a finding** — `Reserve.antt:18–22` vs `21–22` are not contradictory: 18–22 is the
  comment + definition, 21–22 the abbreviation/equation. `CLAIM.md` L13 262 vs 264 is not a
  contradiction: 262 is the L13 heading, 264 the stack sentence.
- **Not a finding** — the apparent `?` characters in `m1-status.md:303` and
  `STACK-BOUNDED.md:238-239` are console rendering of `⊥`, not file corruption; only
  `proof-obligations.md:133/261` contains literal `?` (F-06).
- **Confirmed as findings, not cleared** — the "five fields" wording in `runtime-notes.md`
  (F-17) and the `Fold.antt:104–112` range in `m1-killgate.md` (F-10); the substantive claims
  around them are otherwise correct.
- **Confirmed as a finding, not cleared** — `m1-status.md:37-38`'s "102 declarations" (F-03) is
  not a cleared suspicion; it is not reproducible with the shipped library.

### [unverified]

- `m1-status.md:420-441` — the ad hoc `Neg.antt` rejection (`TacticRefused`, exit 1). The file
  is absent and no log is stored; I checked absence and searched for `Neg.antt`, but did not
  recreate the probe. [unverified]
- `m1/README.md:78-81` — `antt` built with stable Rust 1.100.1 on Windows GNU with local
  patches. I checked `antt --version` (build string only) and the extracted `antt/` tree; no
  rustc version metadata is retained. [unverified]
- `m1/README.md:84-87` — "default AnTT arena size failed on this machine" and
  "`--arena-nodes 16777216` intermittently failed to open a session". I ran 16777216 three
  times (with and without `--memory-limit`) and it succeeded each time; the "intermittent"
  claim is environmental and not reproducible here. [unverified]
- `m1-status.md:37-38` — "102 declarations" (F-03). Not reproducible; treated as a finding,
  not merely unverified.
- `m1-status.md:41-42` / `m1/README.md:5-6` — "no trusted edits" is verified by hashes against
  HEAD for the four trusted directories, modulo symlink dereferencing. No residual doubt.
- `m1-killgate.md` / `proof-obligations.md` — claims about the Lean twin, `CLAIM.md` L1–L21
  beyond the sampled lines, and `DETAILS.md` internals beyond the quoted lines are outside this
  audit; only the sampled anchors were checked. [unverified for the rest]
- `evaluation-plan.md` / `witness-notes.md` — corpus claims beyond the sampled `tests/programs`
  anchors and `variants.sh` lines were not exhaustively re-run. [unverified for the rest]

## (e) Re-audit checklist

1. Re-run the fresh no-cache command and the cached command; require exit 0 and exactly
   `6 modules, 180 declarations, 0 rejected, 0 holes, 137 dependency modules` and the six
   per-module counts.
2. Resolve the gate definition: green = items 1–4 plus reviewed artifacts 5–6, or green =
   items 1–6. Update `README.md:191-226`, `m1-status.md:14-16`, `m1-status.md:468-472`, and
   `m1-killgate.md:352-360` to one reading.
3. Replace the `102 declarations` sentence with a date/commit-qualified "earlier revision"
   claim or delete it; re-run `--arena-nodes 16777216` and record the exact output.
4. Decide the stack-channel status label: `CLOSED_FOR_TOY_SUBSET_ONLY` is not supported while
   `has_res` is unproved. Rename or add a `proof_status` field, and update
   `STACK-BOUNDED.md:113-116, 280, 408-410`.
5. Repair the six literal `?` substitutions in `proof-obligations.md:133, 261` and add a
   Unicode check to the docs build.
6. Align the `φ(f)` definition in `paper-outline.md:111` with `L2.rsp`/`L2.abi`
   (`first-actions.md:394-395`, `proof-obligations.md:94, 246`).
7. Update or explicitly supersede `m1-killgate.md:362-372` (layout) and `first-actions.md:544-549`
   (three-function/15–25-instruction sketch); verify `Keep_B` is documented in
   `StackMachine.antt`.
8. Add `### 1.3`–`### 1.12` headings in `first-actions.md` or rewrite every `§1.x` reference
   (F-08) as an item reference.
9. Resolve `for_tables` in `StackStep.reserves` (F-07): restrict the constructor or reword
   m1-status:80-81. Re-run the AnTT check either way.
10. Pick a commit-date convention and use the full hash at least once:
    `3237c1496bb7566637d2bacf51c67d8c984d4e56` (committed 2026-12-17), with 2026-12-20 labeled
    as the read/audit date if that is the intent.
11. Re-run a markdown link scan and a `§`-reference scan; confirm no `docs/STACK-BOUNDED.md`
    path remains unless the `docs/` target is real.
12. Re-check the [unverified] list: recreate the `Neg.antt` probe if the rejection claim is
    kept, record the rustc version, and re-test the arena-size environmental claim on the
    build machine.
