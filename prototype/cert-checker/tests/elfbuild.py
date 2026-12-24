"""Synthetic ELF64 static-pie builder for the certcheck test suite."""

from __future__ import annotations

import struct
from typing import Iterable, List, Optional, Sequence, Tuple

TEXT_OFF = 0x1000
TEXT_VA = 0x401000
RODATA_OFF = 0x2000
RODATA_VA = 0x402000
DATA_OFF = 0x3000
DATA_VA = 0x403000
DYN_OFF = 0x3F00
DYN_VA = 0x403F00
FILE_SIZE = 0x4000

PT_LOAD = 1
PT_DYNAMIC = 2
PT_INTERP = 3
PF_X = 1
PF_W = 2
PF_R = 4

DT_NULL = 0
DT_NEEDED = 1
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9
DT_INIT = 12
DT_FINI = 13
DT_TEXTREL = 22
DT_JMPREL = 23
DT_INIT_ARRAY = 25
DT_FINI_ARRAY = 26
DT_INIT_ARRAYSZ = 27
DT_FINI_ARRAYSZ = 28

R_X86_64_RELATIVE = 8
R_X86_64_IRELATIVE = 37


def rela(r_offset: int, r_type: int = R_X86_64_RELATIVE, r_addend: int = 0) -> bytes:
    return struct.pack("<QQq", r_offset, r_type & 0xFFFFFFFF, r_addend)


def build_elf(text: bytes = b"", rodata: bytes = b"\x00" * 16, data: bytes = b"",
              dynamic: Optional[Sequence[Tuple[int, int]]] = None,
              text_flags: int = PF_R | PF_X, rodata_flags: int = PF_R,
              data_flags: int = PF_R | PF_W, interp: bool = False,
              file_size: int = FILE_SIZE) -> bytes:
    """Build a minimal ET_DYN x86-64 ELF with PT_LOAD segments and optional PT_DYNAMIC."""
    phdrs: List[Tuple[int, int, int, int, int, int, int]] = []  # type, flags, off, vaddr, filesz, memsz, align
    if interp:
        phdrs.append((PT_INTERP, PF_R, 0x80, 0x400080, 4, 4, 1))
    phdrs.append((PT_LOAD, text_flags, TEXT_OFF, TEXT_VA, len(text), len(text), 0x1000))
    phdrs.append((PT_LOAD, rodata_flags, RODATA_OFF, RODATA_VA, len(rodata), len(rodata), 0x1000))
    if data:
        phdrs.append((PT_LOAD, data_flags, DATA_OFF, DATA_VA, len(data), len(data), 0x1000))
    if dynamic is not None:
        entries = list(dynamic)
        if not entries or entries[-1][0] != DT_NULL:
            entries.append((DT_NULL, 0))
        dyn_bytes = b"".join(struct.pack("<qQ", t, v) for t, v in entries)
        phdrs.append((PT_DYNAMIC, PF_R | PF_W, DYN_OFF, DYN_VA, len(dyn_bytes), len(dyn_bytes), 0x1000))
    else:
        dyn_bytes = b""

    buf = bytearray(file_size)
    # ELF header
    e_ident = b"\x7fELF" + bytes([2, 1, 1, 0, 0]) + b"\x00" * 7
    hdr = e_ident + struct.pack(
        "<HHIQQQIHHHHHH",
        3,      # e_type = ET_DYN
        62,     # e_machine = EM_X86_64
        1,      # e_version
        0,      # e_entry
        64,     # e_phoff
        0,      # e_shoff
        0,      # e_flags
        64,     # e_ehsize
        56,     # e_phentsize
        len(phdrs),
        64,     # e_shentsize
        0,      # e_shnum
        0,      # e_shstrndx
    )
    buf[0:64] = hdr
    off = 64
    for (pt, fl, po, pv, pf, pm, pa) in phdrs:
        buf[off:off + 56] = struct.pack("<IIQQQQQQ", pt, fl, po, pv, pv, pf, pm, pa)
        off += 56
    if interp:
        buf[0x80:0x84] = b"/lib"
    buf[TEXT_OFF:TEXT_OFF + len(text)] = text
    buf[RODATA_OFF:RODATA_OFF + len(rodata)] = rodata
    if data:
        buf[DATA_OFF:DATA_OFF + len(data)] = data
    if dyn_bytes:
        buf[DYN_OFF:DYN_OFF + len(dyn_bytes)] = dyn_bytes
    return bytes(buf)


def place_text(span: int, funcs: Iterable[Tuple[int, bytes]]) -> bytes:
    """Place function blobs at their virtual addresses inside the text segment."""
    buf = bytearray(b"\x00" * span)
    for entry, body in funcs:
        off = entry - TEXT_VA
        assert 0 <= off and off + len(body) <= span, (hex(entry), len(body), span)
        buf[off:off + len(body)] = body
    return bytes(buf)
