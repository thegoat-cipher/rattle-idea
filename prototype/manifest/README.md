# Toy manifest generator

Small Python 3 stdlib-only generator for a STACK-BOUNDED-style checked-vs-assumed
manifest of the toy `RattleStack` library in `logic/stack/src`.

It scans `Lib.antt` for the module list and `logic/stack/src/*.antt` for
declarations, checks LF/no-BOM/no-CR and forbidden declaration keywords, and
(optionally) reads a saved `antt check` log for authoritative per-module
admitted counts. It never runs `antt` or `antt.exe` itself.

## Usage

From the tree root (the copy `D:\rq1-work\work-l3`):

```powershell
python prototype/manifest/gen_manifest.py `
    --tree . `
    --log prototype/manifest/sample-check.log `
    --out prototype/manifest/sample-manifest.yaml
```

Or print YAML to stdout without writing:

```powershell
python prototype/manifest/gen_manifest.py --tree . --log prototype/manifest/sample-check.log
```

If `--log` is omitted or missing, the script still emits a manifest with source
declaration counts and `admitted: null` instead of failing.

`sample-check.log` is the exact captured output of
`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-l3`.
`sample-manifest.yaml` is the generated sample output for that log.

## What is checked vs assumed

- `checked`: all declarations admitted by the AnTT check (per-module counts from
  the log; total at `checked.admitted_total`). This only means the library
  typechecks; it does not discharge the open hypotheses.
- `assumed`: the section parameters and hypothesis fields still carried by
  `Theorem1.antt` (L2/L3 model lemmas, `T1Hyp` fields, `Explains`) plus the
  record fields in `L3.antt` that are explicit premises rather than populated
  inhabitants.
- `l3_status`: concrete definitions and proved small lemmas added in `L3.antt`.
