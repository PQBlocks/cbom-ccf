import json
import os

import pytest
from pqblocks_cbom_ccf import validate_bom

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")
L1_FIXTURE = os.path.join(FIXTURES_DIR, "ccf-l1-base.json")

def _load_fixture():
    with open(L1_FIXTURE) as f:
        return json.load(f)

def test_minimal_ccf1():
    """Slice S1: minimal CCF-1 BOM validates to achievedDataLevel == CCF-1."""
    bom = _load_fixture()
    result = validate_bom(bom, level="CCF-1")
    assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-1"
    assert result["layerResults"]["CCF-1"]["computable"] is True
    assert result["layerResults"]["CCF-1"]["missingFields"] == []
    assert result["layerResults"]["CCF-1"]["malformedFields"] == []

def test_s1_api_returns_dict():
    """Slice S1: validate_bom returns a dict-shaped conformance report."""
    bom = _load_fixture()
    result = validate_bom(bom, level="CCF-1")
    assert isinstance(result, dict)
    for key in ("conformanceClaim", "layerResults", "missingDataQualifications", "validationErrors"):
        assert key in result, f"missing report key: {key}"

def test_s1_report_has_layer_results_for_requested_level():
    """Slice S1: layerResults contains the requested level key."""
    bom = _load_fixture()
    result = validate_bom(bom, level="CCF-1")
    assert "CCF-1" in result["layerResults"]
    layer = result["layerResults"]["CCF-1"]
    for key in ("computable", "missingFields", "malformedFields"):
        assert key in layer, f"missing layer key: {key}"