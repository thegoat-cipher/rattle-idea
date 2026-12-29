"""Byte-built Rattle-shaped static-PIE ELF64 fixture (synthetic, deterministic).

Shape (all vaddrs are link-time PIE vaddrs, offsets == vaddrs):

  PT_LOAD  R      off 0x0000  vaddr 0x0000  ELF header + phdrs + PT_NOTE bytes
  PT_LOAD  R E    off 0x1000  vaddr 0x1000  text (13 certified + 8 probe functions)
  PT_LOAD  R      off 0x2000  vaddr 0x2000  rodata (raw + RELA pointer slots, RELA table)
  PT_LOAD  R W    off 0x3000  vaddr 0x3000  data (RELA-covered pointer, escape slot) + PT_DYNAMIC
  PT_DYNAMIC      off 0x3080  vaddr 0x3080  DT_RELA/DT_RELASZ/DT_RELAENT/DT_NULL
  PT_NOTE         off 0x0200  vaddr 0x0200
  PT_GNU_STACK    RW non-exec

Functions (see FUNCS):
  mir 0 std_leave            push rbp; mov rbp,rsp; sub rsp,0x30; lea-derived
                             stack accesses (rsp and rbp base); call leaf;
                             leave; ret
  mir 1 leaf                 push rbp; mov rbp,rsp; sub rsp,0x10; store; leave; ret
  mir 2 frame_lea_above_save lea rax,[rsp-0x48]; cmp rax,r15; jb trap;
                             mov [rsp+8],rbp; lea rbp,[rsp-8]; mov rsp,rax
                             (matched restore); lea-derived store; lea rsp,[rbp+8];
                             mov rbp,[rbp]; ret
  mir 3 jump_table_raw       Rattle-style prologue; jmp [rip+raw_ro_slot] ->
                             in-function target; add rsp; pop rbp; ret
  mir 4 jump_table_rela      same with a R_X86_64_RELATIVE-covered slot
  mir 5 spilled_restore      Rattle-style prologue; mov rax,rsp; sub rsp,0x28;
                             spill rax to [rbp-8]; reload rax; mov rsp,rax
                             (spilled slot restore, disp 40); pop rbp; ret
  mir 6 push_pop_mem         push/pop qword [rsp+disp], push qword [rbp+disp],
                             pop rcx, lea-derived store, leave, ret
  mir 7 probe_drop           mov [rsp-4096],rdi; sub rsp,4096; cmp rsp,r15;
                             jb trap; add rsp,4096; ret (P3 witness required)
  mir 8 shld_shrd_forms      Rattle-style prologue; shld/shrd reg,reg and
                             shrd [rsp+0x10],rcx,3 (stack read+write)
  mir 9 movbe_crc32_forms    prologue; movbe load/store/reg; crc32 8/4/4/8-byte
                             source forms; bswap; popcnt; lzcnt; tzcnt;
                             lfence/mfence/sfence; clflush [rsp+0x10]
  mir 10 call_loop           prologue; stable-depth loop containing call leaf
                             (P2 window: transient call dip, no per-lap growth)
  mir 11 const_index_fold    Rattle prologue; mov edx,2 (32-bit imm); lea
                             rax,[rsp-0x20]; mov rcx,[rax+rdx*8] (folded
                             constant-index stack access); leave; ret
  mir 12 const_prop_chain    Rattle prologue; mov ecx,1; mov edx,ecx (copy);
                             add rdx,1 (ALU); movzx eax,dl; lea rdx,[rax+1]
                             (const lea); lea rax,[rsp-0x20]; mov
                             rcx,[rax+rdx*8] (folded stack access); leave; ret
  mir 13 bitwise_const_chain  Rattle prologue; mov ecx,6; imul edx,ecx,3;
                             and edx,0x1f; or edx,5; xor edx,0x15; not edx;
                             neg edx (index 3); lea rax,[rsp-0x20]; mov
                             rcx,[rax+rdx*8] (folded stack access); leave; ret
  mir 14 backend_ops_round8  Rattle prologue; movdqu/movq SSE stack moves,
                             cmovne/setne, bsf, bt/bts, xadd, cmpxchg, adc,
                             imul imm, not/neg, pause, prefetcht0, nop; leave; ret

Extra non-certified functions placed in text for rejection probes:
  mir 15 panic_ud2               ud2 (runtime-only instruction)
  mir 16 unmatched_mov_rsp_reg   mov rsp,rax; ret
  mir 17 above_entry_non_save    mov [rsp+8],rdi; ret
  mir 18 misaligned_call         sub rsp,0x20; call leaf; add rsp,0x20; ret
  mir 19 indexed_stack_access_probe  lea rax,[rsp-0x10]; mov rcx,[rax+rdx*8]
  mir 20 stack_ptr_escape_probe      lea rax,[rsp-0x10]; mov [rip+slot],rax;
                                     mov rdx,[rip+slot]; mov [rdx],rdi
  mir 21 killed_const_index_probe    lea rax,[rsp-0x10]; mov edx,2;
                                     mov edx,ecx (kills constant); mov
                                     rcx,[rax+rdx*8]
  mir 22 wrap_const_index_probe      lea rax,[rsp-0x10]; mov edx,0xffffffff;
                                     add edx,1 (32-bit wrap -> unknown); mov
                                     rcx,[rax+rdx*8]
  mir 23 imul_overflow_probe         lea rax,[rsp-0x10]; mov edx,0x10000;
                                     imul edx,edx (signed overflow -> unknown);
                                     mov rcx,[rax+rdx*8]
"""

from __future__ import annotations

import struct
from typing import Dict, List, Optional, Sequence, Tuple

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
DT_NEEDED = 1
DT_RELA = 7
DT_RELASZ = 8
DT_RELAENT = 9

R_X86_64_RELATIVE = 8

TEXT_VA = 0x1000
RODATA_VA = 0x2000
DATA_VA = 0x3000
TEXT_SPAN = 0xA00
RODATA_SPAN = 0x200
DATA_SPAN = 0x100

JRAW_SLOT = RODATA_VA + 0x00
JRELA_SLOT = RODATA_VA + 0x10
RELA_TABLE = RODATA_VA + 0x20
DATA_PTR_SLOT = DATA_VA + 0x00
ESCAPE_SLOT = DATA_VA + 0x10
DYN_VA = DATA_VA + 0x80
FILE_SIZE = 0x4000

JOB_FORMAT = "rq1-stack-cert-job/1"

# certified functions: (mir_id, name, entry)
FUNCS: Tuple[Tuple[int, str, int], ...] = (
    (0, "std_leave", TEXT_VA + 0x000),
    (1, "leaf", TEXT_VA + 0x100),
    (2, "frame_lea_above_save", TEXT_VA + 0x140),
    (3, "jump_table_raw", TEXT_VA + 0x200),
    (4, "jump_table_rela", TEXT_VA + 0x280),
    (5, "spilled_restore", TEXT_VA + 0x300),
    (6, "push_pop_mem", TEXT_VA + 0x380),
    (7, "probe_drop", TEXT_VA + 0x400),
    (8, "shld_shrd_forms", TEXT_VA + 0x500),
    (9, "movbe_crc32_forms", TEXT_VA + 0x580),
    (10, "call_loop", TEXT_VA + 0x600),
    (11, "const_index_fold", TEXT_VA + 0x640),
    (12, "const_prop_chain", TEXT_VA + 0x680),
    (13, "bitwise_const_chain", TEXT_VA + 0x6C0),
    (14, "backend_ops_round8", TEXT_VA + 0x780),
)

# extra, non-certified probe functions: (mir_id, name, entry)
EXTRA_FUNCS: Tuple[Tuple[int, str, int], ...] = (
    (15, "panic_ud2", TEXT_VA + 0x480),
    (16, "unmatched_mov_rsp_reg", TEXT_VA + 0x490),
    (17, "above_entry_non_save", TEXT_VA + 0x4A0),
    (18, "misaligned_call", TEXT_VA + 0x4C0),
    (19, "indexed_stack_access_probe", TEXT_VA + 0x700),
    (20, "stack_ptr_escape_probe", TEXT_VA + 0x720),
    (21, "killed_const_index_probe", TEXT_VA + 0x740),
    (22, "wrap_const_index_probe", TEXT_VA + 0x760),
    (23, "imul_overflow_probe", TEXT_VA + 0x800),
)


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


def rela(r_offset: int, r_addend: int, r_type: int = R_X86_64_RELATIVE) -> bytes:
    return struct.pack("<QQq", r_offset, r_type & 0xFFFFFFFF, r_addend)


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

    def rel32_addr(self, opcode_hex: str, target: int) -> None:
        op = hx(opcode_hex)
        pc = self.pc()
        self.buf += op
        self.buf += struct.pack("<i", target - (self.pc() + 4))

    def rip(self, opcode_hex: str, slot_vaddr: int) -> None:
        op = hx(opcode_hex)
        pc = self.pc()
        self.buf += op
        self.buf += struct.pack("<i", slot_vaddr - (self.pc() + 4))

    def bytes(self) -> bytes:
        return bytes(self.buf)


def _std_leave() -> bytes:
    a = Asm(TEXT_VA + 0x000)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec30")              # sub rsp,0x30
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("488d442420")            # lea rax,[rsp+0x20]
    a.emit("488938")                # mov [rax],rdi
    a.emit("488d55e8")              # lea rdx,[rbp-0x18]
    a.emit("488932")                # mov [rdx],rsi
    a.rel32_addr("e8", TEXT_VA + 0x100)   # call leaf
    a.emit("488d4c2408")            # lea rcx,[rsp+8]
    a.emit("488b01")                # mov rax,[rcx]
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _leaf() -> bytes:
    a = Asm(TEXT_VA + 0x100)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec10")              # sub rsp,0x10
    a.emit("48897c2408")            # mov [rsp+8],rdi
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _frame_lea_above_save() -> bytes:
    base = TEXT_VA + 0x140
    head = hx("f30f1efa") + hx("488d4424b8") + hx("4c39f8")   # endbr64; lea rax,[rsp-0x48]; cmp rax,r15
    rest = (hx("48896c2408")      # mov [rsp+8],rbp (above-entry callee-saved save)
            + hx("488d6c24f8")    # lea rbp,[rsp-8]
            + hx("4889c4")        # mov rsp,rax (matched restore)
            + hx("48897c2410")    # mov [rsp+0x10],rdi
            + hx("488d4df0")      # lea rcx,[rbp-0x10]
            + hx("488931")        # mov [rcx],rsi (lea-derived rbp access)
            + hx("488d6508")      # lea rsp,[rbp+8]
            + hx("488b6d00")      # mov rbp,[rbp]
            + hx("c3"))           # ret
    jb_next_off = len(head) + 2
    size = jb_next_off + len(rest)
    trap_rel = (size + 0x10) - jb_next_off
    assert 0 <= trap_rel <= 127
    return head + hx("72") + bytes([trap_rel]) + rest


def _jump_table(slot_vaddr: int) -> Tuple[bytes, int]:
    a = Asm(TEXT_VA + 0x200 if slot_vaddr == JRAW_SLOT else TEXT_VA + 0x280)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec20")              # sub rsp,0x20
    a.rip("ff25", slot_vaddr)       # jmp [rip+slot]
    a.emit("c3")                    # dead fall-through ret (decoded, unreached)
    target = a.pc()
    a.emit("4883c420")              # target: add rsp,0x20
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    return a.bytes(), target


def _spilled_restore() -> bytes:
    a = Asm(TEXT_VA + 0x300)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4889e0")                # mov rax,rsp (origin: rsp at depth 8)
    a.emit("4883ec28")              # sub rsp,0x28 (depth 48, drift 40)
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("488945f8")              # mov [rbp-8],rax (spill; canonical rsp disp 32)
    a.emit("488b45f8")              # mov rax,[rbp-8] (reload)
    a.emit("4889c4")                # mov rsp,rax (spilled restore, disp 40)
    a.emit("5d")                    # pop rbp (depth 8 -> 0)
    a.emit("c3")                    # ret
    return a.bytes()


def _push_pop_mem() -> bytes:
    a = Asm(TEXT_VA + 0x380)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("ff742410")              # push qword [rsp+0x10]
    a.emit("8f442410")              # pop qword [rsp+0x10]
    a.emit("ff75f0")                # push qword [rbp-0x10]
    a.emit("59")                    # pop rcx
    a.emit("488d442418")            # lea rax,[rsp+0x18]
    a.emit("488938")                # mov [rax],rdi (lea-derived store)
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _probe_drop() -> bytes:
    base = TEXT_VA + 0x400
    head = hx("4889bc2400f0ffff") + hx("4881ec00100000") + hx("4c39fc")   # touch; sub rsp,4096; cmp rsp,r15
    rest = hx("4881c400100000") + hx("c3")                                # add rsp,4096; ret
    jb_next_off = len(head) + 2
    size = jb_next_off + len(rest)
    trap_rel = (size + 0x20) - jb_next_off
    assert 0 <= trap_rel <= 127
    return head + hx("72") + bytes([trap_rel]) + rest


def _shld_shrd_forms() -> bytes:
    a = Asm(TEXT_VA + 0x500)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("488b442410")            # mov rax,[rsp+0x10]
    a.emit("480fa4c804")            # shld rax,rcx,4
    a.emit("480fa5f2")              # shld rdx,rsi,cl
    a.emit("480facc808")            # shrd rax,rcx,8
    a.emit("480fac4c241003")        # shrd qword [rsp+0x10],rcx,3
    a.emit("4d0fa4c801")            # shld r8,r9,1
    a.emit("4889442418")            # mov [rsp+0x18],rax
    a.emit("4883c420")              # add rsp,0x20
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    return a.bytes()


def _movbe_crc32_forms() -> bytes:
    a = Asm(TEXT_VA + 0x580)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("480f38f0442410")        # movbe rax,[rsp+0x10]
    a.emit("480f38f1442418")        # movbe [rsp+0x18],rax
    a.emit("480f38f0d0")            # movbe rdx,rax
    a.emit("f2480f38f1442410")      # crc32 rax,qword [rsp+0x10]
    a.emit("f20f38f14c2414")        # crc32 ecx,dword [rsp+0x14]
    a.emit("f2440f38f14c241c")      # crc32 r9d,dword [rsp+0x1c]
    a.emit("f24c0f38f1542410")      # crc32 r10,qword [rsp+0x10]
    a.emit("480fc8")                # bswap rax
    a.emit("f34c0fb8d8")            # popcnt r11,rax
    a.emit("f34d0fbde3")            # lzcnt r12,r11
    a.emit("f34d0fbcec")            # tzcnt r13,r12
    a.emit("0faee8")                # lfence
    a.emit("0faef0")                # mfence
    a.emit("0faef8")                # sfence
    a.emit("0fae7c2410")            # clflush [rsp+0x10]
    a.emit("4883c420")              # add rsp,0x20
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    return a.bytes()


def _call_loop() -> bytes:
    a = Asm(TEXT_VA + 0x600)
    a.emit("f30f1efa")              # endbr64
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec10")              # sub rsp,0x10
    a.emit("31c9")                  # xor ecx,ecx
    loop = a.pc()
    a.rel32_addr("e8", TEXT_VA + 0x100)   # L: call leaf (depth 24 = 8 mod 16)
    a.emit("48ffc1")                # inc rcx
    a.emit("4883f904")              # cmp rcx,4
    jl = a.pc()
    a.raw(hx("7c") + bytes([(loop - (jl + 2)) & 0xff]))   # jl L
    a.emit("4883c410")              # add rsp,0x10
    a.emit("5d")                    # pop rbp
    a.emit("c3")                    # ret
    return a.bytes()


def _const_index_fold() -> bytes:
    a = Asm(TEXT_VA + 0x640)
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec30")              # sub rsp,0x30
    a.emit("ba02000000")            # mov edx,2 (32-bit imm, zero-extends)
    a.emit("488d4424e0")            # lea rax,[rsp-0x20]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (folded: -0x20+16)
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _const_prop_chain() -> bytes:
    a = Asm(TEXT_VA + 0x680)
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec30")              # sub rsp,0x30
    a.emit("b901000000")            # mov ecx,1
    a.emit("89ca")                  # mov edx,ecx (copy)
    a.emit("4883c201")              # add rdx,1 (ALU -> 2)
    a.emit("0fb6c2")                # movzx eax,dl (-> 2)
    a.emit("488d5001")              # lea rdx,[rax+1] (const lea -> 3)
    a.emit("488d4424e0")            # lea rax,[rsp-0x20]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (folded: -0x20+24)
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _bitwise_const_chain() -> bytes:
    a = Asm(TEXT_VA + 0x6C0)
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec30")              # sub rsp,0x30
    a.emit("b906000000")            # mov ecx,6
    a.emit("6bd103")                # imul edx,ecx,3 (-> 18)
    a.emit("83e21f")                # and edx,0x1f (-> 18)
    a.emit("83ca05")                # or edx,5 (-> 23)
    a.emit("83f215")                # xor edx,0x15 (-> 2)
    a.emit("f7d2")                  # not edx (-> 0xfffffffd)
    a.emit("f7da")                  # neg edx (-> 3)
    a.emit("488d4424e0")            # lea rax,[rsp-0x20]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (folded: -0x20+24)
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _backend_ops_round8() -> bytes:
    a = Asm(TEXT_VA + 0x780)
    a.emit("55")                    # push rbp
    a.emit("4889e5")                # mov rbp,rsp
    a.emit("4883ec40")              # sub rsp,0x40
    a.emit("48897c2410")            # mov [rsp+0x10],rdi
    a.emit("f30f6f442410")          # movdqu xmm0,[rsp+0x10] (stack read 16)
    a.emit("66480f6ec8")            # movq xmm1,rax
    a.emit("660fd64c2418")          # movq [rsp+0x18],xmm1 (stack write 8)
    a.emit("f30f7e542420")          # movq xmm2,[rsp+0x20] (stack read 8)
    a.emit("480f45c1")              # cmovne rax,rcx
    a.emit("0f95c0")                # setne al (partial write kill rax)
    a.emit("4c0fbcc0")              # bsf r8,rax
    a.emit("480fbae005")            # bt rax,5 (read-only)
    a.emit("480fba6c242803")        # bts qword [rsp+0x28],3 (RMW)
    a.emit("480fc1542430")          # xadd [rsp+0x30],rdx (RMW, kills rdx)
    a.emit("480fb1742438")          # cmpxchg [rsp+0x38],rsi (RMW, kills rax)
    a.emit("4d11ca")                # adc r9,r10
    a.emit("486bde07")              # imul rbx,rsi,7
    a.emit("48f7d2")                # not rdx
    a.emit("48f7d9")                # neg rcx
    a.emit("f390")                  # pause
    a.emit("0f18442410")            # prefetcht0 [rsp+0x10] (read, width 1)
    a.emit("0f1f440000")            # nop dword [rax+rax]
    a.emit("c9")                    # leave
    a.emit("c3")                    # ret
    return a.bytes()


def _indexed_probe() -> bytes:
    a = Asm(TEXT_VA + 0x700)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (indexed stack-derived)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def _escape_probe() -> bytes:
    a = Asm(TEXT_VA + 0x720)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.rip("488905", ESCAPE_SLOT)    # mov [rip+ESCAPE_SLOT],rax (escape store)
    a.rip("488b15", ESCAPE_SLOT)    # mov rdx,[rip+ESCAPE_SLOT]
    a.emit("48893a")                # mov [rdx],rdi (reloaded stack-derived ptr)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def _killed_index_probe() -> bytes:
    a = Asm(TEXT_VA + 0x740)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.emit("ba02000000")            # mov edx,2 (constant)
    a.emit("89ca")                  # mov edx,ecx (kills rdx constant)
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (indexed stack-derived)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def _wrap_index_probe() -> bytes:
    a = Asm(TEXT_VA + 0x760)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.emit("baffffffff")            # mov edx,0xffffffff (constant)
    a.emit("83c201")                # add edx,1 (32-bit wrap -> unknown)
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (indexed stack-derived)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def _imul_overflow_probe() -> bytes:
    a = Asm(TEXT_VA + 0x800)
    a.emit("4883ec20")              # sub rsp,0x20
    a.emit("488d4424f0")            # lea rax,[rsp-0x10]
    a.emit("ba00000100")            # mov edx,0x10000 (constant)
    a.emit("0fafd2")                # imul edx,edx (signed overflow -> unknown)
    a.emit("488b0cd0")              # mov rcx,[rax+rdx*8] (indexed stack-derived)
    a.emit("4883c420")              # add rsp,0x20
    a.emit("c3")                    # ret
    return a.bytes()


def function_bodies() -> Dict[int, bytes]:
    """All function bodies keyed by mir_id (certified 0-14, extras 15-23)."""
    jraw, t_raw = _jump_table(JRAW_SLOT)
    jrela, t_rela = _jump_table(JRELA_SLOT)
    # sanity: entries match FUNCS/EXTRA_FUNCS
    mis_call_base = TEXT_VA + 0x4C0
    mis = (hx("4883ec20") + hx("e8") + struct.pack("<i", (TEXT_VA + 0x100) - (mis_call_base + 9))
           + hx("4883c420") + hx("c3"))
    bodies = {
        0: _std_leave(),
        1: _leaf(),
        2: _frame_lea_above_save(),
        3: jraw,
        4: jrela,
        5: _spilled_restore(),
        6: _push_pop_mem(),
        7: _probe_drop(),
        8: _shld_shrd_forms(),
        9: _movbe_crc32_forms(),
        10: _call_loop(),
        11: _const_index_fold(),            # 32-bit constant-index folded stack access
        12: _const_prop_chain(),            # copy/ALU/movzx/lea chain folded stack access
        13: _bitwise_const_chain(),         # imul/and/or/xor/not/neg folded chain
        14: _backend_ops_round8(),          # round-8 integer/SSE backend forms
        15: hx("0f0b"),                     # ud2
        16: hx("4889c4") + hx("c3"),        # mov rsp,rax; ret
        17: hx("48897c2408") + hx("c3"),    # mov [rsp+8],rdi; ret
        18: mis,                            # sub rsp,0x20; call leaf (depth 32, misaligned); add; ret
        19: _indexed_probe(),               # indexed stack-derived access probe
        20: _escape_probe(),                # stack pointer escape probe
        21: _killed_index_probe(),          # killed-constant indexed access probe
        22: _wrap_index_probe(),            # wrap-to-unknown indexed access probe
        23: _imul_overflow_probe(),         # overflowing imul drops constant to unknown
    }
    return bodies


def jump_table_targets() -> Dict[int, int]:
    _, t_raw = _jump_table(JRAW_SLOT)
    _, t_rela = _jump_table(JRELA_SLOT)
    return {3: t_raw, 4: t_rela}


def build_rattle_pie(
    *,
    text_flags: int = PF_R | PF_X,
    rodata_flags: int = PF_R,
    data_flags: int = PF_R | PF_W,
    e_type: int = ET_DYN,
    dynamic_extra: Sequence[Tuple[int, int]] = (),
    include_extras: bool = True,
) -> bytes:
    """Build the deterministic synthetic Rattle-shaped static PIE ELF."""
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

    targets = jump_table_targets()
    ro = bytearray(RODATA_SPAN)
    ro[0x00:0x08] = struct.pack("<Q", targets[3])          # raw jump-table slot
    ro[0x10:0x18] = struct.pack("<Q", 0)                   # RELA-covered jump-table slot
    relocs = [
        rela(JRELA_SLOT, targets[4]),
        rela(DATA_PTR_SLOT, JRAW_SLOT),
    ]
    rela_bytes = b"".join(relocs)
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
    data[0x00:0x08] = struct.pack("<Q", 0)                 # RELA-covered data pointer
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
        TEXT_VA,                       # e_entry (informational; checker ignores)
        64,                            # e_phoff
        0,                             # e_shoff
        0,                             # e_flags
        64,                            # e_ehsize
        56,                            # e_phentsize
        len(phdrs),                    # e_phnum
        64,                            # e_shentsize
        0,                             # e_shnum
        0,                             # e_shstrndx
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


def function_layout(include_extras: bool = True) -> List[dict]:
    bodies = function_bodies()
    out = []
    for mid, name, entry in FUNCS:
        out.append({"mir_id": mid, "name": name, "entry": entry, "size": len(bodies[mid])})
    if include_extras:
        for mid, name, entry in EXTRA_FUNCS:
            out.append({"mir_id": mid, "name": name, "entry": entry, "size": len(bodies[mid]), "extra": True})
    return out


def build_plan_obj() -> dict:
    """Job/spec document for the certified functions of the fixture."""
    bodies = function_bodies()
    return {
        "format": JOB_FORMAT,
        "elf": "rattle_shapes_pie.elf",
        "root_id": 0,
        "policy": "claim",
        "functions": [
            {"mir_id": mid, "name": name, "entry": entry, "size": len(bodies[mid])}
            for mid, name, entry in FUNCS
        ],
        "hints": [],
    }


def extra_specs():
    """FuncSpec-like (mir_id, entry, size) tuples for the non-certified probes."""
    bodies = function_bodies()
    return [(mid, entry, len(bodies[mid])) for mid, _name, entry in EXTRA_FUNCS]
