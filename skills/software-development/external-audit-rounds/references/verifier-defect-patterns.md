# Verifier defect patterns — false-PASS catalog

From the 2026-10-28 round-4 final verification: the pre-send gate script
(`artifact-review/scripts/report_checks.py`) executed correctly on the
happy path yet produced materially wrong verdicts on three adversarial
inputs. Any verifier you (or a fix round) writes/rewrites needs these
probes BEFORE it is trusted. A verifier that lies is worse than absent
— it converts "unverified" into "verified".

## Pattern 1 — failure text embedded, match predicate too narrow
`check_stars` emitted `drift=999 -> FAIL(drift 999>10)` per row, but the
CLI aggregation tested `row.startswith("FAIL")` — true prefix never
occurs, so a 999-star drift exited 0 with `OVERALL: PASS`.
**Rule:** if per-row status text can carry the verdict inside a longer
string, match with `"FAIL" in text` (or better: have the checker
function return a structured status enum, not display strings, and
match the enum). Never let display formatting be the control flow.

## Pattern 2 — uncertainty silently dropped from the fail list
`check_arxiv` marks rows `PASS` / `UNVERIFIED` (fetch error, timeout,
parse failure). The CLI aggregated `fails = [r for r in res if r[1] ==
"FAIL"]` — UNVERIFIED rows fell through, so an all-timeout run reported
`arxiv: PASS` with an empty fail list.
**Rule:** fail-closed means every non-PASS state blocks the gate. If a
verifier intentionally allows UNVERIFIED (e.g. 403 = access-limited is
honest), it must still record it in `failed_checks` under a distinct
label (`arxiv:UNVERIFIED`) and the summary must print it — never merge
unknown into pass.

## Pattern 3 — accepted-but-unused CLI argument (silent bypass)
`--report2` was parsed in the docstring and argparse but never read:
running `--report one.pdf --report2 two.pdf` on different bytes exited 0
with no comparison entry at all, while `--md1/--md2` (the actually-wired
path) correctly failed.
**Rule:** every advertised flag must either do the documented work or
refuse loudly. Probe: run the flag alone / with mismatched inputs and
assert a nonzero exit or an explicit error message — "exit 0 + no
relevant entry in the JSON" is the failure signature.

## Probe recipe (run from the repo root, independent code path)
```python
import runpy, subprocess, sys, json, tempfile, os, types
mod = types.ModuleType("rc"); m = runpy.run_path("path/to/verifier.py")
# mock only the external boundary (network/subprocess), keep real logic
mod.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(
    a[0], 0, stdout='<mock>', stderr='')
# 1) embedded-failure: craft input that produces the FAIL-in-text row
# 2) uncertainty: mock the fetch to fail/timeout; expect nonzero exit
#    and the UNVERIFIED id present in failed_checks
# 3) bypass: invoke the accepted flag with mismatching inputs; expect
#    explicit error (exit 2) or a real comparison entry
```
A verifier is A-grade only when all three probes produce the
documented verdict AND the JSON `failed_checks` matches what a human
reading the per-row text would expect.

## Related honesty rules (non-verifier, same session)
- Statistical outputs: a mean outside its stated 2·SE interval must be
  labeled outside (`within_2SE=False`), even when the pre-declared
  second seed lands inside — the second seed corroborates, it does not
  replace the reported run.
- Documented preflight commands must actually run: a script whose
  docstring says "read --help" can still `int(sys.argv[1])` on
  `--help` and crash with ValueError. Run every documented
  invocation, help included.
- Version claims: verify by downloading the exact artifact into memory
  and recomputing its hash against registry metadata — "the doc says
  0.2.1" is not verification.
