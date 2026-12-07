# API Reference — pqblocks_cbom_ccf v0.1.0

## Public API

### `validate_bom(bom, level="CCF-1", supplement=None)`

Validates a CycloneDX 1.6/1.7 Bill of Materials document against the Applied Quantum CBOM Profile and enforces CCF conformance levels.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bom` | `dict` | required | Parsed CycloneDX 1.6/1.7 JSON document |
| `level` | `str` | `"CCF-1"` | CCF conformance level: `"CCF-1"`, `"CCF-2"`, or `"CCF-3"` (legacy aliases `"L1"`, `"L2"`, `"L3"` also accepted). Higher levels include all lower-level requirements plus additional fields |
| `supplement` | `str \| None` | `None` | Optional path to an assessment supplement directory |

#### Returns

| Key | Type | Description |
|-----|------|-------------|
| `conformanceClaim` | `dict` | Contains `achievedDataLevel`, `targetDataLevel`, and `conformant` |
| `layerResults` | `dict` | Per-level results (`CCF-1`, `CCF-2`, `CCF-3`) including `computable`, `missingFields`, and `malformedFields` |
| `missingDataQualifications` | `list` | Entries `{field, layer, qualification}` for each missing or malformed required field |
| `validationErrors` | `list` | Any validation errors encountered |

#### Raises

| Error | Condition |
|-------|-----------|
| `TypeError` | `bom` is not a dict, `level` is not a string, or `components`/`properties`/`property.name` have invalid types |
| `ValueError` | `level` is unsupported or `bom` is non-empty and missing required top-level keys (`components`, `specVersion`, `bomFormat`) |

## Parameter Policy

| Parameter | Source / Basis | Default | Notes |
|-----------|----------------|---------|-------|
| `level` | CCF CBOM Conformance Statement v1.0-RC, Section 3 (cumulative levels) | `"CCF-1"` | Valid values: `"CCF-1"`, `"CCF-2"`, `"CCF-3"` (`"L1"`, `"L2"`, `"L3"` aliases) |
| `TIER_1_FIELDS` | Applied Quantum CBOM Profile v1.0-RC, Section 4.1 | Always required | `appliedquantum:pqc:vulnerabilityStatus`, `appliedquantum:conc:serviceRef`, `appliedquantum:conc:evidenceTier`, `pki:trustAnchorRef` |
| `TIER_2_FIELDS` | Applied Quantum CBOM Profile v1.0-RC, Section 4.2 | Required at `CCF-2`+ | `appliedquantum:pqc:algorithmIdentifier`, `appliedquantum:pqc:keySize`, `appliedquantum:pqc:parameterSet`, `appliedquantum:pqc:certificationStatus`, `appliedquantum:pqc:transitionPolicy`, `appliedquantum:conc:relationshipRef` |
| `TIER_3_FIELDS` | Applied Quantum CBOM Profile v1.0-RC, Section 4.3 | Required at `CCF-3` | `appliedquantum:pqc:compensatoryControls`, `appliedquantum:pqc:observationWindow`, `appliedquantum:conc:coverageNumerator`, `appliedquantum:conc:coverageDenominator` (`> 0`) |

## CLI

### `pqblocks-cbom-ccf validate --bom <file> --level <level> [--supplement <dir>] [--format json|text]`

Exit codes:
- `0` — validation passed / target conformance level achieved
- `1` — validation failed (non-conformant, file not found, invalid JSON, or invalid input)
- `2` — invalid CLI usage or missing subcommand

## Worked Example

```python
import json
from pqblocks_cbom_ccf import validate_bom

with open("golden-vectors/ccf-l3-full.json", encoding="utf-8") as f:
    bom = json.load(f)

result = validate_bom(bom, level="CCF-3")

assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-3"
assert result["layerResults"]["CCF-3"]["computable"] is True
assert result["layerResults"]["CCF-3"]["missingFields"] == []
assert result["layerResults"]["CCF-3"]["malformedFields"] == []
```
