"""Example 1: Validate the CCF-1 golden vector via the Python API.

Run from the repository root:
    PYTHONPATH=src python examples/example1_api.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pqblocks_cbom_ccf import validate_bom

VECTOR = ROOT / "golden-vectors" / "ccf-l1-base.json"

with open(VECTOR, encoding="utf-8") as fh:
    bom = json.load(fh)

result = validate_bom(bom, level="CCF-1")

claim = result["conformanceClaim"]
assert claim["targetDataLevel"] == "CCF-1", claim
assert claim["achievedDataLevel"] == "CCF-1", claim
assert claim["conformant"] is True, claim
assert result["validationErrors"] == [], result["validationErrors"]

print(json.dumps(result, indent=2))
print("OK")
