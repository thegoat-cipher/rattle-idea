"""Minimal ELF64 (x86-64, little-endian) reader for the checker.

Design reference: certificate-checker-design-2026-12-23.md section 2.2 step 3-5.
Section headers are ignored. Only program headers, PT_LOAD, PT_INTERP,
PT_DYNAMIC (Elf64_Dyn) and RELA relocations are interpreted.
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

PF_X = 0x1
PF_W = 0x2
PF_R = 0x4

ET_DYN = 3
EM_X86_64 = 62

DT_NULL = 0
DT_NEEDED = 1
DT_PLTRELSZ = 2
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9
DT_INIT = 12
DT_FINI = 13
DT_REL = 17
DT_RELSZ = 18
DT_TEXTREL = 22
DT_JMPREL = 23
DT_INIT_ARRAY = 25
DT_FINI_ARRAY = 26
DT_INIT_ARRAYSZ = 27
DT_FINI_ARRAYSZ = 28

R_X86_64_NONE = 0
R_X86_64_RELATIVE = 8
R_X86_64_IRELATIVE = 37

U64_MOD = 1 << 64
MAX_ADDR = 1 << 40
ADDR_HARD_LIMIT = 1 << 48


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
class Relocation:
    r_offset: int
    r_type: int
    r_addend: int


class ElfImage:
    """Parsed ELF with bounds-checked translation helpers."""

    def __init__(self, data: bytes, segments: List[Segment], relocs: List[Relocation]):
        self.data = data
        self.segments = segments
        self.relocs = relocs
        self.exec_segments = [s for s in segments if s.p_type == PT_LOAD and s.is_exec]
        self.load_segments = [s for s in segments if s.p_type == PT_LOAD]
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

    def reloc_qword(self, slot_addr: int) -> Optional[int]:
        """Value of an 8-byte pointer slot at link time.

        If an R_X86_64_RELATIVE relocation covers the slot, the link-time value is
        its r_addend; otherwise the raw little-endian file bytes are read from a
        PF_W-clear PT_LOAD. Readable only from read-only PT_LOAD segments.
        """
        rel = self.relative_by_offset.get(slot_addr)
        if rel is not None:
            # only trust a relocation addend when the slot itself is in read-only bytes
            if self.ro_bytes(slot_addr, 8) is None:
                return None
            return rel.r_addend & (U64_MOD - 1)
        b = self.ro_bytes(slot_addr, 8)
        if b is None:
            return None
        return int.from_bytes(b, "little")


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

    (e_type, e_machine, e_version, _e_entry, e_phoff, e_shoff, _e_flags,
     _e_ehsize, e_phentsize, e_phnum, _e_shentsize, _e_shnum, _e_shstrndx) = struct.unpack_from(
        "<HHIQQQIHHHHHH", data, 16)

    if e_type != ET_DYN:
        raise Reject("elf_header", f"e_type {e_type} is not ET_DYN")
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
        if (s.offset % 4096) != (s.vaddr % 4096):
            raise Reject("elf_bounds", "PT_LOAD p_offset !≡ p_vaddr (mod 4096)")
        loads.append(s)

    # writable text
    for s in loads:
        if s.is_exec and s.is_write:
            raise Reject("writable_text", "PF_X segment also has PF_W set")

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

    # PT_DYNAMIC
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
            dyn_tags[tag] = val
        if not ended:
            raise Reject("elf_bounds", "PT_DYNAMIC has no DT_NULL")

    if DT_RELA in dyn_tags:
        rela_tables.append((dyn_tags[DT_RELA], dyn_tags.get(DT_RELASZ, 0)))
    if DT_JMPREL in dyn_tags:
        rela_tables.append((dyn_tags[DT_JMPREL], dyn_tags.get(DT_PLTRELSZ, 0)))

    # Dynamic tags: NEEDED, init/fini, TEXTREL
    if DT_NEEDED in dyn_tags:
        raise Reject("dynamic_needed", "DT_NEEDED present")
    if dyn_tags.get(DT_INIT, 0) != 0:
        raise Reject("init_code", "DT_INIT non-zero")
    if dyn_tags.get(DT_FINI, 0) != 0:
        raise Reject("init_code", "DT_FINI non-zero")
    if dyn_tags.get(DT_INIT_ARRAY, 0) != 0 and dyn_tags.get(DT_INIT_ARRAYSZ, 0) != 0:
        raise Reject("init_code", "DT_INIT_ARRAY non-empty")
    if dyn_tags.get(DT_FINI_ARRAY, 0) != 0 and dyn_tags.get(DT_FINI_ARRAYSZ, 0) != 0:
        raise Reject("init_code", "DT_FINI_ARRAY non-empty")
    if DT_TEXTREL in dyn_tags:
        raise Reject("writable_text", "DT_TEXTREL present")

    if DT_REL in dyn_tags or DT_RELSZ in dyn_tags:
        raise Reject("elf_bounds", "32-bit REL relocations are not supported")

    # RELA relocations
    relocs: List[Relocation] = []
    image_stub = ElfImage(data, phdrs, [])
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

    image = ElfImage(data, phdrs, relocs)
    return image
