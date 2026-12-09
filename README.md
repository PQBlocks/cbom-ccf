# pqblocks-cbom-ccf

[![Status: Stable](https://img.shields.io/badge/status-Stable-059669.svg)](https://pqblocks.github.io)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python: >=3.10](https://img.shields.io/badge/python-%3E%3D3.10-blue.svg)](pyproject.toml)
[![CI](https://github.com/PQBlocks/cbom-ccf/actions/workflows/ci.yml/badge.svg)](https://github.com/PQBlocks/cbom-ccf/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pqblocks-cbom-ccf.svg)](https://pypi.org/project/pqblocks-cbom-ccf/)
[![Docs](https://img.shields.io/badge/docs-pqblocks.github.io-0f172a.svg)](https://pqblocks.github.io/packages/cbom-ccf/)

CycloneDX Cryptographic Bill of Materials (CBOM) conformance validator for the **Applied Quantum CBOM Profile v1.0-RC** and **CCF CBOM Conformance Statement v1.0-RC** (`CCF-1`, `CCF-2`, and `CCF-3`).

> **Scope Notice:** This package inspects CycloneDX JSON metadata and emits conformance reports. It does not implement cryptographic primitives (such as FIPS 203/204/205), does not perform certificate chain validation, and is not FIPS 140-3 or CMVP certified.

---

## Quickstart

### Installation

**PyPI:** [https://pypi.org/project/pqblocks-cbom-ccf/](https://pypi.org/project/pqblocks-cbom-ccf/) · **Docs:** [https://pqblocks.github.io/packages/cbom-ccf/](https://pqblocks.github.io/packages/cbom-ccf/)

```bash
pip install pqblocks-cbom-ccf
```

### Python API

```python
from pqblocks_cbom_ccf import validate_bom

bom = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.6",
    "components": [{
        "type": "library",
        "name": "pqc-tls",
        "properties": [
            {"name": "appliedquantum:pqc:vulnerabilityStatus", "value": "mitigated"},
            {"name": "appliedquantum:conc:serviceRef", "value": "tls-gateway"},
            {"name": "appliedquantum:conc:evidenceTier", "value": "tier-1"},
            {"name": "pki:trustAnchorRef", "value": "root-ca-1"},
        ],
    }],
}

result = validate_bom(bom, level="CCF-1")
print(result["conformanceClaim"])
```

### Command Line

```bash
pqblocks-cbom-ccf validate --bom golden-vectors/ccf-l3-full.json --level CCF-3 --format text
```

Exit codes:
- `0` — target CCF level achieved (`conformant` is `True`)
- `1` — target level not achieved, file not found, invalid JSON, or invalid BOM structure
- `2` — invalid CLI usage or missing subcommand

---

## Architecture

```mermaid
flowchart TD
    A["CycloneDX JSON BOM + Target Level"] --> B["Input Guard & Structure Validator"]
    B --> C["Component Property Extractor"]
    C --> D["Tier-1 Required Fields (CCF-1)"]
    C --> E["Tier-2 Required Fields (CCF-2)"]
    C --> F["Tier-3 Required Fields (CCF-3)"]
    D --> G["Layer Result Builder"]
    E --> G
    F --> G
    G --> H["Conformance Claim & Qualifications"]
    H --> I["JSON or Text Report"]
```

### Validation Sequence

```mermaid
sequenceDiagram
    participant Caller as "Caller / CLI"
    participant Guard as "Structure Validator"
    participant Layer as "Layer Evaluator"
    participant Report as "Conformance Report"

    Caller->>Guard: "validate_bom(bom, level)"
    alt "Invalid type or missing top-level keys"
        Guard-->>Caller: "Raise TypeError or ValueError"
    else "Empty BOM {}"
        Guard->>Layer: "Evaluate empty properties across CCF-1..CCF-3"
        Layer-->>Caller: "achievedDataLevel = CCF-0, conformant = False"
    else "Valid BOM structure"
        Guard->>Layer: "Extract component properties"
        Layer->>Layer: "Check presence & field formats (Tier 1..3)"
        Layer->>Report: "Determine highest computable CCF level"
        Report-->>Caller: "Return conformanceClaim, layerResults, missingDataQualifications"
    end
```

---

## API Reference

See [docs/API.md](docs/API.md) for full parameter and schema documentation.

### `validate_bom(bom, level="CCF-1", supplement=None)`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bom` | `dict` | required | Parsed CycloneDX 1.6/1.7 JSON document |
| `level` | `str` | `"CCF-1"` | Target CCF level (`"CCF-1"`, `"CCF-2"`, `"CCF-3"`; legacy aliases `"L1"`, `"L2"`, `"L3"` also accepted) |
| `supplement` | `str \| None` | `None` | Optional path to an assessment supplement directory |

**Returns** a `dict` containing:
- `conformanceClaim`: `{"achievedDataLevel": str, "targetDataLevel": str, "conformant": bool}`
- `layerResults`: per-level map (`CCF-1`, `CCF-2`, `CCF-3`) with `computable`, `missingFields`, `malformedFields`
- `missingDataQualifications`: list of `{"field": str, "layer": str, "qualification": "missing" | "malformed"}`
- `validationErrors`: list of validation error records

### Required Fields by CCF Level

| Level | Cumulative Required Properties |
|-------|-------------------------------|
| `CCF-1` | `appliedquantum:pqc:vulnerabilityStatus`, `appliedquantum:conc:serviceRef`, `appliedquantum:conc:evidenceTier`, `pki:trustAnchorRef` |
| `CCF-2` | All `CCF-1` fields plus `appliedquantum:pqc:algorithmIdentifier`, `appliedquantum:pqc:keySize`, `appliedquantum:pqc:parameterSet`, `appliedquantum:pqc:certificationStatus`, `appliedquantum:pqc:transitionPolicy`, `appliedquantum:conc:relationshipRef` |
| `CCF-3` | All `CCF-2` fields plus `appliedquantum:pqc:compensatoryControls`, `appliedquantum:pqc:observationWindow` (ISO 8601 duration), `appliedquantum:conc:coverageNumerator` (int), `appliedquantum:conc:coverageDenominator` (int `> 0`) |

---

## Runnable Examples

```bash
PYTHONPATH=src python examples/example1_api.py
PYTHONPATH=src python examples/example2_qualifications.py
```

---

## Documentation

- [API Reference](docs/API.md)
- [Testing & Coverage](TESTING.md)
- [Verification Report](VERIFICATION_REPORT.md)
- [Benchmarks](BENCHMARKS.md)
- [Evidence & Traceability](EVIDENCE.md)
- [Use Cases](USE_CASES.md)
- [Security Policy](SECURITY.md) & [Security Notes](SECURITY_NOTES.md)
- [Changelog](CHANGELOG.md)

---

## Author & License

- **Author:** Govind Dubey ([@MrGovindDubey](https://github.com/MrGovindDubey)) — `govinddubeycse+pqblocks@gmail.com`
- **Organization:** [PQBlocks](https://github.com/PQBlocks) (`https://pqblocks.github.io`)
- **License:** [Apache-2.0](LICENSE) (see [NOTICE](NOTICE))
