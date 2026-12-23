# RQ1 witness candidates (surface-syntax-checked only)

Status: 2026-12-23. Reconciled against `anthropics/rattle` at commit
`3237c1496bb7566637d2bacf51c67d8c984d4e56` (`3237c14`). Source tree read (read-only):
`D:\rq1-work\rattle-src\rattle`.

**No `rattle` executable was found.** `D:\rq1-work\target\debug` has `antt.exe` and
`antt-core.exe` only; no `rattle*.exe` exists anywhere under `D:\rq1-work`, and no
`build/rattle` exists in the checkout. The compiler was not built (mission constraint).
Therefore **none of these four sources was compiled, proved, or run**, and every expected
verdict/abort below is marked **[check]**. Section 5 records what was checked and the exact
commands that would check them when a compiler exists.

## 1. Witness map

| File | Claim / shape | Expected baseline (`pre_res`) verdict | Expected abort kind | Expected under RQ1 `⊢_res` at `B = 8 MiB` | E2'/ledger class |
|---|---|---|---|---|---|
| `w_frame_16m.rt` | `#[total] fn main() -> u8 ensures { result ≡ 0 }`; live 16 MiB (`16_777_216`-byte) local array | Accepted as vacuous `total` (with proof sidecar; see §4) **[check]** | `stack_overflow` before return (entry `reserve for_frame` / prologue `r15` check -> `Runtime::Overflow`; compiled signal: Linux `SIGTRAP`, shell status 133 per `tests/defs.bzl:12`) **[check]** | Rejected at 8 MiB (`B < φ(main)`; report `φ(main)` / `side_concrete` deficit; `B_min > 8 MiB` is a failure under E2', not a pass) | `W-frame`; stack channel, RQ1's target |
| `w_frame_5m.rt` | same claim; live 5 MiB (`5_242_880`-byte) local array | Accepted as vacuous `total` (with proof sidecar) **[check]** | `stack_overflow` if compiled frame exceeds effective main stack; `THREAT_MODEL_DETAILS.md:23` says one 5 MB local can overflow, but the exact build/limit is unspecified. At default `ulimit -s 8192` a single ~5 MiB frame may fit; test with a smaller `ulimit -s` if needed **[check]** | Rejected at 8 MiB **only if** `φ(main) > 8 MiB` (e.g. two copies in the frame). If `φ(main) ≤ 8 MiB`, `⊢_res` accepts with `B_min ≈ φ(main)`, and this is not an E2' teeth witness at 8 MiB | `W-frame` **[check]** |
| `w_rec.rt` | `#[total] depth(n: u32) -> u8` and `#[total] main`; non-tail `0u8.wrapping_add(depth(n - 1))`; called at `10_000_000` | Accepted as vacuous `total` (with measure + proof sidecar; see §4) **[check]** | `stack_overflow` on the recursive call chain (well before any return; 10M frames > 8 MiB even at a minimal 16 B/frame) **[check]** | Rejected at 8 MiB (recursive frame sum exceeds `B`; logic-stage symbolic side condition / `B_min > 8 MiB`) | `W-rec`; stack channel, RQ1's target |
| `w_heap.rt` | `#[never_panics] fn main() -> u8 ensures { result ≡ 0 }`; published `from_elem(0u8, !0)` body | Accepted as vacuous non-panic verdict (hand proof sidecar required; see §4) **[check]** | `heap_overflow` (infallible allocation in `from_elem`/`Vec` reaches `std::alloc::out_of_memory` -> `intrinsics::heap_overflow`) **[check]** | **Retained** by `⊢_res` as a residual channel: stack judgment does not close heap abort; `B_min`/acceptance unchanged unless RQ1 also budgets heap | `R-heap` (`W-heap` residual), ledger status OPEN/residual; **not** an E2' RQ1 success or failure |

Notes:

- E2' says record abort kind from MIR `Explanation`/`has_cause` (or the instrumented
  machinery), not from wait status; the shell status/signal column is only a sanity check.
  Compiled non-user aborts in this backend are reported to trap (`SIGTRAP`) at `_overflow`
  (`tests/defs.bzl:11-12` defines `PANICKED = 132`, `OVERFLOWED = 133`).
- `w_heap.rt` uses `#[never_panics]` because that is the claim proved by
  `variants.sh:198-232` (`quadratic/solve/src/main.rt:41` is `#[never_panics]`).
  `THREAT_MODEL_DETAILS.md:27` also says the same body meets any `ensures`, “even as
  `#[total]`”; changing the attribute to `#[total]` is a candidate variant **[check]**.
  A direct `std::alloc::out_of_memory()` body is an equivalent residual form
  (`THREAT_MODEL_DETAILS.md:27`; `library/alloc/src/alloc.rt:52-57`) **[check]**.
- `w_frame_5m.rt`: the 5 MiB figure comes from `THREAT_MODEL_DETAILS.md:23`, not from a
  test. It is environment/frame-size dependent; do not count a passing run at default
  `ulimit -s 8192` as a theorem failure of RQ1.
- These are **candidate** sources only. M1 is not green (`m1-status.md`), no analyzer /
  real checker / handshake exists, and no evaluation has been run. Nothing here is an E2'
  result.

## 2. Surface syntax checked against the commit

All quoted snippets were read at `3237c14`. The sources above copy these forms:

- **`#[total]` / `#[never_panics]` / crate defaults.** `tests/programs/operations/src/main.rt:6-12`
  has `#![total]` then `fn main() -> u8` with `ensures { result ≡ 7 }`.
  `tests/programs/quadratic/src/main.rt:8-11` has `#[total]` directly before `fn main`
  with `ensures { result ≡ 3 }`. `tests/programs/quadratic/solve/src/main.rt:41-42` has
  `#[never_panics]` on `main` (and `:6` is crate `#![never_panics]`; `:12` is `#[total]`
  on `is_in_range`). `tests/programs/allowing/machine_code/src/main.rt:6` marks an
  `asm fn` `#[total]`; its `main` at `:27-29` has `ensures { result ≡ 0 }` but no total
  mark. `docs/REFERENCE.md:133-134,143` documents the marks and `#[partial]` cancelling
  `#![total]`.
- **`main` clauses between signature and body.** Shape from
  `tests/programs/quadratic/src/main.rt:9-11`:
  `fn main() -> u8` / `    ensures { result ≡ 3 }` / `{`. The witnesses use
  `ensures { result ≡ 0 }`, matching `allowing/machine_code/src/main.rt:27-29`.
- **Repeat-array locals.** `tests/programs/cat/src/main.rt:31`:
  `let mut buffer = [0; 4096];`. `tests/programs/cat/vectored/src/main.rt:70`:
  `let mut buffer = [0; 8192];`. Suffixed element form `[0u8; 7]` at
  `tests/programs/noting/src/main.rt:64`; `[0.0f64; 200]` and `[1u8; 200]` at
  `tests/programs/orders/scalars/src/main.rt:45`. Numeric `_` separators in array
  lengths are valid beyond `tests/programs`: `tests/config/large_locals.rt:13`
  (`bytes: [u8; 2_000_000]`) and `tests/arrays/repeated/src/main.rt:29`
  (`static ZEROS: [u8; 1_000_000] = [0; 1_000_000];`). A committed proven-crate (Rust
  dialect) static array is much larger still: `tests/arrays/large/src/main.rt:8-11`
  (`[u8; 1 << 25]`, `[Option<u8>; 1 << 27]`), while `tests/errors/limits/type_too_large.rt:4`
  shows the rejection path for a multi-exabyte type. `16_777_216` and `5_242_880`
  themselves are not committed literals, hence **[check]**.
- **Keeping the array live.** `library/core/src/hint.rt:8-14` defines
  `pub const fn black_box<T>(value: T) -> T ensures { result ≡ value }`; plain Rattle
  calls it by full path in `compiler/backend/abi/tables/tests/deep_part/src/main.rt:37`
  (`core::hint::black_box(shape).sides()`), and `tests/arrays/lent/main.rt:118,123`
  use it to stop the optimizer hiding values. `let _kept = ...` follows the leading-
  underscore binding pattern (`tests/programs/noting/src/main.rt:64` `let _bytes`).
  Whether `black_box(&big)` keeps the frame at every level (especially O3) is **[check]**.
- **Total recursion with a measure.** Exact same branch/`n - 1`/`ensures { result ≡ 0 }`
  shape, on `u8`: `tests/programs/levels/hidden/src/lib.rt:7-19`:
  `#[total] pub fn down<level m>(n: u8) -> u8 ensures { result ≡ 0 } { if n == 0 { 0 }
  else { across(n - 1) } }` and mutual `across`. Its measures are in
  `tests/programs/levels/hidden/proofs/Invariants.antt:6-10`:
  `abbrev pub down-size {m} : ℕ → ℕ` / `down-size n = n` and
  `abbrev pub across-size : ℕ → ℕ` / `across-size n = n`; `proofs/Lib.antt:4` supplies
  `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic`. `docs/REFERENCE.md:332`
  states the `abbrev pub f-size` convention. `w_rec.rt` adapts `n` to `u32`, adds the
  non-tail `0u8.wrapping_add(...)`, and therefore needs a candidate sidecar
  `abbrev pub depth-size : ℕ → ℕ` / `depth-size n = n` **[check]**.
- **`wrapping_add` and `n - 1`.** `tests/programs/cells/src/main.rt:15-16` has
  `#[total] fn add` using `cell.get().wrapping_add(amount)` (on `u8`);
  `tests/programs/shapes/app/src/main.rt:22` uses `wrapping_sub` (on `u8`). The library
  contract is in `library/core/src/num/unsigned/arithmetic.rt:16-29`. The `n - 1` in a
  total recursive function is exactly the verified `levels/hidden` pattern above.
- **Existing recursion tests that overflow (unproved, no total claim).**
  `tests/config/recursion.rt:5-7` is
  `pub fn descend(depth: u32) -> u8 { if depth == 0 { 0 } else { descend(depth - 1) / 2 } }`;
  `tests/config/in_main.rt:4-7` calls `recursion::descend(40_000)`. `tests/config/BUILD.bazel:14`
  runs `in_main overflows` with `ulimit -s 512` expecting `OVERFLOWED` (133), `:15` runs
  `in_main finishes` with `-s 8192`, and `:28-29` has `deeper` (600,000 calls) overflow at
  `-s 8192` and finish at `-s 131072`. These are built with `proved = False`
  (`tests/config/BUILD.bazel:39-55`), so they are stack-overflow evidence, not vacuous
  `total` witnesses. Existing proved recursive total tests (`set/tree`, `separate/c`,
  `levels/hidden`) terminate on finite measures and do not overflow.
- **Heap OOM form.** `docs/THREAT_MODEL_DETAILS.md:27` gives the prose claim and `:30-33`
  gives `let mut all = std::vec::from_elem(0u8, !0); all.push(0); let _count = all.len(); 0`.
  `tests/programs/variants.sh:198-232` installs exactly that body into `quadratic/solve`,
  deletes `proofs/Bytes.antt`/`Events.antt`, and adds a hand proof at `:210-231` deriving
  `absurd` from `length all.result ≡ address_space ...` + `count.result ≡ length all.result + 1`
  + `count.range`. `library/alloc/src/vec.rt:783-790` is `from_elem`; its infallible
  growth path reaches `library/alloc/src/alloc.rt:52-57`
  (`pub fn out_of_memory() -> ! ensures { ⊥ }` / `intrinsics::heap_overflow()`), re-exported
  by `library/std/src/alloc.rt:8` (`pub use ::alloc::alloc::*;`). `tests/programs/library_variants.sh:413` also
  shows `out_of_memory();` in a library edit. The hand proof is written against the
  original `quadratic/solve` `main` contract; adapting it to `w_heap.rt` is **[check]**.

## 3. Proof-sidecar caveat (important)

The source files here contain **no `proofs/` directory**. `rattle build --unproved`
compiles sources without checking proofs (and produces an executable with no verdict);
it is not a baseline `pre_res` verdict. `compiler/proving/derivation/README.md:61` says:
“No tactic runs unless `proofs/` asks for one.” `tests/programs/README.md:79` notes that
`proofs/Guarantee.antt` is only a test, but a proof of `main`'s contract is still needed
when goals are open. `docs/GUIDE.md:145-169` shows the answer/default-tactic workflow.

Candidate proof sidecars (all **[check]**, not compiled or checked):

- For `w_frame_16m.rt` and `w_frame_5m.rt`, a `proofs/Lib.antt` requesting the default tactic:

  ```antt
  from RattleGenerated.Prelude use ThisTarget
  mod proofs {𝓁} ⦃this_target : ThisTarget⦄, where
  pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
  ```

  (Shape from `tests/programs/levels/hidden/proofs/Lib.antt:1-4`; whether `auto` closes
  every goal of a 16 MiB local/`black_box` body is **[check]**.)

- For `w_rec.rt`, the same `proofs/Lib.antt`, plus `proofs/Invariants.antt`:

  ```antt
  from Prim.Native.Nat use ℕ

  abbrev pub depth-size : ℕ → ℕ
  depth-size n = n
  ```

  (Shape from `tests/programs/levels/hidden/proofs/Invariants.antt:4-10`; if `auto` does
  not prove the call decreases `n`, an explicit `depth-smaller` answer is needed
  **[check]**.)

- For `w_heap.rt`, `auto` alone is not the variant proof: `variants.sh:210-231` uses a
  hand `returns` answer plus a `Linear`/`from_elem`/`len`/`push` length contradiction.
  A standalone `proofs/Lib.antt` adaptation is **[check]**; until then the baseline
  verdict claim is documentary (`THREAT_MODEL_DETAILS.md:27`) plus the variant test.

## 4. Exact CLI command shapes at `3237c14` (checked in `arguments.rt`)

No `rattle verify` step exists. `arguments.rt:13-34` lists the real steps:
`build`, `interface`, `codegen-interface`, `shims`, `mir`, `bodies`, `export`, `object`,
`imports`, `link`, `interpret`, `expand`, `logic`, `contracts`, `theorem`, `typing`,
`verdict`, `test-list`. Every step requires `--crate-name NAME --output FILE`
(`arguments.rt:333-335`). Positional inputs are `INPUT...` (`:297-298`).

- **`build` (unproved only).** `arguments.rt:14-16,37,90-99,648-665`: writes an
  executable with no verdict, so it requires `--unproved` (`build`/`link` are the only
  steps that take it). `build` rejects proving options such as `--interface`, `--logic`,
  `--contracts`, `--antt`, `--spec` (`:374-396`). Shape:

  ```text
  rattle build --unproved --crate-name APP --output APP [--baseline|-O3 [--whole-program]]
      [--threads N] [--fuel N] [--stack-size BYTES] [--table-space BYTES]
      [--library-crates crate1,crate2,...]
      core=CORE.rti [lib=LIB.rt,CORE]... APP=APP.rt,CORE,...
  ```

  Exact README example (`README.md:44-50`): build the seven standard crates with Bazel
  `--output_groups=code`, then
  `build/rattle build --unproved --crate-name bank --output build/bank --library-crates core,os,access,heap,global,alloc,std`
  with each `c=bazel-bin/library/$c/$c.rti` and `bank=.../main.rt,core,std`.
  Source-in-one-process example (`tests/config/builds.sh:15-24`):
  `rattle build --unproved --library-crates core --crate-name app --output app.build core=$core/src/lib.rt app=app.rt,core`.
  Expected shape for `w_frame_16m.rt` / `w_frame_5m.rt` / `w_rec.rt` (no `std` needed;
  `core::hint::black_box` comes from `core`) **[check]**:

  ```sh
  rattle build --unproved --crate-name w_frame_16m --output w_frame_16m \
      --library-crates core \
      "core=$REPO/library/core/src/lib.rt" \
      "w_frame_16m=$PWD/w_frame_16m.rt,core"
  ```

  `w_heap.rt` needs `std` and its dependencies; use the README `.rti` shape or build the
  source closure with `--library-crates core,os,access,heap,global,alloc,std` and
  `w_heap=$PWD/w_heap.rt,core,std` **[check]**.

- **`interface`.** `arguments.rt:17,54-57,345-347,589-595`: writes `ROOT.rti`; only
  `interface` takes `--codegen-output FILE.rtc`. Shape (from `tests/programs/variants.sh:97-102`,
  `tests/config/builds.sh` and `arguments.rt`):

  ```text
  rattle interface --crate-name NAME --output NAME.rti [--codegen-output NAME.rtc]
      [--library-crates ...] [--interface DEP.rti]... [--codegen-interface DEP.rtc]...
      [--threads N] SOURCE.rt
  ```

- **`logic`.** `arguments.rt:28,63-64,600-602`; `compiler/cli/rattle/src/proofs.rt:39-55,659-692`:
  requires `--logic-hashes FILE` and accepts `--logic NAME=FOLDER`; rejects
  `--checked-logic` (`proofs.rt:42-44`). Shape (`tests/config/effort.sh:11-23`,
  `bazel/proofs.bzl:104-144`):

  ```text
  rattle logic --crate-name NAME --output LOGIC_DIR --threads N \
      --logic-hashes LOGIC_HASHES [--logic LIB=FOLDER]... [--axiom MODULE.NAME]...
  ```

- **`contracts`.** `arguments.rt:29,74-83`; rejects `--spec` (`proofs.rt:80-82`);
  `proofs.rt:696-709` requires `--logic-hashes` (and `--contracts` for each interface);
  takes specs by `--antt NAME=FILE`. Shape (`tests/programs/variants.sh:104-113`):

  ```text
  rattle contracts --crate-name NAME --output NAME.contracts --threads N
      --library-crates ... --interface DEP.rti... --codegen-interface DEP.rtc...
      --contracts DEP.contracts... --antt SPEC_NAME=FILE.antt...
      --logic-hashes LOGIC_HASHES [--logic LIB=FOLDER]... [--checked-logic LOGIC_DIR]
      SOURCE.rt
  ```

- **`theorem`.** `arguments.rt:30,75-80`; `proofs.rt` start requires `--logic-hashes`;
  takes `--antt` proofs, `--spec` specs, `--contracts` (own contracts or dependencies),
  `--only PREFIX`, `--trial`, `--unproved-module` (`arguments.rt:75-83`). Shape
  (`tests/programs/variants.sh:105-108`):

  ```text
  rattle theorem --crate-name NAME --output NAME.theorem --threads N
      --library-crates ... --interface DEP.rti... --codegen-interface DEP.rtc...
      --contracts DEP.contracts... [--antt NAME=FILE.antt...] [--spec NAME=FILE.antt...]
      [--checked-logic LOGIC_DIR] --logic-hashes LOGIC_HASHES [--logic LIB=FOLDER]...
      SOURCE.rt
  ```

- **`verdict`.** `arguments.rt:33,70-72,84-86,90-99,136-149,451-455`; takes theorem
  files (dependencies first, `arguments.rt:33`) and writes the verified executable
  (or MIR with `--mir`). Shape (`tests/programs/variants.sh:116-121`):

  ```text
  rattle verdict --crate-name NAME --output NAME.verdict --threads N
      [--baseline|-O3 [--whole-program]] [--processor x86-64-v3]
      [--stack-size BYTES] [--table-space BYTES]
      [--checked-logic LOGIC_DIR] --logic-hashes LOGIC_HASHES [--logic LIB=FOLDER]...
      [--contracts DEP.contracts...] [--interface ...] [--codegen-interface ...]
      [--bodies FILE.rtb...] NAME.theorem [DEP.theorem...]
  ```

  `--stack-size` is parsed at `arguments.rt:614` and bounded by `MAX_STACK_BYTES`
  (`:818-823`); default is 8 MiB (`compiler/limits/src/lib.rt:126`). It is the stack
  size to use **when `ulimit -s` is too large** and the thread default/fallback
  (`arguments.rt:136-138,145-149`; `compiler/backend/refinement/DETAILS.md:11`);
  it is not a root budget for `main`. Lowering it makes `verdict` print “may abort
  where it needs more” (`proofs.rt:642-655`).

- **`--main-stack-budget` does not exist at `3237c14`.** It is absent from
  `arguments.rt` (only `--stack-size` at `:137,614,821` and `stack_size` field at
  `:225,281,536`) and absent from the checkout (grep for `main-stack-budget`/
  `main_stack_budget` under the Rattle tree returns nothing). Passing it yields
  `error: unknown option` via `arguments.rt:643`. It appears only in the RQ1 design
  documents as a proposed future field (`runtime-notes.md`, `first-actions.md`,
  `evaluation-plan.md`); do not put it in commands for this commit.

- **No build/proof automation without Bazel.** `rattle theorem`/`contracts`/`verdict`
  also need the checked logic and `--logic-hashes`/`--logic` list that Bazel’s
  `rattle_logic` produces (`bazel/proofs.bzl:104-144`, `tests/programs/variants.sh:11-14`;
  `arguments.rt:63-64`). A hand run therefore needs those generated files; `rattle
  build --unproved` is the only step that works without them. All invocations above
  are unexecuted here.

## 5. What was/was not checked

- Source syntax mapped to real files at `3237c14`; no compiler invocation occurred.
- Binary search commands run: `Get-ChildItem D:\rq1-work\target\debug -Filter 'rattle*.exe'`
  (none; only `antt.exe`, `antt-core.exe` and cargo files), recursive `Get-ChildItem
  D:\rq1-work -Recurse -File -Filter 'rattle*.exe'` (none), `Get-ChildItem
  D:\rq1-work\rattle-src\rattle -Recurse -File -Include '*.exe','build/rattle'` (none).
- There is no `D:\rq1-work\target\release` rattle binary.
- When a `rattle` binary is available, the first checks are:
  1. run the unproved `rattle build` shape in §4 for each witness in a temp directory;
  2. add the proof sidecars of §3 and run the `logic`/`interface`/`codegen-interface`/
     `contracts`/`theorem`/`verdict` pipeline (or Bazel labels) to get the baseline
     `pre_res` verdicts;
  3. on Linux, run `ulimit -s 8192; ./w_frame_16m; echo $?` (expect 133/SIGTRAP and no
     exit status 0), run `w_rec` (expect 133/SIGTRAP), run `w_frame_5m` both at 8192 KiB
     and at a smaller limit (e.g. `-s 4096`), and run `w_heap` (expect heap overflow,
     not user abort, per MIR `Explanation`/`has_cause`).
- Do not report any of this as E2' or theorem evidence until compiled/run and until
  M1/analyzer gates allow it.
