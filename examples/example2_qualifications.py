"""Example 2: Same BOM, two targets - CCF-3 conformance and missing-data qualifications.

Loads the CCF-1 golden vector and validates it at CCF-3, where the tier-2 and
tier-3 fields are absent. Then loads the CCF-3 golden vector and validates it
at CCF-3, where every required field is present.

Run from the repository root:
    PYTHONPATH=src python examples/example2_qualifications.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pqblocks_cbom_ccf import validate_bom

L1 = ROOT / "golden-vectors" / "ccf-l1-base.json"
L3 = ROOT / "golden-vectors" / "ccf-l3-full.json"

with open(L1, encoding="utf-8") as fh:
    bom_l1 = json.load(fh)

under = validate_bom(bom_l1, level="CCF-3")
claim = under["conformanceClaim"]
assert claim["targetDataLevel"] == "CCF-3", claim
assert claim["conformant"] is False, claim
assert len(under["missingDataQualifications"]) > 0, "expected gaps at CCF-3"

with open(L3, encoding="utf-8") as fh:
    bom_l3 = json.load(fh)

full = validate_bom(bom_l3, level="CCF-3")
claim_full = full["conformanceClaim"]
assert claim_full["achievedDataLevel"] == "CCF-3", claim_full
assert claim_full["conformant"] is True, claim_full
assert full["missingDataQualifications"] == [], full["missingDataQualifications"]

print(json.dumps(
    {"ccf1_vector_at_ccf3": claim, "ccf3_vector_at_ccf3": claim_full}, indent=2
))
print("OK")
