"""Round-3 hardening: deterministic randomized differential tests, reject-code
reachability audit, and CLI/manifest end-to-end round trip on the 11-function
PIE fixture.

Covers:
  * fixed-seed pseudo-random straight-line x86-64 stack-discipline programs
    (<= ~10 instructions) built from a safe alphabet (push/pop regs, sub/add
    rsp imm, lea reg,[rsp/rbp+disp], mov [rsp/rbp+disp],reg, mov reg,
    [rsp/rbp+disp], mov reg,rsp/rbp copies, leave, call rel32, ret, neutral
    shld/shrd/movbe/crc32/fence/nop forms): analyzer+checker never crash,
    emitted certificate bytes are deterministic, `check` is deterministic,
    policy_report agrees with `check` under both `claim` and `explicit`,
    accepted certificates re-verify, probe lists agree with policy direction,
    and an independently recomputed conservative stack bound is always <= the
    emitted frame_bound (a cert claiming a too-small frame_bound is rejected);
  * single-byte mutations of accepted programs: either AnalyzerFailure or a
    certificate that re-verifies under check() under every policy that
    accepts it;
  * every frozen code in certcheck.errors.CODES has a literal raise site in
    the package (no reserved/legacy codes currently) and the two
    DecodeError-only codes reach checker verdicts at runtime;
  * `python -m certcheck.emit_cli emit` -> `verify` -> `verify-manifest`
    round trip for both `claim` and `explicit`, manifest/cert byte
    determinism across two runs, and single-byte tamper detection in the
    certificate, manifest, and ELF.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, rel32
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import serialize_cert
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one, decode_region
from certcheck.errors import CODES, Reject
from certcheck.tooling import parse_manifest_bytes, policy_report

LEAF = 0x401100
FIX_DIR = os.path.join(HERE, "fixtures_elf")
ELF_PATH = os.path.join(FIX_DIR, "rattle_shapes_pie.elf")
PLAN_PATH = os.path.join(FIX_DIR, "rattle_shapes_pie.plan.json")
STEM = "rattle_shapes_pie.plan"

# AnalyzerFailure classes that are analyzer diagnostics rather than frozen
# checker rejection codes (they appear only in the untrusted analyzer and in
# manifest "failure.class", never in a checker Verdict).
ANALYZER_ONLY_CLASSES = frozenset((
    "elf", "interval", "probe", "root", "unsupported_dynamic",
    "unsupported_indirect",
))

# Explicitly reserved/legacy CODES without a raise site.  Currently empty:
# every frozen code is raised somewhere in certcheck/.
RESERVED_CODES = frozenset()


# =========================================================================== generator

GPR8 = ["rax", "rcx", "rdx", "rbx", "rsp", "rbp", "rsi", "rdi"]
PUSHABLE = ["rax", "rcx", "rdx", "rbx", "rbp", "rsi", "rdi"]
SCRATCH = ["rax", "rcx", "rdx", "rbx", "rsi", "rdi"]
STORE_SRC = ["rax", "rcx", "rdx", "rbx", "rsi", "rdi"]

NEUTRALS = (
    bytes.fromhex("480fa4c804"),        # shld rax,rcx,4
    bytes.fromhex("480fadd6"),          # shrd rdx,rsi,cl
    bytes.fromhex("480f38f0c1"),        # movbe rax,rcx
    bytes.fromhex("f2480f38f1c1"),      # crc32 rax,rcx
    bytes.fromhex("0faee8"),            # lfence
    bytes.fromhex("0faef0"),            # mfence
    bytes.fromhex("0faef8"),            # sfence
    bytes.fromhex("0f1f440000"),        # nop dword [rax+0]
    bytes.fromhex("f30f1efa"),          # endbr64
    bytes.fromhex("6690"),              # xchg ax,ax
)


def g_push(reg: str) -> bytes:
    return bytes([0x50 + GPR8.index(reg)])


def g_pop(reg: str) -> bytes:
    return bytes([0x58 + GPR8.index(reg)])


def g_sub_rsp(imm: int) -> bytes:
    if imm <= 0x7F:
        return bytes([0x48, 0x83, 0xEC, imm])
    return b"\x48\x81\xec" + struct.pack("<I", imm)


def g_add_rsp(imm: int) -> bytes:
    if imm <= 0x7F:
        return bytes([0x48, 0x83, 0xC4, imm])
    return b"\x48\x81\xc4" + struct.pack("<I", imm)


def g_lea(base: str, disp: int, dst: str = "rax") -> bytes:
    d = GPR8.index(dst)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8D, 0x40 | (d << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x8D, 0x80 | (d << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8D, 0x40 | (d << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x8D, 0x80 | (d << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_store(base: str, disp: int, src: str = "rax") -> bytes:
    s = GPR8.index(src)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x89, 0x40 | (s << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x89, 0x80 | (s << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x89, 0x40 | (s << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x89, 0x80 | (s << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_load(base: str, disp: int, dst: str = "rax") -> bytes:
    d = GPR8.index(dst)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8B, 0x40 | (d << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x8B, 0x80 | (d << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8B, 0x40 | (d << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x8B, 0x80 | (d << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_mov(src: str, dst: str) -> bytes:
    s = GPR8.index(src)
    d = GPR8.index(dst)
    return bytes([0x48, 0x89, 0xC0 | (s << 3) | d])


def g_call(pc: int, target: int = LEAF) -> bytes:
    return b"\xe8" + rel32(pc, pc + 5, target)


def gen_structured(rng: random.Random) -> bytes:
    """Random well-shaped function: prologue, random body, epilogue."""
    code = bytearray()
    use_rbp = rng.random() < 0.55
    frame = rng.choice([0, 8, 16, 16, 24, 32, 32, 48, 64, 128])
    if use_rbp:
        code += b"\x55"                  # push rbp
        code += b"\x48\x89\xe5"          # mov rbp,rsp
        if frame:
            code += g_sub_rsp(frame)
    elif frame:
        code += g_sub_rsp(frame)

    for _ in range(rng.randint(2, 7)):
        k = rng.random()
        if k < 0.20:
            base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
            disp = rng.choice([rng.randrange(-32, 160, 8), rng.randrange(-120, 120, 8)])
            code += g_store(base, disp, rng.choice(STORE_SRC))
        elif k < 0.40:
            base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
            disp = rng.choice([rng.randrange(-32, 160, 8), rng.randrange(-120, 120, 8)])
            code += g_load(base, disp, rng.choice(SCRATCH))
        elif k < 0.55:
            code += g_push(rng.choice(PUSHABLE)) + g_pop(rng.choice(PUSHABLE))
        elif k < 0.68:
            imm = rng.choice([8, 16, 24, 32, 40, 48])
            code += (g_sub_rsp(imm)
                     + g_store("rsp", rng.randrange(0, min(imm, 32), 8), rng.choice(SCRATCH))
                     + g_add_rsp(imm))
        elif k < 0.80:
            dst = rng.choice(SCRATCH)
            if use_rbp and rng.random() < 0.5:
                code += g_lea("rbp", rng.choice([-32, -16, -8, 0, 8, 16]), dst)
            else:
                code += g_lea("rsp", rng.choice([-32, -16, -8, 0, 8, 16, 24]), dst)
        elif k < 0.88:
            src = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
            code += g_mov(src, rng.choice(SCRATCH))
        elif k < 0.96:
            code += rng.choice(NEUTRALS)
        elif rng.random() < 0.5:
            code += g_call(MAIN + len(code))
        else:
            code += rng.choice(NEUTRALS)

    style = rng.random()
    if use_rbp and style < 0.45:
        if frame == 0 and rng.random() < 0.5:
            code += b"\xc9"          # leave (rbp == entry rsp)
        else:
            if frame:
                code += g_add_rsp(frame)
            code += b"\xc9" if style < 0.25 else b"\x5d"
    elif use_rbp and style < 0.60 and frame > 0:
        code += g_mov("rbp", "rsp")  # NonConstRsp restore shape
        code += b"\x5d"
    else:
        if frame:
            code += g_add_rsp(frame)
        if use_rbp:
            code += b"\x5d"
    if rng.random() < 0.9:
        code += b"\xc3"
    else:
        code += rng.choice(NEUTRALS) + b"\xc3"
    return bytes(code)


def gen_random(rng: random.Random) -> bytes:
    """Unstructured straight-line sequence from the same alphabet."""
    code = bytearray()
    for _ in range(rng.randint(3, 10)):
        k = rng.random()
        if k < 0.18:
            code += g_push(rng.choice(PUSHABLE))
        elif k < 0.36:
            code += g_pop(rng.choice(PUSHABLE))
        elif k < 0.48:
            code += g_sub_rsp(rng.choice([8, 16, 24, 32]))
        elif k < 0.60:
            code += g_add_rsp(rng.choice([8, 16, 24, 32]))
        elif k < 0.68:
            code += g_store(rng.choice(["rsp", "rbp"]), rng.randrange(-64, 96, 8),
                            rng.choice(SCRATCH))
        elif k < 0.76:
            code += g_load(rng.choice(["rsp", "rbp"]), rng.randrange(-64, 96, 8),
                           rng.choice(SCRATCH))
        elif k < 0.82:
            code += g_lea(rng.choice(["rsp", "rbp"]), rng.randrange(-48, 48, 8),
                          rng.choice(SCRATCH))
        elif k < 0.87:
            code += g_mov(rng.choice(["rsp", "rbp"]), rng.choice(SCRATCH))
        elif k < 0.92:
            code += b"\xc9"
        elif k < 0.96:
            code += g_call(MAIN + len(code))
        else:
            code += rng.choice(NEUTRALS)
    if rng.random() < 0.8:
        code += b"\xc3"
    return bytes(code)


def build_two(body: bytes, span: int = 0x200):
    text = place_text(span, [(MAIN, body), (LEAF, b"\xc3")])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]


def required_bound(body: bytes, entry: int = MAIN):
    """Independent conservative lower bound on frame_bound for `body`.

    Exact depth/rbp tracking over direct rsp/rbp accesses, push/pop, leave,
    calls (return-slot peak), and LeaRbp/LeaStackAddr copies.  Returns None
    when the program uses a shape this simple walker does not model
    (branches, lea-derived memory bases, indexed operands, non-const rsp,
    rbp Top gaps), in which case the bound assertion is skipped.
    """
    instrs, derr = decode_region(entry, body)
    if derr is not None:
        return None
    depth = 0
    rbp = None
    req = 8
    for ins in instrs:
        if (ins.base_reg is not None or ins.index_reg is not None
                or ins.sib_base_reg is not None):
            return None
        cls = ins.cls
        if cls == "Push":
            if ins.is_read and ins.base in ("rsp", "rbp"):
                if ins.base == "rsp":
                    lo_d = depth - ins.disp
                else:
                    if rbp is None:
                        return None
                    lo_d = rbp - ins.disp
                req = max(req, lo_d + (ins.width or 8))
            req = max(req, depth + 16)
            depth += 8
        elif cls == "Pop":
            if depth < 8:
                return None
            if ins.base in ("rsp", "rbp"):
                if ins.base == "rsp":
                    lo_d = (depth - 8) - ins.disp
                else:
                    if rbp is None:
                        return None
                    lo_d = rbp - ins.disp
                req = max(req, lo_d + 8)
            req = max(req, depth + 8)
            depth -= 8
            if ins.reg == "rbp":
                rbp = None
        elif cls == "Leave":
            if rbp is None or rbp < 8:
                return None
            req = max(req, rbp + 8)
            depth = rbp - 8
            rbp = None
        elif cls == "SubRspImm":
            depth += ins.imm or 0
        elif cls == "AddRspImm":
            depth -= ins.imm or 0
            if depth < 0:
                return None
        elif cls == "LeaRsp":
            depth -= ins.imm or 0
            if depth < 0:
                return None
        elif cls == "MovRbpRsp":
            rbp = depth
        elif cls == "LeaRbp":
            v = depth - (ins.imm or 0)
            rbp = v if v >= 0 else None
        elif cls == "OtherRbpWrite":
            rbp = None
        elif cls == "LeaStackAddr":
            pass
        elif cls == "StackOp":
            if ins.base == "rsp":
                bound = depth - ins.disp + ins.width
            elif ins.base == "rbp":
                if rbp is None:
                    return None
                bound = rbp - ins.disp + ins.width
            else:
                continue
            req = max(req, bound)
        elif cls == "CallRel":
            req = max(req, depth + 8)
        elif cls in ("Ret", "Neutral"):
            pass
        else:
            return None
    return req


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def write_bytes(path: str, data: bytes) -> None:
    with open(path, "wb") as fh:
        fh.write(data)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "certcheck.emit_cli", *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


# =========================================================================== differential

class DifferentialBase(unittest.TestCase):
    def assertAcceptedRechecks(self, elf, cert, cb, tag):
        v = check(elf, cb, "claim")
        self.assertTrue(v.accepted, f"{tag}: expected ACCEPT, got {v.code}: {v.detail}")
        self.assertTrue(check(elf, cb, "claim").accepted, f"{tag}: re-check not deterministic")
        self.assertTrue(check(elf, cb, "explicit").accepted,
                        f"{tag}: claim-accepted cert with no probes must also accept explicit")
        for f in cert.functions:
            self.assertEqual(f.probes, [], f"{tag}: claim-accepted cert carries probes")

    def assertPipeline(self, elf, cert, cb, cert_obj, tag):
        """Determinism + cross-policy agreement properties for an emitted cert."""
        self.assertEqual(serialize_cert(cert_obj), cb,
                         f"{tag}: serialized cert differs from emitted bytes")
        v_claim = check(elf, cb, "claim")
        self.assertEqual(check(elf, cb, "claim"), v_claim,
                         f"{tag}: check(claim) nondeterministic")
        v_expl = check(elf, cb, "explicit")
        self.assertEqual(check(elf, cb, "explicit"), v_expl,
                         f"{tag}: check(explicit) nondeterministic")
        rep = policy_report(elf, cb)
        self.assertEqual(rep["claim"]["accepted"], v_claim.accepted, tag)
        self.assertEqual(rep["claim"]["code"], v_claim.code, tag)
        self.assertEqual(rep["explicit"]["accepted"], v_expl.accepted, tag)
        self.assertEqual(rep["explicit"]["code"], v_expl.code, tag)
        all_probes = sum(len(f.probes) for f in cert_obj.functions)
        if all_probes == 0:
            self.assertEqual((v_claim.accepted, v_claim.code),
                             (v_expl.accepted, v_expl.code),
                             f"{tag}: no probes but claim/explicit disagree")
        else:
            self.assertFalse(v_claim.accepted, f"{tag}: claim accepted with probes present")
            self.assertIsInstance(v_claim.code, str, tag)
            if not v_expl.accepted:
                self.assertIsInstance(v_expl.code, str, tag)
        if v_claim.accepted:
            self.assertAcceptedRechecks(elf, cert_obj, cb, tag)
        return v_claim, v_expl, rep

    def assertSafeAnalyze(self, body, tag):
        elf, specs = build_two(body)
        try:
            cert, cb = analyze(elf, specs, 0)
        except AnalyzerFailure as exc:
            self.assertIsInstance(exc.cls, str, tag)
            self.assertTrue(exc.cls, f"{tag}: empty AnalyzerFailure class")
            return None
        cert2, cb2 = analyze(elf, specs, 0)
        self.assertEqual(cb, cb2, f"{tag}: analyzer cert bytes nondeterministic")
        self.assertEqual(cert2, cert, f"{tag}: analyzer cert object nondeterministic")
        self.assertPipeline(elf, cert, cb, cert2, tag)
        return elf, cert, cb

    def assertBoundProper(self, body, elf, cert, cb, tag):
        req = required_bound(body)
        if req is None:
            return False
        phi = cert.functions[0].frame_bound
        self.assertGreaterEqual(
            phi, req, f"{tag}: frame_bound {phi} < independent bound {req}, body={body.hex()}")
        if req > 8:
            f0 = cert.functions[0]
            bad = replace(cert, functions=[replace(f0, frame_bound=req - 1)]
                          + list(cert.functions[1:]))
            vbad = check(elf, serialize_cert(bad), "claim")
            self.assertFalse(vbad.accepted,
                             f"{tag}: accepted cert with frame_bound {req - 1} < bound {req}, "
                             f"body={body.hex()}")
            self.assertIn(vbad.code, ("frame_bound", "interval_domain"),
                          f"{tag}: unexpected reject code {vbad.code} for undersized "
                          f"frame_bound, body={body.hex()}")
        return True


class TestRandomizedDifferential(DifferentialBase):
    def test_structured_random_programs(self):
        rng = random.Random(0x51C0FFEE)
        n_total = 160
        n_accepted = 0
        n_bound_checked = 0
        classes = {}
        for i in range(n_total):
            body = gen_structured(rng)
            tag = f"structured[{i}] {body.hex()}"
            res = self.assertSafeAnalyze(body, tag)
            if res is None:
                continue
            elf, cert, cb = res
            if cert.functions[0].probes:
                # structured frames are <= 128 so no probe drop is synthesised
                self.fail(f"{tag}: unexpected probes emitted")
            v_claim, v_expl, _rep = self.assertPipeline(elf, cert, cb, cert, tag)
            if v_claim.accepted:
                n_accepted += 1
                if self.assertBoundProper(body, elf, cert, cb, tag):
                    n_bound_checked += 1
            else:
                classes[v_claim.code] = classes.get(v_claim.code, 0) + 1
        self.assertGreaterEqual(n_accepted, 60, classes)
        self.assertGreaterEqual(n_bound_checked, 60, classes)

    def test_unstructured_random_programs(self):
        rng = random.Random(0xBADF00D5)
        n_accepted = 0
        for i in range(100):
            body = gen_random(rng)
            tag = f"random[{i}] {body.hex()}"
            res = self.assertSafeAnalyze(body, tag)
            if res is None:
                continue
            elf, cert, cb = res
            v_claim, _v_expl, _rep = self.assertPipeline(elf, cert, cb, cert, tag)
            if v_claim.accepted:
                n_accepted += 1
                self.assertBoundProper(body, elf, cert, cb, tag)
        # the unstructured alphabet still produces a few balanced programs
        self.assertGreaterEqual(n_accepted, 1)

    def test_single_byte_mutations_never_false_accept(self):
        rng = random.Random(0x4D07A7E5)
        accepted_bodies = []
        seed_rng = random.Random(0x51C0FFEE)
        for _ in range(400):
            body = gen_structured(seed_rng)
            elf, specs = build_two(body)
            try:
                _cert, cb = analyze(elf, specs, 0)
            except AnalyzerFailure:
                continue
            if check(elf, cb, "claim").accepted:
                accepted_bodies.append(body)
                if len(accepted_bodies) >= 10:
                    break
        self.assertEqual(len(accepted_bodies), 10)
        n_mutants = 0
        n_mut_accepted = 0
        for idx, body in enumerate(accepted_bodies):
            for j in range(2):
                pos = rng.randrange(len(body))
                mask = 1 << rng.randrange(8)
                mb = bytearray(body)
                mb[pos] ^= mask
                mbody = bytes(mb)
                tag = f"mutant[{idx}.{j}] pos={pos} mask={mask:#x} {mbody.hex()}"
                n_mutants += 1
                res = self.assertSafeAnalyze(mbody, tag)
                if res is None:
                    continue
                elf, cert, cb = res
                v_claim, _v_expl, _rep = self.assertPipeline(elf, cert, cb, cert, tag)
                if v_claim.accepted:
                    n_mut_accepted += 1
                    self.assertAcceptedRechecks(elf, cert, cb, tag)
                    self.assertBoundProper(mbody, elf, cert, cb, tag)
        self.assertEqual(n_mutants, 20)
        # at least some one-byte mutations stay valid certificates
        self.assertGreaterEqual(n_mut_accepted, 1)

    def test_explicit_probe_policy_on_random_probe_program(self):
        # touch above the drop, sub rsp,4096, add rsp,4096, ret
        body = (bytes.fromhex("4889bc2400f0ffff")
                + bytes.fromhex("4881ec00100000")
                + bytes.fromhex("4881c400100000")
                + b"\xc3")
        elf, specs = build_two(body)
        cert_c, cb_c = analyze(elf, specs, 0, probe_policy="claim")
        self.assertEqual(cert_c.functions[0].probes, [])
        vc = check(elf, cb_c, "claim")
        self.assertTrue(vc.accepted, f"{vc.code}: {vc.detail}")
        ve = check(elf, cb_c, "explicit")
        self.assertFalse(ve.accepted)
        self.assertEqual(ve.code, "probe_missing")

        cert_e, cb_e = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(len(cert_e.functions[0].probes), 1)
        w = cert_e.functions[0].probes[0]
        self.assertEqual(w.drop_pc, MAIN + 8)
        self.assertEqual(w.touch_pcs, [MAIN])
        self.assertEqual(w.ks, [4096])
        vc2 = check(elf, cb_e, "claim")
        self.assertFalse(vc2.accepted)
        self.assertEqual(vc2.code, "probe_unexpected")
        ve2 = check(elf, cb_e, "explicit")
        self.assertTrue(ve2.accepted, f"{ve2.code}: {ve2.detail}")
        self.assertEqual(cert_e.functions[0].frame_bound, 4104)
        rep = policy_report(elf, cb_e)
        self.assertFalse(rep["claim"]["accepted"])
        self.assertEqual(rep["claim"]["code"], "probe_unexpected")
        self.assertTrue(rep["explicit"]["accepted"])
        self.assertEqual(check(elf, cb_e, "explicit"), ve2)
        # determinism of the explicit emission
        cert_e2, cb_e2 = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(cb_e, cb_e2)
        self.assertEqual(cert_e2, cert_e)


class TestOutOfFrameBounds(DifferentialBase):
    CASES = (
        # name, body, expected conservative frame_bound
        ("rsp_minus_0x200_load_store",
         bytes.fromhex("4889842400feffff") + bytes.fromhex("488b842400feffff") + b"\xc3", 520),
        ("rsp_minus_0x101_unaligned",
         bytes.fromhex("48898424fffeffff") + b"\xc3", 265),
        ("rbp_minus_0x100",
         bytes.fromhex("554889e548898500ffffffc9c3"), 272),
        ("sub_then_neg_store",
         g_sub_rsp(0x40) + bytes.fromhex("4889842400ffffff") + g_add_rsp(0x40) + b"\xc3", 328),
        ("movbe_neg_read",
         bytes.fromhex("480f38f0842400feffff") + b"\xc3", 520),
        ("clflush_neg_read",
         bytes.fromhex("0faebc2400feffff") + b"\xc3", 513),
        ("shld_neg_mem",
         bytes.fromhex("480fa4942400feffff03") + b"\xc3", 520),
        ("crc32_neg_read",
         bytes.fromhex("f2480f38f1842400feffff") + b"\xc3", 520),
    )

    def test_out_of_frame_accesses_bound_and_tamper(self):
        for name, body, expect in self.CASES:
            tag = f"{name} {body.hex()}"
            elf, specs = build_two(body)
            cert, cb = analyze(elf, specs, 0)
            phi = cert.functions[0].frame_bound
            req = required_bound(body)
            self.assertIsNotNone(req, tag)
            self.assertEqual(req, expect, tag)
            self.assertGreaterEqual(phi, req, f"{tag}: phi {phi} < req {req}")
            self.assertPipeline(elf, cert, cb, cert, tag)
            if req > 8:
                f0 = cert.functions[0]
                bad = replace(cert, functions=[replace(f0, frame_bound=req - 1)]
                              + list(cert.functions[1:]))
                vbad = check(elf, serialize_cert(bad), "claim")
                self.assertFalse(vbad.accepted, tag)
                self.assertIn(vbad.code, ("frame_bound", "interval_domain"), tag)

    def test_above_entry_store_rejected(self):
        for body in (bytes.fromhex("4889442400") + b"\xc3",      # mov [rsp],rax; ret
                     bytes.fromhex("48897c2408") + b"\xc3",      # mov [rsp+8],rdi (non-save)
                     bytes.fromhex("4889442420") + b"\xc3"):     # mov [rsp+0x20],rax
            elf, specs = build_two(body)
            with self.assertRaises(AnalyzerFailure) as cm:
                analyze(elf, specs, 0)
            self.assertEqual(cm.exception.cls, "access_above_entry", body.hex())

    def test_red_zone_with_call_rejected(self):
        body = (bytes.fromhex("48894424f0")
                + g_call(MAIN + 5)
                + b"\xc3")
        elf, specs = build_two(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "red_zone_call")

    def test_random_large_disp_negative_accesses(self):
        rng = random.Random(0x13572468)
        for i in range(30):
            disp = -rng.choice([8, 33, 64, 255, 256, 511, 1024, 4095, 4096, 4097])
            reg = rng.choice(STORE_SRC)
            body = g_store("rsp", disp, reg) + g_load("rsp", disp, rng.choice(SCRATCH)) + b"\xc3"
            tag = f"negdisp[{i}] {body.hex()}"
            elf, specs = build_two(body)
            cert, cb = analyze(elf, specs, 0)
            req = required_bound(body)
            self.assertEqual(req, disp * -1 + 8, tag)
            self.assertGreaterEqual(cert.functions[0].frame_bound, req, tag)
            self.assertEqual(cert.functions[0].frame_bound, req, tag)
            v = check(elf, cb, "claim")
            self.assertTrue(v.accepted, f"{tag}: {v.code}: {v.detail}")
            self.assertTrue(check(elf, cb, "explicit").accepted, tag)


# =========================================================================== CODES audit

class TestRejectCodeAudit(unittest.TestCase):
    def _raise_sites(self):
        pkg = os.path.join(ROOT, "certcheck")
        calls = {"Reject", "AnalyzerFailure", "DecodeError", "reject"}
        found = {}
        for name in sorted(os.listdir(pkg)):
            if not name.endswith(".py") or name == "errors.py":
                continue
            path = os.path.join(pkg, name)
            with open(path, "r", encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), filename=path)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                fn = node.func
                fname = fn.id if isinstance(fn, ast.Name) else (
                    fn.attr if isinstance(fn, ast.Attribute) else None)
                if fname not in calls or not node.args:
                    continue
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    found.setdefault(arg.value, set()).add(name)
        return found

    def test_codes_unique_and_reject_validates_unknown(self):
        self.assertEqual(len(CODES), len(set(CODES)))
        self.assertEqual(len(CODES), 52)
        self.assertTrue(all(isinstance(c, str) and c == c.lower() for c in CODES))
        with self.assertRaises(ValueError):
            Reject("not_a_frozen_code")
        r = Reject("decode", "x")
        self.assertEqual(r.code, "decode")

    def test_every_code_has_raise_site_or_is_reserved(self):
        found = self._raise_sites()
        missing = [c for c in CODES if c not in found and c not in RESERVED_CODES]
        self.assertEqual(missing, [],
                         f"CODES without a raise site and not reserved: {missing}")
        # No code is listed as reserved while still having a raise site.
        stale_reserved = sorted(c for c in RESERVED_CODES if c in found)
        self.assertEqual(stale_reserved, [])
        # DecodeError-only codes are raised in decode.py and propagated.
        self.assertIn("decode", found)
        self.assertIn("decode.py", found["decode"])
        self.assertIn("unsupported_operand", found)
        self.assertIn("decode.py", found["unsupported_operand"])
        extras = sorted(c for c in found if c not in CODES)
        self.assertLessEqual(set(extras), set(ANALYZER_ONLY_CLASSES),
                             f"unclassified raise-site codes: {set(extras) - set(ANALYZER_ONLY_CLASSES)}")
        self.assertFalse(set(extras) & set(CODES))

    def test_decode_error_codes_reach_analyzer_and_checker_verdicts(self):
        # `decode`: invalid long-mode opcode 0x06
        bad_decode = b"\x06"
        elf, specs = build_two(bad_decode)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "decode")
        with self.assertRaises(DecodeError) as dcm:
            decode_one(bad_decode, 0, MAIN)
        self.assertEqual(dcm.exception.code, "decode")

        # `unsupported_operand`: stack base plus index register
        bad_operand = bytes.fromhex("488b04c4")  # mov rax,[rsp+rax*8]
        elf2, specs2 = build_two(bad_operand)
        with self.assertRaises(AnalyzerFailure) as cm2:
            analyze(elf2, specs2, 0)
        self.assertEqual(cm2.exception.cls, "unsupported_operand")
        with self.assertRaises(DecodeError) as dcm2:
            decode_one(bad_operand, 0, MAIN)
        self.assertEqual(dcm2.exception.code, "unsupported_operand")

        # Checker verdicts on hand-built minimal certs for the same programs.
        from fixtures import make_cert_bytes
        for body, code in ((bad_decode, "decode"), (bad_operand, "unsupported_operand")):
            elf_b, _s = build_two(body)
            cert_b = make_cert_bytes(elf_b, [dict(
                mir_id=0, entry=MAIN, size=len(body), frame_bound=8,
                pcs=[dict(pc=MAIN, lo=0, hi=0)])])
            v = check(elf_b, cert_b, "claim")
            self.assertFalse(v.accepted)
            self.assertEqual(v.code, code)


# =========================================================================== CLI round trip

class TestCliRoundTripHardening(unittest.TestCase):
    def _emit(self, out_dir: str, policy: str = None):
        args = ["emit", PLAN_PATH, "--out-dir", out_dir]
        if policy is not None:
            args += ["--policy", policy]
        p = run_cli(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out["status"], "verified")
        self.assertEqual(out["policy"], policy or "claim")
        stem = STEM
        cert_path = os.path.join(out_dir, stem + ".cert.json")
        man_path = os.path.join(out_dir, stem + ".manifest.json")
        self.assertEqual(out["certificate"], cert_path)
        self.assertEqual(out["manifest"], man_path)
        return out, cert_path, man_path

    def test_cli_roundtrip_both_policies_and_byte_determinism(self):
        elf = read_bytes(ELF_PATH)
        elf_sha = hashlib.sha256(elf).hexdigest()
        for policy, other_policy, other_code in (
                ("claim", "explicit", "probe_missing"),
                ("explicit", "claim", "probe_unexpected")):
            with tempfile.TemporaryDirectory() as td:
                d1 = os.path.join(td, "run1")
                d2 = os.path.join(td, "run2")
                _, cert1, man1 = self._emit(d1, policy)
                _, cert2, man2 = self._emit(d2, policy)
                c1, c2 = read_bytes(cert1), read_bytes(cert2)
                m1, m2 = read_bytes(man1), read_bytes(man2)
                self.assertEqual(c1, c2, f"{policy}: certificate bytes not deterministic")
                self.assertEqual(m1, m2, f"{policy}: manifest bytes not deterministic")
                man = parse_manifest_bytes(m1)
                self.assertEqual(man["format"], "rq1-stack-cert-manifest/1")
                self.assertEqual(man["policy"], policy)
                self.assertEqual(man["status"], "verified")
                self.assertEqual(man["image"]["sha256"], elf_sha)
                self.assertEqual(man["image"]["size"], len(elf))
                self.assertEqual(man["certificate"]["sha256"],
                                 hashlib.sha256(c1).hexdigest())
                self.assertEqual(man["certificate"]["size"], len(c1))
                self.assertEqual([f["mir_id"] for f in man["functions"]], list(range(13)))
                self.assertTrue(man["policy_report"][policy]["accepted"])
                self.assertEqual(man["policy_report"][other_policy]["code"], other_code)

                pv = run_cli("verify", ELF_PATH, cert1, "--policy", policy)
                self.assertEqual(pv.returncode, 0, pv.stdout + pv.stderr)
                vout = json.loads(pv.stdout)
                self.assertEqual((vout["policy"], vout["accepted"]), (policy, True))
                self.assertTrue(vout["report"][policy]["accepted"])
                self.assertEqual(vout["report"][other_policy]["code"], other_code)

                pm = run_cli("verify-manifest", ELF_PATH, man1, "--cert", cert1)
                self.assertEqual(pm.returncode, 0, pm.stdout + pm.stderr)
                self.assertEqual(json.loads(pm.stdout), {"ok": True, "problems": []})

    def test_cli_tamper_single_byte_detected(self):
        with tempfile.TemporaryDirectory() as td:
            _, cert_path, man_path = self._emit(td, "claim")
            cert_bytes = read_bytes(cert_path)
            man_bytes = read_bytes(man_path)
            self.assertTrue(cert_bytes)
            self.assertTrue(man_bytes)

            # 1. flip one byte in the certificate
            bad_cert = bytearray(cert_bytes)
            bad_cert[len(bad_cert) // 2] ^= 0x01
            bad_cert_path = os.path.join(td, "tampered.cert.json")
            write_bytes(bad_cert_path, bytes(bad_cert))
            pv = run_cli("verify", ELF_PATH, bad_cert_path, "--policy", "claim")
            self.assertEqual(pv.returncode, 1, pv.stdout + pv.stderr)
            vout = json.loads(pv.stdout)
            self.assertFalse(vout["accepted"])
            self.assertFalse(vout["report"]["claim"]["accepted"])
            pm = run_cli("verify-manifest", ELF_PATH, man_path, "--cert", bad_cert_path)
            self.assertEqual(pm.returncode, 1, pm.stdout + pm.stderr)
            out = json.loads(pm.stdout)
            self.assertFalse(out["ok"])
            self.assertTrue(any("certificate sha256/size differs" in p for p in out["problems"]),
                            out["problems"])

            # 2. flip one byte in the manifest
            bad_man = bytearray(man_bytes)
            bad_man[len(bad_man) // 2] ^= 0x01
            bad_man_path = os.path.join(td, "tampered.manifest.json")
            write_bytes(bad_man_path, bytes(bad_man))
            pm2 = run_cli("verify-manifest", ELF_PATH, bad_man_path, "--cert", cert_path)
            self.assertEqual(pm2.returncode, 1, pm2.stdout + pm2.stderr)
            out2 = json.loads(pm2.stdout)
            self.assertFalse(out2["ok"])
            self.assertTrue(out2["problems"])

            # 3. flip one byte in the ELF
            elf_bytes = bytearray(read_bytes(ELF_PATH))
            elf_bytes[len(elf_bytes) // 2] ^= 0x01
            bad_elf_path = os.path.join(td, "tampered.elf")
            write_bytes(bad_elf_path, bytes(elf_bytes))
            pv2 = run_cli("verify", bad_elf_path, cert_path, "--policy", "claim")
            self.assertEqual(pv2.returncode, 1, pv2.stdout + pv2.stderr)
            self.assertFalse(json.loads(pv2.stdout)["accepted"])
            pm3 = run_cli("verify-manifest", bad_elf_path, man_path, "--cert", cert_path)
            self.assertEqual(pm3.returncode, 1, pm3.stdout + pm3.stderr)
            out3 = json.loads(pm3.stdout)
            self.assertFalse(out3["ok"])
            self.assertTrue(any("image sha256/size differs" in p for p in out3["problems"]),
                            out3["problems"])


if __name__ == "__main__":
    unittest.main()
