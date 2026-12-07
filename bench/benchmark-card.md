# Benchmark Card: pqblocks-cbom-ccf

**Product**: pqblocks_cbom_ccf v0.1.0
**Incumbent**: cyclonedx-python-lib v11.14.0
**Runs per workload**: 12 (percentile bootstrap 95% CI (seed=42, B=2000))
**Memory metric**: tracemalloc per-run peak KB
**Tuning budget**: default API invocation (symmetry across both implementations, 0 tuning iterations)
**Hardware**: {"cpu": "Intel(R) Core(TM) i5-10300H CPU @ 2.50GHz", "threads": "8", "governor": "powersave", "ram_gb": "23.3"}

## Workloads

- KAT-ccf-l1-base.json-CCF-1: ours=0.075ms CI95=[0.073, 0.087] (2.4KB) | inc=0.877ms CI95=[0.825, 0.922] (34.1KB) | eq=PASS speedup=11.64x
- KAT-ccf-l2-extended.json-CCF-2: ours=0.095ms CI95=[0.086, 0.103] (2.9KB) | inc=1.014ms CI95=[0.907, 1.050] (35.0KB) | eq=PASS speedup=10.73x
- KAT-ccf-l3-full.json-CCF-3: ours=0.114ms CI95=[0.102, 0.158] (3.0KB) | inc=1.199ms CI95=[1.156, 1.485] (35.8KB) | eq=PASS speedup=10.53x
- SIZE-2-CCF-1: ours=0.083ms CI95=[0.082, 0.087] (2.5KB) | inc=1.188ms CI95=[1.171, 1.210] (48.1KB) | eq=PASS speedup=14.33x
- SIZE-2-CCF-2: ours=0.128ms CI95=[0.124, 0.133] (3.0KB) | inc=1.610ms CI95=[1.549, 1.634] (51.0KB) | eq=PASS speedup=12.58x
- SIZE-2-CCF-3: ours=0.142ms CI95=[0.138, 0.146] (3.1KB) | inc=1.719ms CI95=[1.687, 1.794] (52.4KB) | eq=PASS speedup=12.1x
- SIZE-5-CCF-1: ours=0.133ms CI95=[0.130, 0.150] (2.6KB) | inc=3.045ms CI95=[2.709, 3.305] (93.3KB) | eq=PASS speedup=22.91x
- SIZE-5-CCF-2: ours=0.225ms CI95=[0.211, 0.230] (3.3KB) | inc=3.543ms CI95=[3.436, 3.606] (100.0KB) | eq=PASS speedup=15.74x
- SIZE-5-CCF-3: ours=0.548ms CI95=[0.526, 0.566] (3.5KB) | inc=7.332ms CI95=[7.256, 7.608] (102.8KB) | eq=PASS speedup=13.39x
- SIZE-15-CCF-1: ours=0.273ms CI95=[0.263, 0.281] (2.9KB) | inc=8.520ms CI95=[8.398, 8.902] (243.6KB) | eq=PASS speedup=31.26x
- SIZE-15-CCF-2: ours=0.539ms CI95=[0.524, 0.552] (4.0KB) | inc=11.392ms CI95=[10.998, 11.674] (262.2KB) | eq=PASS speedup=21.12x
- SIZE-15-CCF-3: ours=0.672ms CI95=[0.650, 0.719] (4.7KB) | inc=13.286ms CI95=[12.376, 14.308] (269.7KB) | eq=PASS speedup=19.77x
- SIZE-50-CCF-1: ours=0.712ms CI95=[0.700, 0.733] (4.0KB) | inc=30.427ms CI95=[29.957, 33.149] (770.6KB) | eq=PASS speedup=42.74x
- SIZE-50-CCF-2: ours=1.574ms CI95=[1.542, 1.665] (6.9KB) | inc=41.873ms CI95=[39.404, 44.599] (831.2KB) | eq=PASS speedup=26.61x
- SIZE-50-CCF-3: ours=2.108ms CI95=[2.097, 2.136] (9.0KB) | inc=45.288ms CI95=[44.837, 46.406] (855.1KB) | eq=PASS speedup=21.49x
- SIZE-100-CCF-1: ours=1.339ms CI95=[1.310, 1.396] (6.1KB) | inc=68.064ms CI95=[65.459, 72.823] (1525.0KB) | eq=PASS speedup=50.85x
- SIZE-100-CCF-2: ours=3.240ms CI95=[3.132, 3.480] (11.2KB) | inc=88.984ms CI95=[86.243, 91.184] (1646.0KB) | eq=PASS speedup=27.46x
- SIZE-100-CCF-3: ours=4.373ms CI95=[4.284, 5.355] (14.9KB) | inc=107.697ms CI95=[98.710, 119.305] (1693.5KB) | eq=PASS speedup=24.63x

## Mismatches: 0/18

---
Regeneration Command:
```
PYTHONPATH=src python3 bench/run_benchmarks.py
```
