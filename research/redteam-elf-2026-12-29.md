# Red-team report: ELF shape support (round 7)

- Date: 2026-12-29
- Workdir: `D:\rq1-work\work-redteam-elf` (copy of `work-checker18`)
- Scope: `certcheck/elf.py`, `certcheck/checker.py` `_ro_pointer`, `certcheck/tooling.py`
  `discover_functions` / job `symbols`, adversarial ELF + job construction, full test run.
- No edits outside the workdir and this report; no commit/push.

## Verdict

**3 bugs found and fixed (unsound accepts), plus regression tests.** No schema bypass
or analyzer/checker pointer-slot divergence found. After the fixes the existing 462
tests and 29 new adversarial tests pass (491 total).

## Bugs found and fixed

### B1. `PT_GNU_RELRO` was checked as an abstract byte range, not page-granular protection

`certcheck/elf.py::ElfImage._section_relro_bytes` previously accepted a section when
`rel.vaddr <= sec.addr` and `sec.addr + sec.size <= rel.vaddr + rel.memsz`. Loaders apply
RELRO with `mprotect`, i.e. whole pages, and glibc's `_dl_protect_relro` computes
`start = ALIGN_DOWN(vaddr, pagesize)` and `end = ALIGN_DOWN(vaddr + memsz, pagesize)`
(glibc `elf/dl-reloc.c`; same rounding discussed in the 2026 libc-alpha multiple-RELRO
patch and Go issue 84137). Non-page-aligned ends therefore protect nothing or only part
of the section.

Counterexample (also the original round-7 test fixture default):

- RW `PT_LOAD` at `vaddr = 0x402000`, file offset `0x2000`, size `0x1000`.
- `.data.rel.ro` section `[0x402000, 0x402100)`, slot at `0x402000` with
  `R_X86_64_RELATIVE` addend `0x401006`.
- `PT_GNU_RELRO` `vaddr = 0x402000`, `memsz = 0x100` (old `jump_table_elf()` default).
- Before fix: `parse_elf` accepted, `pointer_slot(0x402000) == 0x401006`, `analyze`
  produced a certificate and `check` accepted under both policies.
- At runtime under glibc: `start = 0x402000`, `end = ALIGN_DOWN(0x402100, 0x1000) =
  0x402000`; `start == end` so no `mprotect` is performed. The slot remains in the RW
  `PT_LOAD` and is mutable.

Related start-rounding case fixed at the same time: newer glibc (2026 multi-RELRO patch)
rounds the RELRO start UP unless the segment starts a `PT_LOAD`. A `PT_GNU_RELRO` at
`vaddr = 0x402010`, `memsz = 0xFF0` with `.data.rel.ro` at `0x402020` was accepted by
the old logic; under new glibc `start = ALIGN_UP(0x402010) = 0x403000`, `end = 0x403000`,
so no page is protected.

Fix: require every `PT_GNU_RELRO` to cover the section at page granularity:

- `rel_end_page = ALIGN_DOWN(rel.vaddr + rel.memsz, 4096)`
- `rel_start_page = ALIGN_DOWN(rel.vaddr, 4096)` if `rel.vaddr` is page-aligned or equals
  a `PT_LOAD` `p_vaddr`, else `ALIGN_UP(rel.vaddr, 4096)`
- require `rel_start_page <= ALIGN_DOWN(sec.addr, 4096)` and
  `ALIGN_UP(sec.addr + sec.size, 4096) <= rel_end_page`
- reject wrapping `rel.vaddr + rel.memsz >= 2^64` and non-covering/empty RELROs.

The existing round-7 fixture default was changed from `relro_size=0x100` to `0x1000`
(so its accepted cases actually cover the full `0x402000..0x403000` page); this
strengthens the fixture rather than weakening any check.

### B2. Multiple `PT_GNU_RELRO` segments: any-covering was accepted

`_section_relro_bytes` looped over `self.relro_segments` and set `covered = True` when
*any* segment covered the section. Before the 2026 "Support multiple PT_GNU_RELRO
segments" glibc patch, `l_relro_addr`/`l_relro_size` are overwritten while scanning
program headers, so only the **last** `PT_GNU_RELRO` is honoured. An ELF with:

- RELRO #1: `vaddr = 0x402000`, `memsz = 0x1000` (covers `.data.rel.ro` page)
- RELRO #2: `vaddr = 0x402800`, `memsz = 0x800` (later, does not cover the section)

was accepted by the old code; old glibc protects only `0x402800..0x403000` and leaves
the `.data.rel.ro` page writable. Newer glibc protects every segment, so the conservative
rule is: the section must be covered by **all** `PT_GNU_RELRO` segments. Implemented
in the same loop as B1; multiple all-covering RELROs still accept.

### B3. Overlapping `PT_LOAD` segments allowed writable aliases and page-sharing conflicts

`parse_elf` only checked that overlapping `PF_X` segments agree on file bytes. It did not
reject overlapping non-exec `PT_LOAD`s, so:

- **Writable alias of a read-only pointer slot**: text RX at `0x401000` with a jump-table
  slot in `PF_R` rodata at `0x403000`, plus a `PF_R|PF_W` `PT_LOAD` at the same
  `vaddr = 0x403000` / `offset = 0x3000` with the same bytes. `parse_elf` accepted,
  `pointer_slot(0x403000)` returned the static target `0x401006` via `ro_bytes` (first
  `PF_W`-clear segment), and analyzer/checker accepted. The RW alias maps the page
  writable, so the slot (and jump target) is mutable at runtime.
- **Writable alias of RX text**: RX `PT_LOAD` plus a `PF_R|PF_W` `PT_LOAD` with the same
  `vaddr`/`offset` was accepted; the page can be writable despite the "no writable text"
  single-segment check.
- **Same page, disjoint vaddr ranges**: a `PF_R|PF_X` load at `[0x401000, 0x401100)` and a
  `PF_R` load at `[0x401100, 0x401200)` have disjoint virtual ranges and congruent
  offsets, but share page `0x401000`; independent permissions/content cannot be provided
  by a page-granular loader.
- Different bytes mapped at the same vaddr by two `PT_LOAD`s were also ambiguous: the
  checker selects bytes by segment order/flag, while the loader's final mapping depends
  on mapping order.

Fix: reject any pair of non-empty `PT_LOAD` segments whose page-rounded virtual ranges
overlap (`elf_bounds: overlapping PT_LOAD segments`). All existing fixtures and the
Rattle shape fixture (`rattle_shapes_pie.elf`) use page-aligned non-overlapping loads and
continue to pass.

## Areas checked and found sound

- **RELRO section validation**: exact names only (`.data.rel.ro`, `.data.rel.ro.local`),
  `SHT_PROGBITS`, `SHF_ALLOC|SHF_WRITE`, not `SHF_EXECINSTR`, non-zero size, no 64-bit
  wrap, PF_W PT_LOAD file bytes, section file bytes equal PT_LOAD bytes, slot wholly
  inside section; NOBITS/fake-prefix/non-RELRO names rejected. Added regression coverage
  for NOBITS/fake prefix, mismatched section bytes, truncated names, out-of-bounds
  `.shstrtab`, extended section numbering (`e_shnum == 0`, `e_shstrndx == SHN_XINDEX`),
  and absurd extended counts.
- **Dynamic tags**: duplicate tags, unknown tags, `DT_NEEDED`, nonzero
  `DT_INIT`/`DT_FINI`, any nonzero init/fini/preinit array pointer or size, `DT_TEXTREL`,
  `DT_FLAGS` `DF_TEXTREL`, 32-bit `REL`, `RELR`, malformed `DT_RELAENT`/`DT_SYMENT`/
  `DT_PLTREL`, and RELA/JMPREL pairing all reject; zero init/fini tags accepted per
  round-7 policy. No validation bypass found in the new tag policy.
- **Symbol discovery**: validates `sh_entsize == 24`, `sh_size % 24 == 0`, linked
  `SHT_STRTAB`, string table bounds, `sh_info <= count`, `STT_FUNC` only, defined
  non-special `st_shndx`, executable `SHF_ALLOC|SHF_EXECINSTR` `SHT_PROGBITS` section,
  non-zero size, no 64-bit wrap, inside section and one executable `PT_LOAD`, NUL-
  terminated name in bounds, and no pairwise overlap. Added tests for duplicate
  `SHT_SYMTAB`, wrong linked string-table type, `SHN_COMMON`/`SHN_XINDEX`/`SHN_LORESERVE`,
  name offset out of bounds, unterminated name, `st_value` wrap, and non-multiple-of-24
  table size. `discover_functions`/`emit_job` correctly turn discovery `Reject`s into
  `analyzer_failed` class `elf` manifests.
- **PT_LOAD alignment**: `p_align` 0/1/power-of-two validation, congruence modulo
  `max(4096, p_align)`, large alignment, and non-congruent offsets reject; no bypass
  found.
- **Job schema**: `functions`/`symbols` mutual exclusion is enforced on key presence
  (including `symbols` + empty `functions`), unknown keys and bad `symbols.source`
  reject; explicit form unchanged.
- **Analyzer/checker consistency**: both use `checker._ro_pointer(elf, slot)` →
  `ElfImage.pointer_slot(slot)` (same slot policy, same RELRO validation, same relative
  relocation addend), and `DynEntry` `rodata_const` stays `PF_W`-clear-only via
  `ro_bytes`. No divergence found.

## Files changed in workdir

- `certcheck/elf.py`
  - added `ELF_PAGE_SIZE = 4096`
  - page-granular, all-`PT_GNU_RELRO` coverage with glibc end-round-down/start-round-up
    rules in `_section_relro_bytes`
  - reject page-overlapping `PT_LOAD` segments in `parse_elf`
- `tests/test_round7_elf_shapes.py`
  - `jump_table_elf()` default `relro_size` `0x100` → `0x1000` (test fixture only)
- `tests/test_redteam_elf_shapes.py` (new, 29 tests)
- `tests/redteam_last_run.txt` (full-run tail)

`certcheck/checker.py` and `certcheck/tooling.py` unchanged (no defect found requiring
change).

## Test run

```
Ran 491 tests in 18.826s

OK
```

Baseline before changes: 462 tests OK. New adversarial file: 29 tests OK.

## Open concerns

- **Static-PIE loader dependence of RELRO**: checker rejects `PT_INTERP`, so inputs are
  static-PIE (or unlinked ET_DYN). musl 1.2.6 static PIE leaves `PT_GNU_RELRO` writable
  at runtime (openwall musl list, 2026-12-15, "static PIE: PT_GNU_RELRO is left
  writable"); only dynamically loaded objects pass through `reloc_all` protection.
  If the Rattle target is built against an unpatched musl (or any runtime that skips
  `_dl_protect_relro` for static PIE), even a perfectly page-aligned single RELRO does not
  make `.data.rel.ro` read-only. This is a loader/platform assumption, not fixed here
  because the round-7 contract explicitly supports static-PIE `.data.rel.ro` slots;
  confirm the target libc/loader or require an explicit loader guarantee before relying
  on the RELRO extension for such binaries.
- **Zero-valued `DT_INIT`/`DT_FINI` tags** are accepted by explicit round-7 policy
  (tests require this). glibc `call_init`/`_dl_fini` check tag presence rather than
  nonzero `d_ptr` for loaded objects (`l_addr + 0` would be called); the main static-PIE
  path may skip this. Kept as-is to match the frozen policy; worth noting if these ELFs
  can be loaded as shared objects.
- **Relocation-table self-overlap / text relocations**: pre-existing parser behaviour
  does not reject a `RELATIVE` relocation whose `r_offset` overlaps the `DT_RELA` table
  bytes (a writable RELA table can be mutated by an earlier relocation before the loader
  reads later entries), nor RELATIVE relocations targeting read-only/executable pages
  without textrel handling. Not introduced by round 7 and not exercised by the new shape
  code; candidate for a follow-up hardening round.
- `README.md` in the workdir still describes the pre-fix round-7 rules (462 tests and
  "non-overlapping segments ... unchanged"); not edited to keep the diff minimal.
