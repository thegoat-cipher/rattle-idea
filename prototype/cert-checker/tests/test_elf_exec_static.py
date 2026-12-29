"""Static non-PIE ET_EXEC acceptance policy and E7 prepare-script policy tests.

Covers the strict ET_EXEC policy in certcheck/elf.py (no PT_INTERP, no
PT_DYNAMIC, e_entry inside executable PT_LOAD file bytes, absolute non-zero
link-time vaddrs across parser/analyzer/checker/tooling) and the explicit
static-only compile policy of scripts/e7_real_elf_prepare.sh.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import struct
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from fixtures_elf import backend_forms_pie as bp
from certcheck.analyzer import FuncSpec, analyze
from certcheck.checker import check
from certcheck.elf import (
    PT_GNU_RELRO, PT_LOAD, PF_R, PF_W, PF_X, parse_elf,
)
from certcheck.errors import Reject
from certcheck.tooling import (
    JOB_FORMAT, emit_job, parse_job_bytes, verify_manifest_bytes,
)

SCRIPT_PATH = os.path.join(ROOT, "scripts", "e7_real_elf_prepare.sh")

# ---- local deterministic static non-PIE ELF builder ------------------------

ET_EXEC = 2
ET_DYN = 3
EM_X86_64 = 62
PT_DYNAMIC = 2
PT_INTERP = 3
PT_NOTE = 4

SHT_NULL = 0
SHT_PROGBITS = 1
SHT_STRTAB = 3

SHF_WRITE = 0x1
SHF_ALLOC = 0x2
SHF_EXECINSTR = 0x4

DT_NULL = 0
DT_NEEDED = 1
DT_STRTAB = 5

BASE_VA = 0x400000
TEXT_OFF = 0x1000
TEXT_VA = BASE_VA + 0x1000          # 0x401000
RODATA_OFF = 0x2000
RODATA_VA = BASE_VA + 0x2000        # 0x402000
DATA_OFF = 0x3000
DATA_VA = BASE_VA + 0x3000          # 0x403000
FILE_SIZE = 0x4000
SLOT_VA = DATA_VA + 0x0


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


def _align_up(v: int, a: int) -> int:
    return (v + a - 1) // a * a


def _phdr(pt, flags, off, vaddr, filesz, memsz, align):
    return struct.pack("<IIQQQQQQ", pt, flags, off, vaddr, vaddr, filesz, memsz, align)


def _shdr(name_off, sh_type, flags, addr, offset, size, link, info, addralign, entsize):
    return struct.pack("<IIQQQQIIQQ", name_off, sh_type, flags, addr, offset,
                       size, link, info, addralign, entsize)


def build_exec_elf(*, text: bytes = b"", text_va: int = TEXT_VA,
                   text_off: int = TEXT_OFF, entry: int = None,
                   e_type: int = ET_EXEC, machine: int = EM_X86_64,
                   text_flags: int = PF_R | PF_X,
                   data_flags: int = PF_R | PF_W,
                   data: bytes = None, slot: int = 0,
                   relro: bool = True, relro_size: int = 0x1000,
                   include_sections: bool = True,
                   interp: bool = False,
                   dynamic_entries=None,
                   extra_loads=(), file_size: int = FILE_SIZE):
    """Build a fixed-address ET_EXEC ELF with non-zero first PT_LOAD vaddr."""
    data_va = DATA_VA
    if data is None:
        data = bytearray(0x1000)
        struct.pack_into("<Q", data, 0, slot)
        data = bytes(data)
    if entry is None:
        entry = text_va

    phdrs = []
    phdrs.append((PT_LOAD, PF_R, 0x0, BASE_VA, 0x400, 0x400, 0x1000))
    phdrs.append((PT_LOAD, text_flags, text_off, text_va, 0x1000, 0x1000, 0x1000))
    phdrs.append((PT_LOAD, PF_R, RODATA_OFF, RODATA_VA, 0x1000, 0x1000, 0x1000))
    phdrs.append((PT_LOAD, data_flags, DATA_OFF, data_va, len(data), len(data), 0x1000))
    for ld in extra_loads:
        phdrs.append(ld)
    if relro:
        phdrs.append((PT_GNU_RELRO, PF_R, DATA_OFF, data_va, relro_size, relro_size, 0x1000))
    dyn_off = None
    dyn_bytes = b""
    if dynamic_entries is not None:
        entries = list(dynamic_entries)
        if not entries or entries[-1][0] != DT_NULL:
            entries.append((DT_NULL, 0))
        dyn_bytes = b"".join(struct.pack("<qQ", t, v) for t, v in entries)
        dyn_off = DATA_OFF + 0x800
        phdrs.append((PT_DYNAMIC, PF_R | PF_W, dyn_off, data_va + 0x800,
                      len(dyn_bytes), len(dyn_bytes), 0x1000))
    if interp:
        phdrs.append((PT_INTERP, PF_R, 0x300, BASE_VA + 0x300, 4, 4, 1))
    phdrs.append((PT_NOTE, PF_R, 0x200, BASE_VA + 0x200, 0x20, 0x20, 4))

    spec_names = []
    specs = []
    if include_sections:
        specs.append((".text", SHT_PROGBITS, SHF_ALLOC | SHF_EXECINSTR,
                      text_va, text_off, max(len(text), 1), 0, 0, 16, 0))
        specs.append((".data.rel.ro.local", SHT_PROGBITS, SHF_ALLOC | SHF_WRITE,
                      data_va, DATA_OFF, 0x100, 0, 0, 8, 0))
        spec_names = [s[0] for s in specs] + [".shstrtab"]
    shstrtab = bytearray(b"\x00")
    name_offs = {"": 0}
    for nm in spec_names:
        if nm not in name_offs:
            name_offs[nm] = len(shstrtab)
            shstrtab += nm.encode("ascii") + b"\x00"

    cursor = max(file_size, DATA_OFF + len(data))
    if include_sections:
        shstr_off = cursor
        cursor += len(shstrtab)
        shoff = _align_up(cursor, 8)
        total = shoff + 64 * (len(specs) + 2)
    else:
        shoff = 0
        total = cursor
    buf = bytearray(total)
    buf[text_off:text_off + len(text)] = text
    buf[DATA_OFF:DATA_OFF + len(data)] = data
    if dyn_off is not None:
        buf[dyn_off:dyn_off + len(dyn_bytes)] = dyn_bytes
    if include_sections:
        buf[shstr_off:shstr_off + len(shstrtab)] = bytes(shstrtab)
    buf[0x300:0x304] = b"/lib"

    e_ident = b"\x7fELF" + bytes([2, 1, 1, 0, 0]) + b"\x00" * 7
    hdr = e_ident + struct.pack(
        "<HHIQQQIHHHHHH", e_type, machine, 1, entry, 64, shoff, 0, 64, 56,
        len(phdrs), 64, len(specs) + 2 if include_sections else 0,
        len(specs) + 1 if include_sections else 0)
    buf[0:64] = hdr
    off = 64
    for ph in phdrs:
        buf[off:off + 56] = _phdr(*ph)
        off += 56

    if include_sections:
        shdrs = [_shdr(0, SHT_NULL, 0, 0, 0, 0, 0, 0, 0, 0)]
        for nm, st, fl, addr, soff, size, link, info, al, ents in specs:
            shdrs.append(_shdr(name_offs[nm], st, fl, addr, soff, size,
                               link, info, al, ents))
        shdrs.append(_shdr(name_offs[".shstrtab"], SHT_STRTAB, 0, 0,
                           shstr_off, len(shstrtab), 0, 0, 1, 0))
        off = shoff
        for sh in shdrs:
            buf[off:off + 64] = sh
            off += 64
    return bytes(buf)


def build_positive_exec(text_va: int = TEXT_VA, include_sections: bool = True):
    """ET_EXEC with jump-table RELRO slot, folded-const and const-prop bodies."""
    bodies = bp.function_bodies()
    b_jump = hx("ff25") + struct.pack("<i", SLOT_VA - (text_va + 6)) + hx("90c3")
    b_const = bodies[4]
    b_prop = bodies[5]
    text = bytearray(0x1000)
    text[0:len(b_jump)] = b_jump
    e1 = text_va + 0x100
    e2 = text_va + 0x200
    text[0x100:0x100 + len(b_const)] = b_const
    text[0x200:0x200 + len(b_prop)] = b_prop
    elf = build_exec_elf(text=bytes(text), text_va=text_va,
                         slot=text_va + 6, include_sections=include_sections)
    specs = [
        FuncSpec(0, text_va, len(b_jump)),
        FuncSpec(1, e1, len(b_const)),
        FuncSpec(2, e2, len(b_prop)),
    ]
    return elf, specs


class Base(unittest.TestCase):
    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAnalyzerParseReject(self, data, code, msg=""):
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_elf(data)
        self.assertEqual(cm.exception.code, code, f"{cm.exception.detail} {msg}")


# ---- ELF type policy -------------------------------------------------------

class TestStaticExecAcceptance(Base):
    def test_static_exec_positive_parse_analyze_check_emit(self):
        elf, specs = build_positive_exec()
        img = parse_elf(elf)
        self.assertEqual([(s.flags, s.offset, s.vaddr) for s in img.load_segments],
                         [(PF_R, 0x0000, 0x400000),
                          (PF_R | PF_X, 0x1000, 0x401000),
                          (PF_R, 0x2000, 0x402000),
                          (PF_R | PF_W, 0x3000, 0x403000)])
        self.assertEqual(img.exec_bytes(0x401000, 0x200), elf[0x1000:0x1200])
        # absolute raw jump-table slot in validated .data.rel.ro.local / RELRO
        self.assertEqual(img.pointer_slot(SLOT_VA), 0x401006)
        self.assertEqual(img.reloc_qword(SLOT_VA), 0x401006)
        self.assertEqual(img.relative_by_offset, {})

        cert, cb = analyze(elf, specs, 0)
        self.assertEqual({f.mir_id: f.frame_bound for f in cert.functions},
                         {0: 8, 1: 96, 2: 72})
        self.assertEqual(cert.functions[0].pcs[0].targets, [0])
        self.assertAccept(check(elf, cb, probe_policy="claim"))
        self.assertAccept(check(elf, cb, probe_policy="explicit"))

        # deterministic job-driven emit + manifest verify on ET_EXEC
        job_obj = {
            "format": JOB_FORMAT, "elf": "exec.elf", "root_id": 0,
            "policy": "claim",
            "functions": [{"mir_id": s.mir_id, "name": f"f{s.mir_id}",
                           "entry": s.entry, "size": s.size} for s in specs],
            "hints": [],
        }
        job = parse_job_bytes(json.dumps(job_obj).encode("utf-8"))
        r1 = emit_job(job, elf)
        r2 = emit_job(job, elf)
        self.assertEqual(r1.status, "verified", r1.failure)
        self.assertEqual(r1.cert_bytes, cb)
        self.assertEqual(r1.cert_bytes, r2.cert_bytes)
        self.assertEqual(r1.manifest_bytes, r2.manifest_bytes)
        self.assertEqual(verify_manifest_bytes(r1.manifest_bytes, elf,
                                               r1.cert_bytes), [])

    def test_static_exec_without_sections_still_accepted(self):
        elf, specs = build_positive_exec(include_sections=False)
        img = parse_elf(elf)
        self.assertEqual(img.sections, [])
        self.assertIsNone(img.pointer_slot(SLOT_VA))   # no RELRO section names
        # Without section headers the jump-table function cannot resolve its
        # RELRO slot, but the ordinary stack functions still analyze cleanly.
        cert, cb = analyze(elf, specs[1:], 1)
        self.assertEqual({f.mir_id: f.frame_bound for f in cert.functions},
                         {1: 96, 2: 72})
        self.assertAccept(check(elf, cb, probe_policy="claim"))

    def test_static_exec_nonzero_base_addressing_is_absolute(self):
        # text at a different non-zero fixed base; all addresses are absolute
        alt_va = 0x601000
        bodies = bp.function_bodies()
        b = bodies[5]
        text = bytearray(0x1000)
        text[0:len(b)] = b
        elf = build_exec_elf(text=bytes(text), text_va=alt_va,
                             text_off=0x1000, slot=0, include_sections=False)
        specs = [FuncSpec(0, alt_va, len(b))]
        img = parse_elf(elf)
        self.assertIsNotNone(img.exec_bytes(alt_va, len(b)))
        self.assertIsNone(img.exec_bytes(alt_va - 0x200000, len(b)))
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 72)
        self.assertAccept(check(elf, cb))

    def test_static_exec_interp_rejected(self):
        e = build_positive_exec()[0]
        # inject PT_INTERP phdr by rebuilding with interp=True
        elf = build_exec_elf(text=e[0x1000:0x2000], interp=True,
                             slot=0x401006,
                             include_sections=True)
        self.assertAnalyzerParseReject(elf, "interp")

    def test_static_exec_dynamic_and_needed_rejected(self):
        text = build_positive_exec()[0][0x1000:0x2000]
        for entries in (
            [(DT_NULL, 0)],
            [(DT_NEEDED, 1), (DT_NULL, 0)],
            [(DT_STRTAB, 0), (DT_NULL, 0)],
        ):
            elf = build_exec_elf(text=text, dynamic_entries=entries,
                                 slot=0x401006)
            self.assertAnalyzerParseReject(elf, "elf_header",
                                           f"dynamic entries {entries}")

    def test_static_exec_entry_outside_exec_load_rejected(self):
        text = build_positive_exec()[0][0x1000:0x2000]
        # base-0 entry on a non-zero-base ET_EXEC (wrong base assumption)
        elf = build_exec_elf(text=text, text_va=TEXT_VA, entry=0x1000,
                             slot=0x401006)
        self.assertAnalyzerParseReject(elf, "elf_header", "rebased entry")
        # entry at segment end / in writable data / header area
        for ent in (TEXT_VA + 0x1000, DATA_VA, BASE_VA):
            elf = build_exec_elf(text=text, entry=ent, slot=0x401006)
            self.assertAnalyzerParseReject(elf, "elf_header", hex(ent))

    def test_wrong_machine_and_other_elf_types_rejected(self):
        text = build_positive_exec()[0][0x1000:0x2000]
        self.assertAnalyzerParseReject(
            build_exec_elf(text=text, machine=3, slot=0x401006), "elf_header")
        for et in (0, 1, 4):
            self.assertAnalyzerParseReject(
                build_exec_elf(text=text, e_type=et, slot=0x401006), "elf_header")

    def test_static_exec_structural_rejections_remain(self):
        text = build_positive_exec()[0][0x1000:0x2000]
        # writable text
        self.assertAnalyzerParseReject(
            build_exec_elf(text=text, text_flags=PF_R | PF_W | PF_X,
                           slot=0x401006),
            "writable_text")
        # overlapping PT_LOAD at page granularity (aligned offset/vaddr)
        overlap = (PT_LOAD, PF_R, 0x1200, 0x401200, 0x10, 0x10, 0x1000)
        self.assertAnalyzerParseReject(
            build_exec_elf(text=text, extra_loads=[overlap], slot=0x401006),
            "elf_bounds")
        # PT_LOAD file range out of file
        oor = (PT_LOAD, PF_R, 0x3F00, 0x403F00, 0x2000, 0x2000, 0x1000)
        self.assertAnalyzerParseReject(
            build_exec_elf(text=text, extra_loads=[oor], slot=0x401006),
            "elf_bounds")
        # misaligned PT_LOAD offset/vaddr congruence
        self.assertAnalyzerParseReject(
            build_exec_elf(text=text, text_off=0x1001, slot=0x401006),
            "elf_bounds")

    def test_static_exec_relro_jump_slot_requires_relro_and_sections(self):
        elf, specs = build_positive_exec()
        # keep .data.rel.ro.local section but drop PT_GNU_RELRO
        e2 = build_exec_elf(text=elf[0x1000:0x2000], slot=0x401006,
                            relro=False, include_sections=True)
        img = parse_elf(e2)
        self.assertIsNone(img.pointer_slot(SLOT_VA))
        from certcheck.analyzer import AnalyzerFailure
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(e2, specs[:1], 0)
        self.assertEqual(cm.exception.cls, "unsupported_indirect")


class TestE7ScriptPolicy(unittest.TestCase):
    def _src(self):
        with open(SCRIPT_PATH, "rb") as fh:
            raw = fh.read()
        self.assertNotIn(b"\r", raw)
        return raw.decode("utf-8")

    def test_script_static_only_fallback_policy_and_overrides(self):
        src = self._src()
        # preferred static-pie compile comes first
        self.assertIn("-static-pie", src)
        self.assertLess(src.index("-static-pie"), src.index("-no-pie"))
        # static non-PIE fallback must use -static -no-pie (not dynamic pie)
        self.assertIn("-fno-pie -no-pie -static", src)
        self.assertIn("E7_CFLAGS:-", src)
        self.assertIn("E7_LDFLAGS:-", src)
        # no dynamic-pie fallback attempts remain
        self.assertNotIn('"$CC" $CFLAGS -pie -fPIE -o', src)
        self.assertNotIn("compile-pie.log", src)
        # explicit failure explains certcheck requires static ELF
        fail_line = [ln for ln in src.splitlines() if "compilation failed" in ln]
        self.assertEqual(len(fail_line), 1)
        self.assertIn("certcheck requires a static ELF", fail_line[0])
        self.assertIn("static-pie", fail_line[0])
        self.assertIn("dynamic PIE", fail_line[0])
        # deterministic job + verify + manifest + determinism checks remain
        for token in ("rq1-stack-cert-job/1", "certcheck.emit_cli emit",
                      "certcheck.emit_cli verify", "verify-manifest",
                      "cmp -s", "LC_ALL=C nm"):
            self.assertIn(token, src)
        # script header documents env override variables
        self.assertIn("E7_CFLAGS", src)
        self.assertIn("E7_LDFLAGS", src)

    def test_script_bash_syntax_if_available(self):
        src = self._src()
        bash = shutil.which("bash")
        if not bash:
            self.assertTrue(src.rstrip().endswith("exit 0"))
            return
        try:
            r0 = subprocess.run([bash, "-c", "exit 0"], capture_output=True, timeout=10)
        except Exception:
            self.assertTrue(src.rstrip().endswith("exit 0"))
            return
        if r0.returncode != 0:
            self.assertTrue(src.rstrip().endswith("exit 0"))
            return
        r = subprocess.run([bash, "-n", SCRIPT_PATH], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_script_refuses_non_linux_host(self):
        src = self._src()
        guard = src.index("requires a Linux host")
        self.assertLess(guard, src.index("mkdir -p"))
        self.assertLess(guard, src.index("BASE_CFLAGS="))
        if platform.system() == "Linux":
            return
        bash = shutil.which("bash")
        if not bash:
            self.assertIn('[ "$os" = "Linux" ] || die', src)
            return
        try:
            r0 = subprocess.run([bash, "-c", "exit 0"], capture_output=True, timeout=10)
        except Exception:
            self.assertIn('[ "$os" = "Linux" ] || die', src)
            return
        if r0.returncode != 0:
            self.assertIn('[ "$os" = "Linux" ] || die', src)
            return
        r = subprocess.run([bash, SCRIPT_PATH], cwd=ROOT, capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("requires a Linux host", r.stderr)


if __name__ == "__main__":
    unittest.main()
