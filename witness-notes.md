# RQ1 witness notes — surface syntax and stack-overflow seeds in `rattle/tests/programs`

Source: `anthropics/rattle` at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` (`3237c14`; committed 2026-12-17, read/checked 2026-12-20). Line numbers were read from the git store at `C:\Users\Avi\AppData\Local\Temp\opencode\rattle-git` (`git show | numbered` / `git grep -n`); that store path is environment-only. The working checkout is the `rattle/` subtree of the commit with the prefix stripped; paths below are repo-relative (`rattle/...`). No backend/runtime inspected. Witness compile claims are **[check]**. (2026-12-23 provenance correction, F-14: pinned commit replaces mutable `HEAD`.)

## 1. Exact surface syntax in `rattle/tests/programs`

- **Totality mark:** `#[total]` before `fn`/`asm fn`; crate default `#![total]`; `#[never_panics]` / `#![never_panics]`; `#[partial]` cancels `#![total]`. Anchors: `operations/src/main.rt:6,10`; `allowing/machine_code/src/main.rt:6`; `quadratic/solve/src/main.rt:6,12,41`; `docs/REFERENCE.md:133-149` (`total` = no panic and ends; `:147`: "No contract rules out running out of stack. A limit can rule out the heap's abort ...").
- **`fn main() -> u8` contracts:** clauses sit between signature and body: `fn main() -> u8` / `    ensures { result ≡ 0 }` / `{ ... }`. Anchors: `operations/src/main.rt:10-12`; `allowing/machine_code/src/main.rt:27-31`; `quadratic/solve/src/main.rt:41-48`.
- **Clauses:** `requires { P }`, `ensures { Q }`, named `ensures name { Q }`, `always io { ... }`, `requires io { ... }`, `ensures io { ... }`, and full triples `spec { λ run. total ... requires run ensures }` or `partial ...`. Anchors: `docs/REFERENCE.md:96-109,128-135`; `cat/src/main.rt:14-17,26-29`; `triples/marks/src/main.rt:17-20,78-85`; `triples/marks/conditions/src/main.rt:51-66`.
- **Casts:** suffix `as`, e.g. `x as u8`, `answer as u32`, `(number % 256) as u8`; `n as u8` requires the number fit. Anchors: `quadratic/src/main.rt:18`; `linux/sockets/src/main.rt:42`; `quadratic/solve/src/bytes.rt:64`; `docs/REFERENCE.md:408`; `docs/GUIDE.md:208`.
- **Local arrays:** repeat literal `[expr; N]` with inferred type, suffixed `[0u8; N]`, or `[u8; N]` in types; lengths may be constants and literals accept `_` separators. Anchors: `cat/src/main.rt:31` (`let mut buffer = [0; 4096];`); `cat/vectored/src/main.rt:70` (`[0; 8192]`); `noting/src/main.rt:64` (`Box::new([0u8; 7])`); `orders/scalars/src/main.rt:45` (`[0.0f64; 200]`, `[1u8; 200]`); `linux/sockets/src/main.rt:28,47` (`&[u8; 128]`, `[UNWRITTEN; 128]`); `assembly/avx512_instructions/src/main.rt:23` is only a numeric-literal `_` separator example (`0x5377_9467_3df2_5bf3` in an `ensures`, not an array length; no array length in `tests/programs` uses `_`).
- **Heap OOM forms (not stack):** `std::vec::from_elem(0u8, !0)` and `std::alloc::out_of_memory()`. Anchors: `docs/THREAT_MODEL_DETAILS.md:27,30`; `variants.sh:204`; `rattle/library/third_party/rust/alloc/src/vec.rt:783-790` (`pub fn from_elem<T: Clone + Drop>(value: T, len: usize) -> Vec<T>`); `.../alloc/src/alloc.rt:51-57` (`#[inline(never)] pub fn out_of_memory() -> ! ensures { ⊥ }`, body `intrinsics::heap_overflow()`); `library_variants.sh:413`.
- **Proof/annotation placement:** `ghost` struct field (`docs/REFERENCE.md:288-295`); `ghost f: { T → T → T × T }` after signature before clauses (`queue/tree/src/lib.rt:21-22`); `ghost is_clone = { ... }` inside impl (`third_party/nomicon/tests/programs/vec/vec/src/lib.rt:88-89`); `prove! { ... };` at a program point (`docs/REFERENCE.md:320-328`; `macros/src/main.rt:45`); obligations in `proofs/Lib.antt`, loop invariants/measures in `proofs/Invariants.antt`, recursive termination size as `abbrev pub f-size` (`docs/REFERENCE.md:330-334`). Example recursive size: `separate/c/proofs/Invariants.antt:11-19` (`Tree-impl-Drop-drop-size`, `impl-Score-for-Tree-score-size`); `docs/REFERENCE.md:421`.

### Verbatim program A — `rattle/tests/programs/quadratic/src/main.rt:6-21`

```rattle
use roots::{exponent, root, root_or_nan};

#[total]
fn main() -> u8
    ensures { result ≡ 3 }
{
    let no_root = root_or_nan(1.0, 0.0, 1.0);
    if exponent(no_root) != 2047 {
        return 0;
    }

    match root(1.0, -5.0, 6.0) {
        Some(x) => x as u8,
        None => 0,
    }
}
```

### Verbatim program B — `rattle/tests/programs/allowing/machine_code/src/main.rt:6-12,27-31`

```rattle
#[total]
asm fn same(x: u8) -> u8
    ensures { result ≡ x }
    for "x86-64-v3" { specs.copy }
{
    x
}

fn main() -> u8
    ensures { result ≡ 0 }
{
    limited(listed(0))
}
```

## 2. Smallest concrete vacuous-`total` stack-overflow witnesses

Grounding: `docs/THREAT_MODEL_DETAILS.md:21` — "a stack overflow at any call, even when the stack has room. So an executable that reports one at once satisfies it"; `:23` — "At O3, some short programs overflow at a recursion depth of about 100 ... and one local array of 5 MB can overflow. In a dev build, a frame grows with its function's length"; `:27` — the `from_elem(0u8, !0)` body "always runs out of memory ... So it meets any `ensures`, even as `#[total]`." That heap witness is installed at `variants.sh:198-232` (replaces quadratic/solve's solver). No test in `tests/programs` declares a multi-megabyte local array or deliberately overflows stack; largest committed local literal is 8 KiB (`cat/vectored/src/main.rt:70`; `variants.sh` `resize` can rewrite it, see §3 caveat).

### A. Large local array, total `main`, returns 0 — **[check]**

```rattle
#[total]
fn main() -> u8
    ensures { result ≡ 0 }
{
    let _big = [0u8; 16_777_216];
    0
}
```

- 16,777,216 bytes = 16 MiB, above Linux's usual 8 MiB main-stack rlimit, so the entry frame cannot fit. The repo's empirical figure is 5 MB (`THREAT_MODEL_DETAILS.md:23`), which is below 8 MiB; use 16 MiB for a categorical default-rlimit witness (5 MB overflows only under a smaller limit/frame growth). **[check]**: whether this `[0u8; N]` local survives codegen/DCE, passes type-layout limits, and `main` with no calls proves `#[total]` without extra proof files. Syntax anchors: `[0u8; 7]` (`noting/src/main.rt:64`), `#[total] fn main` (`quadratic/src/main.rt:8-10`), `ensures { result ≡ 0 }` (`allowing/machine_code/src/main.rt:28`; the `quadratic` program has `result ≡ 3` at `:10`, not `0`). **[check]**
- If `_big` is eliminated, keep it live (`let big = ...; big[0]`), then check indexing/total obligations. **[check]**

### B. Recursion variant — total, terminates in MIR, overflows compiled stack — **[check]**

```rattle
#[total]
fn depth(n: u32) -> u8
    ensures { result ≡ 0 }
{
    if n == 0 {
        0
    } else {
        0u8.wrapping_add(depth(n - 1))
    }
}

#[total]
fn main() -> u8
    ensures { result ≡ 0 }
{
    depth(10_000_000)
}
```

- Non-tail `0u8.wrapping_add(depth(n - 1))` keeps a frame per call; `docs/REFERENCE.md:527` warns an O3 call just before return may become a jump and lose the caller's frame (an endless recursion may spin instead of overflow). **[check]**: `depth` needs `depth-size` in `proofs/Invariants.antt` (`docs/REFERENCE.md:332,421`) and arithmetic goals for `n - 1` under `n ≠ 0`; `u32` literal `10_000_000` and `wrapping_add` at this position are unverified here. Existing recursion tests terminate over finite data and are proved in `proofs/`, not by deliberate overflow.

## 3. Test programs that recurse or allocate large locals

**Recursion / recursive call cycles**
- `queue/app/src/main.rt:23-33` — `rightmost` directly recurses (`match rightmost(right)`); purpose: `specs.rightmost`; `main` at :54-59 is `#[never_panics]`, returns 15.
- `queue/tree/src/lib.rt:21-42` — `visit` spawns a task that recursively calls `visit(queue, left, ...)` and `visit(queue, right, ...)`; `#![never_panics]` :6; purpose: parallel tree scan; `scan` :44-60.
- `set/tree/src/lib.rt` (symlink -> `rattle/third_party/verus/tests/programs/set/tree/src/lib.rt`) :33-42 `insert` / :45-56 `contains` -> :59-68 `insert_below` / :70-78 `is_below` -> `tree.insert`/`tree.contains`; purpose: mutual recursion proven `#[total]` via one-sided search and invariant.
- `separate/c/src/main.rt:4-5,10-15,26-32` — `Tree::score` -> `b::Pair::score` -> `a::score` -> `Tree::score`; recursive enum `Tree::Node(Box<Pair<Tree>>)`; purpose: cross-crate call cycle ending by measure; `#[total]` main :42-48; proof `separate/c/proofs/Invariants.antt:4,11-19`.
- Linked submodule `vec/vec/src/lib.rt` (symlink -> `rattle/third_party/nomicon/tests/programs/vec/vec/src/lib.rt`) :41-54 `#[total] Vec::push` grows via heap `allocate`, not recursion; `Clone`/`Drop` loops :91-124.
- Nontermination contrasts: `endless/src/main.rt:8-32` (`serve` loops; `#[total] fn main` variant fails per `variants.sh:292-298`); `blocks/src/main.rt:9-19`; `shapes/shape/src/lib.rt:35-48`; `impl_trait/pipes/src/lib.rt:54-60` (`counter`; `:14-21` `Down::next` itself returns `None` after finitely many calls). No `tests/programs` file has a deliberate stack-overflow recursion test.

**Local arrays >= 100 elements (stack locals unless noted)**
- 4 KiB / 8 KiB buffers: `cat/src/main.rt:31` `[0; 4096]`; `cat/vectored/src/main.rt:70` `[0; 8192]`; `cp/src/main.rt:57` `[0; 4096]`; `cp/named/src/main.rt:46` `[0; 4096]`; `save/src/main.rt:16` `[0; 4096]`; `linux/tcp/src/main.rt:88` `&[0; 4096]` temp (copy-loop buffers/test payloads).
- Syscall/options/sockets buffers: `linux/tcp/src/main.rt:69` `[0; 512]`; `linux/others/src/main.rt:20,36,52,61,70,72` `[0; 8]`/`[0; 16]`/`[0; 128]`/`[0; 512]`; `linux/options/src/main.rt:10,49` `[0; 128]`/`[0; 28]`; `linux/sockets/src/main.rt:47,58,75,88,89,108` `[UNWRITTEN; 128]`/`[UNWRITTEN; 8]`; `linux/unclaimed/src/main.rt` `[0; 144]`.
- Test data: `orders/scalars/src/main.rt:45` `[0.0f64; 200]`, `[0.0f64; 200]`, `[1u8; 200]`; `assembly/avx512_copies/src/main.rt:78,90,91,95` `[u32; 100]`, `[5; 100]`, `[0; 100]`, `[0; 100]`. Caveat to "largest local is 8 KiB": `variants.sh:371-376` `resize` rewrites `cat/src/main.rt`'s `[0; 4096]` to an arbitrary `$1`; its calls use 2048/0/8192 (`:460-466`), so "largest committed literal" is 8 KiB.
- Heap growth separate: `vec/vec/src/lib.rt:44-54` (`Vec::push`, `allocate::<T>(capacity)`), `allocator/allocator/src/lib.rt`, and `variants.sh:204` `from_elem(0u8, !0)`.

## 4. Anchor quick index

- `docs/THREAT_MODEL_DETAILS.md:21,23,27,30` — stack overflow at any call; depth ~100 / 5 MB local; `from_elem` / `out_of_memory`; non-total endless recursion.
- `tests/programs/variants.sh:198-232` — `from_elem` witness; code at :204.
- `docs/REFERENCE.md:101-107,128-149,288-295,320-334,408,421,448,527` — marks/clauses/ghost fields/prove!/recursive size/casts/type-depth/O3 tail-call.
- `tests/programs/operations/src/main.rt:6,10-20`; `quadratic/src/main.rt:8-21`; `allowing/machine_code/src/main.rt:6-12,27-31` — short total/main examples.
- `quadratic/solve/src/main.rt:6,12-18,41-53`; `cat/src/main.rt:6,31,41-49` — IO contracts, buffers, `#[never_panics]`.
- `queue/app/src/main.rt:23-33`; `queue/tree/src/lib.rt:21-42`; `third_party/verus/tests/programs/set/tree/src/lib.rt:33-56,59-78`; `separate/c/src/main.rt:4-5,10-15,26-32,42-48`; `separate/c/proofs/Invariants.antt:4,11-19` — recursion/cycles/measures.
