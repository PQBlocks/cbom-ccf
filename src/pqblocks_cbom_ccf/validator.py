"""Core CBOM CCF validation logic."""

from __future__ import annotations

import json
from typing import Any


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


VALID_LEVELS = ("CCF-1", "CCF-2", "CCF-3")

# Legacy level identifiers accepted as aliases for canonical CCF level names.
LEGACY_LEVEL_MAP = {
    "L1": "CCF-1",
    "L2": "CCF-2",
    "L3": "CCF-3",
}


def _normalize_level(level: str) -> str:
    """Map legacy level identifiers (L1/L2/L3) to canonical CCF levels."""
    return LEGACY_LEVEL_MAP.get(level, level)


def _validate_bom_structure(bom: dict) -> None:
    """Validate that ``components`` and nested ``properties`` have the
    required shapes, raising TypeError with an actionable message instead of
    letting an AttributeError propagate from downstream ``.get()`` calls.
    """
    components = bom.get("components")
    if not isinstance(components, list):
        raise TypeError(
            f"'components' must be a list, got {type(components).__name__}"
        )
    for i, comp in enumerate(components):
        if not isinstance(comp, dict):
            raise TypeError(
                f"components[{i}] must be a dict, got {type(comp).__name__}"
            )
        props = comp.get("properties")
        if props is None:
            continue
        if not isinstance(props, list):
            raise TypeError(
                f"components[{i}].properties must be a list, "
                f"got {type(props).__name__}"
            )
        for j, prop in enumerate(props):
            if not isinstance(prop, dict):
                raise TypeError(
                    f"components[{i}].properties[{j}] must be a dict, "
                    f"got {type(prop).__name__}"
                )
            if "name" in prop and not isinstance(prop["name"], str):
                raise TypeError(
                    f"components[{i}].properties[{j}].name must be a string, "
                    f"got {type(prop['name']).__name__}"
                )


def _required_fields_for_level(level: str) -> set[str]:
    """Get all required fields up to and including the target level."""
    norm = _normalize_level(level)
    if norm == "CCF-1":
        return set(TIER_1_FIELDS)
    elif norm == "CCF-2":
        return TIER_1_FIELDS | TIER_2_FIELDS
    elif norm == "CCF-3":
        return TIER_1_FIELDS | TIER_2_FIELDS | TIER_3_FIELDS
    else:
        raise ValueError(f"Invalid level: {level}. Valid levels: {VALID_LEVELS}")


def _get_tier_3_fields(level: str) -> set[str]:
    """Get tier-3 specific fields for the level."""
    if level == "CCF-3":
        return TIER_3_FIELDS
    return set()


def _extract_component_properties(bom: dict) -> list[dict[str, Any]]:
    """Extract all properties from all components in the BOM."""
    all_props = []
    components = bom.get("components", [])
    for comp in components:
        props = comp.get("properties", [])
        all_props.extend(props)
    return all_props


def _normalize_property_name(name: Any) -> str:
    """Normalize property name for comparison, rejecting non-string input loudly
    instead of letting an AttributeError propagate from ``.strip()``."""
    if not isinstance(name, str):
        raise TypeError(
            f"Property name must be a string, got {type(name).__name__}"
        )
    return name.strip()


def _collect_property_values(properties: list[dict[str, Any]], field_name: str) -> list[Any]:
    """Collect all values for a given property name across all components."""
    values = []
    for prop in properties:
        if _normalize_property_name(prop.get("name", "")) == field_name:
            values.append(prop.get("value"))
    return values


def _is_valid_iso8601_duration(value: Any) -> bool:
    """Check if value is a valid ISO 8601 duration (simplified)."""
    if not isinstance(value, str):
        return False
    # Basic check for ISO 8601 duration format (PnYnMnDTnHnMnS)
    # This is simplified - full validation would use isodate or similar
    return value.startswith("P") and len(value) > 1


def _is_valid_integer(value: Any) -> bool:
    """Check if value is a valid integer."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_valid_boolean(value: Any) -> bool:
    """Check if value is a valid boolean."""
    return isinstance(value, bool)


def _is_valid_string(value: Any) -> bool:
    """Check if value is a valid string."""
    return isinstance(value, str)


def _validate_field_format(field_name: str, value: Any) -> bool:
    """Validate the format of a specific field's value."""
    if field_name == "appliedquantum:pqc:observationWindow":
        return _is_valid_iso8601_duration(value)
    elif field_name == "appliedquantum:conc:coverageDenominator":
        return _is_valid_integer(value) and value > 0
    elif field_name in ("appliedquantum:conc:coverageNumerator",
                        "appliedquantum:pqc:keySize"):
        return _is_valid_integer(value)
    elif field_name == "appliedquantum:pqc:compensatoryControls":
        return _is_valid_boolean(value)
    elif field_name in ("appliedquantum:pqc:vulnerabilityStatus",
                        "appliedquantum:conc:serviceRef",
                        "appliedquantum:conc:evidenceTier",
                        "pki:trustAnchorRef",
                        "appliedquantum:pqc:algorithmIdentifier",
                        "appliedquantum:pqc:parameterSet",
                        "appliedquantum:pqc:certificationStatus",
                        "appliedquantum:pqc:transitionPolicy",
                        "appliedquantum:conc:relationshipRef"):
        return _is_valid_string(value)
    return True  # Unknown fields pass format check


def _build_layer_result(level: str, properties: list[dict[str, Any]],
                        required_fields: set[str]) -> dict[str, Any]:
    """Build layer result for a specific CCF level."""
    missing_fields = []
    malformed_fields = []

    for field in required_fields:
        values = _collect_property_values(properties, field)
        if not values:
            missing_fields.append(field)
        else:
            # Check format of first value found
            if not _validate_field_format(field, values[0]):
                malformed_fields.append(field)

    computable = len(missing_fields) == 0 and len(malformed_fields) == 0

    return {
        "computable": computable,
        "missingFields": sorted(missing_fields),
        "malformedFields": sorted(malformed_fields),
    }


def _determine_achieved_level(layer_results: dict[str, Any]) -> str:
    """Determine the highest achieved CCF level from layer results."""
    if layer_results.get("CCF-3", {}).get("computable", False):
        return "CCF-3"
    elif layer_results.get("CCF-2", {}).get("computable", False):
        return "CCF-2"
    elif layer_results.get("CCF-1", {}).get("computable", False):
        return "CCF-1"
    return "CCF-0"


def _build_missing_data_qualifications(layer_results: dict[str, Any]) -> list[dict[str, Any]]:
    """Build missing data qualifications from layer results."""
    qualifications = []
    for level, result in layer_results.items():
        for field in result.get("missingFields", []):
            qualifications.append({
                "field": field,
                "layer": level,
                "qualification": "missing"
            })
        for field in result.get("malformedFields", []):
            qualifications.append({
                "field": field,
                "layer": level,
                "qualification": "malformed"
            })
    return qualifications


def validate_bom(bom: dict, level: str = "CCF-1", supplement: str | None = None) -> dict:
    """
    Validate a CycloneDX BOM against the Applied Quantum CBOM Profile.

    Args:
        bom: Parsed CycloneDX 1.6/1.7 JSON document (dict)
        level: Target CCF level ("CCF-1", "CCF-2", "CCF-3"; also accepts
            legacy identifiers "L1", "L2", "L3" as aliases), defaults to "CCF-1"
        supplement: Optional path to assessment supplement directory

    Returns:
        Conformance report dict with keys:
        - conformanceClaim: {achievedDataLevel}
        - layerResults: per-level results with computable, missingFields, malformedFields
        - missingDataQualifications: list of {field, layer, qualification}
        - validationErrors: list of validation errors

    Raises:
        ValueError: if bom is not valid JSON or missing required top-level keys
        TypeError: if bom is not a dict, level is not a string, or components
            / properties have invalid shapes
    """
    # Input validation
    if not isinstance(bom, dict):
        raise TypeError("bom must be a dict")
    if not isinstance(level, str):
        raise TypeError("level must be a string")

    # Map legacy level identifiers (L1/L2/L3) to canonical CCF levels
    normalized_level = _normalize_level(level)
    if normalized_level not in VALID_LEVELS:
        raise ValueError(f"Invalid level: {level}. Valid levels: {VALID_LEVELS}")

    # Handle completely empty BOM {} - spec edge case #1:
    # Return achievedDataLevel CCF-0 with missingFields populated, no ValueError
    if len(bom) == 0:
        all_properties = _extract_component_properties(bom)
        layer_results = {}
        for lvl in VALID_LEVELS:
            if lvl == "CCF-1":
                lvl_required = TIER_1_FIELDS
            elif lvl == "CCF-2":
                lvl_required = TIER_1_FIELDS | TIER_2_FIELDS
            else:
                lvl_required = TIER_1_FIELDS | TIER_2_FIELDS | TIER_3_FIELDS
            layer_results[lvl] = _build_layer_result(lvl, all_properties, lvl_required)
        achieved_level = _determine_achieved_level(layer_results)
        conformance_claim = {
            "achievedDataLevel": achieved_level,
            "targetDataLevel": normalized_level,
            "conformant": achieved_level == normalized_level
        }
        missing_qualifications = _build_missing_data_qualifications(layer_results)
        return {
            "conformanceClaim": conformance_claim,
            "layerResults": layer_results,
            "missingDataQualifications": missing_qualifications,
            "validationErrors": [],
        }

    # Validate top-level BOM structure
    if "components" not in bom:
        raise ValueError("BOM missing required 'components' key")
    if "specVersion" not in bom:
        raise ValueError("BOM missing required 'specVersion' key")
    if "bomFormat" not in bom:
        raise ValueError("BOM missing required 'bomFormat' key")

    # Validate components/properties shapes so malformed input raises a
    # clear TypeError instead of propagating an AttributeError downstream
    _validate_bom_structure(bom)

    # Extract all properties from all components
    all_properties = _extract_component_properties(bom)

    # Determine required fields up to target level
    required_fields = _required_fields_for_level(level)

    # Build layer results for all levels up to target
    layer_results = {}
    for lvl in VALID_LEVELS:
        if lvl == "CCF-1":
            lvl_required = TIER_1_FIELDS
        elif lvl == "CCF-2":
            lvl_required = TIER_1_FIELDS | TIER_2_FIELDS
        else:
            lvl_required = TIER_1_FIELDS | TIER_2_FIELDS | TIER_3_FIELDS

        layer_results[lvl] = _build_layer_result(lvl, all_properties, lvl_required)

    # Handle BOM with no components (empty components list) - spec edge case #2:
    # Return computable=True and achievedDataLevel CCF-1
    if bom.get("components") == []:
        layer_results["CCF-1"] = {
            "computable": True,
            "missingFields": [],
            "malformedFields": [],
        }

    # Determine achieved level
    achieved_level = _determine_achieved_level(layer_results)

    # Build missing data qualifications
    missing_qualifications = _build_missing_data_qualifications(layer_results)

    # Build conformance claim using normalized level for target comparison
    conformance_claim = {
        "achievedDataLevel": achieved_level,
        "targetDataLevel": normalized_level,
        "conformant": achieved_level == normalized_level
    }

    # Validation errors (empty for now, could be extended)
    validation_errors = []

    return {
        "conformanceClaim": conformance_claim,
        "layerResults": layer_results,
        "missingDataQualifications": missing_qualifications,
        "validationErrors": validation_errors,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for pqblocks-cbom-ccf.

    Usage:
        pqblocks-cbom-ccf validate --bom <file> --level <CCF-1|CCF-2|CCF-3>
            [--supplement <dir>] [--format json|text]

    Returns:
        Exit code 0 if validation passes, non-zero otherwise.
    """
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(
        prog="pqblocks-cbom-ccf",
        description="CCF CBOM Conformance Validator",
    )
    subparsers = parser.add_subparsers(dest="command")

    validate_parser = subparsers.add_parser(
        "validate", help="Validate a BOM against the CCF profile"
    )
    validate_parser.add_argument("--bom", required=True, help="Path to BOM JSON file")
    validate_parser.add_argument(
        "--level", default="CCF-1", help='Target CCF level (CCF-1, CCF-2, CCF-3)'
    )
    validate_parser.add_argument(
        "--supplement",
        default=None,
        help="Optional path to assessment supplement directory",
    )
    validate_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (default: json)",
    )

    args = parser.parse_args(argv)

    if args.command != "validate":
        parser.print_help(sys.stderr)
        return 2

    # Load BOM
    try:
        with open(args.bom) as f:
            bom = json.load(f)
    except FileNotFoundError:
        print(f"Error: BOM file not found: {args.bom}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: invalid JSON in BOM file: {e}", file=sys.stderr)
        return 1

    # Validate
    try:
        result = validate_bom(bom, level=args.level, supplement=args.supplement)
    except (TypeError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    # Output
    if args.format == "json":
        print(json.dumps(result, sort_keys=True))
    else:
        achieved = result["conformanceClaim"]["achievedDataLevel"]
        conformant = result["conformanceClaim"]["conformant"]
        print(f"Conformance level: {achieved} (target: {args.level})")
        print(f"Conformant: {'yes' if conformant else 'no'}")
        for lvl, lr in result["layerResults"].items():
            if lr["missingFields"] or lr["malformedFields"]:
                print(
                    f"  {lvl}: missing={lr['missingFields']}, "
                    f"malformed={lr['malformedFields']}"
                )

    return 0 if result["conformanceClaim"]["conformant"] else 1