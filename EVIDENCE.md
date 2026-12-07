# Evidence & Traceability

## Primary Sources

- `src/pqblocks_cbom_ccf/validator.py` — core validation engine (input guards, structure checks, tiered field format checks, conformance claim logic, CLI entry point)
- `tests/test_validator.py` — 42 unit & CLI tests covering CCF-1/CCF-2/CCF-3 validation, input guards, malformed structures, zero/negative `coverageDenominator`, legacy level aliases, and CLI exit codes
- `tests/test_s1_ccf1.py` — 3 CCF-1 API & report shape tests
- `bench/run_benchmarks.py`, `bench/benchmark-card.md`, `bench/benchmark-card.json` — 18-workload comparative benchmark against `cyclonedx-python-lib` `v11.14.0`
- `examples/example1_api.py`, `examples/example2_qualifications.py` — runnable API demonstrations
- `golden-vectors/` — reference CycloneDX CBOM vectors with verified SHA-256 digests:
  - `golden-vectors/ccf-l1-base.json`: `sha256:772204b2460b54cf70aa1f2d50dc3760b3611a75320510092b50cfe610f3dbda`
  - `golden-vectors/ccf-l2-extended.json`: `sha256:935577e4a26dada0feecbf921c958cbb182639c1dd20343dfc670a2fed211ea1`
  - `golden-vectors/ccf-l3-full.json`: `sha256:6cdf5faa64f3452937bb48925f4895345bb2eb5a2680d25a0dcefa92da3c731f`

## Method

Validation proceeds in three deterministic phases:

1. **Input Sanitization**: Verifies `bom` is a `dict`, `level` is a `str` mapping to `CCF-1`, `CCF-2`, or `CCF-3` (with `L1`/`L2`/`L3` aliases), and non-empty BOMs include `components`, `specVersion`, and `bomFormat`.
2. **Structure Validation**: `_validate_bom_structure()` validates that `components` is a `list` of `dict`s, component `properties` (when present) is a `list` of `dict`s, and `property.name` is a `str`.
3. **Tiered Conformance Assessment**: Evaluates cumulative `TIER_1_FIELDS`, `TIER_2_FIELDS`, and `TIER_3_FIELDS` across `CCF-1`, `CCF-2`, and `CCF-3`. Missing properties emit `{"field", "layer", "qualification": "missing"}`; invalid field formats (such as non-ISO-8601 `observationWindow` or `coverageDenominator <= 0`) emit `{"field", "layer", "qualification": "malformed"}`. `conformanceClaim` reports the highest computable level and `conformant` boolean against the normalized target level.

## Regeneration

```bash
PYTHONPATH=src python -m pytest -v
```

All 45 tests pass deterministically with zero external network dependencies.

## Specification Basis

Conformance rules trace to the **Applied Quantum CBOM Profile v1.0-RC** and **CCF CBOM Conformance Statement v1.0-RC**.
