"""Adversarial ELF-shape regression tests (red-team round 7).

Covers page-granular RELRO protection (glibc rounds the end down and, before
multi-RELRO support, honours only the last PT_GNU_RELRO), overlapping PT_LOAD
segments (writable aliases of read-only/exec bytes), extended section
numbering, malformed shstrtab/name truncation, symbol-table validation, and
job schema edge cases.
"""

from __future__ import annotations

import json
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.elf import (
    PT_GNU_RELRO, PF_R, PF_W, PF_X, parse_elf,
)
from certcheck.errors import Reject
from certcheck.tooling import (
    JOB_FORMAT, discover_functions, emit_job, parse_job_bytes,
)

from test_round7_elf_shapes import (
    DATA_OFF, DATA_VA, RODATA_OFF, RODATA_VA, SHF_ALLOC, SHF_EXECINSTR,
    SHF_WRITE, SHT_NOBITS, SHT_PROGBITS, SHT_STRTAB, SHT_SYMTAB,
    TEXT_OFF, TEXT_VA, DT_RELA, DT_RELAENT, DT_RELASZ, build_elf64, hx,
    jump_table_elf, make_symbol_bytes, symbol_elf, symbol_job_bytes,
)

SHN_UNDEF = 0
SHN_LORESERVE = 0xFF00
SHN_ABS = 0xFFF1
SHN_COMMON = 0xFFF2
SHN_XINDEX = 0xFFFF
SLOT_TARGET = TEXT_VA + 6


def relro_jump_elf(*, relros=None, slot_offset=0, section_addr=DATA_VA,
                   section_size=0x100, use_reloc=True,
                   section_name=".data.rel.ro",
                   section_flags=SHF_ALLOC | SHF_WRITE):
    """Jump-table ELF with a single-page RW data load and configurable RELROs."""
    slot_addr = DATA_VA + slot_offset
    target = SLOT_TARGET
    body = hx("ff25") + struct.pack("<i", slot_addr - (TEXT_VA + 6)) + hx("90c3")
    data = bytearray(0x1000)
    slot_val = 0 if use_reloc else target
    data[slot_offset:slot_offset + 8] = struct.pack("<Q", slot_val)
    if use_reloc:
        rela_bytes = struct.pack("<QQq", slot_addr, 8, target)
        rodata = bytearray(0x100)
        rodata[0:len(rela_bytes)] = rela_bytes
        dyn = [(DT_RELA, RODATA_VA), (DT_RELASZ, len(rela_bytes)),
               (DT_RELAENT, 24)]
    else:
        rodata = None
        dyn = None
    loads = [
        dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
             data=body, align=0x1000),
        dict(flags=PF_R | PF_W, offset=DATA_OFF, vaddr=DATA_VA,
             data=bytes(data), align=0x1000),
    ]
    if rodata is not None:
        loads.append(dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA,
                          data=bytes(rodata), align=0x1000))
    if relros is None:
        relros = [(PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, 0x1000, 0x1000, 1)]
    secs = [
        dict(name=".text", type=SHT_PROGBITS,
             flags=SHF_ALLOC | SHF_EXECINSTR, addr=TEXT_VA,
             offset=TEXT_OFF, size=len(body), addralign=16),
        dict(name=section_name, type=SHT_PROGBITS, flags=section_flags,
             addr=section_addr,
             offset=DATA_OFF + (section_addr - DATA_VA),
             size=section_size, addralign=8),
    ]
    return build_elf64(loads, entry=TEXT_VA,
                       dynamic_entries=dyn,
                       dynamic_vaddr=(DATA_VA + 0x800) if dyn else None,
                       extra_phdrs=relros, sections=secs, file_size=0x4000)


def extend_section_numbering(elf: bytes) -> bytes:
    """Rewrite e_shnum=0 / e_shstrndx=SHN_XINDEX using section 0 fields."""
    img = parse_elf(elf)
    count = len(img.sections)
    shstr_idx = None
    for s in img.sections:
        if s.name == ".shstrtab":
            shstr_idx = s.index
            break
    assert shstr_idx is not None
    b = bytearray(elf)
    shoff = struct.unpack_from("<Q", b, 40)[0]
    struct.pack_into("<H", b, 60, 0)            # e_shnum = 0 (extended)
    struct.pack_into("<H", b, 62, SHN_XINDEX)    # e_shstrndx = XINDEX
    struct.pack_into("<Q", b, shoff + 32, count)  # section0.sh_size
    struct.pack_into("<I", b, shoff + 40, shstr_idx)  # section0.sh_link
    return bytes(b)


def patch_section(elf: bytes, name: str, field_off: int, value, fmt: str,
                  occurrence: int = 0) -> bytes:
    """Patch a field in the section header named `name`."""
    img = parse_elf(elf)
    hits = [s for s in img.sections if s.name == name]
    sec = hits[occurrence]
    b = bytearray(elf)
    shoff = struct.unpack_from("<Q", b, 40)[0]
    struct.pack_into(fmt, b, shoff + sec.index * 64 + field_off, value)
    return bytes(b)


class Base(unittest.TestCase):
    def assertElfReject(self, elf, code, msg=""):
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_elf(elf)
        self.assertEqual(cm.exception.code, code, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def assertAnalyzerFail(self, elf, specs, root, cls, msg=""):
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, root)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception


class TestRelroPageGranularity(Base):
    def _spec(self):
        return [FuncSpec(0, TEXT_VA, 8)]

    def test_unaligned_relro_end_accepted_before_fix_is_rejected(self):
        # glibc _dl_protect_relro computes end = ALIGN_DOWN(vaddr+memsz, page).
        # 0x402000 + 0x100 rounds back to 0x402000: no mprotect at all.
        for relro_size in (0x100, 0x800, 0x108, 0x1080 - 0x1000):
            with self.subTest(relro_size=hex(relro_size)):
                elf = jump_table_elf(relro=True, relro_size=relro_size)
                img = parse_elf(elf)
                self.assertIsNone(img.pointer_slot(DATA_VA))
                self.assertAnalyzerFail(elf, self._spec(), 0,
                                        "unsupported_indirect")

    def test_page_aligned_relro_end_still_accepted(self):
        elf = jump_table_elf(relro=True, relro_size=0x1000)
        img = parse_elf(elf)
        self.assertEqual(img.pointer_slot(DATA_VA), SLOT_TARGET)
        cert, cb = analyze(elf, self._spec(), 0)
        self.assertTrue(check(elf, cb).accepted)

    def test_multiple_relro_only_one_covers_is_rejected(self):
        # Pre-multi-RELRO glibc caches only the last PT_GNU_RELRO, so a second
        # unrelated RELRO leaves the first segment writable.
        relros = [
            (PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, 0x1000, 0x1000, 1),
            (PT_GNU_RELRO, PF_R, DATA_OFF + 0x800, DATA_VA + 0x800, 0x800,
             0x800, 1),
        ]
        elf = relro_jump_elf(relros=relros)
        img = parse_elf(elf)
        self.assertIsNone(img.pointer_slot(DATA_VA))
        self.assertAnalyzerFail(elf, self._spec(), 0, "unsupported_indirect")

    def test_multiple_relro_all_cover_accepted(self):
        relros = [
            (PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, 0x1000, 0x1000, 1),
            (PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, 0x1000, 0x1000, 1),
        ]
        elf = relro_jump_elf(relros=relros)
        img = parse_elf(elf)
        self.assertEqual(img.pointer_slot(DATA_VA), SLOT_TARGET)
        cert, cb = analyze(elf, self._spec(), 0)
        self.assertTrue(check(elf, cb).accepted)

    def test_relro_unaligned_start_off_load_start_rejected(self):
        # Newer glibc rounds start UP unless the RELRO segment starts a
        # PT_LOAD; section shares the leading (unprotected) page with start.
        relros = [(PT_GNU_RELRO, PF_R, DATA_OFF + 0x10, DATA_VA + 0x10,
                   0xFF0, 0xFF0, 1)]
        elf = relro_jump_elf(relros=relros, slot_offset=0x20,
                             section_addr=DATA_VA + 0x20, section_size=0x40,
                             use_reloc=False)
        img = parse_elf(elf)
        self.assertIsNone(img.pointer_slot(DATA_VA + 0x20))
        self.assertAnalyzerFail(elf, self._spec(), 0, "unsupported_indirect")

    def test_relro_page_crossing_section_rejected(self):
        # Section [0x402f80, 0x403080) crosses into an unprotected page.
        relros = [(PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, 0x1000, 0x1000, 1)]
        elf = relro_jump_elf(relros=relros, slot_offset=0xF80,
                             section_addr=DATA_VA + 0xF80, section_size=0x100,
                             use_reloc=False)
        img = parse_elf(elf)
        # slot at 0x402f80 lies in protected page, but section tail does not;
        # section page end 0x404000 > relro end 0x403000 -> rejected.
        self.assertIsNone(img.pointer_slot(DATA_VA + 0xF80))


class TestOverlappingLoads(Base):
    def _text(self):
        return hx("ff25") + struct.pack("<i", RODATA_VA - (TEXT_VA + 6)) + hx("90c3")

    def test_writable_alias_of_ro_pointer_slot_rejected(self):
        body = self._text()
        ro = bytearray(16)
        ro[0:8] = struct.pack("<Q", SLOT_TARGET)
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                 data=body, align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA,
                 data=bytes(ro), align=0x1000),
            dict(flags=PF_R | PF_W, offset=RODATA_OFF, vaddr=RODATA_VA,
                 data=bytes(ro), align=0x1000),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x4000)
        self.assertElfReject(elf, "elf_bounds", "rodata writable alias")

    def test_writable_alias_of_rx_text_rejected(self):
        body = self._text()
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                 data=body, align=0x1000),
            dict(flags=PF_R | PF_W, offset=TEXT_OFF, vaddr=TEXT_VA,
                 data=body, align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA,
                 data=b"\x00" * 16, align=0x1000),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x4000)
        self.assertElfReject(elf, "elf_bounds", "text writable alias")

    def test_different_bytes_same_vaddr_rejected(self):
        body = self._text()
        ro_a = bytearray(16)
        ro_a[0:8] = struct.pack("<Q", SLOT_TARGET)
        ro_b = bytearray(16)
        ro_b[0:8] = struct.pack("<Q", TEXT_VA + 1)
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                 data=body, align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA,
                 data=bytes(ro_a), align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF + 0x1000, vaddr=RODATA_VA,
                 data=bytes(ro_b), align=0x1000),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x5000)
        self.assertElfReject(elf, "elf_bounds", "different bytes")

    def test_disjoint_vaddr_ranges_sharing_a_page_rejected(self):
        # Two PT_LOADs with disjoint vaddr ranges but the same underlying page
        # cannot have independent page protections/content at runtime.
        loads = [
            dict(flags=PF_R | PF_X, offset=0x1000, vaddr=0x401000,
                 data=hx("c3") + b"\x00" * 0xFE, align=0x1000),
            dict(flags=PF_R, offset=0x1100, vaddr=0x401100,
                 data=b"\x00" * 0x100, align=0x1000),
        ]
        elf = build_elf64(loads, entry=0x401000, sections=(), file_size=0x4000)
        self.assertElfReject(elf, "elf_bounds", "shared page")

    def test_adjacent_page_aligned_loads_still_accept(self):
        body = hx("55 5d c3")
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                 data=body, align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA,
                 data=b"\x00" * 16, align=0x1000),
            dict(flags=PF_R | PF_W, offset=DATA_OFF, vaddr=DATA_VA,
                 data=b"\x00" * 16, align=0x1000),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x4000)
        parse_elf(elf)


class TestSectionTableEdges(Base):
    def test_extended_section_numbering_relro_slot_accepted(self):
        elf = extend_section_numbering(jump_table_elf())
        img = parse_elf(elf)
        self.assertEqual(img.pointer_slot(DATA_VA), SLOT_TARGET)
        cert, cb = analyze(elf, [FuncSpec(0, TEXT_VA, 8)], 0)
        self.assertTrue(check(elf, cb).accepted)

    def test_extended_section_numbering_symbol_discovery(self):
        elf = extend_section_numbering(symbol_elf(
            symtab_symbols=[("func_a", 1, TEXT_VA, 1)]))
        specs, names = discover_functions(elf, "auto")
        self.assertEqual([(s.mir_id, s.entry, s.size) for s in specs],
                         [(0, TEXT_VA, 1)])
        self.assertEqual(names[0], "func_a")

    def test_extended_numbering_absurd_count_ignores_sections(self):
        elf = bytearray(extend_section_numbering(jump_table_elf()))
        shoff = struct.unpack_from("<Q", elf, 40)[0]
        struct.pack_into("<Q", elf, shoff + 32, 0x100000)
        img = parse_elf(bytes(elf))
        self.assertEqual(img.sections, [])
        self.assertIsNone(img.pointer_slot(DATA_VA))

    def test_truncated_section_name_rejected(self):
        # Remove the NUL terminator after ".data.rel.ro" by shrinking the
        # .shstrtab section size to end at the name's last byte.
        elf = jump_table_elf()
        img = parse_elf(elf)
        strsec = [s for s in img.sections if s.name == ".shstrtab"][0]
        name = b".data.rel.ro"
        pos = elf.find(name, strsec.offset, strsec.offset + strsec.size)
        self.assertGreaterEqual(pos, 0)
        cut = pos + len(name) - strsec.offset
        mut = patch_section(elf, ".shstrtab", 32, cut, "<Q")
        img2 = parse_elf(mut)
        self.assertIsNone(img2.pointer_slot(DATA_VA))
        self.assertAnalyzerFail(mut, [FuncSpec(0, TEXT_VA, 8)], 0,
                                "unsupported_indirect")

    def test_out_of_bounds_shstrtab_ignores_sections(self):
        elf = jump_table_elf()
        n = len(elf)
        # sh_offset = n - 1 with original sh_size > 1 -> out of file
        mut = patch_section(elf, ".shstrtab", 24, n - 1, "<Q")
        img = parse_elf(mut)
        self.assertEqual(img.sections, [])
        self.assertIsNone(img.pointer_slot(DATA_VA))

    def test_nobits_and_fake_prefix_still_rejected(self):
        for kwargs in (dict(section_type=SHT_NOBITS),
                       dict(section_name=".data.rel.ro.fake")):
            with self.subTest(kwargs=kwargs):
                elf = jump_table_elf(relro=True, relro_size=0x1000, **kwargs)
                self.assertIsNone(parse_elf(elf).pointer_slot(DATA_VA))

    def test_section_file_bytes_mismatch_rejected(self):
        elf = bytearray(jump_table_elf(use_reloc=False))
        img = parse_elf(bytes(elf))
        idx = [s.index for s in img.sections if s.name == ".data.rel.ro"][0]
        shoff = struct.unpack_from("<Q", elf, 40)[0]
        off = shoff + idx * 64
        cur = struct.unpack_from("<Q", elf, off + 24)[0]
        struct.pack_into("<Q", elf, off + 24, cur + 0x100)
        self.assertIsNone(parse_elf(bytes(elf)).pointer_slot(DATA_VA))


class TestSymbolEdges(Base):
    def test_duplicate_symtab_sections_rejected(self):
        syms, strtab, _ = make_symbol_bytes([("a", 1, TEXT_VA, 1)])
        loads = [dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                      data=b"\xc3" * 0x10, align=0x1000)]
        secs = [
            dict(name=".text", type=SHT_PROGBITS,
                 flags=SHF_ALLOC | SHF_EXECINSTR, addr=TEXT_VA,
                 offset=TEXT_OFF, size=0x10),
            dict(name=".strtab", key="strtab", type=SHT_STRTAB,
                 data=strtab),
            dict(name=".symtab", key="t1", type=SHT_SYMTAB, data=syms,
                 link="strtab", info=1, entsize=24),
            dict(name=".symtab2", key="t2", type=SHT_SYMTAB, data=syms,
                 link="strtab", info=1, entsize=24),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=secs,
                          file_size=0x4000)
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_wrong_linked_string_table_section_rejected(self):
        # sym_link_override=2 points at the PROGBITS .data section.
        elf = symbol_elf(symtab_symbols=[("a", 1, TEXT_VA, 1)],
                         sym_link_override=2)
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_special_section_indices_rejected(self):
        for shndx in (SHN_COMMON, SHN_XINDEX, SHN_LORESERVE):
            with self.subTest(shndx=hex(shndx)):
                elf = symbol_elf(symtab_symbols=[("x", shndx, TEXT_VA, 1)])
                with self.assertRaises(Reject) as cm:
                    discover_functions(elf, "auto")
                self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_name_offset_out_of_bounds_rejected(self):
        elf = symbol_elf(symtab_symbols=[("func", 1, TEXT_VA, 1)])
        img = parse_elf(elf)
        symsec = [s for s in img.sections if s.name == ".symtab"][0]
        b = bytearray(elf)
        struct.pack_into("<I", b, symsec.offset + 24, 0xFFFF)
        with self.assertRaises(Reject) as cm:
            discover_functions(bytes(b), "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_name_not_nul_terminated_rejected(self):
        elf = symbol_elf(symtab_symbols=[("func", 1, TEXT_VA, 1)])
        img = parse_elf(elf)
        strsec = [s for s in img.sections if s.name == ".strtab"][0]
        pos = elf.find(b"func\x00", strsec.offset,
                       strsec.offset + strsec.size)
        self.assertGreaterEqual(pos, 0)
        b = bytearray(elf)
        b[pos + 4] = ord("X")
        with self.assertRaises(Reject) as cm:
            discover_functions(bytes(b), "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_wrapping_u64_rejected(self):
        elf = symbol_elf(symtab_symbols=[("wrap", 1, (1 << 64) - 2, 8)])
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_table_size_not_multiple_of_24_rejected(self):
        elf = symbol_elf(symtab_symbols=[("a", 1, TEXT_VA, 1)])
        mut = patch_section(elf, ".symtab", 32, 25, "<Q")
        with self.assertRaises(Reject) as cm:
            discover_functions(mut, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_discovery_outside_exec_ptload_still_rejected(self):
        elf = symbol_elf(
            symtab_symbols=[("ghost", 3, 0x500000, 4)],
            extra_sections=[dict(
                name=".ghost", type=SHT_PROGBITS,
                flags=SHF_ALLOC | SHF_EXECINSTR, addr=0x500000, offset=0,
                size=0, addralign=16)])
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")


class TestJobSchemaEdges(Base):
    def _parse_bad(self, doc):
        with self.assertRaises(Reject) as cm:
            parse_job_bytes(json.dumps(doc).encode())
        self.assertEqual(cm.exception.code, "malformed")
        return cm.exception

    def test_symbols_and_functions_mutual_exclusion(self):
        base = {"format": JOB_FORMAT, "elf": "x.elf", "root_id": 0}
        self._parse_bad(dict(base, symbols={}, functions=[]))
        self._parse_bad(dict(base, symbols={},
                             functions=[{"mir_id": 0, "entry": 1, "size": 1}]))
        self._parse_bad(dict(base, symbols=None))
        self._parse_bad(dict(base, symbols={"source": []}))

    def test_symbols_absent_or_functions_empty_rejected(self):
        base = {"format": JOB_FORMAT, "elf": "x.elf", "root_id": 0}
        self._parse_bad(dict(base))
        self._parse_bad(dict(base, functions=[]))
        self._parse_bad(dict(base, symbols={}, functions=None))

    def test_symbol_job_emit_on_duplicate_symtab_reports_elf_failure(self):
        syms, strtab, _ = make_symbol_bytes([("a", 1, TEXT_VA, 1)])
        loads = [dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                      data=b"\xc3" * 0x10, align=0x1000)]
        secs = [
            dict(name=".text", type=SHT_PROGBITS,
                 flags=SHF_ALLOC | SHF_EXECINSTR, addr=TEXT_VA,
                 offset=TEXT_OFF, size=0x10),
            dict(name=".strtab", key="strtab", type=SHT_STRTAB,
                 data=strtab),
            dict(name=".symtab", key="t1", type=SHT_SYMTAB, data=syms,
                 link="strtab", info=1, entsize=24),
            dict(name=".symtab2", key="t2", type=SHT_SYMTAB, data=syms,
                 link="strtab", info=1, entsize=24),
        ]
        elf = build_elf64(loads, entry=TEXT_VA, sections=secs,
                          file_size=0x4000)
        job = parse_job_bytes(symbol_job_bytes("auto"))
        res = emit_job(job, elf)
        self.assertEqual(res.status, "analyzer_failed")
        self.assertEqual(res.failure["class"], "elf")
        self.assertIsNone(res.cert_bytes)


if __name__ == "__main__":
    unittest.main()
