"""Synthesized realistic ELF64 fixtures for certcheck hardening tests.

These fixtures are synthesized from the Rattle backend encoding specs
(compiler/backend/x86/assembler/src/encode.rt and
compiler/backend/x86/encode/src/table.rt); they are not produced by a real
Rattle build.  They exercise multiple PT_LOAD segments (RX text, R rodata,
RW data), PT_DYNAMIC inside a PT_LOAD, RELA tables with R_X86_64_RELATIVE
entries, rodata pointer/size slots, and prologue/epilogue/SSE/ALU instruction
streams that the backend emits.
"""

from __future__ import annotations

import struct
from typing import Dict, List, Optional, Sequence, Tuple

from certcheck.analyzer import FuncSpec, analyze
from certcheck.canonical import (
    Analyzer, Budget, DynEntry, FuncCert, Image, PcEntry, ProbeWitness, Root,
    StackCert, FORMAT_V1, serialize_cert,
)
from certcheck.checker import RESERVE
from certcheck.elf import parse_elf

PT_LOAD = 1
PT_DYNAMIC = 2
PT_NOTE = 4
PT_GNU_STACK = 0x6474E551
PF_X = 1
PF_W = 2
PF_R = 4

DT_NULL = 0
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9

R_X86_64_RELATIVE = 8

TEXT_VA = 0x401000
RODATA_VA = 0x402000
DATA_VA = 0x403000

MAIN = 0x401000
H = 0x401400
G = 0x401300
BACKEND_F = 0x401000

PTR_SLOT = 0x402000
SIZE_SLOT = 0x402010
SIZE_SLOT4 = 0x402018
RELA_VA = 0x402100
DATA_PTR_SLOT = 0x403000
DYN_VA = 0x403010


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


def rela(r_offset: int, r_addend: int, r_type: int = R_X86_64_RELATIVE) -> bytes:
    return struct.pack("<QQq", r_offset, r_type & 0xFFFFFFFF, r_addend)


class Asm:
    """Tiny label-aware byte emitter for deterministic fixture functions."""

    def __init__(self, base: int):
        self.base = base
        self.buf = bytearray()
        self.labels: Dict[str, int] = {}

    def emit(self, h: str) -> None:
        self.buf += hx(h)

    def raw(self, b: bytes) -> None:
        self.buf += b

    def label(self, name: str) -> None:
        self.labels[name] = self.base + len(self.buf)

    def rel32(self, opcode_hex: str, label: str) -> None:
        self.rel32_addr(opcode_hex, self.labels[label])

    def rel32_addr(self, opcode_hex: str, target: int) -> None:
        op = hx(opcode_hex)
        pc = self.base + len(self.buf)
        self.buf += op
        self.buf += struct.pack("<i", target - (pc + len(op) + 4))

    def rip(self, opcode_hex: str, slot_vaddr: int) -> None:
        op = hx(opcode_hex)
        pc = self.base + len(self.buf)
        self.buf += op
        next_pc = pc + len(op) + 4
        self.buf += struct.pack("<i", slot_vaddr - next_pc)

    def bytes(self) -> bytes:
        return bytes(self.buf)


def place_at(base: int, span: int, funcs: Sequence[Tuple[int, bytes]]) -> bytes:
    buf = bytearray(span)
    for entry, body in funcs:
        off = entry - base
        assert 0 <= off and off + len(body) <= span, (hex(entry), len(body), span)
        buf[off:off + len(body)] = body
    return bytes(buf)


def build_elf_multi(loads: Sequence[dict], dynamic_entries: Optional[Sequence[Tuple[int, int]]] = None,
                    dynamic_vaddr: Optional[int] = None,
                    extra_phdrs: Sequence[Tuple[int, int, int, int, int, int, int]] = (),
                    file_size: Optional[int] = None, e_type: int = 3) -> bytes:
    """Build an ELF64 with arbitrary PT_LOAD segments and an optional PT_DYNAMIC.

    Each load dict has: flags, offset, vaddr, data, optional memsz.
    If dynamic_entries is given, the table is written at dynamic_vaddr inside
    one of the loads (which must already have file space reserved there).
    """
    loads = [dict(x) for x in loads]
    dyn_bytes = b""
    dyn_off = None
    if dynamic_entries is not None:
        entries = list(dynamic_entries)
        if not entries or entries[-1][0] != DT_NULL:
            entries.append((DT_NULL, 0))
        dyn_bytes = b"".join(struct.pack("<qQ", t, v) for t, v in entries)
        assert dynamic_vaddr is not None
        for ld in loads:
            start = ld["vaddr"]
            end = start + max(len(ld["data"]), ld.get("memsz", len(ld["data"])))
            if start <= dynamic_vaddr and dynamic_vaddr + len(dyn_bytes) <= end:
                dyn_off = ld["offset"] + (dynamic_vaddr - start)
                break
        if dyn_off is None:
            raise ValueError("dynamic_vaddr not inside a PT_LOAD")

    phdrs: List[Tuple[int, int, int, int, int, int, int]] = []
    for ld in loads:
        data = ld["data"]
        phdrs.append((PT_LOAD, ld["flags"], ld["offset"], ld["vaddr"],
                      len(data), ld.get("memsz", len(data)), 0x1000))
    if dynamic_entries is not None:
        phdrs.append((PT_DYNAMIC, PF_R | PF_W, dyn_off, dynamic_vaddr,
                      len(dyn_bytes), len(dyn_bytes), 0x1000))
    phdrs.extend(extra_phdrs)

    max_end = max([0x1000] + [ld["offset"] + len(ld["data"]) for ld in loads] +
                  ([dyn_off + len(dyn_bytes)] if dyn_off is not None else []))
    if file_size is None:
        file_size = ((max_end + 0xFFF) // 0x1000) * 0x1000
    buf = bytearray(file_size)
    e_ident = b"\x7fELF" + bytes([2, 1, 1, 0, 0]) + b"\x00" * 7
    hdr = e_ident + struct.pack(
        "<HHIQQQIHHHHHH",
        e_type, 62, 1, 0, 64, 0, 0, 64, 56, len(phdrs), 64, 0, 0,
    )
    buf[0:64] = hdr
    off = 64
    for (pt, fl, po, pv, pf, pm, pa) in phdrs:
        buf[off:off + 56] = struct.pack("<IIQQQQQQ", pt, fl, po, pv, pv, pf, pm, pa)
        off += 56
    for ld in loads:
        buf[ld["offset"]:ld["offset"] + len(ld["data"])] = ld["data"]
    if dyn_off is not None:
        buf[dyn_off:dyn_off + len(dyn_bytes)] = dyn_bytes
    return bytes(buf)


def realistic_main_bytes() -> bytes:
    a = Asm(MAIN)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.rip("488b05", PTR_SLOT)       # mov rax,[rip+slot] (RELA -> G)
    a.rel32_addr("e8", H)           # call h
    a.rip("ff15", PTR_SLOT)         # call [rip+slot] (RELA -> G)
    a.rip("488b05", PTR_SLOT)       # mov rax,[rip+slot] (provenance for call rax)
    a.emit("ffd0")                  # call rax
    a.emit("66480f6ec0")            # movq xmm0,rax
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("480f45c1")              # cmovne rax,rcx
    a.emit("0f94c0")                # sete al
    a.emit("486bc105")              # imul rax,rcx,5
    a.emit("f3480fb8c1")            # popcnt rax,rcx
    a.emit("c5f877")                # vzeroupper
    a.emit("4883c420")              # add rsp,0x20
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    a.label("h")
    return a.bytes()


def realistic_h_bytes() -> bytes:
    a = Asm(H)
    a.emit("f30f1efa")              # endbr64
    a.emit("4883ec40")              # sub rsp,0x40
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("66480f6ec0")            # movq xmm0,rax
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("f30f7f442420")          # movdqu [rsp+0x20],xmm0
    a.emit("660f7f442430")          # movdqa [rsp+0x30],xmm0
    a.emit("0f11442438")            # movups [rsp+0x38],xmm0
    a.emit("f30f11442428")          # movss [rsp+0x28],xmm0
    a.emit("f20f104c2418")          # movsd xmm1,[rsp+0x18]
    a.emit("f20f58c8")              # addsd xmm1,xmm0
    a.emit("660f2ec8")              # ucomisd xmm1,xmm0
    a.emit("660f3a0bc900")          # roundsd xmm1,xmm1,0
    a.emit("480f45c1")              # cmovne rax,rcx
    a.emit("0f94c0")                # sete al
    a.emit("486bc105")              # imul rax,rcx,5
    a.emit("f3480fb8c1")            # popcnt rax,rcx
    a.emit("c5f877")                # vzeroupper
    a.emit("4883c440")              # add rsp,0x40
    a.emit("c3")                    # ret
    return a.bytes()


def realistic_g_bytes() -> bytes:
    return hx("c3")


def build_realistic_pie_elf(e_type: int = 3, text_flags: int = PF_R | PF_X,
                            extra_phdrs: Sequence[Tuple[int, int, int, int, int, int, int]] = ()) -> bytes:
    main_b = realistic_main_bytes()
    h_b = realistic_h_bytes()
    g_b = realistic_g_bytes()
    text = place_at(TEXT_VA, 0x600, [(MAIN, main_b), (G, g_b), (H, h_b)])

    ro = bytearray(0x200)
    ro[0x00:0x08] = struct.pack("<Q", 0)          # pointer slot; RELA supplies addend
    ro[0x10:0x18] = struct.pack("<Q", 1024)       # rodata_const 8-byte word
    ro[0x18:0x1C] = struct.pack("<I", 512)        # rodata_const 4-byte word
    ro[0x100:0x118] = rela(PTR_SLOT, G)
    ro[0x118:0x130] = rela(DATA_PTR_SLOT, SIZE_SLOT)
    rodata = bytes(ro)

    data = bytearray(0x100)
    data[0x00:0x08] = struct.pack("<Q", 0)        # RELA-covered data pointer
    data[0x20:0x28] = struct.pack("<Q", 0x1122334455667788)
    data_bytes = bytes(data)

    loads = [
        dict(flags=text_flags, offset=0x1000, vaddr=TEXT_VA, data=text),
        dict(flags=PF_R, offset=0x2000, vaddr=RODATA_VA, data=rodata),
        dict(flags=PF_R | PF_W, offset=0x3000, vaddr=DATA_VA, data=data_bytes),
    ]
    dyn = [(DT_RELA, RELA_VA), (DT_RELASZ, 48), (DT_RELAENT, 24)]
    note = (PT_NOTE, PF_R, 0x180, 0x400180, 16, 16, 4)
    gnu_stack = (PT_GNU_STACK, PF_R | PF_W, 0, 0, 0, 0, 0x10)
    return build_elf_multi(loads, dynamic_entries=dyn, dynamic_vaddr=DYN_VA,
                           extra_phdrs=[note, gnu_stack] + list(extra_phdrs), e_type=e_type)


def realistic_specs() -> List[FuncSpec]:
    return [
        FuncSpec(0, MAIN, len(realistic_main_bytes())),
        FuncSpec(1, H, len(realistic_h_bytes())),
        FuncSpec(2, G, len(realistic_g_bytes())),
    ]


def realistic_elf_and_cert():
    elf = build_realistic_pie_elf()
    cert, cb = analyze(elf, realistic_specs(), 0)
    return elf, cert, cb


def backend_shaped_bytes() -> bytes:
    return hx(
        "48896c24f8"      # mov [rsp-8],rbp
        "488d6c24f8"      # lea rbp,[rsp-8]
        "4883ec20"        # sub rsp,0x20
        "48897c2410"      # mov [rsp+0x10],rdi
        "66480f6ec0"      # movq xmm0,rax
        "f20f11442418"    # movsd [rsp+0x18],xmm0
        "488d6508"        # lea rsp,[rbp+8]
        "488b6d00"        # mov rbp,[rbp]
        "c3"              # ret
    )


def backend_shaped_elf() -> bytes:
    body = backend_shaped_bytes()
    text = place_at(TEXT_VA, 0x100, [(BACKEND_F, body)])
    loads = [
        dict(flags=PF_R | PF_X, offset=0x1000, vaddr=TEXT_VA, data=text),
        dict(flags=PF_R, offset=0x2000, vaddr=RODATA_VA, data=b"\x00" * 16),
    ]
    return build_elf_multi(loads)


def backend_shaped_cert_bytes(elf: bytes) -> bytes:
    body = backend_shaped_bytes()
    # pc offsets: 0,5,10,14,19,24,30,34,38
    pcs = [
        PcEntry(pc=BACKEND_F + 0, lo=0, hi=0),
        PcEntry(pc=BACKEND_F + 5, lo=0, hi=0),
        PcEntry(pc=BACKEND_F + 10, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 14, lo=32, hi=32, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 19, lo=32, hi=32, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 24, lo=32, hi=32, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 30, lo=32, hi=32, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 34, lo=0, hi=0, rbp_lo=8, rbp_hi=8),
        PcEntry(pc=BACKEND_F + 38, lo=0, hi=0),
    ]
    budget = Budget(B_root=1 << 20, E_rt=16, E_sig=0, reserve=RESERVE,
                    threshold=(1 << 20) + 16)
    cert = StackCert(
        format=FORMAT_V1,
        image=Image(sha256=__import__("hashlib").sha256(elf).hexdigest(), size=len(elf)),
        root=Root(mir_id=0, entry=BACKEND_F),
        budget=budget,
        functions=[FuncCert(mir_id=0, entry=BACKEND_F, size=len(body), frame_bound=32,
                            pcs=pcs, probes=[], dynamic=[])],
        analyzer=Analyzer(name="manual", version="0.1.0", sha256="0" * 64),
    )
    return serialize_cert(cert)
