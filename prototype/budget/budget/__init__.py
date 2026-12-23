"""P0 canonical budget prototype (see prototype/budget/README.md)."""

from .errors import BudgetError
from .evaluator import CheckResult, check_obligation
from .hashing import (
    canonical_table_json,
    hash_obligation,
    hash_term,
    load_phi_file,
    parse_phi_text,
    phi_hash,
)
from .normalize import (
    canonical_obligation,
    canonical_requires,
    canonical_term,
    load_obligation,
    load_requires,
    load_term,
)

__all__ = [
    "BudgetError",
    "CheckResult",
    "canonical_obligation",
    "canonical_requires",
    "canonical_table_json",
    "canonical_term",
    "check_obligation",
    "hash_obligation",
    "hash_term",
    "load_obligation",
    "load_phi_file",
    "load_requires",
    "load_term",
    "parse_phi_text",
    "phi_hash",
]
