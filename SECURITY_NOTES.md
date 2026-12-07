# Security Notes

## Threat Model & Scope

`pqblocks-cbom-ccf` is a metadata compliance validator for CycloneDX 1.6/1.7 Cryptographic Bills of Materials (CBOMs). It does not encrypt, decrypt, sign, verify signatures, generate random numbers, or process cryptographic keys.

- **No secret material:** No keys, seeds, credentials, or confidential tokens are stored or processed at runtime.
- **No secret-dependent branching:** Execution inspects public JSON property names and metadata types only; constant-time execution and key zeroization are not applicable.
- **No FIPS / CMVP claim:** This package is not FIPS 140-3 or CMVP certified.

## Hostile & Malformed Input Handling

Input guards in `src/pqblocks_cbom_ccf/validator.py` validate payloads before property traversal:

- Non-`dict` `bom` or non-`str` `level` raises `TypeError` immediately.
- Unsupported `level` strings raise `ValueError`.
- Non-empty BOMs missing `components`, `specVersion`, or `bomFormat` raise `ValueError`.
- `_validate_bom_structure()` verifies that `components` is a `list` of `dict`s, each `properties` entry is a `list` of `dict`s, and any `property.name` is a `str`, raising `TypeError` with contextual diagnostics instead of leaking `AttributeError`.
- Field format checks reject non-integer `keySize` / `coverageNumerator`, non-positive `coverageDenominator` (`<= 0` or non-int), non-boolean `compensatoryControls`, and malformed ISO 8601 `observationWindow` values by recording them in `malformedFields` and `missingDataQualifications`.
- The CLI handles missing files (`FileNotFoundError`), invalid JSON (`json.JSONDecodeError`), missing subcommands (exit code `2`), and validation failures (exit code `1`) without unhandled tracebacks.

## Dependencies

Core validation (`pqblocks_cbom_ccf.validator`) uses only the Python 3.10+ standard library (`json`, `argparse`, `sys`, `typing`). `cyclonedx-python-lib>=11.12.0` is declared for CycloneDX ecosystem interoperability and comparative benchmarking.
