"""Round-7 ELF shape tests: RELRO slots, dynamic tag policy, symbol discovery,
and PT_LOAD alignment validation (all fixtures byte-built deterministically).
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
from certcheck.canonical import parse_cert
from certcheck.checker import check
from certcheck.elf import (
    PT_GNU_RELRO, PT_LOAD, PF_R, PF_W, PF_X, parse_elf,
)
from certcheck.errors import Reject
from certcheck.tooling import (
    JOB_FORMAT, discover_functions, emit_job, parse_job_bytes,
    verify_manifest_bytes,
)
from fixtures import build_base5_elf, base5_elf_and_specs, base5_specs, base_cert_and_elf, rebind

# ---- constants used by the local deterministic ELF builder -----------------

ET_DYN = 3
EM_X86_64 = 62
PT_DYNAMIC = 2

SHT_NULL = 0
SHT_PROGBITS = 1
SHT_SYMTAB = 2
SHT_STRTAB = 3
SHT_RELA = 4
SHT_NOBITS = 8
SHT_DYNSYM = 11

SHF_WRITE = 0x1
SHF_ALLOC = 0x2
SHF_EXECINSTR = 0x4

SHN_UNDEF = 0
SHN_ABS = 0xFFF1

STT_FUNC = 2
STB_GLOBAL = 1
STB_LOCAL = 0

DT_NULL = 0
DT_NEEDED = 1
DT_PLTRELSZ = 2
DT_PLTGOT = 3
DT_HASH = 4
DT_STRTAB = 5
DT_SYMTAB = 6
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9
DT_STRSZ = 10
DT_SYMENT = 11
DT_INIT = 12
DT_FINI = 13
DT_SONAME = 14
DT_RPATH = 15
DT_SYMBOLIC = 16
DT_REL = 17
DT_RELSZ = 18
DT_RELENT = 19
DT_PLTREL = 20
DT_DEBUG = 21
DT_TEXTREL = 22
DT_JMPREL = 23
DT_BIND_NOW = 24
DT_INIT_ARRAY = 25
DT_FINI_ARRAY = 26
DT_INIT_ARRAYSZ = 27
DT_FINI_ARRAYSZ = 28
DT_RUNPATH = 29
DT_FLAGS = 30
DT_PREINIT_ARRAY = 32
DT_PREINIT_ARRAYSZ = 33
DT_RELRSZ = 35
DT_RELR = 36
DT_RELRENT = 37
DT_GNU_HASH = 0x6FFFFEF5
DT_VERSYM = 0x6FFFFFF0
DT_RELACOUNT = 0x6FFFFFF9
DT_FLAGS_1 = 0x6FFFFFFB
DT_VERDEF = 0x6FFFFFFC
DT_VERDEFNUM = 0x6FFFFFFD
DT_VERNEED = 0x6FFFFFFE
DT_VERNEEDNUM = 0x6FFFFFFF

R_X86_64_RELATIVE = 8
R_X86_64_IRELATIVE = 37

TEXT_OFF = 0x1000
TEXT_VA = 0x401000
DATA_OFF = 0x2000
DATA_VA = 0x402000
RODATA_OFF = 0x3000
RODATA_VA = 0x403000
SLOT_VA = DATA_VA + 0x0


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


def _align_up(v: int, a: int) -> int:
    if a <= 1:
        return v
    return (v + a - 1) // a * a


def _phdr(pt, flags, off, vaddr, filesz, memsz, align):
    return struct.pack("<IIQQQQQQ", pt, flags, off, vaddr, vaddr, filesz, memsz, align)


def _shdr(name_off, sh_type, flags, addr, offset, size, link, info, addralign, entsize):
    return struct.pack("<IIQQQQIIQQ", name_off, sh_type, flags, addr, offset,
                       size, link, info, addralign, entsize)


def build_elf64(loads, *, entry=0, dynamic_entries=None, dynamic_vaddr=None,
                extra_phdrs=(), sections=(), file_size=None):
    """Deterministic ELF64 builder with optional section headers and dynamic.

    loads: list of dicts(flags, offset, vaddr, data, memsz=None, align=0x1000).
    sections: list of dicts(name, type=None, flags=0, addr=0, offset=None,
      size=None, data=None, link=None, info=0, addralign=1, entsize=0, key=None).
    A NULL section (index 0) and .shstrtab (last) are added automatically.
    """
    dyn_bytes = b""
    if dynamic_entries is not None:
        entries = list(dynamic_entries)
        if not entries or entries[-1][0] != DT_NULL:
            entries.append((DT_NULL, 0))
        dyn_bytes = b"".join(struct.pack("<qQ", t, v) for t, v in entries)
        assert dynamic_vaddr is not None

    specs = [dict(s) for s in sections]
    # Resolve section names/index map first.
    for i, sp in enumerate(specs):
        sp.setdefault("type", SHT_PROGBITS)
        sp.setdefault("key", sp["name"])
    name_order = [sp["name"] for sp in specs] + [".shstrtab"]
    shstrtab = bytearray(b"\x00")
    name_offs = {"": 0}
    for nm in name_order:
        if nm in name_offs:
            continue
        name_offs[nm] = len(shstrtab)
        shstrtab += nm.encode("ascii") + b"\x00"
    spec_index = {}
    for i, sp in enumerate(specs):
        spec_index[sp["key"]] = i + 1
        spec_index.setdefault(sp["name"], i + 1)

    # Lay out section payloads appended after all load/dynamic bytes.
    cursor = 0x40 + 56 * (len(loads) + (1 if dynamic_entries is not None else 0) + len(extra_phdrs))
    for ld in loads:
        cursor = max(cursor, ld["offset"] + len(ld["data"]))
    dyn_off = None
    if dynamic_entries is not None:
        for ld in loads:
            if ld["vaddr"] <= dynamic_vaddr and dynamic_vaddr + len(dyn_bytes) <= ld["vaddr"] + len(ld["data"]):
                dyn_off = ld["offset"] + (dynamic_vaddr - ld["vaddr"])
                break
        if dyn_off is None:
            raise ValueError("dynamic_vaddr not inside load file bytes")
        cursor = max(cursor, dyn_off + len(dyn_bytes))

    payload_writes = []
    for sp in specs:
        if sp.get("data") is not None:
            data = sp["data"]
            if sp.get("offset") is None:
                al = max(1, sp.get("addralign", 1))
                cursor = _align_up(cursor, al)
                sp["offset"] = cursor
                cursor += len(data)
            else:
                cursor = max(cursor, sp["offset"] + len(data))
            if sp.get("size") is None:
                sp["size"] = len(data)
            payload_writes.append((sp["offset"], data))
        else:
            if sp.get("offset") is None:
                sp["offset"] = 0
            if sp.get("size") is None:
                sp["size"] = 0
    cursor = _align_up(cursor, 1)
    shstrtab_off = cursor
    cursor += len(shstrtab)
    shstrtab_index = len(specs) + 1
    # Section header table after payloads, 8-byte aligned.
    shoff = _align_up(cursor, 8)
    total_size = shoff + 64 * (len(specs) + 2)
    total_size = max(total_size, cursor)
    if file_size is not None:
        total_size = max(total_size, file_size)
    for ld in loads:
        total_size = max(total_size, ld["offset"] + len(ld["data"]))
    if dyn_off is not None:
        total_size = max(total_size, dyn_off + len(dyn_bytes))
    buf = bytearray(total_size)

    # Write load data and dynamic entries.
    for ld in loads:
        buf[ld["offset"]:ld["offset"] + len(ld["data"])] = ld["data"]
    if dyn_off is not None:
        buf[dyn_off:dyn_off + len(dyn_bytes)] = dyn_bytes
    for off, data in payload_writes:
        buf[off:off + len(data)] = data
    buf[shstrtab_off:shstrtab_off + len(shstrtab)] = bytes(shstrtab)

    # ELF header + program headers (may overlay first load's header bytes).
    phdrs = []
    for ld in loads:
        phdrs.append(_phdr(PT_LOAD, ld["flags"], ld["offset"], ld["vaddr"],
                           len(ld["data"]), ld.get("memsz", len(ld["data"])),
                           ld.get("align", 0x1000)))
    if dynamic_entries is not None:
        phdrs.append(_phdr(PT_DYNAMIC, PF_R | PF_W, dyn_off, dynamic_vaddr,
                           len(dyn_bytes), len(dyn_bytes), 0x1000))
    for ep in extra_phdrs:
        phdrs.append(_phdr(*ep))
    e_ident = b"\x7fELF" + bytes([2, 1, 1, 0, 0]) + b"\x00" * 7
    hdr = e_ident + struct.pack(
        "<HHIQQQIHHHHHH", ET_DYN, EM_X86_64, 1, entry, 64, shoff, 0, 64, 56,
        len(phdrs), 64, len(specs) + 2, shstrtab_index)
    buf[0:64] = hdr
    off = 64
    for ph in phdrs:
        buf[off:off + 56] = ph
        off += 56

    # Section headers: NULL, specs, .shstrtab.
    shdrs = [_shdr(0, SHT_NULL, 0, 0, 0, 0, 0, 0, 0, 0)]
    for sp in specs:
        link = sp.get("link", 0)
        if isinstance(link, str):
            if link not in spec_index:
                raise ValueError(f"unknown section link {link!r}")
            link = spec_index[link]
        shdrs.append(_shdr(name_offs[sp["name"]], sp["type"], sp.get("flags", 0),
                           sp.get("addr", 0), sp["offset"], sp["size"],
                           link, sp.get("info", 0), sp.get("addralign", 1),
                           sp.get("entsize", 0)))
    shdrs.append(_shdr(name_offs[".shstrtab"], SHT_STRTAB, 0, 0, shstrtab_off,
                       len(shstrtab), 0, 0, 1, 0))
    off = shoff
    for sh in shdrs:
        buf[off:off + 64] = sh
        off += 64
    return bytes(buf)


def simple_text_elf(body: bytes, entry: int = TEXT_VA, text_va: int = TEXT_VA) -> bytes:
    """Single RX text + R rodata ELF with valid .text section."""
    text = bytearray(len(body))
    text[0:len(body)] = body
    loads = [
        dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=text_va, data=bytes(text), align=0x1000),
        dict(flags=PF_R, offset=0x2000, vaddr=text_va + 0x1000, data=b"\x00" * 16, align=0x1000),
    ]
    secs = [
        dict(name=".text", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_EXECINSTR,
             addr=text_va, offset=TEXT_OFF, size=len(text), addralign=16),
    ]
    return build_elf64(loads, entry=entry, sections=secs, file_size=0x4000)


def jump_table_elf(*, section_name=".data.rel.ro", use_reloc=True,
                   reloc_type=R_X86_64_RELATIVE, reloc_addend=None,
                   relro=True, relro_size=0x1000,
                   section_flags=SHF_ALLOC | SHF_WRITE,
                   section_type=SHT_PROGBITS,
                   slot_value=None, text_va=TEXT_VA):
    """RX text jump-table function with slot in RW load (optionally RELRO)."""
    body = hx("ff25") + struct.pack("<i", SLOT_VA - (text_va + 6)) + hx("90c3")
    target = text_va + 6
    addend = target if reloc_addend is None else reloc_addend
    raw_slot = target if slot_value is None else slot_value
    if use_reloc:
        raw_slot = 0

    data = bytearray(0x1000)
    data[0:8] = struct.pack("<Q", raw_slot)
    rela_bytes = struct.pack("<QQq", SLOT_VA, reloc_type & 0xFFFFFFFF, addend)
    rodata = bytearray(0x100)
    rodata[0:len(rela_bytes)] = rela_bytes

    dyn = [(DT_RELA, RODATA_VA), (DT_RELASZ, len(rela_bytes)), (DT_RELAENT, 24)]
    loads = [
        dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=text_va, data=body, align=0x1000),
        dict(flags=PF_R | PF_W, offset=DATA_OFF, vaddr=DATA_VA, data=bytes(data), align=0x1000),
        dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA, data=bytes(rodata), align=0x1000),
    ]
    extra = []
    if relro:
        extra.append((PT_GNU_RELRO, PF_R, DATA_OFF, DATA_VA, relro_size, relro_size, 0x1000))
    data_slot_va = SLOT_VA
    # slot VA is always at DATA_VA+0; adjust slot address when text_va is custom
    delta = data_slot_va - SLOT_VA
    secs = [
        dict(name=".text", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_EXECINSTR,
             addr=text_va, offset=TEXT_OFF, size=len(body), addralign=16),
        dict(name=section_name, type=section_type, flags=section_flags,
             addr=DATA_VA + delta, offset=DATA_OFF, size=0x100, addralign=8),
        dict(name=".data", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_WRITE,
             addr=DATA_VA + 0x100, offset=DATA_OFF + 0x100, size=0x100, addralign=8),
        dict(name=".rela.dyn", type=SHT_RELA, flags=SHF_ALLOC,
             addr=RODATA_VA, offset=RODATA_OFF, size=len(rela_bytes), addralign=8, entsize=24),
    ]
    return build_elf64(loads, entry=text_va, dynamic_entries=dyn,
                       dynamic_vaddr=DATA_VA + 0x800, extra_phdrs=extra,
                       sections=secs, file_size=0x4000)


def make_symbol_bytes(symbols):
    """symbols: list of (name, shndx, value, size, type=STT_FUNC, bind=STB_GLOBAL).

    Returns (symtab_bytes, strtab_bytes, name_offsets).
    """
    strtab = bytearray(b"\x00")
    name_offs = []
    for sym in symbols:
        name = sym[0]
        if name in [s[0] for s in symbols[:len(name_offs)]]:
            pass
        off = None
        # reuse identical names deterministically (not used by tests, but exact)
        for prev_i, prev_name in enumerate([s[0] for s in symbols[:len(name_offs)]]):
            if prev_name == name:
                off = name_offs[prev_i]
                break
        if off is None:
            off = len(strtab)
            strtab += name.encode("ascii") + b"\x00"
        name_offs.append(off)
    syms = bytearray(struct.pack("<IBBHQQ", 0, 0, 0, 0, 0, 0))
    for i, sym in enumerate(symbols):
        name, shndx, value, size = sym[0], sym[1], sym[2], sym[3]
        stype = sym[4] if len(sym) > 4 else STT_FUNC
        bind = sym[5] if len(sym) > 5 else STB_GLOBAL
        info = (bind << 4) | (stype & 0xF)
        syms += struct.pack("<IBBHQQ", name_offs[i], info, 0, shndx, value, size)
    return bytes(syms), bytes(strtab), name_offs


def symbol_elf(*, symtab_symbols=None, dynsym_symbols=None,
               sym_entriesize=24, sym_link_override=None,
               extra_sections=(), dynsym_name=".dynsym", dynstr_name=".dynstr"):
    """Two-function text ELF with optional .symtab and/or .dynsym symbols."""
    text = bytearray(0x200)
    text[0x000:0x001] = hx("c3")          # func_a at TEXT_VA
    text[0x100:0x103] = hx("55 5d c3")    # func_b at TEXT_VA+0x100
    loads = [
        dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA, data=bytes(text), align=0x1000),
        dict(flags=PF_R, offset=0x2000, vaddr=RODATA_VA, data=b"\x00" * 16, align=0x1000),
    ]
    secs = [
        dict(name=".text", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_EXECINSTR,
             addr=TEXT_VA, offset=TEXT_OFF, size=len(text), addralign=16),
        dict(name=".data", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_WRITE,
             addr=RODATA_VA, offset=0x2000, size=16, addralign=8),
    ]
    secs.extend(extra_sections)
    if symtab_symbols is not None:
        syms, strtab, _ = make_symbol_bytes(symtab_symbols)
        secs.append(dict(name=".strtab", key="strtab", type=SHT_STRTAB, flags=0,
                         data=strtab, addralign=1))
        link = sym_link_override if sym_link_override is not None else "strtab"
        secs.append(dict(name=".symtab", key="symtab", type=SHT_SYMTAB, flags=0,
                         data=syms, link=link, info=1, addralign=8,
                         entsize=sym_entriesize))
    if dynsym_symbols is not None:
        syms, strtab, _ = make_symbol_bytes(dynsym_symbols)
        secs.append(dict(name=dynstr_name, key="dynstr", type=SHT_STRTAB, flags=0,
                         data=strtab, addralign=1))
        link = sym_link_override if sym_link_override is not None else "dynstr"
        secs.append(dict(name=dynsym_name, key="dynsym", type=SHT_DYNSYM, flags=0,
                         data=syms, link=link, info=1, addralign=8, entsize=24))
    return build_elf64(loads, entry=TEXT_VA, sections=secs, file_size=0x4000)


def symbol_job_bytes(source="auto", root_id=0):
    doc = {
        "format": JOB_FORMAT,
        "elf": "symbols.elf",
        "root_id": root_id,
        "symbols": {"source": source},
    }
    return json.dumps(doc).encode("utf-8")


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerFail(self, elf, specs, root, cls, msg=""):
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, specs, root)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")
        return cm.exception

    def assertElfReject(self, elf, code, msg=""):
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_elf(elf)
        self.assertEqual(cm.exception.code, code, f"{msg} ({cm.exception.detail})")
        return cm.exception


# =========================================================================== 1 RELRO slots

class TestRelroJumpTableSlots(Base):
    def _spec(self, elf, text_va=TEXT_VA):
        return [FuncSpec(0, text_va, 8)]

    def test_data_rel_ro_rela_slot_analyzer_and_checker_accept(self):
        elf = jump_table_elf(section_name=".data.rel.ro", use_reloc=True)
        img = parse_elf(elf)
        target = TEXT_VA + 6
        self.assertEqual(img.pointer_slot(SLOT_VA), target)
        self.assertEqual(img.reloc_qword(SLOT_VA), target)
        specs = self._spec(elf)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 8)
        jt = [p for p in cert.functions[0].pcs if p.pc == TEXT_VA]
        self.assertEqual(jt[0].targets, [0])
        self.assertAccept(check(elf, cb, probe_policy="claim"))
        self.assertAccept(check(elf, cb, probe_policy="explicit"))

    def test_data_rel_ro_local_raw_slot_accept(self):
        elf = jump_table_elf(section_name=".data.rel.ro.local", use_reloc=False)
        img = parse_elf(elf)
        self.assertEqual(img.pointer_slot(SLOT_VA), TEXT_VA + 6)
        cert, cb = analyze(elf, self._spec(elf), 0)
        self.assertAccept(check(elf, cb))

    def test_data_rel_ro_local_rela_slot_accept(self):
        elf = jump_table_elf(section_name=".data.rel.ro.local", use_reloc=True)
        cert, cb = analyze(elf, self._spec(elf), 0)
        self.assertAccept(check(elf, cb))

    def test_relro_required_for_writable_section_slot(self):
        elf = jump_table_elf(relro=False)
        # structurally valid ELF, but slot remains writable at runtime
        self.assertIsNone(parse_elf(elf).pointer_slot(SLOT_VA))
        self.assertAnalyzerFail(elf, self._spec(elf), 0, "unsupported_indirect",
                                "no PT_GNU_RELRO")

    def test_relro_partial_coverage_rejected(self):
        elf = jump_table_elf(relro=True, relro_size=0x80)
        # section size 0x100 is not fully covered by a 0x80 RELRO range
        self.assertIsNone(parse_elf(elf).pointer_slot(SLOT_VA))
        self.assertAnalyzerFail(elf, self._spec(elf), 0, "unsupported_indirect",
                                "partial RELRO coverage")

    def test_relro_section_flags_validation(self):
        for desc, kwargs in (
            ("exec section", dict(section_flags=SHF_ALLOC | SHF_WRITE | SHF_EXECINSTR)),
            ("not writable", dict(section_flags=SHF_ALLOC)),
            ("not alloc", dict(section_flags=SHF_WRITE)),
            ("nobits", dict(section_type=SHT_NOBITS)),
        ):
            with self.subTest(desc):
                elf = jump_table_elf(**kwargs)
                self.assertIsNone(parse_elf(elf).pointer_slot(SLOT_VA), desc)
                self.assertAnalyzerFail(elf, self._spec(elf), 0,
                                        "unsupported_indirect", desc)

    def test_non_relro_section_names_rejected(self):
        for name in (".data", ".data.rel.ro.fake", ".got"):
            with self.subTest(name):
                # .data section slot (first section named .data currently exists
                # at DATA_VA+0x100; instead relabel the slot section with name)
                elf = jump_table_elf(section_name=name)
                # slot at DATA_VA is covered by section at DATA_VA with `name`,
                # which is not one of the two accepted RELRO names
                if name == ".data":
                    # duplicate .data sections; first one starts at slot
                    self.assertAnalyzerFail(elf, self._spec(elf), 0,
                                            "unsupported_indirect", name)
                else:
                    self.assertAnalyzerFail(elf, self._spec(elf), 0,
                                            "unsupported_indirect", name)

    def test_relro_slot_mid_and_out_of_range_targets_rejected(self):
        for addend, what in ((TEXT_VA + 1, "mid"), (0x999999, "out-of-range")):
            with self.subTest(what):
                elf = jump_table_elf(reloc_addend=addend)
                self.assertAnalyzerFail(elf, self._spec(elf), 0, "target_closure", what)

    def test_relro_wrong_reloc_type_rejected_at_parse(self):
        e = jump_table_elf(reloc_type=7)  # R_X86_64_JUMP_SLOT
        self.assertElfReject(e, "elf_bounds", "jump slot reloc")
        e2 = jump_table_elf(reloc_type=R_X86_64_IRELATIVE)
        self.assertElfReject(e2, "ifunc", "irelative")

    def test_overlapping_relocations_rejected(self):
        # two RELATIVE relocs whose 8-byte slots overlap by 4 bytes
        body = simple_text_elf(hx("c3"))
        # mutate rodata/rela via a dedicated build
        data = bytearray(0x100)
        rela = (struct.pack("<QQq", 0x402000, R_X86_64_RELATIVE, 0x401000)
                + struct.pack("<QQq", 0x402004, R_X86_64_RELATIVE, 0x401001))
        ro = bytearray(0x100)
        ro[0:len(rela)] = rela
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA, data=body[0x1000:0x2000], align=0x1000),
            dict(flags=PF_R | PF_W, offset=DATA_OFF, vaddr=DATA_VA, data=bytes(data), align=0x1000),
            dict(flags=PF_R, offset=RODATA_OFF, vaddr=RODATA_VA, data=bytes(ro), align=0x1000),
        ]
        dyn = [(DT_RELA, RODATA_VA), (DT_RELASZ, len(rela)), (DT_RELAENT, 24)]
        e = build_elf64(loads, entry=TEXT_VA, dynamic_entries=dyn,
                        dynamic_vaddr=DATA_VA + 0x80, file_size=0x4000)
        self.assertElfReject(e, "elf_bounds", "overlap")

    def test_missing_or_invalid_section_names_keeps_slot_unreadable(self):
        # PF_W-clear rodata slot still readable without sections (frozen path)
        ro = bytearray(16)
        ro[0:8] = struct.pack("<Q", TEXT_VA + 6)
        body = hx("ff25") + struct.pack("<i", 0x402000 - (TEXT_VA + 6)) + hx("90c3")
        loads = [
            dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA, data=body, align=0x1000),
            dict(flags=PF_R, offset=0x2000, vaddr=0x402000, data=bytes(ro), align=0x1000),
        ]
        e = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x3000)
        self.assertEqual(parse_elf(e).pointer_slot(0x402000), TEXT_VA + 6)
        # writable data slot without section table is rejected conservatively
        e_rw = jump_table_elf(section_name=".data.rel.ro")
        # break section header table (e_shoff = 0, e_shnum = 0) while keeping RELRO
        e_bad = bytearray(e_rw)
        struct.pack_into("<Q", e_bad, 40, 0)
        struct.pack_into("<HHH", e_bad, 58, 64, 0, 0)
        e_bad = bytes(e_bad)
        parsed = parse_elf(e_bad)
        self.assertEqual(parsed.sections, [])
        self.assertIsNone(parsed.pointer_slot(SLOT_VA))
        self.assertAnalyzerFail(e_bad, self._spec(e_bad), 0, "unsupported_indirect",
                                "sections ignored/slot unreadable")

    def test_relro_slot_mismatched_section_file_bytes_rejected(self):
        # Section claims .data.rel.ro at DATA_VA but its file offset points at
        # different bytes than the PT_LOAD mapping -> not validated, unreadable.
        elf = bytearray(jump_table_elf(use_reloc=False))
        # mutate .data.rel.ro section sh_offset (find via parsed sections)
        img = parse_elf(bytes(elf))
        idx = [s.index for s in img.sections if s.name == ".data.rel.ro"][0]
        # e_shoff at header offset 40; section header entry idx
        shoff = struct.unpack_from("<Q", elf, 40)[0]
        off = shoff + idx * 64
        cur_off = struct.unpack_from("<Q", elf, off + 24)[0]
        struct.pack_into("<Q", elf, off + 24, cur_off + 0x200)
        parsed = parse_elf(bytes(elf))
        self.assertIsNone(parsed.pointer_slot(SLOT_VA))
        self.assertAnalyzerFail(bytes(elf), self._spec(bytes(elf)), 0,
                                "unsupported_indirect", "section bytes mismatch")

    def test_relro_pointer_slot_consistent_for_dyn_witness_source(self):
        # ro_bytes stays PF_W-clear-only; .data.rel.ro is accepted only for
        # pointer slots, so a DynEntry rodata_const source in .data.rel.ro is
        # not accepted as read-only constant data.
        elf = jump_table_elf()
        img = parse_elf(elf)
        self.assertIsNone(img.ro_bytes(SLOT_VA, 8))
        self.assertIsNotNone(img.relro_bytes(SLOT_VA, 8))


# =========================================================================== 2 dynamic tags

class TestDynamicTagPolicy(Base):
    def _base_elf(self, extra):
        return build_base5_elf(dynamic_extra=extra)

    def test_inert_dynamic_tags_accepted(self):
        inert = [
            (DT_STRTAB, 0x402000), (DT_SYMTAB, 0x402010), (DT_STRSZ, 16),
            (DT_SYMENT, 24), (DT_HASH, 0x402000), (DT_GNU_HASH, 0x402000),
            (DT_PLTGOT, 0x402000), (DT_SONAME, 1), (DT_RPATH, 2),
            (DT_RUNPATH, 2), (DT_FLAGS, 0), (DT_FLAGS_1, 0x08000000),
            (DT_DEBUG, 0), (DT_BIND_NOW, 0), (DT_RELACOUNT, 0),
            (DT_SYMBOLIC, 0), (DT_PLTREL, DT_RELA),
            (DT_INIT, 0), (DT_FINI, 0),
            (DT_INIT_ARRAY, 0), (DT_INIT_ARRAYSZ, 0),
            (DT_FINI_ARRAY, 0), (DT_FINI_ARRAYSZ, 0),
            (DT_PREINIT_ARRAY, 0), (DT_PREINIT_ARRAYSZ, 0),
            (DT_VERSYM, 0x402000), (DT_VERDEF, 0), (DT_VERDEFNUM, 0),
            (DT_VERNEED, 0), (DT_VERNEEDNUM, 0),
        ]
        for tag, val in inert:
            with self.subTest(tag=hex(tag)):
                elf = self._base_elf([(tag, val)])
                parse_elf(elf)
                cert, cb = analyze(elf, base5_specs(), 0)
                self.assertAccept(check(elf, cb))

    def test_inert_dynamic_tags_combined_accepted(self):
        extra = [
            (DT_STRTAB, 0x402000), (DT_SYMTAB, 0x402010), (DT_STRSZ, 16),
            (DT_SYMENT, 24), (DT_FLAGS, 0), (DT_FLAGS_1, 0x08000000),
            (DT_PLTREL, DT_RELA), (DT_JMPREL, 0x402000), (DT_PLTRELSZ, 0),
        ]
        elf = self._base_elf(extra)
        cert, cb = analyze(elf, base5_specs(), 0)
        self.assertAccept(check(elf, cb))

    def test_needed_still_rejected(self):
        self.assertElfReject(self._base_elf([(DT_NEEDED, 1)]), "dynamic_needed")

    def test_init_and_fini_variants_rejected(self):
        cases = [
            [(DT_INIT, 0x401000)],
            [(DT_FINI, 0x401000)],
            [(DT_INIT_ARRAY, 0x402000), (DT_INIT_ARRAYSZ, 8)],
            [(DT_FINI_ARRAY, 0x402000), (DT_FINI_ARRAYSZ, 8)],
            [(DT_INIT_ARRAY, 0x402000)],            # pointer without size
            [(DT_INIT_ARRAYSZ, 8)],                 # size without pointer
            [(DT_FINI_ARRAY, 0x402000)],
            [(DT_FINI_ARRAYSZ, 8)],
            [(DT_PREINIT_ARRAY, 0x402000), (DT_PREINIT_ARRAYSZ, 8)],
            [(DT_PREINIT_ARRAY, 0x402000)],
            [(DT_PREINIT_ARRAYSZ, 8)],
        ]
        for extra in cases:
            with self.subTest(extra=extra):
                self.assertElfReject(self._base_elf(extra), "init_code")

    def test_textrel_flag_and_tag_rejected(self):
        self.assertElfReject(self._base_elf([(DT_TEXTREL, 0)]), "writable_text")
        self.assertElfReject(self._base_elf([(DT_FLAGS, 0x4)]), "writable_text")

    def test_unsupported_dynamic_tags_rejected(self):
        for extra in ([(0x6FFFFDF5, 0)], [(0x60000000, 0)]):
            with self.subTest(extra=extra):
                self.assertElfReject(self._base_elf(extra), "elf_bounds")

    def test_duplicate_dynamic_tag_rejected(self):
        self.assertElfReject(self._base_elf([(DT_STRTAB, 0x402000)] * 2), "elf_bounds")

    def test_dynamic_metadata_validation(self):
        cases = [
            [(DT_RELAENT, 16)],
            [(DT_SYMENT, 16)],
            [(DT_PLTREL, 17)],
            [(DT_REL, 0x402000)],
            [(DT_RELSZ, 0)],
            [(DT_RELENT, 24)],
            [(DT_RELR, 0x402000)],
            [(DT_RELRSZ, 8)],
            [(DT_RELRENT, 8)],
            [(DT_PLTRELSZ, 0)],
            [(DT_JMPREL, 0x402000)],
        ]
        for extra in cases:
            with self.subTest(extra=extra):
                self.assertElfReject(self._base_elf(extra), "elf_bounds")

    def test_rela_without_size_and_size_without_rela_rejected(self):
        elf = build_base5_elf(dynamic=[(DT_RELA, 0x402100), (DT_RELAENT, 24)])
        self.assertElfReject(elf, "elf_bounds", "RELA without RELASZ")
        elf2 = build_base5_elf(dynamic=[(DT_RELASZ, 24), (DT_RELAENT, 24)])
        self.assertElfReject(elf2, "elf_bounds", "RELASZ without RELA")

    def test_jmprel_rela_table_still_validated(self):
        # nonzero JMPREL with an unsupported relocation type still rejects
        ro = bytearray(0x118)
        ro[0x100:0x118] = struct.pack("<QQq", 0x402000, 7, 0)
        elf = build_base5_elf(dynamic=[(DT_JMPREL, 0x402100), (DT_PLTRELSZ, 24),
                                       (DT_PLTREL, DT_RELA)], rodata=bytes(ro))
        self.assertElfReject(elf, "elf_bounds", "JUMP_SLOT unsupported")


# =========================================================================== 3 symbols

class TestSymbolDerivedFunctions(Base):
    SYMS = [
        ("func_b", 1, TEXT_VA + 0x100, 3),   # intentionally unsorted in table
        ("func_a", 1, TEXT_VA + 0x0, 1),
    ]

    def test_discover_functions_symtab_sorted_and_strict(self):
        elf = symbol_elf(symtab_symbols=self.SYMS)
        specs, names = discover_functions(elf, "auto")
        self.assertEqual(specs, [FuncSpec(0, TEXT_VA, 1),
                                 FuncSpec(1, TEXT_VA + 0x100, 3)])
        self.assertEqual(names, {0: "func_a", 1: "func_b"})
        self.assertEqual(discover_functions(elf, "symtab"), (specs, names))

    def test_discover_functions_dynsym_only_and_auto(self):
        elf = symbol_elf(dynsym_symbols=self.SYMS)
        for src in ("auto", "dynsym"):
            specs, names = discover_functions(elf, src)
            self.assertEqual(specs, [FuncSpec(0, TEXT_VA, 1),
                                     FuncSpec(1, TEXT_VA + 0x100, 3)])
            self.assertEqual(names[0], "func_a")
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "symtab")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_auto_prefers_symtab_over_dynsym(self):
        symtab_syms = [("sym_a", 1, TEXT_VA, 1)]
        dynsym_syms = [("dyn_b", 1, TEXT_VA + 0x100, 3)]
        elf = symbol_elf(symtab_symbols=symtab_syms, dynsym_symbols=dynsym_syms)
        s_auto, n_auto = discover_functions(elf, "auto")
        self.assertEqual(n_auto, {0: "sym_a"})
        s_dyn, n_dyn = discover_functions(elf, "dynsym")
        self.assertEqual(n_dyn, {0: "dyn_b"})
        self.assertEqual(s_dyn, [FuncSpec(0, TEXT_VA + 0x100, 3)])
        s_sym, n_sym = discover_functions(elf, "symtab")
        self.assertEqual(n_sym, {0: "sym_a"})

    def test_symbol_derived_job_parse_and_emit_verified(self):
        elf = symbol_elf(symtab_symbols=self.SYMS)
        job = parse_job_bytes(symbol_job_bytes("symtab"))
        self.assertEqual(job.symbol_source, "symtab")
        self.assertEqual(job.functions, ())
        self.assertEqual(job.names, {})
        self.assertEqual(job.symbol_source, "symtab")
        res = emit_job(job, elf)
        self.assertEqual(res.status, "verified")
        self.assertEqual(res.policy, "claim")
        self.assertEqual([(f.mir_id, f.entry, f.size) for f in res.cert.functions],
                         [(0, TEXT_VA, 1), (1, TEXT_VA + 0x100, 3)])
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])
        # explicit root id 1 works
        res1 = emit_job(parse_job_bytes(symbol_job_bytes("auto", root_id=1)), elf)
        self.assertEqual(res1.status, "verified")
        self.assertEqual(res1.cert.root.entry, TEXT_VA + 0x100)
        # default source is auto
        doc = json.loads(symbol_job_bytes().decode())
        doc["symbols"] = {}
        job_auto = parse_job_bytes(json.dumps(doc).encode())
        self.assertEqual(job_auto.symbol_source, "auto")
        self.assertEqual(emit_job(job_auto, elf).status, "verified")

    def test_symbol_discovery_failures_become_elf_analyzer_failures(self):
        cases = [
            ("undefined", dict(symtab_symbols=[("undef", SHN_UNDEF, 0, 1)])),
            ("zero_size", dict(symtab_symbols=[("zero", 1, TEXT_VA, 0)])),
            ("out_of_section", dict(symtab_symbols=[("oor", 1, TEXT_VA + 0x1FF, 8)])),
            ("overlap", dict(symtab_symbols=[("a", 1, TEXT_VA, 4),
                                             ("b", 1, TEXT_VA + 2, 1)])),
            ("non_exec_section", dict(symtab_symbols=[("data", 2, RODATA_VA, 4)])),
            ("special_shndx", dict(symtab_symbols=[("abs", SHN_ABS, TEXT_VA, 1)])),
            ("bad_entsize", dict(symtab_symbols=self.SYMS, sym_entriesize=16)),
            ("bad_link", dict(symtab_symbols=self.SYMS, sym_link_override=0)),
            ("no_symbols", dict()),
        ]
        for what, kwargs in cases:
            with self.subTest(what):
                elf = symbol_elf(**kwargs)
                with self.assertRaises(Reject) as cm:
                    discover_functions(elf, "auto")
                self.assertEqual(cm.exception.code, "elf_bounds", what)
                job = parse_job_bytes(symbol_job_bytes("auto"))
                res = emit_job(job, elf)
                self.assertEqual(res.status, "analyzer_failed", what)
                self.assertEqual(res.failure["class"], "elf", what)
                self.assertIn("elf_bounds", res.failure["detail"], what)
                self.assertIsNone(res.cert_bytes)
                self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf), [])

    def test_symbol_discovery_rejects_outside_exec_pt_load(self):
        # symbol in an SHF_ALLOC|SHF_EXECINSTR section not mapped by RX PT_LOAD
        elf = symbol_elf(
            symtab_symbols=[("ghost", 3, 0x500000, 4)],
            extra_sections=[dict(
                name=".ghost", type=SHT_PROGBITS,
                flags=SHF_ALLOC | SHF_EXECINSTR, addr=0x500000, offset=0,
                size=0, addralign=16)],
        )
        with self.assertRaises(Reject) as cm:
            discover_functions(elf, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")

    def test_symbol_discovery_no_sections_and_bad_source(self):
        with self.assertRaises(Reject) as cm:
            discover_functions(jump_table_elf_without_sections(), "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")
        with self.assertRaises(ValueError):
            discover_functions(symbol_elf(symtab_symbols=self.SYMS), "bogus")

    def test_symbol_job_schema_rejections(self):
        def bad(doc, what):
            with self.subTest(what):
                with self.assertRaises(Reject) as cm:
                    parse_job_bytes(json.dumps(doc).encode())
                self.assertEqual(cm.exception.code, "malformed", what)

        base = {"format": JOB_FORMAT, "elf": "x.elf", "root_id": 0}
        ok = dict(base, symbols={"source": "auto"})
        parse_job_bytes(json.dumps(ok).encode())
        bad(dict(base), "neither functions nor symbols")
        bad(dict(base, functions=[{"mir_id": 0, "entry": 1, "size": 1}],
                 symbols={}), "both forms")
        bad(dict(base, symbols=[]), "symbols not object")
        bad(dict(base, symbols={"source": "nope"}), "bad source")
        bad(dict(base, symbols={"source": "auto", "extra": 1}), "unknown symbols key")
        bad(dict(base, symbols={"source": 3}), "non-string source")
        # explicit job schema still works unchanged
        job = parse_job_bytes(json.dumps(
            dict(base, functions=[{"mir_id": 0, "entry": "0x1000", "size": 4}])).encode())
        self.assertIsNone(job.symbol_source)
        self.assertEqual(len(job.functions), 1)

    def test_symbol_job_on_fixture_without_sections_fails_elf(self):
        from fixtures_elf import rattle_pie as rp
        job = parse_job_bytes(symbol_job_bytes("auto"))
        res = emit_job(job, rp.build_rattle_pie())
        self.assertEqual(res.status, "analyzer_failed")
        self.assertEqual(res.failure["class"], "elf")


def jump_table_elf_without_sections():
    """Minimal no-section ELF with writable jump-table slot (for symbol absence)."""
    body = hx("c3")
    loads = [dict(flags=PF_R | PF_X, offset=TEXT_OFF, vaddr=TEXT_VA,
                  data=body, align=0x1000)]
    return build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x2000)


# =========================================================================== 4 alignment

class TestLoadAlignment(Base):
    def test_p_align_0x200000_and_nonzero_first_load_vaddr_accept(self):
        body = hx("55 5d c3")
        first = bytearray(0x400)
        loads = [
            dict(flags=PF_R, offset=0x0, vaddr=0x200000, data=bytes(first), align=0x200000),
            dict(flags=PF_R | PF_X, offset=0x1000, vaddr=0x201000, data=body, align=0x200000),
            dict(flags=PF_R, offset=0x2000, vaddr=0x202000, data=b"\x00" * 16, align=0x200000),
        ]
        secs = [dict(name=".text", type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_EXECINSTR,
                     addr=0x201000, offset=0x1000, size=len(body), addralign=16)]
        elf = build_elf64(loads, entry=0x201000, sections=secs, file_size=0x4000)
        img = parse_elf(elf)
        self.assertEqual([s.align for s in img.load_segments], [0x200000] * 3)
        cert, cb = analyze(elf, [FuncSpec(0, 0x201000, len(body))], 0)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertAccept(check(elf, cb))

    def test_p_align_0x200000_congruence_violation_rejected(self):
        body = hx("c3")
        loads = [
            dict(flags=PF_R | PF_X, offset=0x1000, vaddr=TEXT_VA, data=body, align=0x200000),
            dict(flags=PF_R, offset=0x2000, vaddr=0x402000, data=b"\x00" * 16, align=0x1000),
        ]
        # mutate text p_align to 0x200000 and vaddr to 0x402000
        # (offset 0x1000 != vaddr 0x402000 mod 0x200000)
        elf = bytearray(build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x3000))
        struct.pack_into("<Q", elf, 64 + 48, 0x200000)
        struct.pack_into("<Q", elf, 64 + 16, TEXT_VA + 0x1000)
        self.assertElfReject(bytes(elf), "elf_bounds", "align congruence")

    def test_p_align_non_power_of_two_rejected(self):
        body = hx("c3")
        loads = [
            dict(flags=PF_R | PF_X, offset=0x1000, vaddr=TEXT_VA, data=body, align=0x1000),
            dict(flags=PF_R, offset=0x2000, vaddr=0x402000, data=b"\x00" * 16, align=0x1000),
        ]
        elf = bytearray(build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x3000))
        struct.pack_into("<Q", elf, 64 + 48, 0x3000)
        self.assertElfReject(bytes(elf), "elf_bounds", "not power of two")

    def test_p_align_zero_or_one_uses_page_congruence(self):
        body = hx("c3")
        for align in (0, 1):
            with self.subTest(align=align):
                loads = [
                    dict(flags=PF_R | PF_X, offset=0x1000, vaddr=TEXT_VA,
                         data=body, align=align),
                    dict(flags=PF_R, offset=0x2000, vaddr=0x402000,
                         data=b"\x00" * 16, align=0x1000),
                ]
                elf = build_elf64(loads, entry=TEXT_VA, sections=(), file_size=0x3000)
                parse_elf(elf)
                # non-congruent mod 4096 still rejected conservatively
                bad = bytearray(elf)
                struct.pack_into("<Q", bad, 64 + 16, TEXT_VA + 1)
                self.assertElfReject(bytes(bad), "elf_bounds")

    def test_standard_page_align_fixture_unchanged(self):
        elf, specs = base5_elf_and_specs()
        img = parse_elf(elf)
        self.assertTrue(all(s.align == 0x1000 for s in img.load_segments))
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))
        # frozen misaligned +1 rejection still holds
        bad = bytearray(elf)
        off = 64 + 56 + 16  # second phdr (rodata) p_vaddr
        v = struct.unpack_from("<Q", bad, off)[0]
        struct.pack_into("<Q", bad, off, v + 1)
        self.assertElfReject(bytes(bad), "elf_bounds")
        # first PT_LOAD vaddr offset + p_align 0x1000 accepted
        body = hx("c3")
        loads = [
            dict(flags=PF_R, offset=0x0, vaddr=0x400000, data=b"\x00" * 0x400, align=0x1000),
            dict(flags=PF_R | PF_X, offset=0x2000, vaddr=0x402000, data=body, align=0x1000),
        ]
        e2 = build_elf64(loads, entry=0x402000, sections=(), file_size=0x4000)
        cert2, cb2 = analyze(e2, [FuncSpec(0, 0x402000, 1)], 0)
        self.assertAccept(check(e2, cb2))

    def test_text_load_high_align_with_congruent_offset(self):
        # text first load at vaddr 0x400000 offset 0x1000? congruence requires
        # mod 0x200000 equality; choose offset 0x100000 vaddr 0x400000 only if
        # file large enough, so instead use vaddr 0x400000 offset 0 (headers)
        # and text second load at offset 0x200000? Keep small: offset 0 with
        # vaddr 0x200000 for headers and text at offset 0x1000 vaddr 0x201000
        # is already exercised above. Here test exact p_align boundary: 0x1000
        # vs 0x2000.
        body = hx("c3")
        loads = [
            dict(flags=PF_R | PF_X, offset=0x2000, vaddr=0x402000,
                 data=body, align=0x2000),
            dict(flags=PF_R, offset=0x4000, vaddr=0x404000,
                 data=b"\x00" * 16, align=0x2000),
        ]
        elf = build_elf64(loads, entry=0x402000, sections=(), file_size=0x5000)
        parse_elf(elf)
        bad = bytearray(elf)
        struct.pack_into("<Q", bad, 64 + 16, 0x402001)
        self.assertElfReject(bytes(bad), "elf_bounds")


if __name__ == "__main__":
    unittest.main()
