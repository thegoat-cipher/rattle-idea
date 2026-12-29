#!/usr/bin/env bash
# E7 real-ELF preparation script (Linux x86-64 host only).
#
# On an x86-64 Linux host this script:
#   1. verifies host prereqs (Linux, uname -m == x86_64, gcc/clang, python3)
#   2. compiles a tiny C program to a real x86-64 STATIC ELF.  Preferred:
#      -static-pie (ET_DYN static PIE).  Fallback only: -static -no-pie
#      (ET_EXEC, accepted by certcheck only in strict static shape: no
#      PT_INTERP, no PT_DYNAMIC).  Dynamic PIE is never attempted: certcheck
#      rejects PT_INTERP (interp) and DT_NEEDED (dynamic_needed).
#   3. emits a deterministic rq1-stack-cert-job/1 job JSON with explicit
#      function entries read from the ELF symbol table (nm)
#   4. runs `python3 -m certcheck.emit_cli emit <job.json>` into two output
#      dirs, then `verify` and `verify-manifest` on the first emit
#   5. checks byte determinism across the two emits (cmp) and prints SHA-256s
#
# It refuses to run on any non-Linux-x86_64 host; it never pretends to work
# on Windows.
#
# Usage:  scripts/e7_real_elf_prepare.sh [OUT_DIR]
# Env:    E7_FUNC_REGEX   regex of function names to put in the job
#                         (default: ^(main|add3|sel|mix)$)
#         E7_CC           compiler override (default: gcc, else clang)
#         E7_POLICY       claim | explicit (default: claim)
#         E7_CFLAGS       base C compiler flags override (mode flags appended)
#         E7_LDFLAGS      extra linker flags appended to each static attempt
# Exit:   0 verified + deterministic; 1 verification/determinism failure;
#         2 host/prereq/compile/job failure; 3 analyzer emitted non-verified.

set -eu

die() { printf 'e7_real_elf_prepare: ERROR: %s\n' "$*" >&2; exit 2; }
say() { printf 'e7_real_elf_prepare: %s\n' "$*"; }

# ---- 1. host prereqs ------------------------------------------------------
os=$(uname -s 2>/dev/null || echo unknown)
[ "$os" = "Linux" ] || die "this script requires a Linux host (uname -s = '$os'); refusing to pretend on non-Linux"
arch=$(uname -m 2>/dev/null || echo unknown)
[ "$arch" = "x86_64" ] || die "this script requires x86_64 (uname -m = '$arch')"
say "host: $os $arch"

command -v python3 >/dev/null 2>&1 || die "python3 not found in PATH"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' \
  || die "python3 >= 3.8 required (found $(python3 --version 2>&1))"
CC=${E7_CC:-}
if [ -z "$CC" ]; then
  if command -v gcc >/dev/null 2>&1; then CC=gcc
  elif command -v clang >/dev/null 2>&1; then CC=clang
  else die "no C compiler found (need gcc or clang)"; fi
fi
command -v "$CC" >/dev/null 2>&1 || die "compiler '$CC' not found"
command -v nm >/dev/null 2>&1 || die "nm (binutils) not found"
[ -f certcheck/emit_cli.py ] || die "run this script from the cert-checker project root (certcheck/emit_cli.py missing)"
[ -f certcheck/tooling.py ] || die "run this script from the cert-checker project root (certcheck/tooling.py missing)"
say "compiler: $CC ($($CC --version 2>&1 | head -n 1))"
say "python: $(python3 --version 2>&1)"

OUT=${1:-e7-real-elf-out}
mkdir -p "$OUT"
OUT_ABS=$(cd "$OUT" && pwd)
SRC="$OUT_ABS/e7_tiny.c"
ELF="$OUT_ABS/e7_tiny.elf"

# ---- 2. compile tiny C to a real x86-64 ELF --------------------------------
cat > "$SRC" <<'EOF'
/* Tiny target for E7 real-ELF prep. Kept leaf-shaped at -O2 so the
 * analyzer has a fair chance to certify the explicit functions. */
__attribute__((noinline)) long add3(long a, long b, long c) {
    return a + b + c;
}

__attribute__((noinline)) long sel(const long *p, long i) {
    return p[i];
}

__attribute__((noinline)) long mix(long a, long b) {
    return (a << 3) ^ (b + 7);
}

int main(void) {
    long v = mix(add3(1, 2, 3), sel((const long[]){4, 5, 6}, 1));
    return (int)(v & 0x7f);
}
EOF

# Static-only compile policy: static-pie ET_DYN first; strict static non-PIE
# ET_EXEC second.  Dynamic PIE (-pie without -static-pie) is intentionally not
# attempted because certcheck rejects PT_INTERP/DT_NEEDED binaries.
BASE_CFLAGS=${E7_CFLAGS:-"-O2 -fno-stack-protector -fno-asynchronous-unwind-tables -fno-omit-frame-pointer"}
EXTRA_LDFLAGS=${E7_LDFLAGS:-}
LINK_MODE=""
if "$CC" $BASE_CFLAGS -fPIE -pie -static-pie $EXTRA_LDFLAGS -o "$ELF" "$SRC" 2>"$OUT_ABS/compile-static-pie.log"; then
  LINK_MODE="static-pie"
elif "$CC" $BASE_CFLAGS -fno-pie -no-pie -static $EXTRA_LDFLAGS -o "$ELF" "$SRC" 2>"$OUT_ABS/compile-static-nopie.log"; then
  LINK_MODE="static-nopie"
else
  cat "$OUT_ABS/compile-static-pie.log" >&2 || true
  cat "$OUT_ABS/compile-static-nopie.log" >&2 || true
  die "compilation failed: certcheck requires a static ELF (preferred -static-pie ET_DYN, fallback -static -no-pie ET_EXEC); dynamic PIE/PT_INTERP/DT_NEEDED binaries are rejected by certcheck"
fi
say "compiled: $ELF (mode=$LINK_MODE, size=$(wc -c < "$ELF") bytes)"
file "$ELF" 2>/dev/null || true

# ---- 3. deterministic job JSON with explicit func entries -----------------
FUNC_REGEX=${E7_FUNC_REGEX:-^(main|add3|sel|mix)$}
POLICY=${E7_POLICY:-claim}
case "$POLICY" in claim|explicit) ;; *) die "E7_POLICY must be claim or explicit" ;; esac

NM_OUT="$OUT_ABS/nm.txt"
LC_ALL=C nm -n -S --defined-only "$ELF" > "$NM_OUT" 2>/dev/null || die "nm failed on $ELF"

JOB="$OUT_ABS/e7_tiny.plan.json"
python3 - "$NM_OUT" "$JOB" "$(basename "$ELF")" "$POLICY" "$FUNC_REGEX" <<'PYEOF'
import json
import re
import sys

nm_path, job_path, elf_name, policy, regex = sys.argv[1:6]
rx = re.compile(regex)
funcs = []
for line in open(nm_path, "r", encoding="utf-8", errors="replace"):
    parts = line.split()
    # nm -S output: <addr> <size> <type> <name>   (size may be absent)
    if len(parts) != 4:
        continue
    addr, size, typ, name = parts
    if typ not in ("T", "t"):
        continue
    try:
        addr_i = int(addr, 16)
        size_i = int(size, 16)
    except ValueError:
        continue
    if size_i <= 0 or not rx.search(name):
        continue
    funcs.append({"name": name, "entry": addr_i, "size": size_i})
if not funcs:
    sys.stderr.write("e7_real_elf_prepare: ERROR: no matching text functions in nm output\n")
    sys.exit(2)
funcs.sort(key=lambda f: (f["entry"], f["name"]))
main_id = 0
out_funcs = []
for i, f in enumerate(funcs):
    if f["name"] == "main":
        main_id = i
    out_funcs.append({"mir_id": i, "name": f["name"],
                      "entry": f["entry"], "size": f["size"]})
job = {
    "format": "rq1-stack-cert-job/1",
    "elf": elf_name,
    "root_id": main_id,
    "policy": policy,
    "functions": out_funcs,
    "hints": [],
}
with open(job_path, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(job, fh, indent=2, sort_keys=False)
    fh.write("\n")
sys.stderr.write("e7_real_elf_prepare: job functions: %s\n" %
                 ", ".join("%s@0x%x+%d" % (f["name"], f["entry"], f["size"]) for f in out_funcs))
PYEOF
[ -s "$JOB" ] || die "job JSON was not written: $JOB"
say "job: $JOB (sha256=$(sha256sum "$JOB" | cut -d' ' -f1))"

# ---- 4. two emits + verify + verify-manifest ------------------------------
RUN1="$OUT_ABS/run1"
RUN2="$OUT_ABS/run2"
rm -rf "$RUN1" "$RUN2"
mkdir -p "$RUN1" "$RUN2"

emit() {
  python3 -m certcheck.emit_cli emit "$JOB" --out-dir "$1" --policy "$POLICY"
}

set +e
emit "$RUN1" > "$OUT_ABS/emit1.json" 2> "$OUT_ABS/emit1.err"
RC1=$?
emit "$RUN2" > "$OUT_ABS/emit2.json" 2> "$OUT_ABS/emit2.err"
RC2=$?
set -e
say "emit#1 rc=$RC1: $(cat "$OUT_ABS/emit1.json" 2>/dev/null || true)"
if [ "$RC1" -ne 0 ] || [ "$RC2" -ne 0 ]; then
  cat "$OUT_ABS/emit1.err" >&2 || true
  if [ "$RC1" -eq 1 ]; then
    say "emit produced status non-verified (rc=1); inspect manifest/certificate under $RUN1"
    exit 3
  fi
  die "emit_cli failed (rc1=$RC1 rc2=$RC2)"
fi

STEM=$(basename "$JOB" .json)
CERT1="$RUN1/$STEM.cert.json"
CERT2="$RUN2/$STEM.cert.json"
MAN1="$RUN1/$STEM.manifest.json"
MAN2="$RUN2/$STEM.manifest.json"
[ -f "$CERT1" ] || die "missing certificate: $CERT1"
[ -f "$MAN1" ] || die "missing manifest: $MAN1"

python3 -m certcheck.emit_cli verify "$ELF" "$CERT1" --policy "$POLICY" \
  > "$OUT_ABS/verify.json" || { cat "$OUT_ABS/verify.json" >&2; die "emit_cli verify failed"; }
python3 -m certcheck.emit_cli verify-manifest "$ELF" "$MAN1" --cert "$CERT1" \
  > "$OUT_ABS/verify-manifest.json" || { cat "$OUT_ABS/verify-manifest.json" >&2; die "verify-manifest failed"; }
say "verify: $(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("policy=%s accepted=%s" % (d["policy"], d["accepted"]))' "$OUT_ABS/verify.json")"
say "verify-manifest: $(cat "$OUT_ABS/verify-manifest.json")"

# ---- 5. byte determinism across the two emits -----------------------------
cmp -s "$CERT1" "$CERT2" || die "certificate bytes differ across two emits"
cmp -s "$MAN1" "$MAN2" || die "manifest bytes differ across two emits"
say "determinism: cert and manifest bytes identical across two emits"
say "elf sha256:  $(sha256sum "$ELF" | cut -d' ' -f1) ($(wc -c < "$ELF") bytes)"
say "cert sha256: $(sha256sum "$CERT1" | cut -d' ' -f1) ($(wc -c < "$CERT1") bytes)"
say "man sha256:  $(sha256sum "$MAN1" | cut -d' ' -f1) ($(wc -c < "$MAN1") bytes)"
say "OK: real-ELF prepare completed (mode=$LINK_MODE policy=$POLICY)"
exit 0
