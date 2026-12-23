"""SHA-256 hashing over canonical serializations (p0-budget-interface §3)."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Iterable, Mapping

from .errors import (
    BudgetError,
    E_PHI_FORMAT,
    E_PHI_MISSING,
    E_PHI_RANGE,
)
from .normalize import NF, NFFormula, canon_nf_formula, canon_nf_term
from .parser import MAX_BOUND

_DECIMAL_RE = re.compile(r"^[0-9]+$")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_term(nf: NF) -> str:
    """SHA-256 of the canonical term bytes (UTF-8)."""
    return sha256_hex(canon_nf_term(nf).encode("utf-8"))


def hash_obligation(nf: NFFormula) -> str:
    """SHA-256 of the canonical obligation bytes (UTF-8)."""
    return sha256_hex(canon_nf_formula(nf).encode("utf-8"))


# ------------------------------------------------------------ weight table φ


def _to_id(value: object, where: str) -> int:
    if isinstance(value, bool):
        raise BudgetError(E_PHI_FORMAT, f"{where}: boolean is not a FunctionId")
    if isinstance(value, int):
        fid = value
    elif isinstance(value, str) and _DECIMAL_RE.match(value):
        fid = int(value)
    else:
        raise BudgetError(E_PHI_FORMAT, f"{where}: invalid FunctionId {value!r}")
    if fid < 0 or fid >= MAX_BOUND:
        raise BudgetError(E_PHI_RANGE, f"{where}: FunctionId {fid} must be in [0, 2^64)")
    return fid


def _to_weight(value: object, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        else:
            raise BudgetError(E_PHI_FORMAT, f"{where}: weight must be an integer")
    if value < 0:
        raise BudgetError(E_PHI_RANGE, f"{where}: weight must be a natural number")
    if value >= MAX_BOUND:
        raise BudgetError(E_PHI_RANGE, f"{where}: weight {value} must be < 2^64")
    return int(value)


def normalize_table(table: object, reachable: Iterable[int] | None = None) -> dict[int, int]:
    """Accept a mapping or a list of pairs and return {int FunctionId: int weight}.

    For JSON objects the keys are decimal strings.  Duplicate ids and malformed
    entries are rejected.  When ``reachable`` is given, the domain is restricted
    to those ids (every reachable id must be present in the table).
    """
    items: list[object]
    if isinstance(table, Mapping):
        items = [[k, v] for k, v in table.items()]
    elif isinstance(table, (list, tuple)):
        items = list(table)
    else:
        raise BudgetError(E_PHI_FORMAT, "φ must be a JSON object or a list of [id, value] pairs")

    out: dict[int, int] = {}
    for index, item in enumerate(items):
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise BudgetError(
                E_PHI_FORMAT, f"φ entry #{index} must be an [fn_id, value] pair"
            )
        fid = _to_id(item[0], f"φ entry #{index}")
        weight = _to_weight(item[1], f"φ entry #{index}")
        if fid in out:
            raise BudgetError(E_PHI_FORMAT, f"duplicate FunctionId {fid} in φ")
        out[fid] = weight

    if reachable is not None:
        keep: set[int] = set()
        for r in reachable:
            rid = _to_id(r, "reachable")
            if rid not in out:
                raise BudgetError(
                    E_PHI_MISSING, f"reachable FunctionId {rid} is not in φ"
                )
            keep.add(rid)
        out = {fid: w for fid, w in out.items() if fid in keep}
    return out


def canonical_table_pairs(
    table: object, reachable: Iterable[int] | None = None
) -> list[tuple[int, int]]:
    """Sorted [fn_id, weight] pairs, ascending by fn_id, unique ids."""
    norm = normalize_table(table, reachable=reachable)
    return sorted(norm.items(), key=lambda kv: kv[0])


def canonical_table_json(table: object, reachable: Iterable[int] | None = None) -> str:
    """Compact UTF-8 JSON, e.g. [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]."""
    pairs = canonical_table_pairs(table, reachable=reachable)
    return json.dumps([[fid, w] for fid, w in pairs], separators=(",", ":"))


def phi_hash(table: object, reachable: Iterable[int] | None = None) -> str:
    """SHA-256 over the canonical bytes of the sorted weight table."""
    return sha256_hex(canonical_table_json(table, reachable=reachable).encode("utf-8"))


def parse_phi_text(text: str) -> dict[int, int]:
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise BudgetError(E_PHI_FORMAT, f"invalid φ JSON: {exc}") from exc
    return normalize_table(obj)


def load_phi_file(path: str) -> dict[int, int]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise BudgetError(E_PHI_FORMAT, f"cannot read φ file '{path}': {exc}") from exc
    return parse_phi_text(text)


# Convenience for callers that already hold normal forms and source strings.
def term_source_hash(source: str) -> str:
    from .normalize import load_term

    return hash_term(load_term(source))


def obligation_source_hash(source: str) -> str:
    from .normalize import load_obligation

    return hash_obligation(load_obligation(source))
