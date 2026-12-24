"""CLI: python -m certcheck <elf> <cert> [--policy claim|explicit]"""

from __future__ import annotations

import json
import sys

from .checker import check


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    policy = "claim"
    if "--policy" in argv:
        i = argv.index("--policy")
        policy = argv[i + 1]
        del argv[i:i + 2]
    if len(argv) != 2:
        print("usage: python -m certcheck <elf> <cert> [--policy claim|explicit]", file=sys.stderr)
        return 2
    with open(argv[0], "rb") as fh:
        elf = fh.read()
    with open(argv[1], "rb") as fh:
        cert = fh.read()
    v = check(elf, cert, probe_policy=policy)
    out = {"accepted": v.accepted, "code": v.code, "at": list(v.at) if v.at else None,
           "detail": v.detail, "meta": v.meta}
    print(json.dumps(out, sort_keys=True))
    return 0 if v.accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
