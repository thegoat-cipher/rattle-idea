"""Regenerate the deterministic backend_forms_pie fixture files.

Usage (from the cert-checker root):
    python tests/fixtures_elf/build_backend_forms.py

Writes backend_forms_pie.elf and backend_forms_pie.plan.json next to this file.
Does not touch the existing rattle_shapes_pie fixtures.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import backend_forms_pie as bp  # noqa: E402


def build_files(out_dir: str = HERE) -> dict:
    elf = bp.build_backend_forms_pie()
    elf_path = os.path.join(out_dir, "backend_forms_pie.elf")
    plan_path = os.path.join(out_dir, "backend_forms_pie.plan.json")
    with open(elf_path, "wb") as fh:
        fh.write(elf)
    plan_bytes = (json.dumps(bp.build_plan_obj(), indent=2) + "\n").encode("utf-8")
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
    print(json.dumps(build_files(), sort_keys=True))
