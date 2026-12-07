# Testing Guide

## Test Suite Summary

All 45 tests pass (0 failed, 0 skipped) under Python 3.14.10 with `pytest 9.2.0` and `pytest-cov 7.1.0`.

| Area | Cases | Outcome |
|------|-------|---------|
| Minimal CCF-1 conformance & report shape (`tests/test_s1_ccf1.py`) | 3 | PASS |
| Golden-vector CCF-1 & CCF-2 validation | 2 | PASS |
| Input type & top-level key validation | 9 | PASS |
| Empty `components` edge case | 1 | PASS |
| CCF-3 completeness, missing field, malformed window, zero/negative `coverageDenominator` | 5 | PASS |
| Internal helper & field-format checks | 7 | PASS |
| Malformed component & property structure guards | 3 | PASS |
| Non-string property name type checks | 3 | PASS |
| Legacy `L1` / `L2` / `L3` level aliases | 3 | PASS |
| CLI & `python -m pqblocks_cbom_ccf` entry points (including no-subcommand exit 2) | 9 | PASS |

## Coverage

Measured via `PYTHONPATH=src pytest -v --cov=pqblocks_cbom_ccf --cov-report=term-missing`:

| Module | Statements | Missed | Coverage |
|--------|-----------|--------|----------|
| `src/pqblocks_cbom_ccf/__init__.py` | 3 | 0 | 100% |
| `src/pqblocks_cbom_ccf/__main__.py` | 4 | 4 | 0% |
| `src/pqblocks_cbom_ccf/cli.py` | 4 | 1 | 75% |
| `src/pqblocks_cbom_ccf/validator.py` | 191 | 3 | 98% |
| **Total** | **202** | **8** | **96%** |

*(Note: `__main__.py` is exercised via subprocess in `test_cli_module_invocation`, which runs in a child Python process outside the parent coverage tracer.)*

## Golden Vectors

Authoritative test vectors shipped in `golden-vectors/`:

| File | Target Level | SHA-256 |
|------|--------------|---------|
| `golden-vectors/ccf-l1-base.json` | `CCF-1` | `772204b2460b54cf70aa1f2d50dc3760b3611a75320510092b50cfe610f3dbda` |
| `golden-vectors/ccf-l2-extended.json` | `CCF-2` | `935577e4a26dada0feecbf921c958cbb182639c1dd20343dfc670a2fed211ea1` |
| `golden-vectors/ccf-l3-full.json` | `CCF-3` | `6cdf5faa64f3452937bb48925f4895345bb2eb5a2680d25a0dcefa92da3c731f` |

## Running Tests

```bash
PYTHONPATH=src pytest -v
```

With coverage report:

```bash
PYTHONPATH=src pytest -v --cov=pqblocks_cbom_ccf --cov-report=term-missing
```

## Out of Scope

- Cryptographic semantic validation of algorithm parameters, key material, or X.509 trust chains.
- FIPS 140-3 or CMVP certification (this package validates CBOM metadata only).
- Custom external assessment supplement schemas beyond the standard `supplement` parameter passthrough.
