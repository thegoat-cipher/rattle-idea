# Bibliography verification — 2026-12-23

Independent verification pass over the two BibTeX sources for *Closing the Escape Hatch*:

- `research/related-work-expansion-2026-12-22.md` §g — 44 entries, every one marked `[verified]` or `[unverified]` in that file.
- `related-work-notes.md` §4 — 36 entries (the existing bibliography; not edited here).
- `paper-outline.md` and the prose of `related-work-notes.md` were checked for venue/year citations.

Method: every DOI was resolved through Crossref/OpenAlex publisher-deposited metadata
(`api.openalex.org/works?filter=doi:…`, `api.crossref.org/works/…`), Springer chapter pages
were fetched directly for LNCS items, arXiv records were pulled from the arXiv API and DataCite,
the Zenodo record was pulled from the Zenodo API, and official documentation pages were fetched
and searched for the quoted strings. ACM DL article pages themselves return HTTP 403 from this
environment; where the ACM page could not be fetched directly, the ACM-deposited metadata in
Crossref/OpenAlex, plus an ACM/POPL programme page or author PDF indexed by search, was used and
is named in the evidence column. No claim below rests on a search snippet alone.

Artifacts:

- `research/references-2026-12-23.bib` — consolidated, deduplicated clean BibTeX (80 source entries
  + 1 supplementary entry).
- This report — counts, corrections, per-entry verification log, and claim-support notes.

---

## 1. Summary counts

| Source | Entries | Verified as given | Corrected | Unverifiable |
|---|---:|---:|---:|---:|
| `research/related-work-expansion-2026-12-22.md` §g | 44 | 38 | 6 | 0 |
| `related-work-notes.md` §4 | 36 | 35 | 1 | 0 |
| **All source entries** | **80** | **73** | **7** | **0** |
| Supplementary (`paturel2023sel4cp`, cited in prose, in neither BibTeX block) | 1 | 1 | 0 | 0 |
| **Clean file `references-2026-12-23.bib`** | **81** | **74** | **7** | **0** |

Notes on the counts:

- "Verified as given" includes entries where only *optional missing fields* (pages, volume, issue,
  article number) were added from the publisher record; those additions are listed in §4 but are
  not errors in the source.
- "Corrected" means a field that was wrong in the source (venue, issue, author, entry type) or an
  entry marked `[unverified]` that needed an author fix before promotion.
- One further entry, `pulte2023cn`, had correct fields but a wrong verification marker
  (`% [verified] OOPSLA 2023`); it is counted under verified and the marker is fixed in the clean
  file (see §2, row 8).
- No DOI was found that failed to resolve; no title/author mismatch was found that could not be
  resolved from the publisher record.
- Deduplication: no DOI or title occurs in both sources; all 81 keys and all 65 DOIs in the clean
  file are unique. There are no merges to report. Works that look similar but are distinct and are
  both kept: Verus OOPSLA 2023 vs SOSP 2024; RefinedRust PLDI 2024 vs RefinedRust extension 2026;
  CakeML OOPSLA 2020 vs IFL 2021; AARA POPL 2011 vs the 2022 survey.

---

## 2. Corrections table

Fields actually wrong in a source file (all now corrected in `references-2026-12-23.bib`).

| # | Key | Field | Old | New | Source URL |
|---|---|---|---|---|---|
| 1 | `kim2025archmage` | venue (BibTeX comment, §b.1, §c.1 heading) + missing vol./issue/pages | OOPSLA 2025; no volume/number/pages | **POPL 2025**; PACMPL **9**(POPL), Art. 45, pp. **1326--1354** | https://dl.acm.org/doi/10.1145/3704881 · https://popl25.sigplan.org/details/POPL-2025-popl-research-papers/45/Archmage-and-CompCertCast-End-to-End-Verification-Supporting-Integer-Pointer-Casting · https://api.openalex.org/works/doi:10.1145/3704881 |
| 2 | `ho2022aeneas` | `number` (issue) + missing pages | `OOPSLA2` | **`ICFP`**; PACMPL 6(ICFP), Art. 116, pp. **711--741** | https://arxiv.org/abs/2206.07185 (journal ref) · https://www.microsoft.com/en-us/research/publication/aeneas-rust-verification-by-functional-translation/ · https://api.openalex.org/works/doi:10.1145/3547647 |
| 3 | `haslbeck2022dollars` | `number` + missing pages | `1` | **`3`**; TOPLAS 44(3), Art. 14, pp. **1--36** | https://dl.acm.org/toc/toplas/2022/44/3 · https://api.openalex.org/works/doi:10.1145/3486169 |
| 4 | `denis2022creusot` | `booktitle` (venue) + missing volume/pages | `Verified Software. Theories, Tools and Experiments (VSTTE 2022)` | **`Formal Methods and Software Engineering (ICFEM 2022)`**, LNCS **13478**, pp. **90--105** | https://link.springer.com/chapter/10.1007/978-3-031-17244-1_6 |
| 5 | `verbeek2025binptr` | author | `D. W. Engel` | **`Daniel Engel`** (pages **42--53** added) | https://api.openalex.org/works/doi:10.1109/ICSE55347.2025.00231 · https://api.crossref.org/works/10.1109/ICSE55347.2025.00231 |
| 6 | `chatterjee2003stack` | author + marker | `Zhao Tian`; marked `[unverified]` | **`Tian Zhao`**; verified SAS 2003, LNCS 2694, pp. **109--126** | https://link.springer.com/chapter/10.1007/3-540-44898-5_7 |
| 7 | `hance2026verusbelt` (notes) | entry type / fields | `@inproceedings`, `booktitle={PLDI}`, no volume/pages | `@article`, PACMPL **10**(PLDI), pp. **1962--1986**, 2026 (PLDI 2026) | https://api.openalex.org/works/doi:10.1145/3808325 |
| 8 | `pulte2023cn` | marker comment only | `% [verified] OOPSLA 2023` | entry fields were already right (PACMPL 7(POPL), 2023); marker now says POPL 2023 | https://api.openalex.org/works/doi:10.1145/3571194 · https://api.crossref.org/works/10.1145/3571194 |

### 2.1 Exact prose locations in `research/related-work-expansion-2026-12-22.md` that carry a wrong venue

The file was not edited (per mission); these are the strings to fix:

| Line(s) | Text as written | Correct |
|---:|---|---|
| 131 | `CompCertCast (Kim et al., OOPSLA'25)` | `CompCertCast (Kim et al., POPL'25)` |
| 162 | `Creusot (VSTTE'22; 0.6)` | `Creusot (ICFEM'22; 0.6)` |
| 163 | `Aeneas (OOPSLA'22)` | `Aeneas (ICFP'22)` |
| 258 | `#### CompCertCast — Kim et al. (OOPSLA 2025)` | `(POPL 2025)` |
| 577 | `#### Creusot — Denis, Jourdan, Marché (VSTTE 2022); 0.6 changelog` | `(ICFEM 2022)` |
| 596 | `#### Aeneas — Ho & Protzenko (OOPSLA 2022)` | `(ICFP 2022)` |
| 1058 | `% [verified] OOPSLA 2025; DOI + publisher abstract` | `POPL 2025` |
| 1188 | `number = {1},` (Haslbeck–Lammich) | `number = {3},` |
| 1307 | `% [verified] VSTTE 2022; DOI + publisher abstract` | `ICFEM 2022` |
| 1311 | `booktitle = {Verified Software. Theories, Tools and Experiments (VSTTE 2022)},` | `... Formal Methods and Software Engineering (ICFEM 2022)}` |
| 1325 | `% [verified] OOPSLA 2022; DOI + publisher abstract` | `ICFP 2022` |
| 1331 | `number = {OOPSLA2},` (Aeneas) | `number = {ICFP},` |
| 1356 | `% [verified] OOPSLA 2023; DOI + publisher abstract` | `POPL 2023` |

`paper-outline.md` and `related-work-notes.md`: **no wrong venue/year string found**. Every venue
year in those two files matches the publisher record. Two wording caveats are in §5.

---

## 3. Per-entry verification log — expansion (44 entries)

Status: V = verified as given, C = corrected, U = unverifiable. "Fields added" = optional
bibliographic fields supplied from the verified publisher record.

| # | Key | Status | Evidence URL | Fields added / note |
|---:|---|---|---|---|
| 1 | `wang2022nominal` | V | https://api.crossref.org/works/10.1145/3498686 | Crossref: PACMPL 6(POPL), pp. 1–31, 2022, authors match. |
| 2 | `zhang2025compcertoc` | V | https://api.openalex.org/works/doi:10.1145/3729276 | pages 651–674 added. |
| 3 | `wu2023assemblers` | V | https://link.springer.com/chapter/10.1007/978-981-99-8311-7_10 | LNCS 14405, pp. 205–224, 5 authors confirmed. |
| 4 | `kim2025archmage` | **C** | https://dl.acm.org/doi/10.1145/3704881 · https://popl25.sigplan.org/details/POPL-2025-popl-research-papers/45/Archmage-and-CompCertCast-End-to-End-Verification-Supporting-Integer-Pointer-Casting | venue OOPSLA→**POPL 2025**; vol. 9, no. POPL, pp. 1326–1354, Art. 45. |
| 5 | `regehr2005stack` | V | https://api.openalex.org/works/doi:10.1145/1113830.1113833 | TECS 4(4), pp. 751–778, authors match. |
| 6 | `kastner2014stack` | V | https://link.springer.com/chapter/10.1007/978-3-319-10506-2_14 | LNCS 8666, pp. 202–213; names Kästner/Ferdinand confirmed. |
| 7 | `gcc_instrumentation` | V | https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html | Page fetched; quotes confirmed. Corporate author informal (not an error). |
| 8 | `biswas2004memory` | V | https://api.openalex.org/works/doi:10.1145/1023833.1023872 | CASES 2004, pp. 280–291, authors match. |
| 9 | `go13` | V | https://go.dev/doc/go1.3 | Page fetched; quotes confirmed. |
| 10 | `gocontigstacks` | V | https://go.dev/s/contigstacks | Redirects to Google Doc; quotes confirmed. |
| 11 | `stacker` | V | https://docs.rs/stacker/latest/stacker/ | latest = 0.1.25; quotes confirmed. |
| 12 | `ma2023segmented` | V | https://api.crossref.org/works/10.1145/3572864.3580344 | HotMobile '23, pp. 117–123. |
| 13 | `crary2000resource` | V | https://api.openalex.org/works/doi:10.1145/325694.325716 | pp. 184–198 added. |
| 14 | `loidl2009pcc` | V | https://api.openalex.org/works/doi:10.1109/LADC.2009.13 | pp. 127–134 added. |
| 15 | `hermenegildo2005acc` | V | https://api.openalex.org/works/doi:10.1145/1069774.1069775 | pp. 1–11 added. |
| 16 | `namjoshi2021self` | V | https://link.springer.com/chapter/10.1007/978-3-030-67067-2_7 | LNCS 12597, pp. 127–148. |
| 17 | `haslbeck2022dollars` | **C** | https://dl.acm.org/toc/toplas/2022/44/3 | issue 1→**3**; Art. 14, pp. 1–36. |
| 18 | `spies2022later` | V | https://api.openalex.org/works/doi:10.1145/3547631 | PACMPL 6(ICFP), pp. 283–311. |
| 19 | `matsushita2025nola` | V | https://api.openalex.org/works/doi:10.1145/3729250 | PACMPL 9(PLDI), pp. 98–124. |
| 20 | `lohse2024expiris` | V | https://arxiv.org/abs/2406.00884 · https://api.datacite.org/dois/10.48550/arXiv.2406.00884 | title, authors, 2024, DOI confirmed. |
| 21 | `haselwarter2024tachis` | V | https://api.openalex.org/works/doi:10.1145/3689753 | PACMPL 8(OOPSLA2), pp. 1189–1218. |
| 22 | `moine2025irisfit` | V | https://api.openalex.org/works/doi:10.1145/3716312 | vol. 47, no. 1, pp. 1–71 added. |
| 23 | `moine2026parcas` | V | https://api.openalex.org/works/doi:10.1145/3828679 | PACMPL 10(ICFP), pp. 174–203. |
| 24 | `namakonov2026lawyer` | V | https://api.openalex.org/works/doi:10.1145/3798240 | PACMPL 10(OOPSLA1), pp. 1099–1125. |
| 25 | `hoffmann2022two` | V | https://api.openalex.org/works/doi:10.1017/S0960129521000487 | vol. 32, no. 6, pp. 729–759 added. |
| 26 | `chu2026exceptions` | V | https://api.openalex.org/works/doi:10.1145/3798207 | vol. 10, no. OOPSLA1, pp. 201–230 added. |
| 27 | `lattuada2024verus` | V | https://api.openalex.org/works/doi:10.1145/3694715.3695952 | SOSP 2024, pp. 438–454 added. |
| 28 | `delmas2026kani` | V | https://api.openalex.org/works/doi:10.1145/3832783.3834499 | ASE 2026, pp. 4091–4103 added. |
| 29 | `denis2022creusot` | **C** | https://link.springer.com/chapter/10.1007/978-3-031-17244-1_6 | VSTTE→**ICFEM 2022**; LNCS 13478, pp. 90–105. |
| 30 | `creusot_changelog` | V | https://raw.githubusercontent.com/creusot-rs/creusot/master/CHANGELOG.md | 0.6.0 (2025-09-29) contains quoted sentence. |
| 31 | `ho2022aeneas` | **C** | https://arxiv.org/abs/2206.07185 · https://icfp22.sigplan.org/details/icfp-2022-papers/27/Aeneas-Rust-Verification-by-Functional-Translation | OOPSLA2→**ICFP**; pp. 711–741, Art. 116. |
| 32 | `hamza2019systemfr` | V | https://api.openalex.org/works/doi:10.1145/3360592 | pp. 1–30 added. |
| 33 | `sammler2021refinedc` | V | https://api.openalex.org/works/doi:10.1145/3453483.3454036 | PLDI 2021, pp. 158–174 added. |
| 34 | `pulte2023cn` | V | https://api.openalex.org/works/doi:10.1145/3571194 | fields verified; marker comment fixed (see §2 row 8). |
| 35 | `gaher2026realworld` | V | https://api.openalex.org/works/doi:10.1145/3839484 | vol. 10, no. OOPSLA2, pp. 1046–1072 added. |
| 36 | `dafnyref` | V | https://dafny.org/latest/DafnyRef/DafnyRef | Page fetched; both quotes confirmed verbatim. |
| 37 | `clouthier2026vacuity` | V | https://zenodo.org/api/records/21866834 | title, creator, 2026-08-10, type Preprint confirmed. |
| 38 | `gomez2021flat` | V | https://api.openalex.org/works/doi:10.1145/3544885.3544887 | pp. 1–9 added; IFL 2021. |
| 39 | `man7getrlimit` | V | https://man7.org/linux/man-pages/man2/getrlimit.2.html | page footer: Linux man-pages 6.20 (2026-02-08); quote confirmed. |
| 40 | `fstar_termination` | V | https://fstar-lang.org/tutorial/book/part1/part1_termination.html | Page fetched; quotes confirmed. |
| 41 | `verbeek2022lifting` | V | https://api.openalex.org/works/doi:10.1145/3519939.3523702 | PLDI 2022, pp. 934–949 added. |
| 42 | `verbeek2025binptr` | **C** | https://api.openalex.org/works/doi:10.1109/ICSE55347.2025.00231 | author→Daniel Engel; pp. 42–53 added. |
| 43 | `batz2023aert` | V | https://api.openalex.org/works/doi:10.1145/3571260 | PACMPL 7(POPL), pp. 1957–1986. |
| 44 | `chatterjee2003stack` | **C** | https://link.springer.com/chapter/10.1007/3-540-44898-5_7 | promoted from `[unverified]`; author→Tian Zhao; pp. 109–126 added. |

Result: 44 entries → 38 V, 6 C, 0 U.

---

## 4. Per-entry verification log — existing `related-work-notes.md` (36 entries)

| Key | Status | Evidence URL | Fields completed / note |
|---|---|---|---|
| `absint_compcert_structure` | V | https://www.absint.com/compcert/structure.htm | URL HTTP 200, fetched. |
| `absint_stackanalyzer` | V | https://www.absint.com/stackanalyzer/index.htm | URL HTTP 200, fetched. |
| `agda_termination` | V | https://agda.readthedocs.io/en/latest/language/termination-checking.html | URL HTTP 200. |
| `amadio2013cerco` | V | https://link.springer.com/chapter/10.1007/978-3-319-12466-7_1 | full 15-author list from Springer; LNCS 8552, pp. 1–18; FOPARA 2013, proceedings 2014. |
| `atmosphere2023` | V | https://api.openalex.org/works/doi:10.1145/3625275.3625401 | KISV 2023, pp. 9–17. |
| `atmosphere2025` | V | https://api.openalex.org/works/doi:10.1145/3731569.3764821 | SOSP 2025, pp. 752–767 added. |
| `beer1997vacuity` | V | https://api.openalex.org/works/doi:10.1007/3-540-63166-6_28 | pp. 279–290 added. |
| `besson2019compcerts` | V | https://api.openalex.org/works/doi:10.1007/s10817-018-9496-y | JAR 63(2), pp. 369–392. |
| `campbell2007stack` | V (year caveat) | https://homepages.inf.ed.ac.uk/bcampbe2/thesis/ · https://era.ed.ac.uk/items/39cfe9bf-aef4-47f4-a31b-e90b4abcb5e3 | title page says 2007; author bibliography and ERA record say 2008. Kept 2007 with note. |
| `carbonneaux2014stack` | V | https://api.openalex.org/works/doi:10.1145/2594291.2594301 | PLDI 2014, pp. 270–281. |
| `chargueraud2019unionfind` | V | https://api.openalex.org/works/doi:10.1007/s10817-017-9431-7 | JAR 62(3), pp. 331–365. |
| `gaher2024refinedrust` | V | https://api.openalex.org/works/doi:10.1145/3656422 | PACMPL 8(PLDI), pp. 1115–1139. |
| `gomez2020space` | V | https://api.openalex.org/works/doi:10.1145/3428272 | PACMPL 4(OOPSLA), Art. 204. |
| `gu2016certikos` | V | https://www.usenix.org/conference/osdi16/technical-sessions/presentation/gu | full 7-author list and pp. 653–669 completed. |
| `hance2026verusbelt` | **C** | https://api.openalex.org/works/doi:10.1145/3808325 | `@inproceedings`→`@article`, PACMPL 10(PLDI), pp. 1962–1986. |
| `hoffmann2011multivariate` | V | https://doi.org/10.1145/1926385.1926427 · https://tcs.ifi.lmu.de/publikationen/HoffmannEtAl2011 | DOI and pp. 357–370 added. |
| `jourdan2015verasco` | V | https://api.openalex.org/works/doi:10.1145/2676726.2676966 | POPL 2015, pp. 247–259. |
| `jung2018rustbelt` | V | https://api.openalex.org/works/doi:10.1145/3158154 | PACMPL 2(POPL), Art. 66. |
| `kumar2014cakeml` | V | https://api.openalex.org/works/doi:10.1145/2535838.2535841 | POPL 2014, pp. 179–191. |
| `kupferman2003vacuity` | V | https://api.openalex.org/works/doi:10.1007/s100090100062 | STTT 4(2), pp. 224–233. |
| `kupferman2006sanity` | V | https://api.openalex.org/works/doi:10.1007/11817949_3 | CONCUR 2006, pp. 37–51. |
| `lattuada2023verus` | V | https://api.openalex.org/works/doi:10.1145/3586037 | full 9-author list completed; PACMPL 7(OOPSLA1), pp. 286–315. |
| `leroy2009cacm` | V | https://api.openalex.org/works/doi:10.1145/1538788.1538814 | CACM 52(7), pp. 107–115. |
| `leroy2009jar` | V | https://api.openalex.org/works/doi:10.1007/s10817-009-9155-4 | JAR 43(4), pp. 363–446. |
| `mevel2019credits` | V | https://api.openalex.org/works/doi:10.1007/978-3-030-17184-1_1 | ESOP 2019, LNCS 11423, pp. 3–29. |
| `necula2000tv` | V | https://api.openalex.org/works/doi:10.1145/358438.349314 | PLDI 2000, pp. 83–94. |
| `pnueli1998tv` | V | https://api.openalex.org/works/doi:10.1007/BFb0054170 | TACAS 1998, LNCS 1384, pp. 151–166. |
| `qualys2017stackclash` | V | https://www.qualys.com/2017/06/19/stack-clash/stack-clash.txt | URL HTTP 200. |
| `tan2019cakeml` | V | https://api.openalex.org/works/doi:10.1017/S0956796818000229 | JFP 29, e2. |
| `tristan2008validator` | V | https://api.openalex.org/works/doi:10.1145/1328438.1328444 | POPL 2008, pp. 17–27. |
| `tristan2010validator` | V | https://api.openalex.org/works/doi:10.1145/1706299.1706311 | POPL 2010, pp. 83–92. |
| `vasconcelos2008space` | V | https://api.openalex.org/works?search=Space%20cost%20analysis%20using%20sized%20types | dissertation, St Andrews, 2008. |
| `verus_guarantees` | V | https://verus-lang.github.io/verus/guide/verus-guarantees.html | page fetched; all current-word quotes confirmed. |
| `wang2019stackaware` | V | https://api.openalex.org/works/doi:10.1145/3290375 | PACMPL 3(POPL), Art. 62. |
| `wang2020compcertelf` | V | https://api.openalex.org/works/doi:10.1145/3428265 | PACMPL 4(OOPSLA), Art. 197. |
| `wu2026rustcompcert` | V | https://arxiv.org/abs/2602.07455 · https://api.datacite.org/dois/10.48550/arXiv.2602.07455 | title/authors confirmed via arXiv API; DOI/URL added. |

Result: 36 entries → 35 V, 1 C, 0 U.

Supplementary entry: `paturel2023sel4cp` — verified at
https://doi.org/10.1145/3609510.3609821 (APSys 2023, pp. 9–15; authors Mathieu Paturel, Isitha
Subasinghe, Gernot Heiser; quote "We do not yet verify the absence of stack overflows" confirmed
in the paper text).

---

## 5. Cross-check: `related-work-notes.md` vs the expansion

- **No conflicts.** The two sources share no duplicate entry and make no contradictory metadata
  claim about the same work.
- `related-work-notes.md` contains **no wrong venue or year**. Its only metadata weaknesses are
  incomplete author lists (`gu2016certikos`, `lattuada2023verus`, `amadio2013cerco` wrote "and
  others") and missing fields (`hoffmann2011multivariate` lacked DOI/pages; `hance2026verusbelt`
  was typed as a PLDI proceedings paper instead of a PACMPL article). All are fixed in the clean
  file; the notes file itself was left untouched.
- `verus_guarantees` / the Verus row: the notes quote "Verus does not verify that your executable
  code will terminate." The current page also says "While Verus verifies decreases clauses, this
  only provides lightweight termination checking, not a guarantee of program termination." Both
  sentences exist on the page; the expansion's C1 update is correct and should be adopted in the
  notes. The table shorthand "no exec termination guarantee" is fair but the current wording is
  more precise.
- `related-work-notes.md` §1 and §2 mention works with no BibTeX entry in either file: the seL4
  Core Platform paper (C8 gives its DOI), the RAML tool paper at CAV'12, and AbsInt's 2006 paper.
  Only the seL4 Core Platform paper was added to the clean file (as a supplementary entry); the
  other two are bibliography gaps, not errors.
- `hoffmann2011multivariate` (notes) and `hoffmann2022two` (expansion) are the POPL 2011 paper and
  the 2022 MSCS survey respectively — both correct, distinct.

---

## 6. Capability-table claims: support check and flagged items

### 6.1 Direct mismatches with the primary record

1. **CompCertCast / Archmage** — expansion §b.1 (line 131), §c.1 heading (line 258), BibTeX comment
   (line 1058): "OOPSLA 2025 / OOPSLA'25" is wrong. The paper is **POPL 2025**, PACMPL 9(POPL),
   Art. 45. The row's substantive claims ("end-to-end compilation with integer–pointer casts
   (Archmage memory model)", "refinement with a formal out-of-memory notion", endpoint "CompCert
   assembly") are supported by the publisher abstract (formal notion of out-of-memory; CompCertCast
   extension of CompCert; full verified compilation chain).
2. **Aeneas** — expansion §b.2 row (line 163), §c.5 heading (line 596), BibTeX comment (line 1325):
   "OOPSLA'22 / OOPSLA 2022" is wrong. The paper is **ICFP 2022**, PACMPL 6(ICFP), Art. 116. The
   row's claims (LLBC, pure functional translation) match the abstract.
3. **Creusot** — expansion §b.2 row (line 162), §c.5 heading (line 577), BibTeX booktitle/comment
   (lines 1307–1311): "VSTTE'22 / VSTTE 2022" is wrong. The paper is **ICFEM 2022**, LNCS 13478,
   pp. 90–105. The row's claim about `#[variant]` termination is supported by https://creusot.rs/
   ("The variant is a quantity that decreases at every iteration"); the prose's `#[check(terminates)]`
   is also on that page; the 0.6.0 changelog sentence is quoted verbatim from the official changelog.
4. **Haslbeck & Lammich** — venue names "ESOP 2021; TOPLAS 2022" are right (TOPLAS special issue on
   ESOP 2021), but the BibTeX issue `44(1)` is wrong: it is **44(3)**, Art. 14. Claims in the row
   (resource currencies, LLVM IR, amortized worst-case operation counts) match the abstract.

### 6.2 Quotes/claims confirmed against primary pages or publisher abstracts

- **Verified ELF assemblers (APLAS 2023):** full Springer text confirms four assembly passes with
  lock-step forward simulation, CSLED-generated encoders/decoders, complete X86 (32/64-bit) and
  RISC-V, connection to Stack-Aware CompCert, and the explicit limitation that the **pretty printers
  are the only unverified phase** (Sect. 5.1). The CompCertELF comparison (89 X86-32 instructions
  implemented, 24 fully verified) is also in that full text.
- **CompCertOC:** abstract confirms threaded Kripke memory relations, 18 CompCert passes, shared
  stacks, `first optimizing verified compiler...`.
- **Regehr, Reid & Webb:** abstract confirms "context-sensitive dataflow analysis of object code",
  Atmel AVR prototype; "absolute stack-safety guarantee" is the paper's headline criterion.
- **Kästner & Ferdinand:** Springer abstract contains the quoted sentence "it can be formally proven
  that the maximal stack usage will never be underestimated" verbatim; nothing there indicates a
  machine-checked development, so the "soundness argument, not Coq/Isabelle proof" reading is right.
- **Verbeek et al. (PLDI 2022 / ICSE 2025):** PLDI abstract confirms "first approach to provably
  overapproximative x86-64 binary lifting", "return address integrity and calling convention
  adherence", export to Isabelle/HOL. ICSE abstract confirms sanity property "relevant parts of the
  stack frame are not overwritten during function execution".
- **Crary & Weirich:** abstract confirms decidable type system, bounds on resource consumption,
  certified executables.
- **Loidl et al.:** abstract confirms PCC infrastructure for mobile JVM programs, heap-consumption
  bounds, independent validation at the consumer side.
- **Hermenegildo et al.:** abstract confirms PCC/abstract-interpretation cost certificates.
- **Namjoshi & Xue:** Springer abstract confirms self-certifying compilation, independent proof
  validator, verified compilation without verifying the compiler.
- **Later credits, Nola/RustHalt, Tachis, ExpIris, aert, IrisFit, Parcas, Lawyer, AARA survey, Chu
  et al., Kani, Ho & Protzenko, Hamza et al., RefinedC, CN, Gäher et al. 2026:** every quoted
  sentence in §c.4–c.5 and §b.2 matches the publisher abstract / arXiv abstract / Zenodo record /
  OpenAlex abstract (reconstructed full abstracts checked string by string).
- **Verus guarantees page:** all four quoted statements confirmed verbatim on
  https://verus-lang.github.io/verus/guide/verus-guarantees.html.
- **Dafny manual, F\* tutorial, GCC instrumentation options, Go 1.3 notes, Go contiguous-stacks
  design doc, stacker docs, Linux getrlimit(2) man page (6.20):** all quoted strings confirmed on
  the fetched pages.
- **Biswas et al. (CASES 2004), Ma & Zhong (HotMobile 2023), Gómez-Londoño & Myreen (IFL 2021):**
  quoted sentences confirmed in the publisher abstracts (OpenAlex record carrying the abstract).
- **Existing-notes rows** for CompCert/CompCertS/Stack-Aware CompCert/CompCertELF/CakeML/CerCo/
  CertiKOS/Verus/RustCompCert/RustBelt/RefinedRust/VerusBelt/AARA/time credits/Atmosphere/seL4/
  vacuity: venue and year all verified. The RustCompCert "Rustlight" naming, "borrow checking" and
  CompCert backend are confirmed in the arXiv HTML full text/abstract.

### 6.3 Claims that could NOT be independently confirmed in this pass (flagged, not contradicted)

1. **Nominal CompCert / Multi-Stack CompCert row (expansion §b.1 line 128; §c.1):** the
   publisher abstract (OpenAlex/Crossref) covers only the nominal memory model and its CompCert
   extensions. It does **not** mention "Multi-Stack CompCert", `MAX_STACK`, `stackspace(f)`, the
   preservation theorem, or the "first compiler … all the way down to multi-stack machines" quote.
   ACM DL returned HTTP 403, so the paper body could not be re-fetched to re-verify those specific
   quotes. The claims are likely correct (they are presented as paper-body quotes), but the table
   row's stack-specific content currently rests on un-rechecked body text. Treat as "author's
   reading of paper body; not independently re-verified here".
2. **CompCertELF limitations (expansion C2):** the APLAS 2023 full text supports "CompCertELF only
   supports a subset of X86-32 instructions … 89 … implemented, out of which 24 are fully verified."
   The remaining specifics in C2 (limited ELF subset, GNU `ld` for libraries, no static-symbol
   linking, "EVALUATION AND LIMITATIONS" wording) were not independently re-fetched (ACM DL 403).
   Only cite the APLAS-supported part unless the OOPSLA 2020 paper is checked directly.
3. **Atmosphere row in `related-work-notes.md` §1:** the row joins KISV'23 and SOSP'25, but the
   SOSP 2025 abstract (OpenAlex) covers Verus verification of the microkernel and does not mention
   compile-time stack analysis, per-entry stack bounds, cyclic-call-graph rejection, or boot-loader
   stack allocation. That claim rests entirely on the KISV 2023 paper (whose quote is in the notes).
   Attribute the stack-provisioning claim to the KISV 2023 paper (Chen et al., `atmosphere2023`)
   specifically, or verify it in the SOSP'25 body before citing SOSP'25 for it.
4. **`gcc_instrumentation` author field:** `{{GCC Team}}` is an informal corporate author; the page
   itself is © Free Software Foundation and carries no personal author. Not an error, but do not
   treat it as a verified named-person attribution.
5. **`campbell2007stack`:** thesis title page says 2007; Edinburgh Research Archive item and
   Campbell's own bibliography list 2008. The clean file keeps 2007 with an explanatory note.

### 6.4 No capability-table claim was found to be positively false

Apart from the venue/issue errors listed in §2 and the unconfirmed body-only items in §6.3, every
quoted sentence and every row-level "what it does / does not do" statement checked against its
cited primary source is consistent with that source. The strongest rows for the paper's argument
(Nola/RustHalt "first semantic and mechanized foundation for total correctness verification of
Rust programs"; Crary–Weirich certified resource bounds; Loidl et al. consumer-side checkable
resource certificates; APLAS 2023 verified ELF assemblers; CompCertOC 18-pass shared-stack
compiler; Kästner–Ferdinand "formally proven … never underestimated") are all supported verbatim.

---

## 7. Files written

- `research/references-2026-12-23.bib` — 81 entries (44 expansion + 36 notes + 1 supplementary),
  0 duplicate keys/DOIs, balanced braces, status comment above each entry.
- `research/bibtex-verification-2026-12-23.md` — this report.

No existing file was modified.
