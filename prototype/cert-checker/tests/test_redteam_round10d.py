"""Adversarial round-10d regression suite (round-10c tree audit).

Hand-built adversarial encodings/ELFs; deterministic, no external tools.
Each bug test consumes a tiny ELF whose unchecked stack access is accepted on
the 806-test round-10c tree and rejected after the round-10d fixes.
"""

from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import decode_one


def _elf(body: bytes):
    return build_elf(text=place_text(0x400, [(MAIN, body)]), rodata=b"\x00" * 16)


def _specs(body: bytes):
    return [FuncSpec(0, MAIN, len(body))]


def _dec(hexstr: str):
    b = bytes.fromhex(hexstr.replace(" ", ""))
    ins = decode_one(b, 0, 0x1000)
    assert ins.length == len(b), hexstr
    return ins


class Base(unittest.TestCase):
    def _fail(self, body: bytes, cls: str = "stack_ptr_escape"):
        elf = _elf(body)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, _specs(body), 0)
        self.assertEqual(cm.exception.cls, cls,
                         f"{cm.exception.cls}: {cm.exception.detail}")

    def _ok(self, body: bytes):
        elf = _elf(body)
        cert, cb = analyze(elf, _specs(body), 0)
        self.assertTrue(check(elf, cb).accepted)


class TestAtomicSourceTaintAndRbpOperands(Base):
    def test_adc_sbb_source_taint(self):
        # xor edx,edx clears CF; adc rdx,rcx yields the exact rbp pointer.
        self._fail(hx("55 488b0c24 31d2 4811ca 488b4208 5d c3"))
        # sbb rdx,rcx yields -rbp; neg rdx restores the exact pointer.
        self._fail(hx("55 488b0c24 31d2 4819ca 48f7da 488b4208 5d c3"))

    def test_xadd_cmpxchg_source_taint(self):
        # xadd rdx,rcx with rdx=0: rdx=old rdx+rcx (exact pointer).
        self._fail(hx("55 488b0c24 31d2 480fc1ca 488b4208 5d c3"))
        # cmpxchg rdx,rcx with rax=rdx=0: equal, rdx=rcx (exact pointer).
        self._fail(hx("55 488b0c24 31c0 31d2 480fb1ca 488b4208 5d c3"))

    def test_cmpxchg_rbp_source(self):
        # cmpxchg rdx,rbp with rax=rdx=0 copies rbp into rdx.
        self._fail(hx("31c0 31d2 480fb1ea 488b4a08 c3"))

    def test_xadd_rbp_destination_and_source(self):
        # xadd rax,rbp (dest rax, src rbp): rax = old rax + rbp.
        self._fail(hx("31c0 480fc1c5 488b4808 c3"))
        # xadd rbp,rcx: rcx receives old rbp.
        self._fail(hx("31c9 480fc1cd 488b4108 c3"))
        # xadd rdx,rbp: rdx receives old rdx + rbp; decoder must record rdx.
        self._fail(hx("31d2 480fc1ea 488b4208 c3"))
        # cmpxchg rbp,rcx mismatch: rax receives old rbp.
        self._fail(hx("31c0 480fb1cd 488b4808 c3"))

    def test_xadd_rbp_dest_write_metadata(self):
        ins = _dec("480fc1ea")           # xadd rdx,rbp
        self.assertEqual(ins.cls, "OtherRbpWrite")
        self.assertEqual(ins.dest_reg, "rdx")
        self.assertIn("rbp", ins.extra_writes)
        self.assertEqual(ins.taint_src, "rbp")
        ins2 = _dec("480fb1ea")          # cmpxchg rdx,rbp
        self.assertEqual((ins2.dest_reg, ins2.extra_writes, ins2.taint_src),
                         ("rdx", ("rax",), "rbp"))

    def test_xchg_xadd_memory_rbp_store_escapes(self):
        # xchg [rbx],rbp writes the exact rbp pointer into non-stack memory.
        self._fail(hx("48872b 488b0b 488b5108 c3"))
        # xadd [rbx],rbp stores old mem + rbp; conservative escape required.
        self._fail(hx("480fc12b 488b0b 488b5108 c3"))


class TestRotateSwapAndShiftForms(Base):
    def test_rorx_source_taint(self):
        # rorx rdx,rcx,0: identity rotate copies the pointer into clean rdx.
        self._fail(hx("55 488b0c24 c4e3fbf0d100 488b4208 5d c3"))
        # rorx rdx,rcx,32 twice reconstructs the pointer.
        self._fail(hx("55 488b0c24 c4e3fbf0d120 c4e3fbf0d220 488b4208 5d c3"))

    def test_movbe_double_swap_tainted_and_active(self):
        # movbe rdx,rcx; movbe rax,rdx is a byte-swap identity.
        self._fail(hx("55 488b0c24 480f38f0d1 480f38f0c2 488b5008 5d c3"))
        # active rsp provenance: lea rax,[rsp+0x28] (above entry), swap twice,
        # store [rax] must reject access_above_entry.
        self._fail(hx("4883ec20 488d442428 480f38f0d0 480f38f0c2 "
                      "488938 4883c420 c3"))

    def test_bswap_double_swap_active(self):
        self._fail(hx("4883ec20 488d442428 480fc8 480fc8 488938 "
                      "4883c420 c3"))

    def test_shld_shrd_reconstruct_tainted_pointer(self):
        # shld/shrd split rbp pointer into clean halves, shifts/or rebuild it.
        self._fail(hx("55 488b0c24 31d2 480fa4ca20 48c1e220 31c0 "
                      "480facc820 48c1e820 4809d0 488b4a08 5d c3"))

    def test_mulx_source_and_implicit_rdx_taint(self):
        # rdx=1; mulx rax,rsi,rcx -> rsi = rcx (low product), exact pointer.
        self._fail(hx("55 488b0c24 48c7c201000000 c4e2cbf6c1 "
                      "488b7608 5d c3"))
        # rdx=rbp tainted; mulx rsi,rax,[rsp] with -1 at [rsp] -> rsi=rbp-1.
        self._fail(hx("55 488b1424 6aff c4e2fbf63424 488b5608 "
                      "4883c408 5d c3"))

    def test_f7_mul_memory_implicit_rax_taint(self):
        # rax=rbp; push -1; mul qword [rsp] -> rdx = rbp-1 (high product).
        self._fail(hx("55 488b0424 6aff 48f72424 488b4a08 "
                      "4883c408 5d c3"))


class TestXmmAndFloatTaint(Base):
    def test_cvtsi2sd_cvttsd2si_roundtrip(self):
        self._fail(hx("55 488b0c24 f2480f2ac1 f2480f2cc0 488b5008 5d c3"))

    def test_vex_movq_gpr_xmm_roundtrip(self):
        self._fail(hx("55 488b0c24 c4e1f96ec1 c4e1f97ec2 488b4208 5d c3"))

    def test_vex_cvtsi2sd_roundtrip(self):
        self._fail(hx("55 488b0c24 c4e1fb2ac1 c4e1fb2cc0 488b4208 5d c3"))

    def test_nonvex_movq_active_provenance_roundtrip(self):
        self._fail(hx("4883ec20 488d442420 660f6ec0 660f7ec2 "
                      "488b5208 4883c420 c3"))


class TestRestoreDepthAndSlotTaint(Base):
    def test_matched_mov_rsp_reg_restore_keeps_depth(self):
        # direct register-copy restore (no spill): saved rbp slot read must
        # stay tracked by rsp depth after mov rsp,rax.
        self._fail(hx("55 4889e0 4889c4 488b0c24 488b5108 5d c3"))
        # mov rbp,rsp after the restore must keep rbp_depth.
        self._fail(hx("55 4889e0 4889c4 4889e5 488b4d00 488b5108 5d c3"))
        # mov rsp,rbp restore keeps rbp_depth for rsp-based slot reads.
        self._fail(hx("55 4889e5 4889ec 488b0c24 488b5108 5d c3"))


class TestDroppedPointerCopiesAndLeave(Base):
    def test_rbp_copy_survives_rbp_write(self):
        # mov rcx,rbp; mov rbp,rsp leaves rcx holding the old frame pointer.
        self._fail(hx("4889e9 4889e5 488b5108 c3"))

    def test_lea_rbp_copy_survives_rbp_write(self):
        self._fail(hx("488d6c24f8 488d4508 4889e5 488938 c3"))

    def test_rsp_copy_survives_matched_restore(self):
        self._fail(hx("55 4889e3 4889e0 4889c4 488b0b 488b5108 5d c3"))

    def test_rsp_copy_survives_lea_rsp_rbp(self):
        self._fail(hx("55 4889e5 4889e3 488d6500 488b0b 488b5108 5d c3"))

    def test_leave_preserves_active_copy(self):
        self._fail(hx("55 4889e5 4889e0 c9 488b4808 c3"))

    def test_leave_preserves_tainted_reg(self):
        self._fail(hx("55 4889e5 488b0c24 c9 488b5108 c3"))


class TestLiteralRbpIndex(Base):
    def test_sib_index_rbp_memory_read(self):
        # xor eax,eax; mov rcx,[rax+rbp*1] reads [rbp] unchecked.
        self._fail(hx("31c0 488b0c28 c3"))

    def test_lea_index_rbp_then_access(self):
        # xor eax,eax; lea rcx,[rax+rbp*1]; mov rdx,[rcx].
        self._fail(hx("31c0 488d0c28 488b11 c3"))

    def test_push_index_rbp_memory_read(self):
        # push qword [rax+rbp*1]; pop rbp; ret
        self._fail(hx("ff3428 5d c3"))


class TestIdentityProvenanceArithmetic(Base):
    def test_and_or_xor_identity(self):
        for op in ("4883e0ff", "4883c800", "4883f000"):
            self._fail(hx("4883ec20 488d442428 " + op + " 488938 "
                          "4883c420 c3"), "access_above_entry")

    def test_shift_rotate_identity(self):
        for op in ("48c1e000", "48c1e800", "48c1c000", "48c1c800"):
            self._fail(hx("4883ec20 488d442428 " + op + " 488938 "
                          "4883c420 c3"), "access_above_entry")

    def test_imul_one_identity(self):
        self._fail(hx("4883ec20 488d442428 486bc001 488938 "
                      "4883c420 c3"), "access_above_entry")


class TestPositiveControls(Base):
    def test_clean_rbp_local_still_accepted(self):
        self._ok(hx("55 4889e5 4883ec20 48894424f8 488b4424f8 "
                    "488b08 4883c420 5d c3"))

    def test_zero_idiom_clears_taint(self):
        self._ok(hx("55 488b0c24 31c9 488b5108 5d c3"))

    def test_identity_operation_on_clean_pointer_in_frame(self):
        # lea rax,[rsp-0x10]; shl rax,0 keeps the exact tracked offset;
        # store at depth 16 is inside a 24-byte frame.
        self._ok(hx("4883ec20 488d442410 48c1e000 488938 "
                    "4883c420 c3"))


if __name__ == "__main__":
    unittest.main()
