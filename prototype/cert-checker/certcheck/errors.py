"""Shared verdict/error types for the rq1-stack-cert/1 checker prototype."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Tuple

# Frozen rejection codes (certificate-checker-design-2026-12-23.md section 2.10).
CODES = (
    "malformed", "noncanonical", "version", "resource_limit", "hash_mismatch",
    "budget_mismatch", "elf_header", "elf_bounds", "interp", "dynamic_needed",
    "init_code", "ifunc", "writable_text", "decode", "unsupported_instr",
    "unsupported_rsp", "decode_mid", "decode_overrun", "missing_pc", "extra_pc",
    "duplicate_id", "unsorted_id", "entry_unknown", "target_unknown",
    "indirect_empty", "target_set", "target_closure", "missing_pc_invariant",
    "interval_domain", "interval_inconsistent", "rsp_underflow",
    "interval_overflow", "rsp_not_exact", "align", "frame_bound",
    "access_above_entry", "fp_unknown", "red_zone_call", "ret_offset",
    "tail_call", "unsupported_operand", "probe_missing", "probe_unexpected",
    "probe_order", "probe_gap", "probe_predecessor", "window_exceeded",
    "dynamic_uncovered", "dynamic_witness", "tls_charge",
    # conservative stack-derived pointer restrictions (shared lea resolver)
    "indexed_stack_access", "stack_ptr_escape",
)

At = Optional[Tuple[int, int]]  # (mir_id, pc)


class Reject(Exception):
    """Internal control-flow exception carrying one frozen rejection code."""

    def __init__(self, code: str, detail: str = "", at: At = None):
        if code not in CODES:
            raise ValueError(f"unknown reject code {code!r}")
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail
        self.at = at


@dataclass(frozen=True)
class Verdict:
    accepted: bool
    code: Optional[str] = None
    at: At = None
    detail: str = ""
    meta: dict = field(default_factory=dict)

    def __bool__(self) -> bool:
        return self.accepted


def accept(**meta) -> Verdict:
    return Verdict(accepted=True, meta=meta)


def reject(code: str, detail: str = "", at: At = None) -> Verdict:
    return Verdict(accepted=False, code=code, at=at, detail=detail)
