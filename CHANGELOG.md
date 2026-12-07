# Changelog

All notable changes to `pqblocks-cbom-ccf` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-07

### Added
- Core CycloneDX 1.6/1.7 CBOM conformance validator (`validate_bom`) covering `CCF-1`, `CCF-2`, and `CCF-3` cumulative field tiers.
- CLI (`pqblocks-cbom-ccf` and `python -m pqblocks_cbom_ccf`) with `validate` subcommand and `json`/`text` output formatting.
- Support for legacy level aliases (`L1`, `L2`, `L3`) mapped to canonical `CCF-1`, `CCF-2`, `CCF-3`.
- PEP 561 `py.typed` marker and `pyproject.toml` package metadata.
- Reference golden vectors (`golden-vectors/`) and runnable examples (`examples/`).
- Comparative benchmark suite (`bench/run_benchmarks.py`) against `cyclonedx-python-lib`.

### Fixed
- Enforce positive integer check (`> 0`) on `appliedquantum:conc:coverageDenominator` so zero and negative denominators are flagged as `malformed`.
- Handle CLI invocation without a subcommand cleanly (prints usage help and exits with code `2` instead of raising `AttributeError`).
- Guard malformed `components`, `properties`, and non-string `property.name` values with explicit `TypeError` diagnostics.
