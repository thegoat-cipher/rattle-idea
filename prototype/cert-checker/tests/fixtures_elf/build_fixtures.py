"""Regenerate the deterministic rattle_shapes_pie fixture files.

Usage (from the cert-checker root):
    python tests/fixtures_elf/build_fixtures.py

Writes rattle_shapes_pie.elf and rattle_shapes_pie.plan.json next to this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import rattle_pie as rp  # noqa: E402


def build_files(out_dir: str = HERE) -> dict:
    elf = rp.build_rattle_pie()
    elf_path = os.path.join(out_dir, "rattle_shapes_pie.elf")
    plan_path = os.path.join(out_dir, "rattle_shapes_pie.plan.json")
    with open(elf_path, "wb") as fh:
        fh.write(elf)
    plan_bytes = (json.dumps(rp.build_plan_obj(), indent=2) + "\n").encode("utf-8")
    with open(plan_path, "wb") as fh:
        fh.write(plan_bytes)
    return {
        "elf": elf_path,
        "elf_sha256": hashlib.sha256(elf).hexdigest(),
        "elf_size": len(elf),
        "plan": plan_path,
        "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
    }


if __name__ == "__main__":
    info = build_files()
    print(json.dumps(info, sort_keys=True))
