# report-checker20 — 2026-12-29

Workdir: `D:\rq1-work\work-checker20` (private copy of `prototype/cert-checker` at 424 baseline tests).
Scope: E7 real-ELF preparation without a Linux host.

## Verdict

GREEN. `certcheck/` untouched, no soundness bug found. Baseline 424 tests unchanged and
still pass; 9 new E7 tests added (7 pass, 2 skip here because no working bash; the 3rd
skip is the Linux-only end-to-end script test — total 3 skipped). Full suite:
433 tests, OK (skipped=3). Existing `rattle_shapes_pie.elf` / `.plan.json` bytes and
hashes unchanged. No edits outside `work-checker20` and this report. No antt calls, no
commit/push.

## Test count + summary tail

`python -m unittest discover -s tests -v` (from `D:\rq1-work\work-checker20`):

```
Ran 433 tests in 20.880s
OK (skipped=3)
```

(last full verbose output written to `tests/last_run.txt`)

Skips on this Windows host, all in `tests/test_e7_backend_forms.py`:
- `test_script_syntax_if_real_bash_available` — no working bash
- `test_script_refuses_non_linux_host_on_windows_if_bash_available` — no working bash
- `test_script_end_to_end_only_on_linux_x86_64` — only runs on Linux x86_64

No Windows-incompatible test hard-fails.

## Files added

- `scripts/e7_real_elf_prepare.sh` (8363 B) — Linux x86-64 host-only build+analyze prep
- `tests/test_e7_backend_forms.py` — 9 E7 tests
- `tests/fixtures_elf/backend_forms_pie.py` — deterministic byte builder
- `tests/fixtures_elf/build_backend_forms.py` — regeneration script (`python tests/fixtures_elf/build_backend_forms.py`)
- `tests/fixtures_elf/backend_forms_pie.elf` (16384 B)
- `tests/fixtures_elf/backend_forms_pie.plan.json` (878 B, strict `rq1-stack-cert-job/1`)

## Files changed

- `README.md` — working-dir/round-7 header, layout entries, round-7 notes/limits, run count 433, host probe record
- `tests/fixtures_elf/README.md` — appended `backend_forms_pie.elf` section (functions, phi, probes, hashes)
- `tests/last_run.txt` — refreshed with exact 433-test verbose run

Unchanged: all existing `tests/*.py` (incl. `test_certcheck.py`), `certcheck/*.py`, existing
`rattle_shapes_pie.*` fixtures.

## Script usage

```
scripts/e7_real_elf_prepare.sh [OUT_DIR]
```

Run from the cert-checker project root on an x86-64 Linux host (32 GiB target host).
Env overrides: `E7_FUNC_REGEX` (default `^(main|add3|sel|mix)$`), `E7_CC` (default `gcc`,
else `clang`), `E7_POLICY` (`claim`|`explicit`, default `claim`).

Steps on Linux x86_64:
1. Verifies host prereqs: `uname -s == Linux`, `uname -m == x86_64`, `python3 >= 3.8`,
   `gcc` or `clang`, `nm`, and project files. On any non-Linux/non-x86_64 host it prints
   `e7_real_elf_prepare: ERROR: this script requires a Linux host ...; refusing to pretend
   on non-Linux` (or the x86_64 message) to stderr and exits 2 — never pretends on Windows.
2. Compiles `e7_tiny.c` (leaf-shaped `add3`, `sel`, `mix`, `main`) with
   `-O2 -fPIE -fno-stack-protector -fno-asynchronous-unwind-tables -fno-omit-frame-pointer`:
   first `-pie -static-pie`, then `-pie`, then `-no-pie -fno-pie` as fallbacks; reports
   `mode=static-pie|pie|no-pie`.
3. Reads `nm -n -S --defined-only` and writes a deterministic strict
   `rq1-stack-cert-job/1` job JSON with explicit `functions` entries (`mir_id`, `name`,
   `entry`, `size`), `root_id` = `main`'s mir_id, `policy`, empty `hints`.
4. Runs `python3 -m certcheck.emit_cli emit <job.json> --out-dir run1 --policy POL` and
   the same into `run2`, then `python3 -m certcheck.emit_cli verify <elf> <cert> --policy
   POL` and `python3 -m certcheck.emit_cli verify-manifest <elf> <manifest> --cert <cert>`.
5. Checks `cmp -s` byte equality of cert and manifest across the two emits; prints
   ELF/cert/manifest SHA-256 and sizes.
Exit codes: 0 verified + deterministic; 1 verify/determinism failure; 2 host/prereq/
compile/job failure; 3 emit reached non-verified status.

Note: the CLI `emit` subcommand takes the job path positionally (`emit <job.json>`), not
`--job`; script and tests use the real CLI signature.

## Fixture hashes (new, deterministic)

| File | Size | SHA-256 |
|---|---:|---|
| `tests/fixtures_elf/backend_forms_pie.elf` | 16384 | `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` |
| `tests/fixtures_elf/backend_forms_pie.plan.json` | 878 | `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04` |

Existing fixture hashes asserted unchanged:

| File | SHA-256 |
|---|---|
| `tests/fixtures_elf/rattle_shapes_pie.elf` | `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` |
| `tests/fixtures_elf/rattle_shapes_pie.plan.json` | `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` |

Fixture content: static-PIE ELF64 ET_DYN, 4 PT_LOAD (R header, RX text 0x1000, R rodata
0x2800 with one R_X86_64_RELATIVE slot, RW data 0x3000 + PT_DYNAMIC 0x3080), PT_NOTE,
PT_GNU_STACK RW. 7 certified functions mir 0..6, phi `{0:72, 1:72, 2:56, 3:32, 4:96, 5:72,
6:72}`, verified under both `claim` and `explicit` (byte-identical cert/manifest across
two emits, including two `emit_cli` subprocess emits, manifests re-verify, tampered
manifest rejected):
- 0 `backend_leave_sse` @0x1000 — prologue; movsd/movups/movaps/addsd SSE stream; lea store; leave; ret
- 1 `movbe_crc32_fences` @0x1140 — movbe load/store/reg; crc32 (8/4/4-byte); bswap/popcnt/lzcnt/tzcnt; lfence/mfence/sfence; clflush [rsp+0x10]; SSE spill/reload; epilogue
- 2 `shld_shrd_stream` @0x1280 — shld/shrd reg,reg and shrd memory; SSE spill/reload; epilogue
- 3 `call_dip_loop` @0x13A0 — stable-depth loop with call (P2 transient dip) + consecutive call at same depth
- 4 `folded_const_index` @0x1400 — `mov edx,2`; `lea rax,[rsp-0x20]`; folded `mov rcx,[rax+rdx*8]` and folded `movbe rax,[rax+rdx*8]`; SSE; leave
- 5 `const_prop_fold` @0x1480 — propagated `mov edx,3; add edx,1; shl edx,1`; folded load at rsp+0x10; leave
- 6 `push_pop_sse_leave` @0x1500 — push/pop [rsp+0x10]; push [rbp-0x10]; pop rcx; SSE spill/reload; lea store; leave
Probes mir 7..9 outside certified regions: 7 `indexed_stack_access_probe` @0x1800 →
`indexed_stack_access`; 8 `unmatched_mov_rsp_reg` @0x1820 → `unsupported_dynamic`;
9 `panic_ud2` @0x1830 → `unsupported_instr`.

## Host probe output (2026-12-29)

Host: Windows NT 10.0.26200.0, PROCESSOR_ARCHITECTURE=AMD64, Python 3.13.14
(`C:\Users\Avi\AppData\Local\Microsoft\WindowsApps\python.exe`).

`wsl -l -v` (exit -1; UTF-16LE output):

```
Windows Subsystem for Linux has no installed distributions.
You can resolve this by installing a distribution with the instructions below:

Use 'wsl.exe --list --online' to list available distributions
and 'wsl.exe --install <Distro>' to install.
```

Command lookup:
- `wsl` => `C:\WINDOWS\system32\wsl.exe`
- `wslconfig` => `C:\WINDOWS\system32\wslconfig.exe`
- `bash` => `C:\WINDOWS\system32\bash.exe`; `bash --version` prints the same "no installed
  distributions" stub text and exits 1 (so it is not a working bash; `-n` syntax check
  skipped)
- `gcc`, `clang`, `cc`, `ld`, `sh`, `py` => NOT FOUND
- `python3` => `C:\Users\Avi\AppData\Local\Microsoft\WindowsApps\python3.exe` (WindowsApps
  python launcher alias, 0-byte reparse)
- `python` => WindowsApps `python.exe`, Python 3.13.14
- Git Bash not present at `C:\Program Files\Git\bin\bash.exe`

Conclusion: no Linux distro/WSL runtime and no C toolchain or working bash on this
machine, so a real x86-64 ELF build cannot be attempted here. The E7 script was tested on
Windows only by static content assertions and python-level skips; its bash syntax and
end-to-end run remain for an actual Linux x86-64 host.

## Remaining limits

- `backend_forms_pie` is synthetic (byte-built in Python), not compiler output; it covers
  only the listed round 1-6 decoder forms embedded in backend-shaped streams and is not a
  real Rattle/gcc/Clang build.
- `scripts/e7_real_elf_prepare.sh` has never been executed on Linux. Its C target
  (`(const long[]){4,5,6}` compound literal, call alignment at depth 8, explicitly listed
  functions staying leaf-shaped at -O2) and its `nm` symbol regex allowlist may need
  adjustment after the first real run; CRT/compiler-generated functions are intentionally
  excluded from the job by `E7_FUNC_REGEX`.
- Real-ELF analysis remains unproven: static-pie, pie, and no-pie outputs from a real
  compiler (PLT/GOT calls, `.init`/`.fini`, stack protector absent by flag, unwind tables
  disabled by flag) have not been run through `emit_cli` here.
- Script exit paths `verify`/`verify-manifest` and `cmp` determinism were exercised only
  through the analogous python/CLI tests on the synthetic fixture, not on the shell
  script itself.
- Round-7 left `certcheck/` and all baseline tests untouched; no certcheck bug surfaced
  while building the backend-shaped fixture.
