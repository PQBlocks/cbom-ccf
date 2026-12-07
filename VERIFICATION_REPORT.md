# Verification Report

## Summary

This is a self-verification record for `pqblocks-cbom-ccf` `v0.1.0`. It is not a third-party audit, and this package is not FIPS 140-3 or CMVP certified.

Verification confirms conformance with the **Applied Quantum CBOM Profile v1.0-RC** and **CCF CBOM Conformance Statement v1.0-RC** across unit tests, CLI execution, examples, and equivalence benchmarks.

## Verified Checks

| Check | Result | Evidence |
|-------|--------|----------|
| Unit & integration test suite | **45 passed, 0 failed, 0 skipped** (0.33s) | `PYTHONPATH=src pytest -v` |
| Code coverage | **96% total, 98% on `validator.py`** | `PYTHONPATH=src pytest -v --cov=pqblocks_cbom_ccf --cov-report=term-missing` |
| Golden vectors (`CCF-1`, `CCF-2`, `CCF-3`) | **3/3 pass** | `golden-vectors/ccf-l1-base.json`, `ccf-l2-extended.json`, `ccf-l3-full.json` |
| CLI valid BOM (`CCF-3`) | **Exit code `0`**, `Conformant: yes` | `python -m pqblocks_cbom_ccf validate --bom golden-vectors/ccf-l3-full.json --level CCF-3 --format text` |
| CLI malformed BOM (`CCF-3`) | **Exit code `1`**, flags `appliedquantum:pqc:observationWindow` | `python -m pqblocks_cbom_ccf validate --bom tests/fixtures/l3-malformed.json --level CCF-3 --format text` |
| CLI missing subcommand | **Exit code `2`**, prints usage help cleanly | `python -m pqblocks_cbom_ccf` |
| Zero / negative `coverageDenominator` | Flagged as `malformed` in `CCF-3` | `test_ccf3_zero_coverage_denominator_is_malformed`, `test_ccf3_negative_coverage_denominator_is_malformed` |
| Runnable examples | **2/2 pass** (`OK`) | `examples/example1_api.py`, `examples/example2_qualifications.py` |
| Incumbent equivalence benchmark | **18/18 workloads, 0 mismatches** | `bench/run_benchmarks.py` vs `cyclonedx-python-lib` `v11.14.0` |

## Defects Resolved

1. **Zero `coverageDenominator` validation**: `appliedquantum:conc:coverageDenominator` previously accepted `0` and negative integers. Updated `_validate_field_format` in `src/pqblocks_cbom_ccf/validator.py` to require `_is_valid_integer(value) and value > 0` and added regression tests.
2. **CLI missing subcommand crash**: Invoking `pqblocks-cbom-ccf` without a subcommand raised `AttributeError: 'Namespace' object has no attribute 'bom'`. Added subcommand dispatch check in `main()` to print help and exit cleanly with code `2`.
3. **Input structure & legacy level identifiers**: Tightened `_validate_bom_structure()` type guards to raise `TypeError` with contextual messages and mapped legacy `L1`/`L2`/`L3` identifiers to `CCF-1`/`CCF-2`/`CCF-3`.

## Known Limitations

- Evaluates CycloneDX metadata presence and field types; does not verify cryptographic algorithm parameter semantics or certificate chains.
- Evaluates the CBOM document standalone when `supplement=None`.
- Not FIPS 140-3 or CMVP certified.

## Reproducibility

```bash
PYTHONPATH=src python -m pytest -v
PYTHONPATH=src python bench/run_benchmarks.py
PYTHONPATH=src python examples/example1_api.py
PYTHONPATH=src python examples/example2_qualifications.py
```
