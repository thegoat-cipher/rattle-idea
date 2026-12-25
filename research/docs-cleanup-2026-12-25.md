# Docs cleanup after `904c267` — 2026-12-25

Scope: finish the remaining findings of `research/final-audit-2026-12-25.md` against the
`904c267` state without overclaiming. The library is green at **1545 declarations / 24
modules** (commit `8f8487a`), the `artifact/` package is refreshed to 1545/24 (commit
`a43e8fd`: 129 checksum entries, stage `M1-toy-partial-1545`, `RESULT: PASS`, never invokes
`antt`), and the status docs were reconciled to 1545/24 in `904c267`. No `antt` process was
run; no `.antt` file, `artifact/verify.py`, `artifact/manifest.json`,
`artifact/checksums.sha256`, `prototype/` file or `cipher-portfolio/` entry was modified; no
commit or push. Pre-existing untracked files `dec15_17_interesting.txt` and
`research/l3model-2026-12-25.md` (not mine) were left untouched.

## What was fixed

1. **`paper-outline.md`** (audit F5, F13, F18; item 6)
   - Status, abstract, §1 contribution bullet, §9 conclusion and claims row 4 updated from
     729/13 to **1545 declarations / 24 modules** at `8f8487a` (0 rejected, 0 holes, no new
     axioms), with `InToyFix`/`InToyR` inhabited, legacy `InToy` proved uninhabited
     (`intoy_uninhabited`), `Vacuity` findings, `PortR`/`PortR2` ports, and `LeafClose`
     results (`lcLeafNoResidual`, concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
     `lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, refuted universal
     `is_built`/`handshake_code` fields, fully closed `theorem1_leaf_toy_R_closed`/
     `_closed_keep`).
   - Removed false/stale statements: "concrete `Program`/`InToy` not constructed", "`L2Sim`
     not inhabited" (now degenerate `l2simCall`), "`FairMIR` not connected to trusted
     `IsFair`" (`IsFair → FairMIR → FairBE` is proved; inverse not claimed), "`NoResidualAbort`
     is unformalized", and "or evaluation harness exists"; "no evaluation has been run"
     qualified to no paper evaluation (a labelled dry-run harness exists).
   - §4 checker bullet now mentions the Python `prototype/cert-checker/` reference model
     (79/79 tests, decoder/P2-window/analyzer gaps, not the proved checker); §4/§8 records
     now mention concrete leaf instances from `ConcreteT1`/`PortR2`/`LeafClose` and `Vacuity`
     witnesses while `Cover(ρ,crates)`/`L2.agree` remain unbuilt and no real
     `Program`/ELF/run inhabitant exists.
   - §7/§8 updated for the dry-run `prototype/eval/` harness (125 rows: 69 pass, 0 fail, 56
     blocked), `prototype/budget/` (27/27), `prototype/manifest/` (sample only), `artifact/`
     (1545/24, `a43e8fd`, `RESULT: PASS`, 129 checksums, never invokes `antt`) and unbuilt
     source-level runtime fixes in `D:\rq1-work\work-runtime`.
   - Claims rows 15, 21, 35, 36 updated for vacuity/concrete leaf instances/degenerate
     `L2Sim`; new row 39 records the `LeafClose` close/refutations.

2. **`evaluation-plan.md`** (audit F5, F13; item 6)
   - Header updated to 2026-12-25 / 1545 declarations / 24 modules with the same LeafClose,
     InToyR, vacuity, prototype, dry-run harness and artifact status; removed "no evaluation
     harness exists at this commit" and the 729/13 counts.
   - §0 stop-rule gaps, "What to run at M1 only" (toy E4' 24 modules/1545; existing dry-run
     artifacts list), and the blocked-G0 paragraph updated; added a 1545 proof-state notes
     paragraph (InToyFix/InToyR, vacuity, PortR/PortR2, LeafClose, unbuilt runtime fixes).
   - E4' M1 line and §14 M1 protocol row 1 updated (24 modules/1545 per-module counts, ~14 s
     command unchanged); §14 adds the existing dry-run artifact caveat and the real open
     gaps; §13 and closing line qualified for the dry-run harness; host hardware spec
     lowered from "≥32 GiB RAM" to "≥16 GiB RAM" so no 32 GiB string remains.
   - E1'–E12' structure preserved.

3. **`STACK-BOUNDED.md`** (audit F11; item 2, item 6)
   - Repaired **41 broken relative links**: 32 `../research/...` → `research/...`, 3
     `../prototype/...` → `prototype/...`, and 4 bare report names
     (`termination-endings-draft-2026-12-23.md`, `theorem1-witness-draft-2026-12-23.md`,
     `allow-h1-design-2026-12-23.md`, `l2-probe-valid-sound-2026-12-23.md`) →
     `research/...`.
   - Fixed stale artifact notes in the manifest `proved_properties`/`status`/`note` strings
     and "What this manifest does not claim" (was "refreshed to 1465 in `3528e68`, not yet
     refreshed to 1545") to the actual 1545/24 refresh in `a43e8fd` (`RESULT: PASS`, 129
     checksum entries).

4. **`research/README.md`** (audit F8, F12; item 3, item 6)
   - Fixed the three artifact index rows (`artifact-2026-12-24.md`) that claimed a
     24-module/1545 scan with 126 entries refreshed in `3528e68`; they now describe the
     report as the initial skeleton report superseded by the refresh reports, with the
     current 1545/24 package refreshed in `a43e8fd` (129 entries).
   - Rewrote the stale 1465 wrap-up artifact bullet (was "1341/22 state … not refreshed to
     1465") to the actual 1545/24 state and linked the refresh reports.
   - Added index rows for **`artifact-refresh-2026-12-24.md`**,
     **`artifact-refresh-1545-2026-12-25.md`**, **`final-audit-2026-12-25.md`** and
     `docs-cleanup-2026-12-25.md`; `leaf-close-2026-12-24.md` and
     `docs-1545-2026-12-25.md` were already indexed and remain.
   - Annotated the 1465 "Still open" bullet with the `LeafClose` closures/refutations and
     updated the 1545 status artifact note (was "not yet refreshed to 1545").

5. **`m1/README.md`** (audit F4; item 5)
   - Fixed the two stale artifact notes (lines 72–73 and 219–223): 1545/24 snapshot refreshed
     in `a43e8fd`, 129 checksum entries, `RESULT: PASS`; removed the wrong
     "`3528e68` … not yet refreshed to 1545" self-contradiction. Added
     `artifact-refresh-2026-12-24`, `artifact-refresh-1545-2026-12-25` and
     `final-audit-2026-12-25` to the report list.

6. **`README.md`** (audit F13, F9-adjacent; item 6)
   - Fixed artifact notes that still said "refreshed in `3528e68`, not yet refreshed to
     1545" (intro, artifact row, M1 item 6, provenance) to `a43e8fd`, 129 entries,
     `RESULT: PASS`.
   - Added the refresh/final-audit/cleanup reports to the research index; provenance now
     names current `main` @ `904c267` on top of `a43e8fd` and `8f8487a`. The "root notes were
     reconciled to the 1545 state on 2026-12-25" sentence is now true because
     `paper-outline.md` and `evaluation-plan.md` were reconciled in this pass.

7. **`m1-status.md`** (artifact refresh/commit drift)
   - Fixed all "not yet refreshed to 1545" / `3528e68` artifact notes (opening status block,
     stop-rule artifact list, kill-gate row 6, item 6 paragraph, closing paragraphs, reports
     list) to `a43e8fd`, 129 checksum entries, `RESULT: PASS`. Current open lists already
     reflected the `LeafClose` closures from `904c267`; no remaining current-facing claim
     that `NoResidualAbort K_toy leafProgram` or leaf `MIRRun`/`IsFair`/`Starts_B` is open
     was found.

8. **`artifact/README.md`** (audit F9, F10, F18; item 4)
   - `sample-check.log` corrected: it is the historical **507-declaration / 10-module**
     `work-l3` capture (`admitted_total: 507` in the log / sample manifest), not 753/15; the
     753/15 capture is named as `prototype/eval/eval/artifacts/toy_check_753.txt`.
   - "Documentation drift" paragraph rewritten: status docs were reconciled to 1545/24 in
     `904c267`; `verify.py`/`manifest.json` still carry an embedded stale drift note saying
     the docs are at 1465/23; `gen_manifest.py` still emits the stale `M1-toy-L3` label and
     undercounts `Allow`/`Check`/`StackMachine` (1515 vs 1545); `STACK-BOUNDED.md` keeps
     `stack_overflow: OPEN_PENDING_HAS_RES`.
   - "Concrete Theorem 1 is leaf-only" now states the leaf `no_residual` is proved
     (`lcLeafNoResidual`); `L3ModelL3R`/`HypToyL3R` remain open.
   - Rephrased the two "never 32 GiB" prohibitions to remove the string.

## Verification

- **Links:** a Python check of every relative Markdown link in the eight owned Markdown
  files found **0 broken** after the edits (`STACK-BOUNDED.md` was 41 before; the only
  initial remaining miss was the new report itself, now created).
- **Line endings/encoding:** all eight owned files are LF-only, zero CR bytes, no UTF-8 BOM.
- **No 32 GiB in the eight owned status/doc files:** no `32 GiB`/`32GiB` token remains there;
  check commands use `--arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1` (fresh) or
  the cached `--arena-nodes 33554432 -j 1` form. `evaluation-plan.md` host spec is now ≥16 GiB
  RAM. (This report quotes the token only when describing its removal.)
- **Diff scope:** my `git diff --stat` covers only `README.md`, `STACK-BOUNDED.md`,
  `artifact/README.md`, `evaluation-plan.md`, `m1-status.md`, `m1/README.md`,
  `paper-outline.md`, `research/README.md` (plus this new untracked report). No `.antt`,
  `artifact/verify.py`/manifest/checksums, `prototype/`, or `cipher-portfolio/` edits were made
  by this pass. **Concurrent work:** while this pass ran, commit `30e077f`
  (`ResourcesInst`, 1562 declarations in 25 modules with new `ResourcesInst.antt` and
  `research/resources-instance-2026-12-25.md`) landed on `main` and the working tree gained
  concurrent `.antt` edits (`ConcreteT1.antt`, `LeafClose.antt`, `Lib.antt`, `PortR2.antt`,
  untracked `L3Closure.antt`) from another agent; those are not mine and are not reflected
  in these 1545/24 numbers.

## Remaining issues / checksum staleness (for the orchestrator)

- **`artifact/checksums.sha256` is now stale for six edited hashed files.** It contains
  repo-relative entries for `README.md`, `STACK-BOUNDED.md`, `evaluation-plan.md`,
  `m1-status.md`, `paper-outline.md` and `research/README.md`; all six were edited here, so
  those lines no longer match the live tree until `artifact/verify.py` is re-run (which also
  regenerates `manifest.json` and `verify-output.txt`). `m1/README.md` and
  `artifact/README.md` are **not** listed in `artifact/checksums.sha256`, so their edits do
  not stale checksum entries.
- **`artifact/verify.py` / `manifest.json` embedded notes still say status docs are at
  1465/23** (static drift note) and the generator still emits stage label `M1-toy-L3`; these
  are outside this pass's ownership and should be refreshed with the artifact.
- **New report not in checksums yet:** `verify.py` hashes `research/*.md` (except the three
  artifact self-reports), so a re-run will add `research/docs-cleanup-2026-12-25.md`
  (129 → 130 entries) and include the other untracked research report
  `research/l3model-2026-12-25.md` if present. `research/final-audit-2026-12-25.md` is also
  untracked and not yet hashed.
- **`artifact/README.md` hash recorded in `research/artifact-refresh-1545-2026-12-25.md`
  (`73a10a…`) is now stale** because this pass edited `artifact/README.md`; the report itself
  is not hashed by checksums, but the recorded hash line needs updating if exact hashes are
  cited.
- **Docs not owned / still stale:**
  - `research/docs-1545-2026-12-25.md` still states `artifact/` is "not yet refreshed to
    1545" and that `verify.py` expects 23/1465, false after `a43e8fd`; it also still has its
    "artifact static expectations 23/1465" unresolved bullet.
  - `research/artifact-2026-12-24.md` retains the historical 1341/22 description and its
    line 218 still calls `sample-check.log` a 753/15 capture (should point to the 507/10
    `work-l3` capture / `toy_check_753.txt`).
  - Audit F14 (`research/hasres-2026-12-24.md` vacuity superseded note), F15
    (`prototype/eval/eval/README.md:265` "729/13 snapshot" for `STACK-BOUNDED.md`), F16
    historical `--memory-limit 32GiB` commands in `research/evaluation-expansion-2026-12-22.md`,
    `research/allow-h1-design-2026-12-23.md`, old audit reports, and F17 wording
    ("chosen `it`") in `research/leaf-close-2026-12-24.md` were not edited (not owned).
  - `research/final-audit-2026-12-25.md` remains the audit record of `8f8487a` /
    post-`904c267`; it does not reflect this cleanup pass.
- **The target state moved during this pass.** `30e077f` adds `ResourcesInst.antt` (100) and
  reports 1562 declarations / 25 modules, with a `ResourcesInst` report
  (`research/resources-instance-2026-12-25.md`) describing a concrete `modelR`/`modelT`
  instance and grounded `P0_model`/`leaf_keep_R_model`/`has_res_model`; further
  working-tree `.antt` edits are uncommitted. All docs updated here are accurate for
  `904c267`/1545/24 only; a follow-up reconciliation (and artifact refresh) will be needed
  once that work lands. `research/l3model-2026-12-25.md` is also untracked and was not
  reviewed.
- The pre-existing untracked `dec15_17_interesting.txt` and the concurrent untracked
  `research/l3model-2026-12-25.md` were left untouched.
