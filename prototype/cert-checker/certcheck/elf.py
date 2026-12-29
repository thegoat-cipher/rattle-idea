"""Minimal ELF64 (x86-64, little-endian) reader for the checker.

Design reference: certificate-checker-design-2026-12-23.md section 2.2 step 3-5.
Program headers, PT_LOAD, PT_INTERP, PT_GNU_RELRO, PT_DYNAMIC (Elf64_Dyn) and
RELA relocations are interpreted. Accepted object types:
  * ET_DYN: static PIE / shared-object shape (base-0 link-time addresses); and
  * ET_EXEC: strictly static non-PIE only -- no PT_INTERP, no PT_DYNAMIC (so no
    DT_NEEDED/DT_INIT/DT_FINI/RELA), and e_entry inside an executable PT_LOAD
    file range. Fixed link-time virtual addresses are runtime addresses.
Section headers are optional: when they are
absent or structurally invalid they are ignored (the frozen P11 behaviour), but
when valid they are used only for two conservative extensions:
  * validated ``.data.rel.ro`` / ``.data.rel.ro.local`` jump-table slots
    (SHT_PROGBITS, SHF_ALLOC|SHF_WRITE, no SHF_EXECINSTR, fully covered by a
    PT_GNU_RELRO segment and mapped by PF_W PT_LOAD file bytes); and
  * STT_FUNC symbol discovery from ``.symtab`` / ``.dynsym`` via
    :meth:`ElfImage.function_symbols` (used by the tooling job driver).
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .errors import Reject

PT_NULL = 0
PT_LOAD = 1
PT_DYNAMIC = 2
PT_INTERP = 3
PT_NOTE = 4
PT_SHLIB = 5
PT_PHDR = 6
PT_GNU_RELRO = 0x6474E552

PF_X = 0x1
PF_W = 0x2
PF_R = 0x4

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
SHN_LORESERVE = 0xFF00
SHN_ABS = 0xFFF1
SHN_COMMON = 0xFFF2
SHN_XINDEX = 0xFFFF

STB_LOCAL = 0
STT_FUNC = 2

ELF64_SHDR_SIZE = 64
ELF64_SYM_SIZE = 24

ET_EXEC = 2
ET_DYN = 3
EM_X86_64 = 62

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
DT_SYMTAB_SHNDX = 34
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

R_X86_64_NONE = 0
R_X86_64_RELATIVE = 8
R_X86_64_IRELATIVE = 37

U64_MOD = 1 << 64
MAX_ADDR = 1 << 40
ADDR_HARD_LIMIT = 1 << 48
MAX_SECTIONS = 65536
ELF_PAGE_SIZE = 4096

# Dynamic tags whose runtime effect is only bookkeeping / symbol naming and
# which cannot redirect or add code when DT_NEEDED, DT_INIT*, DT_FINI*,
# DT_TEXTREL and non-RELATIVE relocations are absent.
_DT_INERT_TAGS = frozenset({
    DT_PLTGOT, DT_HASH, DT_STRTAB, DT_SYMTAB, DT_STRSZ, DT_SYMENT,
    DT_SONAME, DT_RPATH, DT_SYMBOLIC, DT_DEBUG, DT_BIND_NOW, DT_RUNPATH,
    DT_FLAGS, DT_FLAGS_1, DT_GNU_HASH, DT_VERSYM, DT_RELACOUNT,
    DT_VERDEF, DT_VERDEFNUM, DT_VERNEED, DT_VERNEEDNUM,
})

# Standard RELRO section names eligible for pointer-slot reads.
_RELRO_SECTION_NAMES = frozenset({".data.rel.ro", ".data.rel.ro.local"})


@dataclass(frozen=True)
class Segment:
    p_type: int
    flags: int
    offset: int
    vaddr: int
    filesz: int
    memsz: int
    align: int

    @property
    def is_exec(self) -> bool:
        return bool(self.flags & PF_X)

    @property
    def is_write(self) -> bool:
        return bool(self.flags & PF_W)

    @property
    def end(self) -> int:
        return self.vaddr + self.filesz

    @property
    def mem_end(self) -> int:
        return self.vaddr + self.memsz


@dataclass(frozen=True)
class Section:
    index: int
    name: Optional[str]
    sh_type: int
    flags: int
    addr: int
    offset: int
    size: int
    link: int
    info: int
    addralign: int
    entsize: int


@dataclass(frozen=True)
class Relocation:
    r_offset: int
    r_type: int
    r_addend: int


@dataclass(frozen=True)
class FunctionSymbol:
    """Deterministically discovered STT_FUNC symbol (validated against exec PT_LOAD)."""
    name: str
    entry: int
    size: int
    table: str          # ".symtab" or ".dynsym"
    shndx: int
    index: int          # symbol index inside the table


def _read_sections(data: bytes, n: int, e_shoff: int, e_shentsize: int,
                   e_shnum: int, e_shstrndx: int) -> List[Section]:
    """Parse optional section headers; return [] when absent/invalid.

    Section headers are informational for the checker except for the explicit
    RELRO/symbol extensions, so malformed tables are ignored rather than
    rejected (preserves the frozen "sections ignored" acceptance).
    """
    if e_shoff == 0 and e_shnum == 0 and e_shstrndx == 0:
        return []
    if e_shentsize != ELF64_SHDR_SIZE:
        return []
    if e_shoff == 0 or e_shoff > n or e_shoff + ELF64_SHDR_SIZE > n:
        return []
    raw0 = struct.unpack_from("<IIQQQQIIQQ", data, e_shoff)
    if e_shnum == 0:
        e_shnum = raw0[5]
    if e_shstrndx == SHN_XINDEX:
        e_shstrndx = raw0[6]
    if e_shnum <= 0 or e_shnum > MAX_SECTIONS:
        return []
    if e_shoff + e_shnum * ELF64_SHDR_SIZE > n:
        return []
    raw_sections = []
    for i in range(e_shnum):
        off = e_shoff + i * ELF64_SHDR_SIZE
        sh = struct.unpack_from("<IIQQQQIIQQ", data, off)
        (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size,
         sh_link, sh_info, sh_addralign, sh_entsize) = sh
        if sh_type not in (SHT_NULL, SHT_NOBITS):
            if sh_offset > n or sh_size > n - sh_offset:
                return []
        raw_sections.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset,
                             sh_size, sh_link, sh_info, sh_addralign, sh_entsize))

    strtab: Optional[bytes] = None
    if 0 < e_shstrndx < e_shnum:
        st = raw_sections[e_shstrndx]
        if st[1] == SHT_STRTAB and st[4] <= n and st[5] <= n - st[4]:
            strtab = data[st[4]:st[4] + st[5]]

    sections: List[Section] = []
    for i, sh in enumerate(raw_sections):
        (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size,
         sh_link, sh_info, sh_addralign, sh_entsize) = sh
        name: Optional[str] = None
        if strtab is not None:
            if sh_name == 0:
                name = ""
            elif sh_name < len(strtab):
                end = strtab.find(b"\x00", sh_name)
                if end >= 0:
                    name = strtab[sh_name:end].decode("latin-1")
        sections.append(Section(
            index=i, name=name, sh_type=sh_type, flags=sh_flags,
            addr=sh_addr, offset=sh_offset, size=sh_size, link=sh_link,
            info=sh_info, addralign=sh_addralign, entsize=sh_entsize,
        ))
    return sections


class ElfImage:
    """Parsed ELF with bounds-checked translation helpers."""

    def __init__(self, data: bytes, segments: List[Segment], relocs: List[Relocation],
                 sections: Optional[List[Section]] = None):
        self.data = data
        self.segments = segments
        self.relocs = relocs
        self.sections = list(sections) if sections else []
        self.exec_segments = [s for s in segments if s.p_type == PT_LOAD and s.is_exec]
        self.load_segments = [s for s in segments if s.p_type == PT_LOAD]
        self.relro_segments = [s for s in segments if s.p_type == PT_GNU_RELRO]
        self.relative_by_offset: Dict[int, Relocation] = {
            r.r_offset: r for r in relocs if r.r_type == R_X86_64_RELATIVE
        }

    # ---- translation -----------------------------------------------------

    def exec_bytes(self, vaddr: int, length: int) -> Optional[bytes]:
        """Return `length` executable bytes at `vaddr` from one PF_X PT_LOAD, or None."""
        if length < 0:
            return None
        for s in self.exec_segments:
            if vaddr >= s.vaddr and vaddr + length <= s.vaddr + s.filesz:
                off = s.offset + (vaddr - s.vaddr)
                return self.data[off:off + length]
        return None

    def exec_segment_for(self, vaddr: int) -> Optional[Segment]:
        for s in self.exec_segments:
            if s.vaddr <= vaddr < s.vaddr + s.filesz:
                return s
        return None

    def ro_bytes(self, vaddr: int, length: int) -> Optional[bytes]:
        """Read link-time bytes from a PF_W-clear PT_LOAD (file bytes only)."""
        if length < 0:
            return None
        for s in self.load_segments:
            if s.is_write:
                continue
            if vaddr >= s.vaddr and vaddr + length <= s.vaddr + s.filesz:
                off = s.offset + (vaddr - s.vaddr)
                return self.data[off:off + length]
        return None

    def load_file_range(self, vaddr: int, length: int) -> Optional[bytes]:
        """Any PT_LOAD file bytes (used for relocation tables)."""
        if length < 0:
            return None
        for s in self.load_segments:
            if vaddr >= s.vaddr and vaddr + length <= s.vaddr + s.filesz:
                off = s.offset + (vaddr - s.vaddr)
                return self.data[off:off + length]
        return None

    # ---- RELRO section validation ---------------------------------------

    def _section_relro_bytes(self, sec: Section, addr: int, length: int) -> Optional[bytes]:
        """Return bytes for [addr, addr+length) inside a validated RELRO section."""
        if sec.name not in _RELRO_SECTION_NAMES:
            return None
        if sec.sh_type != SHT_PROGBITS:
            return None
        if not (sec.flags & SHF_ALLOC) or not (sec.flags & SHF_WRITE):
            return None
        if sec.flags & SHF_EXECINSTR:
            return None
        if sec.size == 0 or sec.addr + sec.size >= U64_MOD:
            return None
        if addr < sec.addr or addr + length > sec.addr + sec.size:
            return None
        # Section must be fully covered at page granularity by the RELRO
        # protection that loaders actually apply (mprotect works on whole
        # pages).  glibc rounds the RELRO end DOWN to a page boundary and
        # (pre multi-RELRO support) only honours the last PT_GNU_RELRO; newer
        # glibc also rounds the start UP unless the segment starts a PT_LOAD.
        # Require every PT_GNU_RELRO to cover the section's pages, which is
        # sound for both single-segment and all-segments loader policies.
        if not self.relro_segments:
            return None
        page = ELF_PAGE_SIZE
        sec_page = sec.addr & ~(page - 1)
        sec_end_page = (sec.addr + sec.size + page - 1) & ~(page - 1)
        for rel in self.relro_segments:
            if not rel.memsz or rel.vaddr > sec.addr:
                return None
            if rel.vaddr + rel.memsz >= U64_MOD:
                return None
            rel_end_page = (rel.vaddr + rel.memsz) & ~(page - 1)
            at_load_start = any(ld.vaddr == rel.vaddr for ld in self.load_segments)
            if at_load_start or (rel.vaddr & (page - 1)) == 0:
                rel_start_page = rel.vaddr & ~(page - 1)
            else:
                rel_start_page = (rel.vaddr + page - 1) & ~(page - 1)
            if rel_start_page > sec_page or sec_end_page > rel_end_page:
                return None
        # Authoritative runtime bytes come from the PF_W PT_LOAD mapping.
        load_bytes = None
        for s in self.load_segments:
            if not s.is_write:
                continue
            if sec.addr >= s.vaddr and sec.addr + sec.size <= s.vaddr + s.filesz:
                off = s.offset + (sec.addr - s.vaddr)
                load_bytes = self.data[off:off + sec.size]
                break
        if load_bytes is None:
            return None
        # Section file bytes must agree with the PT_LOAD mapping of the same range.
        if sec.offset > len(self.data) or sec.size > len(self.data) - sec.offset:
            return None
        if self.data[sec.offset:sec.offset + sec.size] != load_bytes:
            return None
        rel = addr - sec.addr
        return load_bytes[rel:rel + length]

    def relro_bytes(self, vaddr: int, length: int) -> Optional[bytes]:
        """Read bytes from a validated .data.rel.ro / .data.rel.ro.local section."""
        if length < 0:
            return None
        for sec in self.sections:
            if sec.name not in _RELRO_SECTION_NAMES:
                continue
            if sec.addr <= vaddr and vaddr + length <= sec.addr + sec.size:
                return self._section_relro_bytes(sec, vaddr, length)
        return None

    def pointer_slot_bytes(self, slot_addr: int) -> Optional[bytes]:
        """Bytes of an 8-byte pointer slot readable at link/runtime load time.

        PF_W-clear PT_LOAD bytes are accepted as before; otherwise the slot must
        lie wholly inside a validated RELRO ``.data.rel.ro`` section.
        """
        b = self.ro_bytes(slot_addr, 8)
        if b is not None:
            return b
        return self.relro_bytes(slot_addr, 8)

    def pointer_slot(self, slot_addr: int) -> Optional[int]:
        """Link-time pointer value with the same policy as checker._ro_pointer."""
        raw = self.pointer_slot_bytes(slot_addr)
        if raw is None:
            return None
        rel = self.relative_by_offset.get(slot_addr)
        if rel is not None:
            return rel.r_addend & (U64_MOD - 1)
        return int.from_bytes(raw, "little")

    def reloc_qword(self, slot_addr: int) -> Optional[int]:
        """Value of an 8-byte pointer slot at link time (same slot policy)."""
        return self.pointer_slot(slot_addr)

    # ---- symbol-derived function discovery ------------------------------

    def _symbol_tables(self) -> Tuple[Optional[Section], Optional[Section]]:
        symtab = None
        dynsym = None
        for sec in self.sections:
            if sec.sh_type == SHT_SYMTAB:
                if symtab is not None:
                    raise Reject("elf_bounds", "multiple SHT_SYMTAB sections")
                symtab = sec
            elif sec.sh_type == SHT_DYNSYM:
                if dynsym is not None:
                    raise Reject("elf_bounds", "multiple SHT_DYNSYM sections")
                dynsym = sec
        return symtab, dynsym

    def _read_symtab(self, sec: Section, table_name: str) -> List[FunctionSymbol]:
        if sec.sh_type == SHT_NOBITS:
            raise Reject("elf_bounds", f"{table_name}: NOBITS symbol table")
        if sec.entsize != ELF64_SYM_SIZE:
            raise Reject("elf_bounds", f"{table_name}: symbol entry size is not 24")
        if sec.size % ELF64_SYM_SIZE != 0:
            raise Reject("elf_bounds", f"{table_name}: size not a multiple of 24")
        if sec.offset > len(self.data) or sec.size > len(self.data) - sec.offset:
            raise Reject("elf_bounds", f"{table_name}: file range out of file")
        if not (0 < sec.link < len(self.sections)):
            raise Reject("elf_bounds", f"{table_name}: bad linked string table index")
        st = self.sections[sec.link]
        if st.sh_type != SHT_STRTAB or st.sh_type == SHT_NOBITS:
            raise Reject("elf_bounds", f"{table_name}: linked section is not SHT_STRTAB")
        if st.offset > len(self.data) or st.size > len(self.data) - st.offset:
            raise Reject("elf_bounds", f"{table_name}: string table range out of file")
        strtab = self.data[st.offset:st.offset + st.size]
        count = sec.size // ELF64_SYM_SIZE
        if sec.info > count:
            raise Reject("elf_bounds", f"{table_name}: sh_info exceeds symbol count")

        out: List[FunctionSymbol] = []
        for i in range(count):
            off = sec.offset + i * ELF64_SYM_SIZE
            st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
                "<IBBHQQ", self.data, off)
            if (st_info & 0xF) != STT_FUNC:
                continue
            if st_shndx == SHN_UNDEF:
                raise Reject("elf_bounds", f"{table_name}: undefined STT_FUNC symbol at index {i}")
            if st_shndx >= SHN_LORESERVE:
                raise Reject("elf_bounds", f"{table_name}: special-section STT_FUNC symbol at index {i}")
            if st_shndx >= len(self.sections):
                raise Reject("elf_bounds", f"{table_name}: bad section index {st_shndx} at symbol {i}")
            ssec = self.sections[st_shndx]
            if (ssec.sh_type != SHT_PROGBITS or not (ssec.flags & SHF_ALLOC)
                    or not (ssec.flags & SHF_EXECINSTR)):
                raise Reject("elf_bounds", f"{table_name}: STT_FUNC symbol {i} is not in an executable alloc section")
            if st_size == 0:
                raise Reject("elf_bounds", f"{table_name}: zero-size STT_FUNC symbol at index {i}")
            if st_value + st_size >= U64_MOD:
                raise Reject("elf_bounds", f"{table_name}: STT_FUNC symbol {i} wraps 64-bit space")
            if st_value < ssec.addr or st_value + st_size > ssec.addr + ssec.size:
                raise Reject("elf_bounds", f"{table_name}: STT_FUNC symbol {i} outside its section")
            if self.exec_bytes(st_value, st_size) is None:
                raise Reject("elf_bounds", f"{table_name}: STT_FUNC symbol {i} outside executable PT_LOAD")
            if st_name >= len(strtab) and not (st_name == 0 and len(strtab) == 0):
                raise Reject("elf_bounds", f"{table_name}: symbol {i} name offset out of string table")
            if st_name == 0:
                name = ""
            else:
                end = strtab.find(b"\x00", st_name)
                if end < 0:
                    raise Reject("elf_bounds", f"{table_name}: symbol {i} name not NUL-terminated")
                name = strtab[st_name:end].decode("latin-1")
            out.append(FunctionSymbol(name=name, entry=st_value, size=st_size,
                                      table=table_name, shndx=st_shndx, index=i))

        out.sort(key=lambda s: (s.entry, s.size, s.name, s.index))
        for a, b in zip(out, out[1:]):
            if b.entry < a.entry + a.size:
                raise Reject("elf_bounds",
                             f"{table_name}: overlapping STT_FUNC symbols {a.name or a.index} and {b.name or b.index}")
        return out

    def function_symbols(self, source: str = "auto") -> List[FunctionSymbol]:
        """Discover validated STT_FUNC symbols in deterministic address order.

        source: "auto" (prefer SHT_SYMTAB, else SHT_DYNSYM), "symtab", "dynsym".
        Raises Reject("elf_bounds") on any structural or symbol validation error.
        """
        if source not in ("auto", "symtab", "dynsym"):
            raise ValueError(f"unknown symbol source {source!r}")
        if not self.sections:
            raise Reject("elf_bounds", "no section headers for symbol discovery")
        symtab, dynsym = self._symbol_tables()
        if source == "symtab" or (source == "auto" and symtab is not None):
            if symtab is None:
                raise Reject("elf_bounds", "no SHT_SYMTAB section")
            return self._read_symtab(symtab, ".symtab")
        if dynsym is None:
            raise Reject("elf_bounds", "no SHT_DYNSYM section")
        return self._read_symtab(dynsym, ".dynsym")


def default_elf() -> ElfImage:
    raise NotImplementedError


def parse_elf(data: bytes) -> ElfImage:
    """Parse and validate the ELF subset. Raises Reject with frozen codes."""
    n = len(data)
    if n < 16:
        raise Reject("elf_header", "file too short for e_ident")
    if data[:4] != b"\x7fELF":
        raise Reject("elf_header", "bad ELF magic")
    ei_class = data[4]
    ei_data = data[5]
    ei_version = data[6]
    if ei_class != 2:
        raise Reject("elf_header", "not ELFCLASS64")
    if ei_data != 1:
        raise Reject("elf_header", "not ELFDATA2LSB")
    if ei_version != 1:
        raise Reject("elf_header", "bad EI_VERSION")
    if n < 64:
        raise Reject("elf_bounds", "truncated ELF header")

    (e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, _e_flags,
     _e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(
        "<HHIQQQIHHHHHH", data, 16)

    if e_type not in (ET_DYN, ET_EXEC):
        raise Reject("elf_header", f"e_type {e_type} is not ET_DYN or ET_EXEC")
    if e_machine != EM_X86_64:
        raise Reject("elf_header", f"e_machine {e_machine} is not EM_X86_64")
    if e_version != 1:
        raise Reject("elf_header", f"e_version {e_version} is not 1")
    if e_phentsize != 56:
        raise Reject("elf_bounds", f"e_phentsize {e_phentsize} != 56")
    if e_phoff > n or e_phnum > 65536:
        raise Reject("elf_bounds", "program header table out of file")
    if e_phoff + e_phnum * 56 > n:
        raise Reject("elf_bounds", "program header table out of file")

    phdrs: List[Segment] = []
    for i in range(e_phnum):
        off = e_phoff + i * 56
        (p_type, p_flags, p_offset, p_vaddr, _p_paddr, p_filesz, p_memsz, p_align) = struct.unpack_from(
            "<IIQQQQQQ", data, off)
        phdrs.append(Segment(p_type, p_flags, p_offset, p_vaddr, p_filesz, p_memsz, p_align))

    # PT_INTERP rejects (static-pie only)
    for s in phdrs:
        if s.p_type == PT_INTERP:
            raise Reject("interp", "PT_INTERP present")

    # PT_LOAD validation
    loads: List[Segment] = []
    for s in phdrs:
        if s.p_type != PT_LOAD:
            continue
        if s.filesz > s.memsz:
            raise Reject("elf_bounds", "PT_LOAD p_filesz > p_memsz")
        if s.offset + s.filesz > n:
            raise Reject("elf_bounds", "PT_LOAD file range out of file")
        if s.vaddr >= U64_MOD or s.vaddr + s.memsz >= U64_MOD:
            raise Reject("elf_bounds", "PT_LOAD vaddr wraps 64-bit space")
        if s.vaddr >= ADDR_HARD_LIMIT or (s.memsz and s.vaddr + s.memsz > MAX_ADDR):
            raise Reject("elf_bounds", "PT_LOAD vaddr outside checker address range")
        # p_align: 0/1 mean no alignment; otherwise a power of two (ELF spec).
        if s.align not in (0, 1) and (s.align & (s.align - 1)) != 0:
            raise Reject("elf_bounds", "PT_LOAD p_align is not a power of two")
        # File offset and vaddr must agree modulo the page/segment alignment.
        # Always enforce at least the host page 4096 (frozen behaviour); for
        # larger p_align (e.g. 0x200000) enforce the ELF p_align congruence.
        mod = 4096 if s.align < 4096 else s.align
        if (s.offset % mod) != (s.vaddr % mod):
            raise Reject("elf_bounds", f"PT_LOAD p_offset !≡ p_vaddr (mod {mod:#x})")
        loads.append(s)

    # ET_EXEC: strictly static non-PIE only.  A fixed-address executable has
    # no loader-supplied base; any dynamic segment could bring in DT_NEEDED,
    # init/fini code or relocations that mutate link-time state, so reject the
    # whole shape rather than trying to model it.  The ELF entry point must
    # land in file-backed executable segment bytes (the checker resolves all
    # entries, symbols and jump-table slots as absolute link-time vaddrs).
    if e_type == ET_EXEC:
        if any(s.p_type == PT_DYNAMIC for s in phdrs):
            raise Reject("elf_header",
                         "ET_EXEC with PT_DYNAMIC is not supported (static non-PIE only)")
        if not any(e_entry >= s.vaddr and e_entry < s.vaddr + s.filesz
                   for s in loads if s.is_exec):
            raise Reject("elf_header",
                         f"ET_EXEC e_entry {e_entry:#x} is not inside executable PT_LOAD file bytes")

    # writable text
    for s in loads:
        if s.is_exec and s.is_write:
            raise Reject("writable_text", "PF_X segment also has PF_W set")

    # PT_LOAD segments must not overlap at page granularity.  Overlapping
    # mappings make flags/file bytes at an address ambiguous (a PF_W alias of
    # PF_R/PF_X text or of a read-only pointer slot makes it writable, and
    # different offsets map different bytes depending on loader order).
    page_ranges = []
    for s in loads:
        if s.memsz == 0:
            continue
        p_lo = s.vaddr & ~(ELF_PAGE_SIZE - 1)
        p_hi = (s.vaddr + s.memsz + ELF_PAGE_SIZE - 1) & ~(ELF_PAGE_SIZE - 1)
        page_ranges.append((p_lo, p_hi))
    page_ranges.sort()
    for (lo1, hi1), (lo2, hi2) in zip(page_ranges, page_ranges[1:]):
        if lo2 < hi1:
            raise Reject("elf_bounds", "overlapping PT_LOAD segments")

    # overlapping PF_X segments must agree on file contents
    execs = [s for s in loads if s.is_exec]
    for i in range(len(execs)):
        for j in range(i + 1, len(execs)):
            a, b = execs[i], execs[j]
            lo = max(a.vaddr, b.vaddr)
            hi = min(a.vaddr + a.filesz, b.vaddr + b.filesz)
            if lo < hi:
                la = a.offset + (lo - a.vaddr)
                lb = b.offset + (lo - b.vaddr)
                if data[la:la + (hi - lo)] != data[lb:lb + (hi - lo)]:
                    raise Reject("elf_bounds", "overlapping PF_X segments differ in file contents")

    # PT_DYNAMIC: collect tags with explicit duplicate rejection
    dyn_tags: Dict[int, int] = {}
    rela_tables: List[Tuple[int, int]] = []
    for s in phdrs:
        if s.p_type != PT_DYNAMIC:
            continue
        if s.offset + s.filesz > n:
            raise Reject("elf_bounds", "PT_DYNAMIC file range out of file")
        if s.filesz % 16 != 0:
            raise Reject("elf_bounds", "PT_DYNAMIC size is not a multiple of 16")
        ended = False
        for off in range(s.offset, s.offset + s.filesz, 16):
            tag, val = struct.unpack_from("<qQ", data, off)
            if tag == DT_NULL:
                ended = True
                break
            if tag in dyn_tags:
                raise Reject("elf_bounds", f"duplicate dynamic tag {tag}")
            dyn_tags[tag] = val
        if not ended:
            raise Reject("elf_bounds", "PT_DYNAMIC has no DT_NULL")

    # Dynamic tags: explicit policy (see README round 7).
    # Rejections that imply unanalyzed code or dynamic linking come first.
    if DT_NEEDED in dyn_tags:
        raise Reject("dynamic_needed", "DT_NEEDED present")
    if dyn_tags.get(DT_INIT, 0) != 0:
        raise Reject("init_code", "DT_INIT non-zero")
    if dyn_tags.get(DT_FINI, 0) != 0:
        raise Reject("init_code", "DT_FINI non-zero")
    for ptr_tag, sz_tag, what in (
        (DT_INIT_ARRAY, DT_INIT_ARRAYSZ, "DT_INIT_ARRAY"),
        (DT_FINI_ARRAY, DT_FINI_ARRAYSZ, "DT_FINI_ARRAY"),
        (DT_PREINIT_ARRAY, DT_PREINIT_ARRAYSZ, "DT_PREINIT_ARRAY"),
    ):
        if dyn_tags.get(ptr_tag, 0) != 0 or dyn_tags.get(sz_tag, 0) != 0:
            raise Reject("init_code", f"{what} non-empty")
    if DT_TEXTREL in dyn_tags:
        raise Reject("writable_text", "DT_TEXTREL present")
    if dyn_tags.get(DT_FLAGS, 0) & 0x4:      # DF_TEXTREL
        raise Reject("writable_text", "DT_FLAGS DF_TEXTREL set")
    if DT_REL in dyn_tags or DT_RELSZ in dyn_tags or DT_RELENT in dyn_tags:
        raise Reject("elf_bounds", "32-bit REL relocations are not supported")
    if (DT_RELR in dyn_tags or DT_RELRSZ in dyn_tags or DT_RELRENT in dyn_tags):
        raise Reject("elf_bounds", "DT_RELR relative relocations are not supported")

    # Unknown dynamic tags are rejected rather than silently ignored.
    for tag in dyn_tags:
        if tag in (DT_RELA, DT_RELASZ, DT_RELAENT, DT_JMPREL, DT_PLTRELSZ,
                   DT_PLTREL, DT_INIT, DT_FINI, DT_INIT_ARRAY, DT_FINI_ARRAY,
                   DT_INIT_ARRAYSZ, DT_FINI_ARRAYSZ, DT_PREINIT_ARRAY,
                   DT_PREINIT_ARRAYSZ, DT_REL, DT_RELSZ, DT_RELENT,
                   DT_RELR, DT_RELRSZ, DT_RELRENT, DT_TEXTREL, DT_NEEDED,
                   DT_NULL):
            continue
        if tag in _DT_INERT_TAGS:
            continue
        raise Reject("elf_bounds", f"unsupported dynamic tag {tag:#x}")

    if DT_RELAENT in dyn_tags and dyn_tags[DT_RELAENT] != 24:
        raise Reject("elf_bounds", "DT_RELAENT is not 24")
    if DT_SYMENT in dyn_tags and dyn_tags[DT_SYMENT] != 24:
        raise Reject("elf_bounds", "DT_SYMENT is not 24")
    if DT_PLTREL in dyn_tags and dyn_tags[DT_PLTREL] != DT_RELA:
        raise Reject("elf_bounds", "DT_PLTREL is not DT_RELA")
    if DT_RELA in dyn_tags and DT_RELASZ not in dyn_tags:
        raise Reject("elf_bounds", "DT_RELA without DT_RELASZ")
    if DT_RELASZ in dyn_tags and DT_RELA not in dyn_tags:
        raise Reject("elf_bounds", "DT_RELASZ without DT_RELA")
    if DT_JMPREL in dyn_tags and DT_PLTRELSZ not in dyn_tags:
        raise Reject("elf_bounds", "DT_JMPREL without DT_PLTRELSZ")
    if DT_PLTRELSZ in dyn_tags and DT_JMPREL not in dyn_tags:
        raise Reject("elf_bounds", "DT_PLTRELSZ without DT_JMPREL")

    if DT_RELA in dyn_tags:
        rela_tables.append((dyn_tags[DT_RELA], dyn_tags.get(DT_RELASZ, 0)))
    if DT_JMPREL in dyn_tags:
        rela_tables.append((dyn_tags[DT_JMPREL], dyn_tags.get(DT_PLTRELSZ, 0)))

    # RELA relocations
    relocs: List[Relocation] = []
    image_stub = ElfImage(data, phdrs, [], [])
    for (vaddr, size) in rela_tables:
        if size == 0:
            continue
        if size % 24 != 0:
            raise Reject("elf_bounds", "RELA table size not a multiple of 24")
        raw = image_stub.load_file_range(vaddr, size)
        if raw is None:
            raise Reject("elf_bounds", "RELA table vaddr outside PT_LOAD file bytes")
        for k in range(0, size, 24):
            r_offset, r_info, r_addend = struct.unpack_from("<QQq", raw, k)
            r_type = r_info & 0xFFFFFFFF
            if r_type == R_X86_64_IRELATIVE:
                raise Reject("ifunc", "R_X86_64_IRELATIVE relocation")
            if r_type == R_X86_64_RELATIVE:
                relocs.append(Relocation(r_offset, r_type, r_addend & (U64_MOD - 1)))
            else:
                raise Reject("elf_bounds", f"unknown relocation type {r_type}")

    # Relocations must not overlap each other (partial overlap could mutate a
    # pointer slot at load time in a way the per-slot lookup would not model).
    relocs_sorted = sorted(relocs, key=lambda r: r.r_offset)
    for a, b in zip(relocs_sorted, relocs_sorted[1:]):
        if b.r_offset < a.r_offset + 8:
            raise Reject("elf_bounds", "overlapping RELA relocations")

    sections = _read_sections(data, n, e_shoff, e_shentsize, e_shnum, e_shstrndx)
    image = ElfImage(data, phdrs, relocs, sections)
    return image
