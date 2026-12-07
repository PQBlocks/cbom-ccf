# Benchmarks

## Setup

- **Product**: `pqblocks-cbom-ccf` `v0.1.0`
- **Incumbent**: `cyclonedx-python-lib` `v11.14.0` (full CycloneDX `Bom.from_json()` schema parser + property conformance check)
- **Runs per workload**: 12 (percentile bootstrap 95% CI, `seed=42`, `B=2000`)
- **Memory metric**: `tracemalloc` per-run peak KB
- **Tuning budget**: default API invocation (symmetry across both implementations, 0 tuning iterations)
- **Hardware**: Intel(R) Core(TM) i5-10300H CPU @ 2.50GHz, 8 threads, `powersave` governor, 23.3 GB RAM (Python 3.14.10)

## Results

| Workload | Ours (median) | Incumbent (`cyclonedx-python-lib v11.14.0`) | Speedup | Peak Memory (Ours) |
|----------|---------------|---------------------------------------------|---------|--------------------|
| `KAT-ccf-l1-base.json-CCF-1` | 0.075ms | 0.877ms | 11.64x | 2.4KB |
| `KAT-ccf-l2-extended.json-CCF-2` | 0.095ms | 1.014ms | 10.73x | 2.9KB |
| `KAT-ccf-l3-full.json-CCF-3` | 0.114ms | 1.199ms | 10.53x | 3.0KB |
| `SIZE-2-CCF-1` | 0.083ms | 1.188ms | 14.33x | 2.5KB |
| `SIZE-2-CCF-2` | 0.128ms | 1.610ms | 12.58x | 3.0KB |
| `SIZE-2-CCF-3` | 0.142ms | 1.719ms | 12.1x | 3.1KB |
| `SIZE-5-CCF-1` | 0.133ms | 3.045ms | 22.91x | 2.6KB |
| `SIZE-5-CCF-2` | 0.225ms | 3.543ms | 15.74x | 3.3KB |
| `SIZE-5-CCF-3` | 0.548ms | 7.332ms | 13.39x | 3.5KB |
| `SIZE-15-CCF-1` | 0.273ms | 8.520ms | 31.26x | 2.9KB |
| `SIZE-15-CCF-2` | 0.539ms | 11.392ms | 21.12x | 4.0KB |
| `SIZE-15-CCF-3` | 0.672ms | 13.286ms | 19.77x | 4.7KB |
| `SIZE-50-CCF-1` | 0.712ms | 30.427ms | 42.74x | 4.0KB |
| `SIZE-50-CCF-2` | 1.574ms | 41.873ms | 26.61x | 6.9KB |
| `SIZE-50-CCF-3` | 2.108ms | 45.288ms | 21.49x | 9.0KB |
| `SIZE-100-CCF-1` | 1.339ms | 68.064ms | 50.85x | 6.1KB |
| `SIZE-100-CCF-2` | 3.240ms | 88.984ms | 27.46x | 11.2KB |
| `SIZE-100-CCF-3` | 4.373ms | 107.697ms | 24.63x | 14.9KB |

Source: `bench/benchmark-card.md` (18/18 workloads, 0/18 output-equality mismatches).
Not measured: CPU instructions, energy consumption, GPU execution.

## Losing Cases & Scope Boundaries

`pqblocks-cbom-ccf` is specialized for CCF profile property validation only. Use full CycloneDX schema tooling when:
- Full CycloneDX object-model deserialization or strict schema validation of non-CCF extensions is required.
- BOM documents lack the `components` key or are malformed JSON (the validator fails fast with explicit `TypeError`/`ValueError` rather than attempting partial recovery).
- Cryptographic semantic validation beyond presence and field-type checking is required.

## Reproducibility

```bash
PYTHONPATH=src python3 bench/run_benchmarks.py
```

This script runs 12 timed iterations per workload, computes percentile bootstrap 95% confidence intervals, checks structural and conformance equivalence across all 18 workloads, and regenerates `bench/benchmark-card.md`, `bench/benchmark-card.json`, and `bench/BENCHMARK-SUMMARY.json`.
