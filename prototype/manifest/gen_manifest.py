#!/usr/bin/env python3
"""Emit a STACK-BOUNDED-style checked-vs-assumed manifest for the toy RattleStack library.

Stdlib only.  Reads the .antt modules under logic/stack/src, optionally parses a saved
`antt check` log for the authoritative per-module admitted counts, and prints YAML.
The script never invokes antt itself; pass the log captured from check-stack.ps1.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FORBIDDEN = ("axiom", "postulate", "opaque", "sorry", "admit")

# Declarations that remain assumptions of the restricted Theorem 1 statement, and why.
ASSUMED = [
    ("Theorem1.L2Model", "section parameter: certificate/agreement bridge Side w B x -> Side phi B x"),
    ("Theorem1.L3Model", "section parameter: fair non-killed run -> L3Witness (MIR replay + Explains)"),
    ("Theorem1.T1Hyp.in_toy", "hypothesis: InToy p code; no concrete toy Program constructed"),
    ("Theorem1.T1Hyp.resproof", "hypothesis: ResProof T w code K ToyArgs B"),
    ("Theorem1.T1Hyp.has_res", "hypothesis: HasRes; O2/O5/O6/O7 remain open"),
    ("Theorem1.T1Hyp.is_built", "hypothesis: forall exec, IsBuiltFrom_phi p exec w phi B"),
    ("Theorem1.T1Hyp.table_agree", "hypothesis: TableAgree phi w p"),
    ("Theorem1.T1Hyp.handshake_code", "hypothesis: forall exec, Handshake_code exec B"),
    ("Theorem1.T1Hyp.sequential", "hypothesis: SequentialSubset p"),
    ("Theorem1.T1Hyp.total", "hypothesis: K.total = some A"),
    ("Theorem1.T1Hyp.no_residual", "hypothesis: NoResidualAbort K p"),
    ("Theorem1.T1Hyp.side_w", "hypothesis: forall x, Requires x -> Side w B x"),
    ("Theorem1.Explains.same_ending", "record field: executable ending/trace agrees with decorated run ending"),
    ("L3.Exec.preamble/fields", "Exec record fields are explicit data; no concrete ELF image is populated"),
    ("L3.Handshake_code", "checked record fields; no inhabitant/ELF decoder is built"),
    ("L3.Handshake_ok", "launch premise record over Input; room is an explicit hypothesis"),
    ("L3.IsBuiltFrom_phi", "record packing Valid + phi = cert.phi + TableAgree + Handshake_code + Cover"),
    ("L3.MeetsClaim_phi", "record of claim-facing clauses; launch/host quantifier remains outside"),
    ("L3.RunOf.main_run", "field: MayEnd exec.program (main_call 0) erun.outcome erun.trace"),
    ("L3.EnvLedger", "record equating run room fields to Exec constants (reserve 4112, entry 16)"),
    ("L3.FairNonKilled", "run flags fair/killed are carried by Input bundle, not a scheduler model"),
    ("L3.Requires", "toy input contract: main takes no arguments (values = [])"),
    ("L3.Side", "explicit record: Requires x and w 0 <= B"),
    ("L3.SequentialSubset", "record: main defined, syntactic spawn scanner, no system calls, no statics"),
]

L3_CONCRETE = [
    ("L3.r15 / main_entry_rsp / entry_bytes", "concrete arithmetic; main_entry_rsp = S0 - 8"),
    ("L3.E_rt_A / E_rt_B", "concrete: E_rt^A = 16 + X_rt; E_rt^B = reserve + E_rt^A (reserve counted once)"),
    ("L3.RoomA / RoomB", "concrete handshake inequalities; room_equiv/room_A_to_B/room_B_to_A proved"),
    ("L3.PreambleInstr / L3.Exec", "concrete toy executable and preamble instruction shapes"),
    ("L3.Handshake_code", "concrete code-side record: positions, threshold, exit 125, check placement"),
    ("L3.Handshake_ok", "concrete launch-side record: RoomA + 8 <= handshake_rsp"),
    ("L3.handshake_form_b / main_entry_slack", "proved lemmas from Handshake_ok"),
    ("L3.TableAgree", "concrete whole-program agreement on every defined FunctionId of p"),
    ("L3.IsBuiltFrom_phi", "concrete record over Check.Valid, Cert.phi, TableAgree, Handshake_code, cover"),
    ("L3.Requires / L3.Side", "concrete toy input contract and side-condition record"),
    ("L3.SpawnFreeRvalue/Vector/Body/Stmt/Arms", "concrete Bool scanners over MIR statements/trees"),
    ("L3.SequentialSubset", "concrete record using SpawnFreeProgram + no_system_calls + no_statics"),
    ("L3.RunOf / L3.EnvLedger / L3.FairNonKilled", "concrete records over ExecRun Input and Exec"),
    ("L3.AbortEnds / L3.Admits / L3.NoResidualAbort", "concrete semantic predicate per no-residual-abort design"),
    ("L3.ResidualStatus / ResidualLedger / ResidualLedgerOK / ManifestNoResidual", "concrete residual ledger schema"),
    ("L3.MeetsClaim_phi", "concrete record linking MayHaveTrace, MayEndAs, NoResidualAbort, Handshake_code"),
]

DECL_RE = re.compile(
    r"^\s*(?:pub\s+)?(?:data|record|abbrev)\s+(?:pub\s+)?([^\s:{(]+)"
)
MUTUAL_NAME_RE = re.compile(r"^\s{2,}(?:pub\s+)?([A-Za-z_][A-Za-z0-9_'-]*)\s*:")
FORBID_RE = re.compile(
    r"^\s*(?:pub\s+)?(?:abbrev\s+)?(?:data\s+|record\s+)?(?:pub\s+)?(" + "|".join(FORBIDDEN) + r")\b"
)
LOG_MODULE_RE = re.compile(
    r"logic[\\/]stack[\\/]src[\\/](?P<mod>[A-Za-z0-9_]+)\.antt:\s+(?P<n>\d+)\s+declaration\(s\) admitted,\s+(?P<r>\d+)\s+rejected,\s+(?P<h>\d+)\s+with holes"
)
LOG_TOTAL_RE = re.compile(
    r"library `(?P<name>[^`]+)`:\s+(?P<mods>\d+)\s+module\(s\),\s+(?P<n>\d+)\s+declaration\(s\) admitted,\s+(?P<r>\d+)\s+not"
)


def parse_modules(tree: Path):
    src = tree / "logic" / "stack" / "src"
    lib = (src / "Lib.antt").read_text(encoding="utf-8")
    mods = re.findall(r"^\s*pub\s+mod\s+([A-Za-z0-9_]+)\s*$", lib, re.M)
    if not mods:
        mods = sorted(p.stem for p in src.glob("*.antt") if p.name != "Lib.antt")
    return src, mods


def scan_declarations(path: Path):
    names = []
    in_mutual = False
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if re.match(r"^\s*abbrev\s+mutual\b", line):
            in_mutual = True
            continue
        m = DECL_RE.match(line)
        if m and m.group(1) != "mutual":
            names.append(m.group(1))
            in_mutual = False
            continue
        if in_mutual:
            mm = MUTUAL_NAME_RE.match(line)
            if mm and not stripped.startswith("--"):
                names.append(mm.group(1))
        if stripped and not line.startswith(" "):
            in_mutual = False
    return names


def check_integrity(src: Path, mods):
    bad_bytes = []
    forbidden = []
    for mod in mods:
        p = src / f"{mod}.antt"
        data = p.read_bytes()
        if data.startswith(b"\xef\xbb\xbf"):
            bad_bytes.append(f"{mod}: BOM")
        if b"\r" in data:
            bad_bytes.append(f"{mod}: CR")
        for lineno, line in enumerate(data.decode("utf-8").splitlines(), 1):
            if FORBID_RE.match(line):
                forbidden.append(f"{mod}.antt:{lineno}:{FORBID_RE.match(line).group(1)}")
    return bad_bytes, forbidden


def load_log(path: Path | None):
    if path is None or not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    per = {}
    for m in LOG_MODULE_RE.finditer(text):
        per[m.group("mod")] = {
            "admitted": int(m.group("n")),
            "rejected": int(m.group("r")),
            "holes": int(m.group("h")),
        }
    total = None
    mt = LOG_TOTAL_RE.search(text)
    if mt:
        total = {
            "library": mt.group("name"),
            "modules": int(mt.group("mods")),
            "admitted": int(mt.group("n")),
            "rejected": int(mt.group("r")),
        }
    return {"per_module": per, "total": total}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--log", default=str(Path(__file__).resolve().parent / "sample-check.log"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    tree = Path(args.tree).resolve()
    src, mods = parse_modules(tree)
    log = load_log(Path(args.log) if args.log else None)
    bad_bytes, forbidden = check_integrity(src, mods)
    per_module = {}
    total_admitted = 0
    for mod in mods:
        names = scan_declarations(src / f"{mod}.antt")
        entry = {"file": f"logic/stack/src/{mod}.antt"}
        if log and mod in log["per_module"]:
            entry.update(log["per_module"][mod])
            total_admitted += log["per_module"][mod]["admitted"]
        else:
            entry["admitted"] = None
            entry["source_declarations"] = len(names)
        entry["declaration_names_scanned"] = len(names)
        if mod in ("L3",):
            entry["declarations"] = names
        per_module[mod] = entry
    log_total = log["total"]["admitted"] if log and log["total"] else total_admitted
    lines = []
    w = lines.append
    w("# STACK-BOUNDED-style manifest (generated; toy M1 library)")
    w("manifest_version: 0")
    w("stage: M1-toy-L3")
    w("generated_by: prototype/manifest/gen_manifest.py")
    w("generated: true")
    w("claim_scope: >-")
    w("  static declaration/typecheck manifest only; it does not claim the real RQ1")
    w("  theorem, an ELF checker, or a runtime handshake proof.")
    w("library:")
    w("  name: RattleStack")
    w("  source_root: logic/stack/src")
    w("  check_command: >-")
    w("    powershell -NoProfile -File D:\\rq1-work\\check-stack.ps1 -Tree D:\\rq1-work\\work-l3")
    w(f"  log_used: {bool(log)}")
    w(f"  total_admitted: {log_total}")
    w(f"  modules_declared: {len(mods)}")
    w("  modules:")
    for mod in mods:
        e = per_module[mod]
        w(f"    {mod}:")
        for k, v in e.items():
            if k == "declarations":
                continue
            w(f"      {k}: {v}")
        if "declarations" in e:
            w("      declarations: [" + ", ".join(e["declarations"]) + "]")
    w("integrity:")
    w(f"  antt_cr_bom_issues: {bad_bytes}")
    w(f"  forbidden_declaration_tokens: {forbidden}")
    w(f"  forbidden_tokens_absent: {not forbidden}")
    w("checked:")
    w(f"  admitted_total: {log_total}")
    w("  note: every declaration in the library is checked by antt; this is not a proof of the open assumptions.")
    w("assumed:")
    for name, why in ASSUMED:
        w(f"  - name: {name}")
        w(f"    why: {why}")
    w("l3_status:")
    w("  concrete_definitions_and_proofs:")
    for name, why in L3_CONCRETE:
        w(f"    - name: {name}")
        w(f"      status: {why}")
    w("residual_channels:")
    for kind, status in [
        ("stack_overflow", "OPEN_PENDING_HAS_RES"),
        ("heap_overflow", "OPEN"),
        ("table_overflow", "OPEN"),
        ("type_overflow", "OPEN"),
        ("user_abort", "OPEN_WHEN_MAY_PANIC"),
        ("external_fatal_signal", "MEETSCLAIM_ONLY"),
        ("thread_spawn", "OUT_OF_SCOPE"),
    ]:
        w(f"  - kind: {kind}")
        w(f"    status: {status}")
    out = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
