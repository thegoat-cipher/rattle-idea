# RQ1 witness reproduction — source verification and candidate pack (2026-12-23)

Status: source-verification pass only. **No witness was compiled, proved, or run.**
M1 is not green (`m1-status.md`); these are candidate witnesses and `[check]` mappings,
not E2' results.

## 0. Result summary

- **No prebuilt `rattle` binary exists in the work area, and the compiler was not
  built** (mission constraint). `D:\rq1-work\target\debug` contains `antt.exe` and
  `antt-core.exe`; there is no `rattle*.exe` under `target`, no `D:\rq1-work\target\release`,
  no `build/rattle`, and no `*.exe` in the Rattle source checkout.
- Four candidate sources and a mapping README were written under `witnesses/`:
  `w_frame_16m.rt`, `w_frame_5m.rt`, `w_rec.rt`, `w_heap.rt`, `README.md`.
- Surface syntax was checked against the commit `3237c14` checkout and the git store
  (`C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git`, `HEAD =
  3237c1496bb7566637d2bacf51c67d8c984d4e56`, committed 2026-12-17). Existing files were
  not edited.
- All expected baseline verdicts, abort kinds, RQ1 verdicts, and proof sidecars are
  **[check]**. The main new facts that change the notes/plan are:
  1. **`--main-stack-budget` does not exist at `3237c14`**; only `--stack-size` exists,
     and it is the fallback/thread default, not a root budget.
  2. A `#[total]`/`ensures` main needs proof answers/a default-tactic sidecar; no tactic
     runs unless `proofs/` asks for one. `rattle build --unproved` is not a baseline
     verdict.
  3. The commit has **unproved deliberate stack-overflow tests** in `tests/config`
     (`in_main.rt`, `deeper.rt`, recursive `recursion.rt`), and a **1 MiB local literal**
     in `tests/language/futures/stack/large_buffer.rt`; the "largest local is 8 KiB"
     statement is true only for `tests/programs` (and examples).
  4. A verified `#[total]` recursion + measure pattern exists at
     `tests/programs/levels/hidden/src/lib.rt:7-19` and
     `tests/programs/levels/hidden/proofs/Invariants.antt:6-10`; `wrapping_add` and
     underscore literals are verified in committed tests/programs.
  5. `w_frame_5m` is environment/frame dependent; it is not categorically a rejection
     at `B = 8 MiB` if `φ(main) ≤ 8 MiB`.

## 1. Binary check and compile/run status

Commands run (PowerShell, read-only):

```powershell
Get-ChildItem D:\rq1-work\target\debug -Filter 'rattle*.exe' -ErrorAction SilentlyContinue
Get-ChildItem D:\rq1-work -Recurse -File -Filter 'rattle*.exe' -ErrorAction SilentlyContinue
Get-ChildItem D:\rq1-work\rattle-src\rattle -Recurse -File -Include '*.exe','build/rattle' -ErrorAction SilentlyContinue
```

Results: none for `rattle`; only

```text
D:\rq1-work\target\debug\antt-core.exe   17028247
D:\rq1-work\target\debug\antt.exe       123121078
```

plus Cargo metadata files (`antt-core.d`, `antt.d`, `libantt_core.rlib`). No verification
build/run was attempted. The commands that should be run when a binary exists are in
`witnesses/README.md` §4–§5 and summarized in §5 below.

## 2. Surface syntax verified at `3237c14`

### 2.1 Marks and `main` contracts

`tests/programs/operations/src/main.rt:6-12` (crate default `#![total]`, `main` has an
`ensures`, no function-level mark):

```rattle
#![total]

use core::operations::{addr, load, store, with_addr};

fn main() -> u8
    ensures { result ≡ 7 }
```

`tests/programs/quadratic/src/main.rt:8-11` (function-level `#[total]` immediately before
`fn main`, clause between signature and body):

```rattle
#[total]
fn main() -> u8
    ensures { result ≡ 3 }
{
```

`tests/programs/allowing/machine_code/src/main.rt:6,27-31`: line 6 is `#[total] asm fn same`;
`main` at 27–31 is

```rattle
fn main() -> u8
    ensures { result ≡ 0 }
{
    limited(listed(0))
}
```

so this is an anchor for a `main` with `ensures { result ≡ 0 }`, **not** for a total
`main`. For `#[never_panics]` on `main`, see `tests/programs/quadratic/solve/src/main.rt:41-42`
(`#[never_panics]`), with crate `#![never_panics]` at `:6` and `#[total]` on
`is_in_range` at `:12`. `docs/REFERENCE.md:133-134` defines `#[never_panics]` and
`#[total]`; `:143` says `#[partial]` cancels `#![total]` even on `main`; `:147` says
“No contract rules out running out of stack. A limit can rule out the heap's abort, for
code that uses the `try_` methods ...”.

### 2.2 Local arrays and numeric separators

Verified syntax in `tests/programs`:

- `tests/programs/cat/src/main.rt:31`: `let mut buffer = [0; 4096];`
- `tests/programs/cat/vectored/src/main.rt:70`: `let mut buffer = [0; 8192];`
- `tests/programs/noting/src/main.rt:64`: `let _bytes = Box::new([0u8; 7]);` (suffixed
  element type in repeat expression)
- `tests/programs/orders/scalars/src/main.rt:45`:
  `let (zeros, mut others, mut bytes) = ([0.0f64; 200], [0.0f64; 200], [1u8; 200]);`
- `tests/programs/linux/sockets/src/main.rt:47,58,75,88-89`: `[UNWRITTEN; 128]`,
  `[UNWRITTEN; 8]`; types `[u8; 128]`, `[u8; 4]` at `:23,28`.
- `tests/programs/assembly/avx512_instructions/src/main.rt:23`: numeric literal with
  `_` separators in an `ensures` (`0x5377_9467_3df2_5bf3`), not an array length.

Scan results (important scope corrections):

- **`tests/programs`**: largest committed local repeat-array literal is 8 KiB at
  `cat/vectored/src/main.rt:70`; largest local array declaration otherwise `[0; 4096]`
  (`cat/src/main.rt:31`, `cp/src/main.rt:57`, `cp/named/src/main.rt:46`,
  `save/src/main.rt:16`); largest fixed local/test arrays are 200 elements
  (`orders/scalars`) and 100 elements (`assembly/avx512_copies`). No multi-megabyte local
  array and no `_` separator in an array length in `tests/programs`.
- **All `tests/`** (not only `tests/programs`):
  - `tests/language/futures/stack/large_buffer.rt:46,69`:
    `let mut buffer = [outer; 1048576];` — **1 MiB local literal** (u8 repeated from
    `outer`), with `[seed; 131072]` at `:92`. This file is built with `proved = False`
    (`tests/language/futures/stack/BUILD.bazel:13`) and has no proof/contracts, so it is
    not a proved test; it still verifies that a 1 MiB local literal parses/compiles at
    this commit (caveat: those tests may not all run in a proof build).
  - `tests/arrays/lent/main.rt:122,128,154`: by-value parameter type `[u8; 100_000]`
    and call literal `[7; 100_000]` (Rust dialect, `proved = False` in
    `tests/arrays/lent/BUILD.bazel:13`).
  - `tests/language/futures/stack/dyn_call.rt:60` and `wide_integer.rt:47`:
    `[outer; 65536]` locals (`proved = False`).
  - `tests/config/large_locals.rt:13`: `bytes: [u8; 2_000_000],` inside struct `Large`;
    `#[thread_local] static LARGE: Large;` at `:17-18`; comment at `:4` says “Its thread
    locals take about 2 MB.” This is TLS/startup storage, **not** a local stack frame;
    `tests/config/BUILD.bazel:27` runs `large_locals come_on_top` with `-s 1024`
    expecting exit 2.
  - `tests/arrays/repeated/src/main.rt:24-25,29`: `[value; 50_000]`, static
    `[0; 1_000_000]` (proved crate; statics, not locals).
  - `tests/arrays/large/src/main.rt:8-11`: static arrays `[u8; 1 << 25]` and
    `[Option<u8>; 1 << 27]` (Rust dialect; statics, not locals).
  - `tests/errors/limits/type_too_large.rt:4` rejects `[[u64; 4_000_000_000]; 4_000_000_000]`
    as “type that is too large, nests too deeply or holds too many others”; so 16 MiB is
    far below the rejection scale, while the 16 MiB/5 MiB literals themselves remain
    **[check]**.
- **`examples/`**: largest numeric repeat-array literal found is `[0; 4096]` at
  `examples/exprc/cli/src/main.rt:42` and `examples/ray_tracer/claim/src/main.rt:47`.
- Underscore array lengths are valid in committed tests outside `tests/programs`:
  `tests/config/large_locals.rt:13` (`[u8; 2_000_000]`),
  `tests/arrays/repeated/src/main.rt:24,29` (`[u8; 50_000]`, `[u8; 1_000_000]`).
  This corrects the unqualified sentence in `witness-notes.md:11`.

Keeping a local live: `library/core/src/hint.rt:8-14` defines

```rattle
#[inline]
pub const fn black_box<T>(value: T) -> T
    ensures { result ≡ value }
{
    intrinsics::black_box(value)
}
```

Plain Rattle uses the full path at
`compiler/backend/abi/tables/tests/deep_part/src/main.rt:37`:
`core::hint::black_box(shape).sides()`; `tests/arrays/lent/main.rt:118,123,129`
uses it to hide values from the optimizer. `let _kept = core::hint::black_box(&big);`
follows `let _bytes` naming at `tests/programs/noting/src/main.rt:64`. Whether this
keeps the `reserve for_frame` in Dev/baseline/O3 is **[check]**.

### 2.3 Total recursion, `wrapping_add`, and measures

`tests/programs/levels/hidden/src/lib.rt:7-19` is a verified total recursive pattern
with `ensures { result ≡ 0 }` and `n - 1`:

```rattle
#[total]
pub fn down<level m>(n: u8) -> u8
    ensures { result ≡ 0 }
{
    if n == 0 { 0 } else { across(n - 1) }
}

#[total]
fn across(n: u8) -> u8
    ensures { result ≡ 0 }
{
    if n == 0 { 0 } else { down::<0>(n - 1) }
}
```

Its `tests/programs/levels/hidden/proofs/Invariants.antt:6-10` gives the measures;
`:4` of `proofs/Lib.antt` asks the default tactic:

```antt
from Prim.Native.Nat use ℕ

abbrev pub down-size {m} : ℕ → ℕ
down-size n = n

abbrev pub across-size : ℕ → ℕ
across-size n = n
```

```antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

`w_rec.rt` adapts this with `n: u32`, one non-mutual function, non-tail
`0u8.wrapping_add(depth(n - 1))`, and call depth `10_000_000`. `wrapping_add` on `u8` is
used inside `#[total] fn add` at `tests/programs/cells/src/main.rt:15-16`; the contract
is `library/core/src/num/unsigned/arithmetic.rt:16-29`. Literal underscores are common
in tests (e.g. `tests/config/recursion.rt:7` `descend(40_000)`; array-length scans
above). `docs/REFERENCE.md:332` says a recursive `f` that must end gives a `f-size` in
`proofs/Invariants.antt`; `:421` gives the recursive-drop size example; `:527` warns that
at O3 a call just before a return may become a jump (tail-call frame loss). `w_rec`'s
add-after-call is deliberately non-tail, but exact O3 behavior is **[check]**.

Other recursion anchors checked:

- `tests/programs/queue/app/src/main.rt:23-33`: direct recursion `rightmost(right)`;
  crate/main are `#[never_panics]` (`:7,54-58`), **not** total.
- `tests/programs/queue/tree/src/lib.rt:21-42`: `visit` spawns recursively; crate
  `#![never_panics]` at `:6`; no total claim; `proofs/Invariants.antt` has no size
  measure for it (it is a `never_panics` parallel scan).
- `tests/programs/set/tree/src/lib.rt:33-56,59-78`: `insert`/`contains` call
  `insert_below`/`is_below`; measures at `proofs/Invariants.antt:9-19`. In the git store
  this path is mode `120000` (symlink target
  `../../../../../third_party/verus/tests/programs/set/tree/src/lib.rt`).
- `tests/programs/vec/vec/src/lib.rt` is also mode `120000` in git store (target
  `../../../../../third_party/nomicon/tests/programs/vec/vec/src/lib.rt`); `Vec::push`
  at `:40-54` uses heap allocation, not stack recursion.
- `tests/programs/separate/c/src/main.rt:4-5,10-15,26-32,42-48`: cross-crate cycle
  `Tree::score -> b::Pair::score -> a::score -> Tree::score`; total; sizes at
  `tests/programs/separate/c/proofs/Invariants.antt:11-19`.
- Non-total recursion tests (actual stack-overflow stress) are in `tests/config`:
  `recursion.rt:5-7` is
  `pub fn descend(depth: u32) -> u8 { if depth == 0 { 0 } else { descend(depth - 1) / 2 } }`;
  `in_main.rt:4-7` calls `recursion::descend(40_000)`. `tests/config/BUILD.bazel:14`
  runs `in_main overflows` under `ulimit -s 512` with `OVERFLOWED` (133);
  `:15` runs `in_main finishes` under `-s 8192`; `:28-29` runs `deeper`
  (`deeper.rt:11-12`, 600,000 calls) overflowing at `-s 8192` and finishing at `-s 131072`. These tests are built with
  `proved = False` (`tests/config/BUILD.bazel:39-55`), so they show stack-overflow
  behavior but are not vacuous `total` verdicts.
- `tests/programs/endless/src/main.rt:8-32`: `serve` loops forever; a total-main
  variant fails per `tests/programs/variants.sh:290-298`.

### 2.4 Heap-abort form

`docs/THREAT_MODEL_DETAILS.md:27` states that a body which always runs out of memory
“meets any `ensures`, even as `#[total]`”, and `:30-33` gives:

```rattle
let mut all = std::vec::from_elem(0u8, !0);
all.push(0);
let _count = all.len();
0
```

`tests/programs/variants.sh:198-232` installs exactly those lines into `quadratic/solve`
(removing `proofs/Bytes.antt` and `Events.antt`), and writes a hand proof in
`proofs/Lib.antt` at `:210-231`: it extracts `known.from_elem-all`, `known.len-_count`,
derives `length all.result ≡ address_space known.target - 1 - 0 = all.ensures.len` and
`count.result ≡ length all.result + 1`, gets `count.range`, and closes with
`absurd (omega only (full, more, fits))`. Note the installed claim is `#[never_panics]`
(the `sed` at `:202` selects `quadratic/solve/src/main.rt:41`, whose mark is
`#[never_panics]`; see `:41-48`), not `#[total]`. The `#[total]` variant is prose-only in
`THREAT_MODEL_DETAILS.md:27` and **[check]**.

Library anchors: `library/alloc/src/vec.rt:783-790` defines
`pub fn from_elem<T: Clone + Drop>(value: T, len: usize) -> Vec<T>` with
`ensures len { length result ≡ len }`; `library/alloc/src/alloc.rt:51-57` defines
`#[inline(never)] pub fn out_of_memory() -> ! ensures { ⊥ }` whose body is
`intrinsics::heap_overflow()`; `library/std/src/alloc.rt:8` re-exports
`::alloc::alloc::*`. `tests/programs/library_variants.sh:413` shows `out_of_memory();`
as an edit in that library test (the line cited as `library_variants.sh:413` in
`witness-notes.md`; it is not `variants.sh`). No standalone test source uses
`from_elem(0u8, !0)`; the only committed use is generated by `variants.sh:204`.

## 3. Candidate witness pack

Files written (new):

- `witnesses/w_frame_16m.rt` — `#[total] main`, `ensures result ≡ 0`, local
  `[0u8; 16_777_216]`, kept live via `core::hint::black_box(&big)`.
- `witnesses/w_frame_5m.rt` — same with `[0u8; 5_242_880]` (5 MiB).
- `witnesses/w_rec.rt` — `#[total] depth(n: u32) -> u8` with non-tail
  `0u8.wrapping_add(depth(n - 1))` and `#[total] main` calling `depth(10_000_000)`.
- `witnesses/w_heap.rt` — `#[never_panics] main`, `ensures result ≡ 0`, exact
  `from_elem(0u8, !0)` body from `THREAT_MODEL_DETAILS.md:30-33`.
- `witnesses/README.md` — full mapping and CLI shapes.

Expected baseline/abort/RQ1 mapping (all **[check]**):

| File | Baseline `pre_res` | Abort kind | RQ1 at `B = 8 MiB` | Class/ledger |
|---|---|---|---|---|
| `w_frame_16m.rt` | accepted, vacuous `total` (needs proof sidecar) | `stack_overflow` at entry frame check (SIGTRAP/133 expected) | reject: `B < φ(main)`; `B_min > 8 MiB` | `W-frame` |
| `w_frame_5m.rt` | accepted, vacuous `total` (needs proof sidecar) | `stack_overflow` iff compiled frame > effective stack; `THREAT_MODEL_DETAILS.md:23` empirical 5 MB overflow, build/limit unspecified | reject only if `φ(main) > 8 MiB`; otherwise accepted at 8 MiB with `B_min ≈ φ` (not a teeth witness at 8 MiB) | `W-frame` |
| `w_rec.rt` | accepted, vacuous `total` (needs measure + proof sidecar) | `stack_overflow` on recursive call chain | reject: recursive weight sum > `B`; symbolic side condition / `B_min > 8 MiB` | `W-rec` |
| `w_heap.rt` | accepted, vacuous non-panic verdict (hand proof sidecar) | `heap_overflow` via `from_elem`/`out_of_memory` | retained: stack judgment does not close heap abort; ledger residual | `R-heap` / OPEN residual; not an RQ1 success/failure |

`witnesses/README.md` §3 records the proof-sidecar caveat and §4 gives the exact
`rattle` step shapes. Key syntax corrections visible in the candidate files:

- `w_frame_5m` uses `5_242_880` (5 × 1024² bytes); `THREAT_MODEL_DETAILS.md:23` says
  “5 MB” without pinning 5,000,000 vs 5 MiB. The exact value is a `[check]`.
- `w_heap` uses `#[never_panics]` to match `variants.sh`; changing to `#[total]` is
  allowed by the prose at `THREAT_MODEL_DETAILS.md:27` but unverified and **[check]**.
- The candidate files intentionally do **not** include `proofs/`; without a sidecar a
  baseline `pre_res` verdict is not established.

## 4. CLI command shapes checked in `arguments.rt`

Full shapes are in `witnesses/README.md` §4; the decisive facts:

- Steps are `build`, `interface`, `codegen-interface`, `shims`, `mir`, `bodies`,
  `export`, `object`, `imports`, `link`, `interpret`, `expand`, `logic`, `contracts`,
  `theorem`, `typing`, `verdict`, `test-list` (`compiler/cli/src/arguments.rt:13-34`);
  there is **no `rattle verify`**.
- Every step requires `--crate-name NAME --output FILE` (`arguments.rt:333-335`).
- `build` and `link` write executables with no verdict and require `--unproved`
  (`arguments.rt:37,648-665`); `build` refuses proof options (`:374-396`). `build` takes
  `NAME=ROOT[,DEPENDENCY]...` positional crate specs (`:14-16`; `README.md:44-50`;
  `tests/config/builds.sh:15-24`).
- `interface` writes `.rti`; `--codegen-output` is interface-only (`:17,345-347,589-595`).
- `logic` requires `--logic-hashes FILE`, accepts `--logic NAME=FOLDER`, rejects
  `--checked-logic` (`proofs.rt:39-55,659-692`; shape `tests/config/effort.sh:11-23`).
- `contracts` rejects `--spec` and takes `--antt NAME=FILE` (`proofs.rt:80-82,88-113`);
  `contracts`/`theorem`/`verdict` need the logic hashes (`proofs.rt:661-663,696-709`).
- `theorem` takes `--antt`, `--spec`, `--contracts`, `--only`, `--trial`,
  `--unproved-module` (`arguments.rt:30,75-83`; `variants.sh:105-113`).
- `verdict` takes theorem files and writes the verified executable (or `--mir` MIR)
  (`arguments.rt:33,70-72,451-455`; `variants.sh:116-121`). `--stack-size BYTES`
  (`arguments.rt:137,614,818-823`; default 8 MiB at `compiler/limits/src/lib.rt:126`) is
  the stack size to use when `ulimit -s` is too large and the thread default/fallback
  (`arguments.rt:136-149`; `compiler/backend/refinement/DETAILS.md:11`), **not** the
  root budget.
- **`--main-stack-budget` is absent** from `arguments.rt` and the Rattle tree at
  `3237c14`; an unknown option error comes from `arguments.rt:643`. It is a proposed
  future design field in `runtime-notes.md`, `first-actions.md`, `evaluation-plan.md`.
  To lower `main`'s usable stack on Linux for the baseline executable, use
  `ulimit -s`; do not pass `--main-stack-budget` to this compiler.
- `verdict` warns when `--stack-size` or `--table-space` is below default
  (`proofs.rt:642-655`); E2' `B = 8 MiB` corresponds to the Linux main stack limit /
  `ulimit -s 8192` and the RQ1 budget, not a `--main-stack-budget` flag at this commit.

## 5. Commands for the eventual reproduction run

1. With a `rattle` binary and `REPO` pointing at the commit source:
   - `w_frame_16m`/`w_frame_5m`/`w_rec` unproved build shape (from
     `tests/config/builds.sh:15-24`):
     `rattle build --unproved --crate-name w_frame_16m --output w_frame_16m
     --library-crates core "core=$REPO/library/core/src/lib.rt"
     "w_frame_16m=$PWD/w_frame_16m.rt,core"`.
   - `w_heap`: use the seven-std-crate `.rti` layout from `README.md:44-50` (`core`, `os`,
     `access`, `heap`, `global`, `alloc`, `std`), with `w_heap=.../w_heap.rt,core,std`.
2. Add candidate proof sidecars (§3 of `witnesses/README.md`), run `interface` /
   `codegen-interface` / `logic` / `contracts` / `theorem` / `verdict` (or the equivalent
   Bazel labels) to establish baseline `pre_res` verdicts; `--unproved` builds are not
   verdicts.
3. On Linux:
   - `ulimit -s 8192; ./w_frame_16m; echo $?` — expect SIGTRAP/status 133 (or record
     `Explanation`/`has_cause` = `stack_overflow`), never exit 0.
   - `./w_rec` — expect SIGTRAP/status 133 from the recursive chain; inspect MIR/trace
     for `stack_overflow` rather than relying on wait status.
   - `./w_frame_5m` — run at `ulimit -s 8192` and at `ulimit -s 4096`; record both; only
     a `φ(main) > 8 MiB` result is a teeth rejection at the default budget.
   - `./w_heap` — expect heap overflow (`heap_overflow`), not user abort; verify via MIR
     `Explanation`/instrumentation rather than signal alone.
4. Do not count these as E2' results until M1/analyzer gates allow it.

## 6. Witness-notes corrections list (file owned by another agent; not edited)

Keyed to `witness-notes.md` line numbers (2026-12-23 version read). These are
corrections/clarifications for the owner to apply; none changes the main existence
argument.

1. **Line 7 / line 8 anchors (marks on `main`):**
   - `allowing/machine_code/src/main.rt:6` is `#[total]` on **`asm fn same`**, not on
     `main`; `main` at `:27-31` has `ensures { result ≡ 0 }` but no total/
     never_panics mark. Keep it as the `ensures { result ≡ 0 }` anchor, not a total
     `main` anchor.
   - `quadratic/solve/src/main.rt:6,12,41`: `:6` is `#![never_panics]`, `:12` is
     `#[total]` on `is_in_range`, `:41` is `#[never_panics]` on `main`. The total
     function-level anchor at `quadratic/src/main.rt:8-10` is correct.
2. **Line 11 (numeric separators in array lengths):** the statement “no array length in
   `tests/programs` uses `_`” is true, but the implied repo-wide absence is false:
   `tests/config/large_locals.rt:13` (`[u8; 2_000_000]`),
   `tests/arrays/repeated/src/main.rt:24-25,29` (`[u8; 50_000]`, `[u8; 1_000_000]`,
   `[0; 1_000_000]`). Scope the claim to `tests/programs`. `[check]` remains for
   `16_777_216`/`5_242_880` as uncommitted lengths.
3. **Line 12 (heap anchors):** `library/alloc/src/vec.rt:783-790` and
   `library/alloc/src/alloc.rt:51-57` are the canonical files present; the
   `third_party/rust/alloc` copies are duplicates, not the only anchors.
   `library_variants.sh:413` is under `tests/programs/` (`tests/programs/library_variants.sh:413`);
   the `variants.sh:198-232` proof is for `#[never_panics]`, not `#[total]`; `#[total]`
   is only prose at `THREAT_MODEL_DETAILS.md:27` and is **[check]**.
4. **Line 56 (largest committed local / overflow tests):** “No test in
   `tests/programs`...” is true; repo-wide it needs qualification:
   - deliberate stack-overflow tests exist at `tests/config/recursion.rt:5-7`,
     `tests/config/in_main.rt:4-7`, `tests/config/deeper.rt:11-12`, with `_STACKS` cases at
     `tests/config/BUILD.bazel:14-15,28-30` and `proved = False` at `:39-55`; these
     are unproved baseline tests, not vacuous total proofs.
   - largest local literal outside `tests/programs` found in `tests/`:
     `tests/language/futures/stack/large_buffer.rt:46,69` (`[outer; 1048576]`, 1 MiB,
     `proved = False` per its `BUILD.bazel:13`); plus `tests/arrays/lent/main.rt:122,128,154`
     (`[u8; 100_000]` by-value param/literal, `proved = False`).
   - `tests/config/large_locals.rt:13,17-18` has a 2,000,000-byte array **field in a
     `#[thread_local] static`**, not a local stack frame; `tests/config/BUILD.bazel:27`
     tests it as startup/TLS storage (`come_on_top`, `-s 1024`, status 2).
   - examples: largest found is `[0; 4096]` (`examples/exprc/cli/src/main.rt:42`,
     `examples/ray_tracer/claim/src/main.rt:47`).
5. **Line 70 (“main with no calls proves `#[total]` without extra proof files”):**
   unsupported/likely wrong. `compiler/proving/derivation/README.md:61`: “No tactic runs
   unless `proofs/` asks for one.” A `proofs/Lib.antt` requesting the default tactic is
   used by `tests/programs/levels/hidden/proofs/Lib.antt:4` and
   `tests/programs/noting/proofs/Lib.antt:5`; `docs/GUIDE.md:145-169` documents the
   answer/default-tactic workflow. `rattle build --unproved` produces no verdict.
   Candidate proof sidecar for the frame witnesses is in `witnesses/README.md` §3
   (**[check]**). For keeping the array live, `core::hint::black_box(&big)` is anchored
   in `library/core/src/hint.rt:8-14` and plain-Rattle use at
   `compiler/backend/abi/tables/tests/deep_part/src/main.rt:37`; whether
   `big[0]` indexing or `black_box` proves/keeps frame at all levels is **[check]**.
6. **Line 95 (recursion variant `[check]`s):** syntax is now verified more fully:
   - total recursive `ensures result ≡ 0`, `if n == 0 { 0 } else { ... n - 1 ... }`
     pattern and measure files: `tests/programs/levels/hidden/src/lib.rt:7-19`,
     `proofs/Invariants.antt:6-10` (`abbrev pub down-size : ℕ → ℕ`, `down-size n = n`),
     `proofs/Lib.antt:4` (auto default tactic).
   - `0u8.wrapping_add` in a `#[total]` function: `tests/programs/cells/src/main.rt:15-16`;
     `wrapping_sub` at `shapes/app/src/main.rt:22`; contracts at
     `library/core/src/num/unsigned/arithmetic.rt:16-29`.
   - underscores in `u32` recursion argument verified by `tests/config/recursion.rt:7`
     (`40_000`), not only in array literals.
   - `depth-size` is likely `abbrev pub depth-size : ℕ → ℕ` / `depth-size n = n` (the
     `levels/hidden` pattern); whether `auto` proves the `n - 1 < n` call goal without
     an explicit `depth-smaller` answer remains **[check]**. The exact O3 tail-call/body
     behavior remains **[check]**.
7. **Lines 100–105 (recursion anchors):** no line errors found for `queue/app`,
   `queue/tree`, `set/tree`, `vec/vec`, `separate/c`, `endless`; note:
   - `queue/app/src/main.rt` `rightmost` recursion is in a `#![never_panics]` crate
     (`:7`), `main` is `#[never_panics]` (`:54-56`), not total; fine as “recursion” but
     not a total/measure witness.
   - `queue/tree/src/lib.rt:21-42` is likewise `#![never_panics]` (`:6`); its
     `proofs/Invariants.antt` has no termination size for `visit`; it is a parallel scan,
     not a proven-total recursive terminating example.
   - `set/tree/src/lib.rt` and `vec/vec/src/lib.rt` are symlinks in git at `3237c14`
     (`git ls-tree`: mode `120000`, targets `../../../../../third_party/verus/tests/programs/set/tree/src/lib.rt`
     and `../../../../../third_party/nomicon/tests/programs/vec/vec/src/lib.rt`); the
     working checkout materializes them as regular files, so line refs there are the
     resolved target's.
   - `variants.sh:290-298` total-main failure anchor for `endless` verified.
8. **Line 110 (`variants.sh` anchors/largest local):** `resize` at `variants.sh:371-376`
   and calls `resize 2048`, `resize 0`, `resize 8192` at `:460,463,466` verified; the
   “largest committed literal 8 KiB” needs the `tests/programs` scope per correction 4.
   The `cp` edit at `variants.sh:390` is a separate 4096→2048 edit, not `resize`.
9. **Line 68 / plan-facing CLI correction (not a witness-notes anchor but critical for
   reproduction):** at `3237c14` there is no `--main-stack-budget`; only `--stack-size`
   exists (`arguments.rt:137,614,818-823`) and it is the fallback/thread default, not the
   main root budget (`arguments.rt:145-149`; `compiler/backend/refinement/DETAILS.md:11`).
   For the baseline executable's main stack use Linux `ulimit -s`; `verdict` notes lower
   `--stack-size` only as “may abort where it needs more” (`proofs.rt:642-655`).
10. **Line 115/quick-index:** `docs/THREAT_MODEL_DETAILS.md:21,23,27,30`, `docs/REFERENCE.md:133-149,288-295,320-334,408,421,448,527`
    were spot-checked; `:147` quote is accurate, `:527` tail-call note accurate, `:421`
    recursive drop-size accurate, `:332` recursive `f-size` accurate. No further line
    correction found there.

## 7. Remaining `[check]` items

- Compile `w_frame_16m.rt`, `w_frame_5m.rt`, `w_rec.rt`, `w_heap.rt`; check that
  `[0u8; 16_777_216]`, `[0u8; 5_242_880]`, `core::hint::black_box(&big)`, and
  `std::vec::from_elem(0u8, !0)` all pass frontend/typecheck/layout and survive to the
  intended codegen frame.
- Establish baseline `pre_res` verdicts with proof sidecars for each; record exact
  `Explanation`/`has_cause` abort kind (`stack_overflow` vs `heap_overflow`), not only
  wait status.
- Record actual `φ(main)`/frame sizes on Dev, `--baseline`, `-O3` for `w_frame_16m`,
  `w_frame_5m`, and `w_rec`; this decides whether `w_frame_5m` is a teeth case at
  `B = 8 MiB` and whether `w_rec` is optimized/shrunk at O3.
- No analyzer/handshake/`--main-stack-budget` exists at `3237c14`; RQ1 expected
  verdicts in `witnesses/README.md` are design expectations only and are not E2' results.
