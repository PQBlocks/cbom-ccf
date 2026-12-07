# Use Cases

## 1. CCF Conformance Gates in CI/CD Pipelines

Enforce CCF profile compliance on every pull request. A commit introducing cryptographic components without required `CCF-1` metadata (vulnerability status, service reference, evidence tier, trust anchor) fails the pipeline gate with an exact list of missing or malformed fields:

```bash
pqblocks-cbom-ccf validate --bom sbom.json --level CCF-1 --format text
```

## 2. Post-Quantum Migration Tracking (`CCF-2` / `CCF-3`)

Inventory a cryptographic estate at `CCF-2` or `CCF-3` to identify components missing algorithm identifiers, key sizes, parameter sets, transition policies, or coverage accounting (`coverageNumerator` / `coverageDenominator`). The `missingDataQualifications` list enumerates every gap per layer so remediation work can be prioritized automatically.

## 3. Multi-Level Staged Compliance Reporting

A single call evaluates all three layers (`CCF-1`, `CCF-2`, `CCF-3`) simultaneously. Validate at `CCF-3` and inspect `layerResults` to track which components already meet `CCF-1` or `CCF-2` while planning staged migration toward `CCF-3`.

## 4. Regulatory Evidence Packaging

The JSON output maps directly onto cryptographic inventory evidence requests under CNSA 2.0 and OMB M-23-02 migration programs. `conformanceClaim` provides an auditable `achievedDataLevel`, `targetDataLevel`, and `conformant` verdict for each BOM.

## 5. Vendor & Supplier CBOM Intake

Validate third-party supplier CBOMs before ingesting them into internal SBOM repositories. Distinguishing `missing` from `malformed` fields clarifies whether to request supplemental metadata or reject corrupted field values (such as a zero `coverageDenominator` or invalid ISO 8601 `observationWindow`).

## 6. Periodic Estate Re-Validation

Run `pqblocks-cbom-ccf` on scheduled inventory snapshots. Deterministic, sorted JSON output (`--format json`) can be diffed cleanly over time to measure migration progress across services.
