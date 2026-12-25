# Final consistency and overclaim audit — 2026-12-25

**Scope.** Independent read-only audit of the repository at commit `8f8487a`
("LeafClose: NoResidualAbort leaf, concrete MIRRun/IsFair/Starts_B, fully closed
theorem1_leaf_toy_R_closed (1545 decls)"). Every file:line in the findings table is read
from `git show 8f8487a:<path>`, not from the moving working tree. No `.antt` check was run
(no `antt`), no file was edited except this report, and `cipher-portfolio/` was not touched.

**Repository moved during the audit.** While this audit ran, two follow-up commits landed:
`a43e8fd` (artifact refresh to 1545/24) and `904c267` (docs reconcile to 1545/24). A separate
"Still open after `904c267`" note records which findings survive those commits. The findings
below describe `8f8487a` as requested.

---

## Verdict

**No critical proof overclaim exists at `8f8487a`.**

- All 234 names in `STACK-BOUNDED.md` `proved_properties` and all 13 names in
  `proved_rejections` exist in the `8f8487a` library; 91 key theorem/prototype names
  spot-checked individually all exist.
- Every "merged" statement is true; no unmerged draft is called merged.
- Runtime, checker, ELF, evaluation and L2Sim claims stay inside their actual status
  (unbuilt / reference model only / dry-run only / degenerate inhabitant).
- Legacy `InToy` vacuity and the `InToyR` port are stated in all six status/artifact docs
  and in the leaf-close report.
- `research/leaf-close-2026-12-24.md` is accurate: `lcLeafNoResidual`,
  `theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep`,
  `lcNotUniversalBuilt`/`lcNotUniversalHandshake`, and concrete leaf
  `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcLeafReplay` all exist and have the
  stated shapes.

**Dominant defect: staleness, not overclaiming.** At `8f8487a` only `LeafClose.antt`,
`Lib.antt` (one line) and the leaf-close report landed. Every status document still reports
the `1465 declarations / 23 modules` state and still lists items LeafClose closed or refuted
as open; `paper-outline.md` and `evaluation-plan.md` are four batches staler at `729 / 13`.
The artifact at `8f8487a` is a `1465/23` snapshot whose verifier and checksums do not verify
against the `8f8487a` tree.

---

## Findings

Severity scale: High = current-state claim is false or the artifact fails to reproduce;
Medium = audible contradiction / stale open item / broken link or index;
Low = historical or wording issue.

| # | Sev | File:line (at `8f8487a`) | Claim | Correction |
|---|---|---|---|---|
| F1 | High | `README.md:13–28`, `:62`, `:78–80`, `:187`, `:334–344`, `:356–360` | "1465 declarations in 23 modules … verified at commit `1f3068e`"; `NoResidualAbort K_toy leafProgram` is "sole remaining hypothesis of `PortR2.theorem1_leaf_toy_R_core`"; "no concrete leaf `MIRRun`/`IsFair`/`Starts_B`"; universal `is_built`/`handshake_code` open. | At `8f8487a` the library is **1545 declarations / 24 modules** (`LeafClose` 80; sum 1545). `LeafClose.antt` closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), constructs concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/`NotStackExhaustStep` (`lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`) and `lcLeafReplay`, proves fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`, and **refutes** universal `is_built`/`handshake_code` (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`, strongest variant `lcIsBuiltToHandshake`). (`research/leaf-close-2026-12-24.md:14–19, 127–158`; `LeafClose.antt:724, 743–755, 838–929`.) |
| F2 | High | `m1-status.md:3–11`, `:26`, `:94–95`, `:125–130`, `:159–161`, `:168`, `:184–226`, `:1298` | Same 1465/23 state; "NoResidualAbort … one hypothesis left"; "no concrete `MIRRun`/`IsFair`/`Starts_B` at the leaf"; "verified at commit `1f3068e`"; 23-module check output; final library 1465. | Same correction as F1: update to 1545/24 and the LeafClose results; re-record a 1545/24 AnTT run (leaf-close report §9 shows 24 modules, 1545 admitted, 0 rejected, 0 holes, 180 deps, exit 0). |
| F3 | High | `STACK-BOUNDED.md:9`, `:50`, `:66–68`, `:126–142`, `:208–212`, `:866` | `stage: M1-toy-partial-1465`; `antt_check` result 23 modules/1465; `per_module_admitted` lacks `LeafClose`; `proved_properties`/`status` omit LeafClose declarations and still call `NoResidualAbort K_toy leafProgram` open. | Manifest is a 1465/23 snapshot. At `8f8487a` it should be `stage: M1-toy-partial-1545`, 24 modules, `LeafClose: 80`, add `lcLeafNoResidual`, `lcMirRun`, `lcFairMIR`, `lcFairRun`, `lcStartsB`, `lcLeafReplay`, `theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep`, `lcNotUniversalBuilt`, `lcNotUniversalHandshake`, `lcIsBuiltToHandshake` to `proved_properties`, and move `NoResidualAbort`/leaf `MIRRun`/`IsFair`/`Starts_B` out of "open". `proof.status` (line 142) still says `NoResidualAbort/MeetsClaim_phi/L3Model unknown`. |
| F4 | High | `m1/README.md:5–10`, `:63`, `:72`, `:98–99`, `:180`, `:203`, `:240–289` | 1465/23 status; `Lib.antt` re-exports 22 modules (no `LeafClose`); "no concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`/`PortR2`"; check block 23 modules/1465; artifact paragraph says "stage `M1-toy-partial-1341`, 22-module/1341 static scan" next to "1465/23 snapshot". | Update to 24 modules/1545, add `LeafClose` to `Lib.antt` exports and the contents table, add the module's key declarations, replace 1465 check block with 1545 (or point to `leaf-close` §9). Line 203 is internally contradictory even for the 1465 snapshot: at `8f8487a` artifact is stage `M1-toy-partial-1465`, 23/1465 scan, refreshed in `3528e68`. |
| F5 | High | `paper-outline.md:11–15`, `:34–38`, `:103–111`, `:155–156`, `:217`, `:769–772`, `:785`; `evaluation-plan.md:7–11`, `:38`, `:60`, `:519–520`, `:1468` | "M1 is not green at the 729-declaration, 13-module state"; abstract "core checks at 729 declarations in 13 modules"; "No … evaluation harness exists at this commit"; "`has_res` is proved for `K_toy` only"; "concrete `Program`/`InToy`, `L2Sim` inhabitation … remain open"; `evaluation-plan.md:10–11` points to `README.md:12–21` (a different state). | Both files were reconciled to 729 by `docs-729` and never touched by `docs-989`, `docs-1341` or `docs-1465` (their "Files changed" lists omit both). At `8f8487a`: 1545/24; dry-run `prototype/eval/` (125 rows: 69 pass, 0 fail, 56 blocked), `prototype/cert-checker/` (79/79), `prototype/budget/` (27/27), `artifact/` all exist; leaf `Program` exists (`ToyProgram.leafProgram`), `InToyR` is inhabited (`InToyFix.leafInToy`/`leafInToyTables`), `L2Sim` is inhabited degenerately (`L2SimInhabit.l2simCall`); `has_res` is proved for `K_toy` over `InToyR` (`PortR`) and vacuously under legacy `InToy` (`ToyProgram.intoy_uninhabited`, `Vacuity`). Add LeafClose closed theorem + refutations. |
| F6 | High | `artifact/verify.py:59–60`, `:375`, `:520`; `artifact/README.md:46`, `:49`, `:65`, `:126–127`, `:159` | `EXPECTED_MODULE_COUNT = 23`, `EXPECTED_DECL_TOTAL = 1465`; generator check expects `modules_declared == 22`; README says "Expected: exit 0, `RESULT: PASS`" for the "current live tree" at 23 modules/1465. | Running the `8f8487a` verifier against the `8f8487a` tree fails: `scan_library` returns `static_ok False`, `lib_exports_match False`, `extra_files ['LeafClose']`, 24/1545 vs expected 23/1465; `gen_manifest.py` emits `modules_declared 23` and heuristic source sum 1515, so the generator check also fails. Refresh `EXPECTED_MODULES` (`LeafClose: 80`), count 24, total 1545, generator expectation 23 (+Lib = 24), heuristic 1515. (Done in `a43e8fd`.) |
| F7 | High | `artifact/checksums.sha256` (126 lines); `artifact/manifest.json`; `artifact/README.md:133` | Checksums and manifest claim to cover the current tree and `sha256sum -c` is offered as verification. | At `8f8487a` five entries are stale: `README.md`, `STACK-BOUNDED.md`, `m1-status.md`, `research/README.md` (changed in `e8aa9e1` after `3528e68`) and `m1/rattle/logic/stack/src/Lib.antt` (changed in `8f8487a`). `sha256sum -c` fails on those five. (Regenerated in `a43e8fd`, 129 entries.) |
| F8 | Medium-High | `research/README.md:371–376` | In the "2026-12-24 wrap-up status (1465)" block: "`artifact/` … is a skeleton at the 1341/22 state … **not refreshed to 1465** (`verify.py`'s static expectations and checksums reflect 1341/22 …)", source sum 1311. | Wrong at `8f8487a`: artifact was refreshed to 1465/23 in `3528e68` (before `8f8487a`), as `artifact/README.md:4` and `research/README.md:322` itself say; checksums 126, static 23/1465, source sum 1435. (Now also stale vs the `a43e8fd` 1545/24 refresh.) **Still present at `904c267`.** |
| F9 | Medium | `artifact/README.md:214–219` | "Status docs (`STACK-BOUNDED.md`, `m1-status.md`, `README.md`, `m1/README.md`, `research/README.md`, `research/docs-1341-2026-12-24.md`) still describe the **1341 declarations / 22 modules** state; only `artifact/` and `research/portr2-2026-12-24.md` reflect 1465/23." | False at `8f8487a`: those docs were reconciled to 1465/23 in `e8aa9e1`; only `research/docs-1341` is a historical 1341 report. **Still says 1465/23 at `904c267`** (where docs are 1545/24). Update or delete the drift paragraph. |
| F10 | Medium | `artifact/README.md:107–108`; `research/artifact-2026-12-24.md:218`; `research/artifact-refresh-2026-12-24.md:98` | "`prototype/manifest/sample-check.log`, which is a historical **753-declaration / 15-module** capture; using it prints `admitted_total: 507` for the current tree." | `sample-check.log` is the **507-declaration / 10-module** `work-l3` capture (last line: `10 module(s), 507 declaration(s)`; `sample-manifest.yaml`: `modules_declared: 9`, `admitted_total: 507`, `stage: M1-toy-L3`). The 753/15 log is `prototype/eval/eval/artifacts/toy_check_753.txt`. The `507` comes from the log, not from the current tree. **Still present at `904c267`.** |
| F11 | Medium | `STACK-BOUNDED.md:451`, `:563`, `:581`, `:606`, `:626`, `:651`, `:679`, `:700`, `:739`, `:847–865`, `:873`, `:876`, `:878`, `:884`, `:888`, `:817–820` | Relative links to reports/prototypes. | **39 broken relative links** at `8f8487a`: 32 use `../research/...`, 3 use `../prototype/...`, 4 are bare report filenames (`termination-endings-draft-2026-12-23.md`, `theorem1-witness-draft-2026-12-23.md`, `allow-h1-design-2026-12-23.md`, `l2-probe-valid-sound-2026-12-23.md`). `STACK-BOUNDED.md` is a repo-root file, so these should be `research/...` and `prototype/...`. **Still ~45 broken at `904c267`.** |
| F12 | Medium | `research/README.md` index; `README.md:193`, `:195`; `m1-status.md:44–50`; `m1/README.md:54–57`; `STACK-BOUNDED.md` report lists | Report index/map. | At `8f8487a` the newly added `research/leaf-close-2026-12-24.md` is indexed nowhere (0 mentions in README, m1-status, m1/README, STACK-BOUNDED, research/README, artifact/README), and `research/artifact-refresh-2026-12-24.md` is also missing from `research/README.md`. (`leaf-close` was added to `research/README.md` at `904c267`; `artifact-refresh-2026-12-24` still absent there.) |
| F13 | Medium | `README.md:345` | "The root notes were reconciled to the 1465 state on 2026-12-24". | True for the four status docs, false for the other two root notes: `paper-outline.md` and `evaluation-plan.md` remain at 729/13 (F5). Qualify the sentence or reconcile those two. **Still true at `904c267`.** |
| F14 | Low-Medium | `research/hasres-2026-12-24.md:206–235` (no `vacuous`/`uninhabited` anywhere in file) | "Proved (checked): … `has_res_toy`/`has_res`/`has_res_HasRes` assemble `Keep_B p w K_toy B`"; caveats mention no concrete `InToy`. | Historical 729 report written before the vacuity proof (`ToyProgram` landed in the 989 batch). Add a superseded note: legacy-`InToy` `has_res` is vacuous (`intoy_uninhabited`); the non-vacuous `K_toy` version is `PortR.has_res` over `InToyR`; `Vacuity.hasRes_witness` inhabits `HasRes` only vacuously. |
| F15 | Low | `prototype/eval/eval/README.md:265` | "`STACK-BOUNDED.md` in the main repo still shows the earlier 729/13 snapshot". | Stale at `8f8487a` (`STACK-BOUNDED.md` is 1465/23; 1545/24 from `904c267`). |
| F16 | Low | `artifact/README.md:75`, `:148`; `artifact/reproduce.ps1:26`; `artifact/verify.py:686`; `artifact/manifest.json` note; `artifact/verify-output.txt:11`; `research/artifact-*.md` | 32 GiB mentions (all phrased as "never 32 GiB" / "NEVER 32GiB"). | No current-facing doc recommends 32 GiB; these are prohibitions. Historical 2026-12-22/23 reports still contain the old command: `audit/consistency-audit-2026-12-22.md:121`, `audit/implementation-round-1-2026-12-22.md:76`, `audit/m1-library-audit-2026-12-22.md:1524`, `research/allow-h1-design-2026-12-23.md:9`, `research/evaluation-expansion-2026-12-22.md:269,553`. `evaluation-plan.md:1106` mentions "≥32 GiB RAM" (host hardware spec, not `--memory-limit`). Annotate the two research reports if they may be read as current guidance. |
| F17 | Low | `research/leaf-close-2026-12-24.md:143–145` | "Both are fully closed … beyond the section parameters `R : Resources`, `T : Table ℕ` and the chosen `it`." | `theorem1_leaf_toy_R_closed` has no `it` parameter; only `theorem1_leaf_toy_R_closed_keep` takes `it`. Wording only. |
| F18 | Low | `artifact/README.md:184–185`, `:192–194` | "`theorem1_leaf_toy_R_core` with one remaining hypothesis `NoResidualAbort K_toy leafProgram`"; "no concrete `Runs_B`/`FairB`/`MIRRun`/`IsFair`/`Starts_B` is constructed". | Stale at `8f8487a` for the same reason as F1: hypothesis closed, concrete leaf run/fairness/replay constructed; `theorem1_leaf_toy_R` universal route is not "open" but refuted. Update the "What is not claimed" list (done in `a43e8fd`). |

---

## Verified-consistent items

1. **Library at `8f8487a`.** 24 `.antt` files under `m1/rattle/logic/stack/src/`; the
   calibrated scanner gives: Allow 6, Check 111, ConcreteT1 87, HasRes 90, InToyFix 62,
   KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, **LeafClose 80**, Lib 0, PortR 171,
   PortR2 124, Replay 85, ResJudge 4, StackMachine 72, Term 70, Theorem1 16,
   Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57 —
   **sum 1545**, matches the commit message and the leaf-close report (sum recomputed:
   1545).
2. **LeafClose file facts.** 39,871 bytes, 931 LF lines, 0 CR, no BOM, no
   `axiom`/`postulate`/`opaque`/`sorry`/`admit`; 80 declarations; `Lib.antt` is 507 bytes
   with 23 `pub mod` lines including `LeafClose`.
3. **1465-state per-module lists agree.** `README.md:356–360`, `m1-status.md:216–218`,
   `STACK-BOUNDED.md` `per_module_admitted`, `m1/README.md:280–283`,
   `artifact/README.md:135–138` all list the same 23 modules and sum to 1465, matching the
   actual library at `8f8487a` minus `LeafClose`.
4. **Leaf-close report accuracy.** `lcLeafNoResidual : NoResidualAbort K_toy leafProgram`,
   `lcNotUniversalHandshake`, `lcNotUniversalBuilt`, `lcIsBuiltToHandshake`, `lcMirRun`,
   `lcFairMIR`, `lcFairRun`, `lcStartsB`, `lcMirNoStackExhaust`, `lcLeafReplay`,
   `theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep` all exist with the
   quoted signatures; the closed theorem sits in `mod _ ⦃R : Resources⦄ (T : Table ℕ)` and
   depends only on `R`, `T` (plus `it` for `_keep`).
5. **Tests re-run read-only.** `prototype/budget` 27/27 OK; `prototype/cert-checker`
   79/79 OK (bytecode writing disabled).
6. **Eval harness.** `prototype/eval/out/results.json`: 125 rows, 69 pass, 0 fail,
   56 blocked; `manifest_verify` line agrees; `results.json` sha256
   `84727fa4…` and `manifest.json` sha256 `5074a023…` match the repo samples at
   `8f8487a`; captured log is 753/15 (`toy_check_753.txt`) and is flagged stale in
   `artifact/README.md:210–211` and `prototype/eval/eval/README.md:262–265`.
7. **Commit hashes.** All repo commit hashes quoted in the audited docs exist in git
   history; `3237c14` is the upstream Rattle baseline, expected absent here.
8. **Proof-name existence.** 234/234 `proved_properties`, 13/13 `proved_rejections`, and
   91 key theorem/prototype names checked exist in the `8f8487a` library.
9. **Vacuity honesty in the six status docs.** Legacy `InToy` uninhabited
   (`intoy_uninhabited`), vacuous legacy theorems (`has_res`, `step_match`/`run_match`,
   `T1Hyp.in_toy`), `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` leaf empty for
   all `K`/`B`, `Keep_B` leaf empty at `B = 0`, `HasRes`/`HasResNoFaults` only vacuously
   inhabited, and the `InToyR` port in `PortR`/`PortR2` are all stated consistently in
   `README.md`, `m1-status.md`, `STACK-BOUNDED.md`, `m1/README.md`, `research/README.md`
   (1465 block) and `artifact/README.md`.
10. **Open-hypothesis honesty.** `L3ModelL3R`, `HypToyL3R`, arbitrary-`K` `HasRes`/
    `Keep_BR`, general `SequentialSubset`, `NotStackExhaustStep`, executable/MIR
    correspondence, non-degenerate `L2Sim`, `valid_sound → Keep_B`, no concrete
    semantic `Resources`/`Table` instance, `codeP0`–`codeP3` `InToyR` inhabitants, and
    legacy copies still on legacy `InToy` are stated as open across the status docs.
    (The only stale "open" items are the ones LeafClose closed/refuted, F1–F4/F18.)
11. **No overclaim on runtime/checker/eval/bridge.** Runtime "unbuilt, not re-proved, not
    merged"; cert-checker "reference model only, not the proved checker"; eval "dry-run
    only, not paper results"; `L2Sim` "inhabited only degenerately"; `valid_sound` "does
    not connect to `Keep_B`"; unrestricted `Keep_BE` false (`keep_BE_false`,
    `keepBE_leaf_false`, `keep_BE_R_false`); leaf `Keep_BR` iff `64 ≤ B`
    (`leaf_keep_toyw_R`, `witness_fails_keep_BR_leaf`).
12. **Drafts.** No stale "drafts not merged" text: `m1/README.md:142–143`,
    `m1-status.md:1266–1267`, `STACK-BOUNDED.md:814`, `research/README.md:116–118` all state
    round-3 merged the drafts, which is true.
13. **Link check.** No broken relative links found in `README.md`, `m1-status.md`,
    `m1/README.md`, `research/README.md`, `paper-outline.md`, `evaluation-plan.md`,
    `artifact/README.md`, or the prototype READMEs. Only `STACK-BOUNDED.md` has broken
    links (F11).
14. **Artifact internal consistency at `8f8487a`.** `verify-output.txt` reflects a
    1465/23 run (checksums 126 files, manifest 83,698 bytes, eval determinism hashes);
    `artifact/README.md` and `artifact/manifest.json` match that 1465/23 snapshot. The
    defect is that it is not the `8f8487a` tree (F6–F7), not that the snapshot is internally
    inconsistent.

---

## Still open after `904c267` (observed during the audit; outside the `8f8487a` pin)

`a43e8fd` refreshed the artifact to 1545/24 and `904c267` reconciled the six status docs.
The following findings survive or were introduced by those commits:

- **F5 persists:** `paper-outline.md` and `evaluation-plan.md` are untouched at `904c267`
  (still 729/13, still "no evaluation harness exists").
- **F8 persists:** `research/README.md` still has the "1341/22 state … not refreshed to
  1465" artifact bullet inside the 1465 wrap-up.
- **F9 persists:** `artifact/README.md` "Documentation drift" still says the status docs
  describe 1465/23 while `904c267` has just reconciled them to 1545/24.
- **F10 persists:** `artifact/README.md` still calls `sample-check.log` a 753/15 capture.
- **F11 persists:** `STACK-BOUNDED.md` still has ~45 broken relative links.
- **F12 partially persists:** `artifact-refresh-2026-12-24.md` remains absent from the
  `research/README.md` index.
- **F13 persists:** `README.md` still says the root notes were reconciled to 1465 while
  `paper-outline.md`/`evaluation-plan.md` were not.
- **New contradiction in `m1/README.md:222`** at `904c267`: "`1545/24 snapshot, refreshed
  in commit 3528e68, not yet refreshed to 1545`" — `3528e68` was the 1465 refresh; the
  1545 refresh is `a43e8fd`.
- **New report not indexed:** `research/docs-1545-2026-12-25.md` and
  `research/artifact-refresh-1545-2026-12-25.md` should be checked against the
  `research/README.md` index after `904c267`.
- **Working tree:** untracked `dec15_17_interesting.txt` sits in the repo root.

---

## Prioritized fix list (for the `8f8487a` state; ticked if `a43e8fd`/`904c267` handled it)

**P0 — restore current-state truth**
1. Reconcile all status docs to **1545/24** and LeafClose: `README.md`, `m1-status.md`,
   `STACK-BOUNDED.md` (stage, `per_module_admitted`, `proved_properties`, `status` strings,
   result line), `m1/README.md` (`Lib` exports + module row + check block), `research/README.md`
   wrap-up, `artifact/README.md`. *(Partially done in `904c267`.)*
2. Reconcile `paper-outline.md` and `evaluation-plan.md` — still 729/13; add 1545/24,
   vacuity/`InToyR`, concrete leaf `Program`, degenerate `L2Sim`, artifact + dry-run harness
   + prototypes, LeafClose closed theorem/refutations. *(Not done at `904c267`.)*
3. Refresh artifact verifier/manifest/checksums to 1545/24 so `verify.py` passes and
   `sha256sum -c` succeeds on the live tree. *(Done in `a43e8fd`.)*

**P1 — remove contradictions and broken navigation**
4. Fix `research/README.md:371–376` (artifact at 1341/22 / "not refreshed to 1465").
   *(Still open at `904c267`.)*
5. Fix the ~39–45 broken relative links in `STACK-BOUNDED.md` (`../research/` →
   `research/`, `../prototype/` → `prototype/`, bare report names → `research/...`).
   *(Still open at `904c267`.)*
6. Fix `artifact/README.md` "Documentation drift" section and the `sample-check.log`
   description (507/10, not 753/15), plus the same 753 claim in
   `research/artifact-2026-12-24.md:218` and `research/artifact-refresh-2026-12-24.md:98`.
7. Add `leaf-close-2026-12-24.md` (and `artifact-refresh-2026-12-24.md`,
   `docs-1545`/`artifact-refresh-1545` as applicable) to `research/README.md` and to the
   report lists in `README.md`/`m1-status.md`/`m1/README.md`/`STACK-BOUNDED.md`; fix
   `m1/README.md:203` (`M1-toy-partial-1341`, 22/1341) and the self-contradiction at
   `904c267` `m1/README.md:222`; fix `README.md:345` "root notes reconciled".
8. Remove the remaining stale "`NoResidualAbort` leaf is the sole hypothesis" /
   "no concrete leaf `MIRRun`/`IsFair`/`Starts_B`" / "universal `is_built`/`handshake_code`
   open" statements from `artifact/README.md:184–194` and anywhere they survive in the
   reconciled docs; state instead that `theorem1_leaf_toy_R_closed` is closed, the leaf
   run/fairness/replay are concrete, and the universal fields are refuted.

**P2 — wording and historical annotations**
9. Annotate `research/hasres-2026-12-24.md` as superseded on vacuity (legacy `InToy`
   vacuous; non-vacuous `PortR.has_res` over `InToyR`).
10. Fix `prototype/eval/eval/README.md:265` ("729/13 snapshot" → 1465/23 at `8f8487a`).
11. Consider annotating the old `--memory-limit 32GiB` commands in
    `research/evaluation-expansion-2026-12-22.md:269,553`, `research/allow-h1-design-2026-12-23.md:9`
    and the 2026-12-22 audit reports as historical; current docs mention 32 GiB only as a
    prohibition.
12. Minor: `research/leaf-close-2026-12-24.md:143–145` "and the chosen `it`" (only `_keep`
    takes `it`); remove untracked `dec15_17_interesting.txt` from the repo root.
