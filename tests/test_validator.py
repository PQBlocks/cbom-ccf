"""Tests for pqblocks_cbom_ccf - Slice S1: Core validate_bom function."""

import json
import pytest
from pqblocks_cbom_ccf import validate_bom


class TestMinimalCCF1:
    """Slice S1: Validate a minimal CCF-1 BOM."""

    def test_minimal_ccf1(self):
        """Test minimal CCF-1 BOM validation."""
        with open("golden-vectors/ccf-l1-base.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="CCF-1")

        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-1"
        assert result["layerResults"]["CCF-1"]["computable"] is True
        assert result["layerResults"]["CCF-1"]["missingFields"] == []
        assert result["layerResults"]["CCF-1"]["malformedFields"] == []
        assert result["conformanceClaim"]["conformant"] is True


class TestInputValidation:
    """Edge cases from the spec: input validation."""

    def test_empty_bom(self):
        """Edge case 1: Empty BOM {}."""
        result = validate_bom({}, level="CCF-1")

        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-0"
        assert (
            "appliedquantum:pqc:vulnerabilityStatus"
            in result["layerResults"]["CCF-1"]["missingFields"]
        )
        assert (
            "appliedquantum:conc:serviceRef"
            in result["layerResults"]["CCF-1"]["missingFields"]
        )
        assert (
            "appliedquantum:conc:evidenceTier"
            in result["layerResults"]["CCF-1"]["missingFields"]
        )
        assert (
            "pki:trustAnchorRef" in result["layerResults"]["CCF-1"]["missingFields"]
        )
        assert result["conformanceClaim"]["conformant"] is False

    def test_malformed_json(self):
        """Edge case 3: Malformed JSON string."""
        with pytest.raises(TypeError, match="bom must be a dict"):
            validate_bom("not json", level="CCF-1")

    def test_none_input(self):
        """Edge case 4: bom is None."""
        with pytest.raises(TypeError, match="bom must be a dict"):
            validate_bom(None, level="CCF-1")

    def test_string_input(self):
        """Edge case 5: bom is string not JSON."""
        with pytest.raises(TypeError, match="bom must be a dict"):
            validate_bom("{}", level="CCF-1")

    def test_invalid_level(self):
        """Invalid level string."""
        with pytest.raises(ValueError, match="Invalid level"):
            validate_bom({"components": []}, level="CCF-4")

    def test_non_string_level(self):
        """Non-string level."""
        with pytest.raises(TypeError, match="level must be a string"):
            validate_bom({"components": []}, level=1)

    def test_missing_components_key(self):
        """BOM missing components key."""
        with pytest.raises(ValueError, match="missing required 'components' key"):
            validate_bom({"specVersion": "1.7", "bomFormat": "CycloneDX 1.7"}, level="CCF-1")

    def test_missing_specversion_key(self):
        """BOM missing specVersion key."""
        with pytest.raises(ValueError, match="missing required 'specVersion' key"):
            validate_bom({"components": [], "bomFormat": "CycloneDX 1.7"}, level="CCF-1")

    def test_missing_bomformat_key(self):
        """BOM missing bomFormat key."""
        with pytest.raises(ValueError, match="missing required 'bomFormat' key"):
            validate_bom({"components": [], "specVersion": "1.7"}, level="CCF-1")


class TestNoComponents:
    """Edge case 2: BOM with no components."""

    def test_no_components(self):
        """BOM with empty components list."""
        bom = {"components": [], "specVersion": "1.7", "bomFormat": "CycloneDX 1.7"}
        result = validate_bom(bom, level="CCF-1")

        assert result["layerResults"]["CCF-1"]["computable"] is True
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-1"


class TestCCF3CompletenessAndFailures:
    """End-to-end CCF-3 conformance scenarios using reference fixtures.

    Asserts: (a) l3-complete exits 0 with zero missingFields, (b) l3-missing-field
    exits 1 with exactly one CCF-3 required field in missingFields, (c) l3-malformed
    exits 1 with the malformed field in malformedFields.
    """

    FIXTURES_DIR = "tests/fixtures"

    def test_ccf3_complete_exits_zero(self):
        """(a) l3-complete.json at CCF-3: conformant, zero missingFields."""
        with open(f"{self.FIXTURES_DIR}/l3-complete.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="CCF-3")

        assert result["conformanceClaim"]["conformant"] is True
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-3"
        assert result["layerResults"]["CCF-3"]["missingFields"] == []
        assert result["layerResults"]["CCF-3"]["malformedFields"] == []

    def test_ccf3_missing_field_exits_one(self):
        """(b) l3-missing-field.json at CCF-3: non-conformant, exactly one missing field."""
        with open(f"{self.FIXTURES_DIR}/l3-missing-field.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="CCF-3")

        assert result["conformanceClaim"]["conformant"] is False
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-2"
        # CCF-2 layer must be computable (relationshipRef present), CCF-3 must
        # be non-computable with exactly one CCF-3 required missing field.
        assert result["layerResults"]["CCF-2"]["computable"] is True
        assert result["layerResults"]["CCF-2"]["missingFields"] == []
        missing = result["layerResults"]["CCF-3"]["missingFields"]
        assert len(missing) == 1
        assert missing[0] == "appliedquantum:conc:coverageDenominator"

    def test_ccf3_malformed_exits_one(self):
        """(c) l3-malformed.json at CCF-3: non-conformant, malformed field listed."""
        with open(f"{self.FIXTURES_DIR}/l3-malformed.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="CCF-3")

        assert result["conformanceClaim"]["conformant"] is False
        assert "appliedquantum:pqc:observationWindow" in result["layerResults"]["CCF-3"]["malformedFields"]

    def test_ccf3_zero_coverage_denominator_is_malformed(self):
        """A zero coverageDenominator must be reported as malformed, not valid."""
        with open(f"{self.FIXTURES_DIR}/l3-complete.json") as f:
            bom = json.load(f)

        for prop in bom["components"][0]["properties"]:
            if prop["name"] == "appliedquantum:conc:coverageDenominator":
                prop["value"] = 0

        result = validate_bom(bom, level="CCF-3")

        assert result["conformanceClaim"]["conformant"] is False
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-2"
        assert result["layerResults"]["CCF-3"]["computable"] is False
        assert "appliedquantum:conc:coverageDenominator" in result["layerResults"]["CCF-3"]["malformedFields"]
        assert {
            "field": "appliedquantum:conc:coverageDenominator",
            "layer": "CCF-3",
            "qualification": "malformed",
        } in result["missingDataQualifications"]

    def test_ccf3_negative_coverage_denominator_is_malformed(self):
        """A negative coverageDenominator must be reported as malformed."""
        with open(f"{self.FIXTURES_DIR}/l3-complete.json") as f:
            bom = json.load(f)

        for prop in bom["components"][0]["properties"]:
            if prop["name"] == "appliedquantum:conc:coverageDenominator":
                prop["value"] = -10

        result = validate_bom(bom, level="CCF-3")

        assert result["conformanceClaim"]["conformant"] is False
        assert result["layerResults"]["CCF-3"]["computable"] is False
        assert "appliedquantum:conc:coverageDenominator" in result["layerResults"]["CCF-3"]["malformedFields"]


class TestCCF2Level:
    """CCF-2 level validation — covers _required_fields_for_level CCF-2 branch (validator.py:41)."""

    def test_ccf2_extended_golden_vector(self):
        """ccf-l2-extended.json at CCF-2 should be fully computable."""
        with open("golden-vectors/ccf-l2-extended.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="CCF-2")

        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-2"
        assert result["layerResults"]["CCF-2"]["computable"] is True
        assert result["layerResults"]["CCF-2"]["missingFields"] == []
        assert result["layerResults"]["CCF-2"]["malformedFields"] == []
        assert result["conformanceClaim"]["conformant"] is True


class TestValidatorPrivateHelpers:
    """Coverage for private helper functions (validator.py:45, 50-52, 82, 123)."""

    def test_required_fields_for_level_ccf2(self):
        from pqblocks_cbom_ccf.validator import _required_fields_for_level, TIER_1_FIELDS, TIER_2_FIELDS

        fields = _required_fields_for_level("CCF-2")
        assert fields == TIER_1_FIELDS | TIER_2_FIELDS

    def test_required_fields_for_level_invalid_raises(self):
        from pqblocks_cbom_ccf.validator import _required_fields_for_level

        with pytest.raises(ValueError, match="Invalid level"):
            _required_fields_for_level("CCF-4")

    def test_get_tier_3_fields_ccf3(self):
        from pqblocks_cbom_ccf.validator import _get_tier_3_fields, TIER_3_FIELDS

        assert _get_tier_3_fields("CCF-3") == TIER_3_FIELDS

    def test_get_tier_3_fields_not_ccf3(self):
        from pqblocks_cbom_ccf.validator import _get_tier_3_fields

        assert _get_tier_3_fields("CCF-1") == set()

    def test_is_valid_iso8601_duration_invalid(self):
        from pqblocks_cbom_ccf.validator import _is_valid_iso8601_duration

        assert _is_valid_iso8601_duration("NOT-A-DUR") is False
        assert _is_valid_iso8601_duration("") is False

    def test_is_valid_iso8601_duration_non_string(self):
        from pqblocks_cbom_ccf.validator import _is_valid_iso8601_duration

        # Line 82: non-string values return False
        assert _is_valid_iso8601_duration(123) is False
        assert _is_valid_iso8601_duration(None) is False
        assert _is_valid_iso8601_duration(["P1D"]) is False

    def test_validate_field_format_unknown_field(self):
        from pqblocks_cbom_ccf.validator import _validate_field_format

        assert _validate_field_format("unknown:field", "anything") is True


class TestMalformedComponents:
    """List validation for components and properties must raise TypeError
    with a clear message instead of letting AttributeError propagate.
    """

    def test_components_string_raises_type_error(self):
        """components must be a list; a string must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": "not-a-list",
        }
        with pytest.raises(TypeError, match="components"):
            validate_bom(bom, level="CCF-1")

    def test_component_properties_string_raises_type_error(self):
        """A component's properties must be a list; a string must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [{"name": "x", "properties": "not-a-list"}],
        }
        with pytest.raises(TypeError, match="properties"):
            validate_bom(bom, level="CCF-1")

    def test_component_properties_non_dict_entry_raises_type_error(self):
        """A component's properties must be a list of dicts; a list of
        strings must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [{"name": "x", "properties": ["not-a-dict"]}],
        }
        with pytest.raises(TypeError, match="properties"):
            validate_bom(bom, level="CCF-1")


class TestPropertyNameTypeCheck:
    """property.name as non-string (int, None, list) must raise TypeError
    with a clear message instead of letting AttributeError propagate from
    _normalize_property_name().
    """

    def test_property_name_integer_raises_type_error(self):
        """property.name must be a string; an integer must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [{"properties": [{"name": 123, "value": "x"}]}],
        }
        with pytest.raises(TypeError, match="name"):
            validate_bom(bom, level="CCF-1")

    def test_property_name_none_raises_type_error(self):
        """property.name must be a string; None must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [{"properties": [{"name": None, "value": "x"}]}],
        }
        with pytest.raises(TypeError, match="name"):
            validate_bom(bom, level="CCF-1")

    def test_property_name_list_raises_type_error(self):
        """property.name must be a string; a list must raise TypeError."""
        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [{"properties": [{"name": ["a"], "value": "x"}]}],
        }
        with pytest.raises(TypeError, match="name"):
            validate_bom(bom, level="CCF-1")


class TestLegacyLevelIdentifiers:
    """Legacy level identifiers L1/L2/L3 map to canonical CCF-1/CCF-2/CCF-3."""

    def test_validate_bom_accepts_legacy_l3(self):
        """validate_bom(bom, level='L3') must behave as level='CCF-3'."""
        with open("tests/fixtures/l3-complete.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="L3")

        assert result["conformanceClaim"]["conformant"] is True
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-3"
        assert result["layerResults"]["CCF-3"]["missingFields"] == []
        assert result["layerResults"]["CCF-3"]["malformedFields"] == []

    def test_validate_bom_accepts_legacy_l1(self):
        """validate_bom(bom, level='L1') must behave as level='CCF-1'."""
        with open("golden-vectors/ccf-l1-base.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="L1")

        assert result["conformanceClaim"]["conformant"] is True
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-1"

    def test_validate_bom_accepts_legacy_l2(self):
        """validate_bom(bom, level='L2') must behave as level='CCF-2'."""
        with open("golden-vectors/ccf-l2-extended.json") as f:
            bom = json.load(f)

        result = validate_bom(bom, level="L2")

        assert result["conformanceClaim"]["conformant"] is True
        assert result["conformanceClaim"]["achievedDataLevel"] == "CCF-2"


class TestCLIMain:
    """Coverage for CLI main() function (validator.py:304-372)."""

    def test_cli_valid_ccf1_exits_zero(self, tmp_path):
        from pqblocks_cbom_ccf.validator import main

        with open("golden-vectors/ccf-l1-base.json") as f:
            bom = json.load(f)

        bom_file = tmp_path / "bom.json"
        bom_file.write_text(json.dumps(bom))

        rc = main(["validate", "--bom", str(bom_file), "--level", "CCF-1"])
        assert rc == 0

    def test_cli_valid_ccf3_exits_zero(self, tmp_path):
        from pqblocks_cbom_ccf.validator import main

        with open("tests/fixtures/l3-complete.json") as f:
            bom = json.load(f)

        bom_file = tmp_path / "bom.json"
        bom_file.write_text(json.dumps(bom))

        rc = main(["validate", "--bom", str(bom_file), "--level", "CCF-3"])
        assert rc == 0

    def test_cli_file_not_found_exits_one(self):
        from pqblocks_cbom_ccf.validator import main

        rc = main(["validate", "--bom", "/nonexistent/file.json", "--level", "CCF-1"])
        assert rc == 1

    def test_cli_invalid_json_exits_one(self, tmp_path):
        from pqblocks_cbom_ccf.validator import main

        bom_file = tmp_path / "bad.json"
        bom_file.write_text("not valid json{{{")

        rc = main(["validate", "--bom", str(bom_file), "--level", "CCF-1"])
        assert rc == 1

    def test_cli_invalid_level_exits_one(self, tmp_path):
        from pqblocks_cbom_ccf.validator import main

        bom_file = tmp_path / "bom.json"
        bom_file.write_text(json.dumps({"bomFormat": "CycloneDX 1.7", "specVersion": "1.7", "components": []}))

        rc = main(["validate", "--bom", str(bom_file), "--level", "CCF-9"])
        assert rc == 1

    def test_cli_text_format(self, tmp_path):
        from pqblocks_cbom_ccf.validator import main

        bom = {
            "bomFormat": "CycloneDX 1.7",
            "specVersion": "1.7",
            "components": [],
        }
        bom_file = tmp_path / "bom.json"
        bom_file.write_text(json.dumps(bom))

        rc = main(["validate", "--bom", str(bom_file), "--level", "CCF-1", "--format", "text"])
        assert rc == 0

    def test_cli_no_subcommand_exits_cleanly(self, capsys):
        from pqblocks_cbom_ccf.validator import main

        rc = main([])
        assert rc == 2
        captured = capsys.readouterr()
        assert "usage:" in captured.err.lower() or "usage:" in captured.out.lower()

    def test_cli_nonconformant_exits_one(self, tmp_path):
        from pqblocks_cbom_ccf.cli import main as cli_main

        with open("tests/fixtures/l3-missing-field.json") as f:
            bom = json.load(f)

        bom_file = tmp_path / "bom.json"
        bom_file.write_text(json.dumps(bom))

        rc = cli_main(["validate", "--bom", str(bom_file), "--level", "CCF-3", "--format", "text"])
        assert rc == 1

    def test_cli_module_invocation(self):
        import subprocess
        import sys

        proc = subprocess.run(
            [sys.executable, "-m", "pqblocks_cbom_ccf", "validate", "--bom", "golden-vectors/ccf-l1-base.json", "--level", "CCF-1"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0
        out = json.loads(proc.stdout)
        assert out["conformanceClaim"]["achievedDataLevel"] == "CCF-1"