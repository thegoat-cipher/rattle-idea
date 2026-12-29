"""Byte-built backend-shaped static-PIE ELF64 fixture (synthetic, deterministic).

Separate from rattle_pie.py so existing fixture bytes/hashes stay untouched.
Covers decoder/checker forms accepted in rounds 1-6 inside backend-shaped
prologue/epilogue/SSE streams:

  PT_LOAD  R      off 0x0000  vaddr 0x0000  ELF header + phdrs
  PT_LOAD  R E    off 0x1000  vaddr 0x1000  text (7 certified + 3 probes)
  PT_LOAD  R      off 0x2800  vaddr 0x2800  rodata (R_X86_64_RELATIVE slot)
  PT_LOAD  R W    off 0x3000  vaddr 0x3000  data + PT_DYNAMIC
  PT_DYNAMIC      off 0x3080  vaddr 0x3080  DT_RELA/DT_RELASZ/DT_RELAENT
  PT_NOTE         off 0x0200  vaddr 0x0200
  PT_GNU_STACK    RW non-exec

Functions (mir 0..6 certified):
  0 backend_leave_sse        prologue; SSE movsd/movups/movaps/addsd stream;
                             lea-derived store; leave; ret
  1 movbe_crc32_fences       prologue; movbe load/store/reg; crc32 forms;
                             bswap/popcnt/lzcnt/tzcnt; lfence/mfence/sfence;
                             clflush stack; SSE spill/reload; epilogue
  2 shld_shrd_stream         prologue; shld/shrd reg,reg and memory forms;
                             SSE spill; epilogue
  3 call_dip_loop            stable-depth loop with call (P2 transient dip)
                             followed by a second call at the same depth
  4 folded_const_index       prologue; mov edx,2; lea rax,[rsp-0x20];
                             mov rcx,[rax+rdx*8]; movbe folded load;
                             SSE store; leave; ret
  5 const_prop_fold          prologue; mov edx,3; add edx,1; shl edx,1;
                             folded indexed load; leave; ret
  6 push_pop_sse_leave       prologue; push/pop qword [rsp+disp]; push
                             [rbp+disp]; pop rcx; SSE spill/reload; leave

Probe functions (mir 7..9, outside certified regions):
  7 indexed_stack_access_probe  lea rax,[rsp-0x10]; mov rcx,[rax+rdx*8]
  8 unmatched_mov_rsp_reg       mov rsp,rax; ret
  9 panic_ud2                   ud2
"""

from __future__ import annotations

import struct
from typing import Dict, List, Sequence, Tuple

PT_LOAD = 1
PT_DYNAMIC = 2
PT_NOTE = 4
PT_GNU_STACK = 0x6474E551

PF_X = 1
PF_W = 2
PF_R = 4

ET_DYN = 3
EM_X86_64 = 62

DT_NULL = 0
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9

R_X86_64_RELATIVE = 8

TEXT_VA = 0x1000
RODATA_VA = 0x2800
DATA_VA = 0x3000
TEXT_SPAN = 0x1000
RODATA_SPAN = 0x100
DATA_SPAN = 0x100

RELA_SLOT = RODATA_VA + 0x00
RELA_TABLE = RODATA_VA + 0x20
DATA_PTR_SLOT = DATA_VA + 0x00
DYN_VA = DATA_VA + 0x80
FILE_SIZE = 0x4000

JOB_FORMAT = "rq1-stack-cert-job/1"

FUNCS: Tuple[Tuple[int, str, int], ...] = (
    (0, "backend_leave_sse", TEXT_VA + 0x000),
    (1, "movbe_crc32_fences", TEXT_VA + 0x140),
    (2, "shld_shrd_stream", TEXT_VA + 0x280),
    (3, "call_dip_loop", TEXT_VA + 0x3A0),
    (4, "folded_const_index", TEXT_VA + 0x400),
    (5, "const_prop_fold", TEXT_VA + 0x480),
    (6, "push_pop_sse_leave", TEXT_VA + 0x500),
)

EXTRA_FUNCS: Tuple[Tuple[int, str, int], ...] = (
    (7, "indexed_stack_access_probe", TEXT_VA + 0x800),
    (8, "unmatched_mov_rsp_reg", TEXT_VA + 0x820),
    (9, "panic_ud2", TEXT_VA + 0x830),
)


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


class Asm:
    def __init__(self, base: int):
        self.base = base
        self.buf = bytearray()

    def emit(self, h: str) -> None:
        self.buf += hx(h)

    def raw(self, b: bytes) -> None:
        self.buf += b

    def pc(self) -> int:
        return self.base + len(self.buf)

    def rel32(self, opcode_hex: str, target_label_pc: int) -> None:
        op = hx(opcode_hex)
        self.buf += op
        self.buf += struct.pack("<i", target_label_pc - (self.pc() + 4))

    def bytes(self) -> bytes:
        return bytes(self.buf)


def _prologue(a: Asm, frame: int) -> None:
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec" + f"{frame:02x}")   # sub rsp,frame


def _epilogue(a: Asm, frame: int) -> None:
    a.emit("4883c4" + f"{frame:02x}")   # add rsp,frame
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret


def _backend_leave_sse() -> bytes:
    a = Asm(TEXT_VA + 0x000)
    _prologue(a, 0x40)
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("0f11442420")            # movups [rsp+0x20],xmm0
    a.emit("0f104c2420")            # movups xmm1,[rsp+0x20]
    a.emit("0f294c2430")            # movaps [rsp+0x30],xmm1
    a.emit("0f28542430")            # movaps xmm2,[rsp+0x30]
    a.emit("f20f58c1")              # addsd xmm0,xmm1
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("488d442418")            # lea rax,[rsp+0x18]
    a.emit("488938")                # mov [rax],rdi
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _movbe_crc32_fences() -> bytes:
    a = Asm(TEXT_VA + 0x140)
    _prologue(a, 0x40)
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("480f38f0442410")        # movbe rax,[rsp+0x10]
    a.emit("480f38f1442418")        # movbe [rsp+0x18],rax
    a.emit("480f38f0d0")            # movbe rdx,rax
    a.emit("f2480f38f1442410")      # crc32 rax,qword [rsp+0x10]
    a.emit("f20f38f14c2414")        # crc32 ecx,dword [rsp+0x14]
    a.emit("f2440f38f14c241c")      # crc32 r9d,dword [rsp+0x1c]
    a.emit("480fc8")                # bswap rax
    a.emit("f34c0fb8d8")            # popcnt r11,rax
    a.emit("f34d0fbde3")            # lzcnt r12,r11
    a.emit("f34d0fbcec")            # tzcnt r13,r12
    a.emit("0faee8")                # lfence
    a.emit("0faef0")                # mfence
    a.emit("0faef8")                # sfence
    a.emit("0fae7c2410")            # clflush [rsp+0x10]
    a.emit("0f11442420")            # movups [rsp+0x20],xmm0
    a.emit("0f10442420")            # movups xmm0,[rsp+0x20]
    _epilogue(a, 0x40)
    return a.bytes()


def _shld_shrd_stream() -> bytes:
    a = Asm(TEXT_VA + 0x280)
    _prologue(a, 0x30)
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("488b442410")            # mov rax,[rsp+0x10]
    a.emit("480fa4c804")            # shld rax,rcx,4
    a.emit("480fa5f2")              # shld rdx,rsi,cl
    a.emit("480facc808")            # shrd rax,rcx,8
    a.emit("480fac4c241003")        # shrd qword [rsp+0x10],rcx,3
    a.emit("4d0fa4c801")            # shld r8,r9,1
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("4889442418")            # mov [rsp+0x18],rax
    a.emit("f20f104c2418")          # movsd xmm1,[rsp+0x18]
    _epilogue(a, 0x30)
    return a.bytes()


def _call_dip_loop() -> bytes:
    a = Asm(TEXT_VA + 0x3A0)
    _prologue(a, 0x10)
    a.emit("31c9")                  # xor ecx,ecx
    loop = a.pc()
    a.rel32("e8", TEXT_VA + 0x000)  # L: call backend_leave_sse (depth 24)
    a.emit("48ffc1")                # inc rcx
    a.emit("4883f904")              # cmp rcx,4
    jl = a.pc()
    a.raw(hx("7c") + bytes([(loop - (jl + 2)) & 0xFF]))   # jl L
    a.rel32("e8", TEXT_VA + 0x000)  # second call at same depth (no accumulation)
    a.emit("4883c410")              # add rsp,0x10
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    return a.bytes()


def _folded_const_index() -> bytes:
    a = Asm(TEXT_VA + 0x400)
    _prologue(a, 0x40)
    a.emit("ba02000000")            # mov edx,2 (32-bit imm, zero-extends)
    a.emit("488d4424e0")            # lea rax,[rsp-0x20]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (folded disp -0x10)
    a.emit("480f38f004d0")          # movbe rax,[rax+rdx*8] (folded load)
    a.emit("0f11442420")            # movups [rsp+0x20],xmm0
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _const_prop_fold() -> bytes:
    a = Asm(TEXT_VA + 0x480)
    _prologue(a, 0x40)
    a.emit("ba03000000")            # mov edx,3
    a.emit("83c201")                # add edx,1 -> 4
    a.emit("c1e201")                # shl edx,1 -> 8
    a.emit("488d4424d0")            # lea rax,[rsp-0x30]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (disp +0x10)
    a.emit("f20f11442418")          # movsd [rsp+0x18],xmm0
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _push_pop_sse_leave() -> bytes:
    a = Asm(TEXT_VA + 0x500)
    _prologue(a, 0x30)
    a.emit("ff742410")              # push qword [rsp+0x10]
    a.emit("8f442410")              # pop qword [rsp+0x10]
    a.emit("ff75f0")                # push qword [rbp-0x10]
    a.emit("59")                    # pop rcx
    a.emit("0f11442418")            # movups [rsp+0x18],xmm0
    a.emit("0f104c2418")            # movups xmm1,[rsp+0x18]
    a.emit("488d442408")            # lea rax,[rsp+8]
    a.emit("488938")                # mov [rax],rdi
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _indexed_probe() -> bytes:
    a = Asm(TEXT_VA + 0x800)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (indexed)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def function_bodies() -> Dict[int, bytes]:
    return {
        0: _backend_leave_sse(),
        1: _movbe_crc32_fences(),
        2: _shld_shrd_stream(),
        3: _call_dip_loop(),
        4: _folded_const_index(),
        5: _const_prop_fold(),
        6: _push_pop_sse_leave(),
        7: _indexed_probe(),
        8: hx("4889c4") + hx("c3"),    # mov rsp,rax; ret
        9: hx("0f0b"),                 # ud2
    }


def rela(r_offset: int, r_addend: int, r_type: int = R_X86_64_RELATIVE) -> bytes:
    return struct.pack("<QQq", r_offset, r_type & 0xFFFFFFFF, r_addend)


def build_backend_forms_pie(
    *,
    text_flags: int = PF_R | PF_X,
    rodata_flags: int = PF_R,
    data_flags: int = PF_R | PF_W,
    e_type: int = ET_DYN,
    dynamic_extra: Sequence[Tuple[int, int]] = (),
    include_extras: bool = True,
) -> bytes:
    bodies = function_bodies()
    layout: List[Tuple[int, bytes]] = []
    for mid, _name, entry in FUNCS:
        layout.append((entry, bodies[mid]))
    if include_extras:
        for mid, _name, entry in EXTRA_FUNCS:
            layout.append((entry, bodies[mid]))
    text = bytearray(TEXT_SPAN)
    for entry, body in layout:
        off = entry - TEXT_VA
        assert 0 <= off and off + len(body) <= TEXT_SPAN, (hex(entry), len(body))
        assert not any(text[off:off + len(body)]), f"overlap at {hex(entry)}"
        text[off:off + len(body)] = body
    text = bytes(text)

    ro = bytearray(RODATA_SPAN)
    ro[0x00:0x08] = struct.pack("<Q", 0)
    rela_bytes = rela(RELA_SLOT, TEXT_VA + 0x000)
    ro[0x20:0x20 + len(rela_bytes)] = rela_bytes

    dyn_entries: List[Tuple[int, int]] = [
        (DT_RELA, RELA_TABLE),
        (DT_RELASZ, len(rela_bytes)),
        (DT_RELAENT, 24),
    ]
    dyn_entries.extend(dynamic_extra)
    dyn_entries.append((DT_NULL, 0))
    dyn_bytes = b"".join(struct.pack("<qQ", t, v) for t, v in dyn_entries)

    data = bytearray(DATA_SPAN)
    data[0x00:0x08] = struct.pack("<Q", 0)
    data[0x80:0x80 + len(dyn_bytes)] = dyn_bytes

    phdrs: List[Tuple[int, int, int, int, int, int, int]] = [
        (PT_LOAD, PF_R, 0x0000, 0x0000, 0x400, 0x400, 0x1000),
        (PT_LOAD, text_flags, TEXT_VA, TEXT_VA, len(text), len(text), 0x1000),
        (PT_LOAD, rodata_flags, RODATA_VA, RODATA_VA, len(ro), len(ro), 0x1000),
        (PT_LOAD, data_flags, DATA_VA, DATA_VA, len(data), len(data), 0x1000),
        (PT_DYNAMIC, PF_R | PF_W, DYN_VA, DYN_VA, len(dyn_bytes), len(dyn_bytes), 0x1000),
        (PT_NOTE, PF_R, 0x0200, 0x0200, 0x20, 0x20, 4),
        (PT_GNU_STACK, PF_R | PF_W, 0, 0, 0, 0, 0x10),
    ]

    buf = bytearray(FILE_SIZE)
    e_ident = b"\x7fELF" + bytes([2, 1, 1, 0, 0]) + b"\x00" * 7
    hdr = e_ident + struct.pack(
        "<HHIQQQIHHHHHH",
        e_type, EM_X86_64, 1,
        TEXT_VA, 64, 0, 0, 64, 56, len(phdrs), 64, 0, 0,
    )
    buf[0:64] = hdr
    off = 64
    for (pt, fl, po, pv, pf, pm, pa) in phdrs:
        buf[off:off + 56] = struct.pack("<IIQQQQQQ", pt, fl, po, pv, pv, pf, pm, pa)
        off += 56
    buf[TEXT_VA:TEXT_VA + len(text)] = text
    buf[RODATA_VA:RODATA_VA + len(ro)] = bytes(ro)
    buf[DATA_VA:DATA_VA + len(data)] = bytes(data)
    return bytes(buf)


def build_plan_obj() -> dict:
    bodies = function_bodies()
    return {
        "format": JOB_FORMAT,
        "elf": "backend_forms_pie.elf",
        "root_id": 0,
        "policy": "claim",
        "functions": [
            {"mir_id": mid, "name": name, "entry": entry, "size": len(bodies[mid])}
            for mid, name, entry in FUNCS
        ],
        "hints": [],
    }


def extra_specs():
    bodies = function_bodies()
    return [(mid, entry, len(bodies[mid])) for mid, _name, entry in EXTRA_FUNCS]
