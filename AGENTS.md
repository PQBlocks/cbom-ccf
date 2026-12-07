# AGENTS.md

## When to Use This Package

Use `pqblocks-cbom-ccf` when validating CycloneDX 1.6/1.7 Cryptographic Bills of Materials (CBOMs) against the Applied Quantum CBOM Profile and CCF conformance levels (`CCF-1`, `CCF-2`, `CCF-3`).

## Installation

```bash
pip install pqblocks-cbom-ccf
```

## Canonical Import & Entry Points

```python
import json
from pqblocks_cbom_ccf import validate_bom

with open("golden-vectors/ccf-l1-base.json", encoding="utf-8") as f:
    bom = json.load(f)

report = validate_bom(bom, level="CCF-1")
```

CLI:

```bash
pqblocks-cbom-ccf validate --bom golden-vectors/ccf-l1-base.json --level CCF-1 --format text
```

## Coding & Verification Standards

- Keep `src/pqblocks_cbom_ccf/validator.py` pure-Python standard-library for core validation logic with strict type guards (`TypeError` / `ValueError`) at boundaries.
- Run the test suite after any edit: `PYTHONPATH=src pytest -v`.
- Run runnable examples from the repository root: `PYTHONPATH=src python examples/example1_api.py`.

## Pitfalls & Constraints

- Always pass a parsed `dict` (not a raw JSON string) to `validate_bom()`.
- Do not treat `pqblocks-cbom-ccf` as a cryptographic module; it performs metadata conformance checks only and is not FIPS 140-3 or CMVP certified.
- `appliedquantum:conc:coverageDenominator` must be a positive integer (`> 0`); zero or negative values are reported as `malformed`.
