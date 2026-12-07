#!/usr/bin/env python3
"""
CBOM Conformance Benchmark (pqblocks-cbom-ccf)

Measures validation latency (ms) and per-run traced peak memory (KB) for CBOM
CCF conformance checking across 5 component-count workloads (2, 5, 15, 50, 100)
at all 3 CCF target levels (CCF-1, CCF-2, CCF-3), plus 3 golden-vector KAT
fixtures (18 distinct workloads total, n=12 runs each).

Product: pqblocks_cbom_ccf (our validator)
Incumbent: cyclonedx-python-lib (PyPI Bom.from_json + CycloneDX Property conformance check)
Equality: non-vacuous structural AND conformance equivalence comparing:
  - conformanceClaim.achievedDataLevel & conformanceClaim.conformant
  - layerResults[level].missingFields & layerResults[level].malformedFields
  - parsed component count, names, types, properties, bomFormat, specVersion, serialNumber UUID

Regeneration: PYTHONPATH=src python3 bench/run_benchmarks.py
"""

import copy
import json
import os
import random
import statistics
import sys
import time
import tomllib
import tracemalloc
import uuid
from pathlib import Path
from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BENCHMARK_RUNS_DIR = "bench/runs"
BENCHMARK_CARD_PATH = "bench/benchmark-card.json"
BENCHMARK_SUMMARY_PATH = "bench/BENCHMARK-SUMMARY.json"
BENCHMARK_CARD_MD_PATH = "bench/benchmark-card.md"
GOLDEN_FIXTURES_DIR = "golden-vectors"

# 5 component counts spanning >1 order of magnitude across all 3 CCF levels (15 size cases)
COMPONENT_COUNTS = [2, 5, 15, 50, 100]
CCF_LEVELS = ["CCF-1", "CCF-2", "CCF-3"]

TEMPLATE_FOR_LEVEL = {
    "CCF-1": "ccf-l1-base.json",
    "CCF-2": "ccf-l2-extended.json",
    "CCF-3": "ccf-l3-full.json",
}

# Match validator.py tier requirements for independent incumbent evaluation
TIER_1_FIELDS = frozenset({
    "appliedquantum:pqc:vulnerabilityStatus",
    "appliedquantum:conc:serviceRef",
    "appliedquantum:conc:evidenceTier",
    "pki:trustAnchorRef",
})
TIER_2_FIELDS = frozenset({
    "appliedquantum:pqc:algorithmIdentifier",
    "appliedquantum:pqc:keySize",
    "appliedquantum:pqc:parameterSet",
    "appliedquantum:pqc:certificationStatus",
    "appliedquantum:pqc:transitionPolicy",
    "appliedquantum:conc:relationshipRef",
})
TIER_3_FIELDS = frozenset({
    "appliedquantum:pqc:compensatoryControls",
    "appliedquantum:pqc:observationWindow",
    "appliedquantum:conc:coverageNumerator",
    "appliedquantum:conc:coverageDenominator",
})
INT_FIELDS = frozenset({
    "appliedquantum:conc:coverageNumerator",
    "appliedquantum:conc:coverageDenominator",
    "appliedquantum:pqc:keySize",
})
BOOL_FIELDS = frozenset({"appliedquantum:pqc:compensatoryControls"})

RUNS_PER_WORKLOAD = 12
BOOTSTRAP_ITERATIONS = 2000


def get_product_version() -> str:
    """Read authoritative product version from pyproject.toml."""
    try:
        with open("pyproject.toml", "rb") as f:
            data = tomllib.load(f)
        return str(data.get("project", {}).get("version", "0.1.0"))
    except Exception:
        return "0.1.0"


def get_incumbent_version() -> str:
    """Read installed cyclonedx-python-lib version."""
    try:
        import importlib.metadata
        return importlib.metadata.version("cyclonedx-python-lib")
    except Exception:
        return "unknown"


# ---------------------------------------------------------------------------
# Hardware fingerprint (real host measurements)
# ---------------------------------------------------------------------------
def get_hardware_fingerprint() -> Dict[str, str]:
    """Capture real CPU, thread count, governor, and RAM from the host."""
    cpu_model = "unknown"
    threads = "unknown"
    governor = "unknown"
    try:
        with open("/proc/cpuinfo", "r") as f:
            for line in f:
                if line.startswith("model name") and cpu_model == "unknown":
                    cpu_model = line.split(":", 1)[1].strip()
                elif line.startswith("siblings") and threads == "unknown":
                    threads = line.split(":", 1)[1].strip()
                elif line.startswith("cpu cores") and threads == "unknown":
                    threads = line.split(":", 1)[1].strip()
                if cpu_model != "unknown" and threads != "unknown":
                    break
        if threads == "unknown" and os.cpu_count():
            threads = str(os.cpu_count())
        try:
            with open("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor", "r") as f:
                governor = f.read().strip()
        except Exception:
            pass
    except Exception:
        pass
    ram_gb = (
        str(round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024**3), 1))
        if hasattr(os, "sysconf")
        else "unknown"
    )
    return {
        "cpu": cpu_model,
        "threads": threads,
        "governor": governor,
        "ram_gb": ram_gb,
    }


def _is_valid_uuid(s: Any) -> bool:
    try:
        uuid.UUID(str(s))
        return True
    except Exception:
        return False


def load_fixture(name: str) -> Dict[str, Any]:
    path = Path(GOLDEN_FIXTURES_DIR) / name
    with open(path, "r") as f:
        return json.load(f)


def normalize_bom_fair(bom: Dict[str, Any]) -> Dict[str, Any]:
    """Return a deep copy with valid CycloneDX UUIDs while preserving JSON value types for both validators."""
    fair = copy.deepcopy(bom)
    serial = fair.get("serialNumber", "")
    if not _is_valid_uuid(serial):
        fair["serialNumber"] = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"serial-{serial}"))
    for comp in fair.get("components", []):
        comp_uuid = comp.get("uuid", "")
        if not _is_valid_uuid(comp_uuid):
            comp["uuid"] = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"component-{comp_uuid}"))
    return fair


def normalize_bom_for_incumbent(bom: Dict[str, Any]) -> Dict[str, Any]:
    """Deep-copy a BOM into CycloneDX-python-lib compatible JSON shape (enum types + string properties)."""
    normalized = normalize_bom_fair(bom)
    for comp in normalized.get("components", []):
        if "type" in comp and comp["type"]:
            tval = str(comp["type"]).lower()
            comp["type"] = {"hardware": "device"}.get(tval, tval)
        if comp.get("properties"):
            for prop in comp["properties"]:
                if "name" in prop and prop["name"] is not None:
                    prop["name"] = str(prop["name"])
                if "value" in prop and prop["value"] is not None:
                    prop["value"] = str(prop["value"])
    return normalized


# ---------------------------------------------------------------------------
# Validators (ours vs incumbent cyclonedx-python-lib)
# ---------------------------------------------------------------------------
def validate_bom_ours(bom: Dict[str, Any], level: str) -> Dict[str, Any]:
    """Run our pqblocks_cbom_ccf validator directly via import."""
    from pqblocks_cbom_ccf import validate_bom
    return validate_bom(bom, level)


def _incumbent_value_valid(field: str, raw_str: str) -> bool:
    if field == "appliedquantum:pqc:observationWindow":
        return isinstance(raw_str, str) and raw_str.startswith("P") and len(raw_str) > 1
    if field in INT_FIELDS:
        try:
            val = int(raw_str)
            if str(val) != str(raw_str).strip():
                return False
            if field == "appliedquantum:conc:coverageDenominator" and val <= 0:
                return False
            return True
        except Exception:
            return False
    if field in BOOL_FIELDS:
        return str(raw_str) in ("True", "False", "true", "false")
    return isinstance(raw_str, str)


def validate_bom_incumbent(normalized_bom: Dict[str, Any], level: str) -> Dict[str, Any]:
    """Parse normalized BOM via cyclonedx-python-lib Bom.from_json() and evaluate CCF conformance."""
    from cyclonedx.model.bom import Bom

    bom_obj = Bom.from_json(normalized_bom)
    props_by_name: Dict[str, List[str]] = {}
    for comp in getattr(bom_obj, "components", []) or []:
        for prop in getattr(comp, "properties", []) or []:
            pname = str(getattr(prop, "name", "") or "").strip()
            pval = getattr(prop, "value", None)
            if pname:
                props_by_name.setdefault(pname, []).append("" if pval is None else str(pval))

    required_map = {
        "CCF-1": TIER_1_FIELDS,
        "CCF-2": TIER_1_FIELDS | TIER_2_FIELDS,
        "CCF-3": TIER_1_FIELDS | TIER_2_FIELDS | TIER_3_FIELDS,
    }
    layer_results: Dict[str, Any] = {}
    for lvl in CCF_LEVELS:
        missing = []
        malformed = []
        for field in required_map[lvl]:
            vals = props_by_name.get(field)
            if not vals:
                missing.append(field)
            elif not _incumbent_value_valid(field, vals[0]):
                malformed.append(field)
        layer_results[lvl] = {
            "computable": (not missing and not malformed),
            "missingFields": sorted(missing),
            "malformedFields": sorted(malformed),
        }

    achieved = "CCF-0"
    for lvl in ("CCF-3", "CCF-2", "CCF-1"):
        if layer_results[lvl]["computable"]:
            achieved = lvl
            break

    return {
        "bom_obj": bom_obj,
        "report": {
            "conformanceClaim": {
                "achievedDataLevel": achieved,
                "targetDataLevel": level,
                "conformant": achieved == level,
            },
            "layerResults": layer_results,
        },
    }


def check_output_equality(
    fair_bom: Dict[str, Any],
    ours_report: Dict[str, Any],
    inc_out: Dict[str, Any],
    level: str,
) -> Dict[str, Any]:
    """Verify both conformance output agreement AND CycloneDX structural fidelity."""
    try:
        inc_bom = inc_out["bom_obj"]
        inc_rep = inc_out["report"]

        # 1. Conformance agreement (non-vacuous comparison of validator verdicts)
        ours_claim = ours_report.get("conformanceClaim", {})
        inc_claim = inc_rep.get("conformanceClaim", {})
        achieved_match = ours_claim.get("achievedDataLevel") == inc_claim.get("achievedDataLevel")
        conformant_match = ours_claim.get("conformant") == inc_claim.get("conformant")

        ours_layer = ours_report.get("layerResults", {}).get(level, {})
        inc_layer = inc_rep.get("layerResults", {}).get(level, {})
        missing_match = ours_layer.get("missingFields") == inc_layer.get("missingFields")
        malformed_match = ours_layer.get("malformedFields") == inc_layer.get("malformedFields")

        # 2. Structural parse fidelity
        orig_comps = fair_bom.get("components", [])
        orig_names = sorted(c.get("name") for c in orig_comps if c.get("name") is not None)
        orig_types = sorted(
            {"hardware": "device"}.get(str(c.get("type", "")).lower(), str(c.get("type", "")).lower())
            for c in orig_comps
            if c.get("type") is not None
        )
        orig_props = sorted(
            (str(p.get("name")), str(p.get("value")))
            for c in orig_comps
            for p in (c.get("properties") or [])
            if p.get("name") is not None and p.get("value") is not None
        )

        inc_comps = list(getattr(inc_bom, "components", []))
        inc_names = sorted(getattr(c, "name", None) for c in inc_comps if getattr(c, "name", None) is not None)
        inc_types = sorted(
            str(getattr(getattr(c, "type", None), "value", getattr(c, "type", ""))).lower()
            for c in inc_comps
            if getattr(c, "type", None) is not None
        )
        inc_props = sorted(
            (str(getattr(p, "name", None)), str(getattr(p, "value", None)))
            for c in inc_comps
            for p in (getattr(c, "properties", None) or [])
            if getattr(p, "name", None) is not None and getattr(p, "value", None) is not None
        )
        inc_serial = str(getattr(inc_bom, "serial_number", "")) if getattr(inc_bom, "serial_number", None) else None
        serial_match = inc_serial == fair_bom.get("serialNumber")

        equal = all([
            achieved_match,
            conformant_match,
            missing_match,
            malformed_match,
            len(orig_comps) == len(inc_comps),
            orig_names == inc_names,
            orig_types == inc_types,
            orig_props == inc_props,
            serial_match,
        ])
        return {
            "equal": equal,
            "details": {
                "achieved_match": achieved_match,
                "conformant_match": conformant_match,
                "missing_fields_match": missing_match,
                "malformed_fields_match": malformed_match,
                "component_count_match": len(orig_comps) == len(inc_comps),
                "properties_match": orig_props == inc_props,
                "serial_match": serial_match,
            },
        }
    except Exception as e:
        return {"equal": False, "details": {"error": str(e)}}


# ---------------------------------------------------------------------------
# Statistics + Timing (per-run tracemalloc peak memory)
# ---------------------------------------------------------------------------
def bootstrap_ci(data: List[float], iterations: int = BOOTSTRAP_ITERATIONS) -> List[float]:
    if len(data) < 2:
        val = float(data[0]) if data else 0.0
        return [val, val]
    rng = random.Random(42)
    n = len(data)
    samples = sorted(
        statistics.median(data[rng.randrange(n)] for _ in range(n))
        for _ in range(iterations)
    )
    return [samples[int(0.025 * iterations)], samples[int(0.975 * iterations)]]


def summarize_runs(times: List[float], mems: List[float]) -> Dict[str, Any]:
    if not times:
        return {"median_ms": 0.0, "ci95_ms": [0.0, 0.0], "median_kb": 0.0, "ci95_kb": [0.0, 0.0], "n": 0}
    return {
        "median_ms": round(statistics.median(times), 4),
        "ci95_ms": [round(x, 4) for x in bootstrap_ci(times)],
        "median_kb": round(statistics.median(mems), 2),
        "ci95_kb": [round(x, 2) for x in bootstrap_ci(mems)],
        "n": len(times),
    }


def run_single_timed(fn, *args) -> Dict[str, Any]:
    """Measure single invocation wall-clock ms and per-run traced peak KB via tracemalloc."""
    if tracemalloc.is_tracing():
        tracemalloc.stop()
    tracemalloc.start()
    tracemalloc.clear_traces()
    t0 = time.perf_counter()
    err = None
    res = None
    try:
        res = fn(*args)
    except Exception as e:
        err = str(e)
    t1 = time.perf_counter()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "wall_clock_ms": (t1 - t0) * 1000.0,
        "memory_kb": peak_bytes / 1024.0,
        "result": res,
        "error": err,
    }


def build_workload_bom(template_bom: Dict[str, Any], component_count: int) -> Dict[str, Any]:
    src_comps = template_bom.get("components", [])
    bom = copy.deepcopy(template_bom)
    expanded = []
    for idx in range(component_count):
        comp = copy.deepcopy(src_comps[idx % len(src_comps)])
        if idx >= len(src_comps):
            comp["name"] = f"{comp.get('name', 'comp')}-{idx}"
            if "componentId" in comp:
                comp["componentId"] = f"{comp['componentId']}-{idx}"
            if "uuid" in comp:
                comp["uuid"] = f"{comp['uuid']}-{idx}"
        expanded.append(comp)
    bom["components"] = expanded
    return bom


def run_case(case_id: str, raw_bom: Dict[str, Any], ccf_level: str) -> List[Dict[str, Any]]:
    fair_bom = normalize_bom_fair(raw_bom)
    inc_bom = normalize_bom_for_incumbent(raw_bom)
    comp_count = len(fair_bom.get("components", []))

    # Warmup outside timed loop
    validate_bom_ours(fair_bom, ccf_level)
    validate_bom_incumbent(inc_bom, ccf_level)

    runs = []
    for i in range(RUNS_PER_WORKLOAD):
        ours = run_single_timed(validate_bom_ours, fair_bom, ccf_level)
        inc = run_single_timed(validate_bom_incumbent, inc_bom, ccf_level)

        ours_ok = ours["error"] is None and isinstance(ours["result"], dict)
        inc_ok = inc["error"] is None and isinstance(inc["result"], dict)
        eq = (
            check_output_equality(fair_bom, ours["result"], inc["result"], ccf_level)
            if (ours_ok and inc_ok)
            else {"equal": False, "details": {"error": ours["error"] or inc["error"] or "run failed"}}
        )

        rec = {
            "run": i,
            "case_id": case_id,
            "component_count": comp_count,
            "ccf_level": ccf_level,
            "ours": {
                "wall_clock_ms": ours["wall_clock_ms"],
                "memory_kb": ours["memory_kb"],
                "success": ours_ok,
                "conformant": ours["result"]["conformanceClaim"]["conformant"] if ours_ok else False,
            },
            "incumbent": {
                "wall_clock_ms": inc["wall_clock_ms"],
                "memory_kb": inc["memory_kb"],
                "success": inc_ok,
                "conformant": inc["result"]["report"]["conformanceClaim"]["conformant"] if inc_ok else False,
            },
            "output_equality": eq,
        }
        runs.append(rec)

        run_file = Path(BENCHMARK_RUNS_DIR) / f"run_{case_id}_r{i:02d}.json"
        run_file.write_text(json.dumps(rec, indent=2))
    return runs


def main():
    product_ver = get_product_version()
    incumbent_ver = get_incumbent_version()
    hw = get_hardware_fingerprint()

    runs_dir = Path(BENCHMARK_RUNS_DIR)
    runs_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale run artifacts so raw files align 1:1 with the current suite
    for stale in runs_dir.glob("run_*.json"):
        stale.unlink()

    print(f"Starting CBOM Conformance Benchmark (pqblocks_cbom_ccf v{product_ver} vs cyclonedx-python-lib v{incumbent_ver})")
    print(f"Hardware: {hw}")

    workloads = []
    # Phase 1: 3 KAT golden vectors
    for fname, lvl in [("ccf-l1-base.json", "CCF-1"), ("ccf-l2-extended.json", "CCF-2"), ("ccf-l3-full.json", "CCF-3")]:
        cid = f"KAT-{fname}-{lvl}"
        raw_bom = load_fixture(fname)
        case_runs = run_case(cid, raw_bom, lvl)
        workloads.append(_summarize_case(cid, len(raw_bom.get("components", [])), lvl, case_runs))

    # Phase 2: Complete grid of 5 sizes x 3 CCF levels (15 distinct size workloads)
    for count in COMPONENT_COUNTS:
        for lvl in CCF_LEVELS:
            cid = f"SIZE-{count}-{lvl}"
            tpl = load_fixture(TEMPLATE_FOR_LEVEL[lvl])
            raw_bom = build_workload_bom(tpl, count)
            case_runs = run_case(cid, raw_bom, lvl)
            workloads.append(_summarize_case(cid, count, lvl, case_runs))

    loss_count = sum(1 for w in workloads if not w["output_equality"])
    summary = {
        "benchmark_suite": "pqblocks-cbom-ccf",
        "product_name": "pqblocks_cbom_ccf",
        "product_version": product_ver,
        "incumbent_name": "cyclonedx-python-lib",
        "incumbent_version": incumbent_ver,
        "hardware_fingerprint": hw,
        "tuning_budget": "default API invocation (symmetry across both implementations, 0 tuning iterations)",
        "runs_per_workload": RUNS_PER_WORKLOAD,
        "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        "memory_metric": "tracemalloc per-run peak KB",
        "ci_method": "percentile bootstrap 95% CI (seed=42, B=2000)",
        "workloads": workloads,
        "loss_count": loss_count,
        "total_cases": len(workloads),
        "regeneration_command": "PYTHONPATH=src python3 bench/run_benchmarks.py",
    }

    Path(BENCHMARK_SUMMARY_PATH).write_text(json.dumps(summary, indent=2))
    Path(BENCHMARK_CARD_PATH).write_text(json.dumps(summary, indent=2))
    _write_card_md(summary)

    print(f"Generated {BENCHMARK_SUMMARY_PATH}, {BENCHMARK_CARD_PATH}, and {BENCHMARK_CARD_MD_PATH}")
    print(f"Total cases: {len(workloads)} | Output-equality mismatches: {loss_count}/{len(workloads)}")


def _summarize_case(cid: str, comp_count: int, lvl: str, case_runs: List[Dict[str, Any]]) -> Dict[str, Any]:
    ours_s = summarize_runs(
        [x["ours"]["wall_clock_ms"] for x in case_runs],
        [x["ours"]["memory_kb"] for x in case_runs],
    )
    inc_s = summarize_runs(
        [x["incumbent"]["wall_clock_ms"] for x in case_runs],
        [x["incumbent"]["memory_kb"] for x in case_runs],
    )
    eq_all = all(x["output_equality"]["equal"] for x in case_runs)
    speedup = round(inc_s["median_ms"] / ours_s["median_ms"], 2) if (eq_all and ours_s["median_ms"] > 0) else None
    print(
        f"  {cid:<28} ours={ours_s['median_ms']:.3f}ms ({ours_s['median_kb']:.1f}KB) "
        f"inc={inc_s['median_ms']:.3f}ms ({inc_s['median_kb']:.1f}KB) eq={sum(1 for x in case_runs if x['output_equality']['equal'])}/{len(case_runs)}"
    )
    return {
        "case_id": cid,
        "component_count": comp_count,
        "ccf_level": lvl,
        "n_runs": len(case_runs),
        "ours": {
            "median_ms": ours_s["median_ms"],
            "ci95_ms": ours_s["ci95_ms"],
            "median_kb": ours_s["median_kb"],
            "ci95_kb": ours_s["ci95_kb"],
            "success": all(x["ours"]["success"] for x in case_runs),
        },
        "incumbent": {
            "median_ms": inc_s["median_ms"],
            "ci95_ms": inc_s["ci95_ms"],
            "median_kb": inc_s["median_kb"],
            "ci95_kb": inc_s["ci95_kb"],
            "success": all(x["incumbent"]["success"] for x in case_runs),
        },
        "output_equality": eq_all,
        "speedup": speedup,
    }


def _write_card_md(summary: Dict[str, Any]) -> None:
    lines = [
        f"# Benchmark Card: {summary['benchmark_suite']}",
        "",
        f"**Product**: {summary['product_name']} v{summary['product_version']}",
        f"**Incumbent**: {summary['incumbent_name']} v{summary['incumbent_version']}",
        f"**Runs per workload**: {summary['runs_per_workload']} ({summary['ci_method']})",
        f"**Memory metric**: {summary['memory_metric']}",
        f"**Tuning budget**: {summary['tuning_budget']}",
        f"**Hardware**: {json.dumps(summary['hardware_fingerprint'])}",
        "",
        "## Workloads",
        "",
    ]
    for w in summary["workloads"]:
        o = w["ours"]
        inc = w["incumbent"]
        eq = "PASS" if w["output_equality"] else "FAIL"
        spd = f" speedup={w['speedup']}x" if w["speedup"] is not None else ""
        lines.append(
            f"- {w['case_id']}: ours={o['median_ms']:.3f}ms CI95=[{o['ci95_ms'][0]:.3f}, {o['ci95_ms'][1]:.3f}] "
            f"({o['median_kb']:.1f}KB) | inc={inc['median_ms']:.3f}ms CI95=[{inc['ci95_ms'][0]:.3f}, {inc['ci95_ms'][1]:.3f}] "
            f"({inc['median_kb']:.1f}KB) | eq={eq}{spd}"
        )
    lines.extend([
        "",
        f"## Mismatches: {summary['loss_count']}/{summary['total_cases']}",
        "",
        "---",
        "Regeneration Command:",
        "```",
        summary["regeneration_command"],
        "```",
        "",
    ])
    Path(BENCHMARK_CARD_MD_PATH).write_text("\n".join(lines))


if __name__ == "__main__":
    main()
