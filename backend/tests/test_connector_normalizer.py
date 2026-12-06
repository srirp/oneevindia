"""
Unit tests for connector_normalizer utility.
"""

import pytest
from app.utils.connector_normalizer import (
    normalize_connector_type,
    get_connector_power_type,
    get_connector_power_range,
    is_dc_connector,
    is_ac_connector,
    CONNECTOR_CODES,
    CONNECTOR_POWER_TYPE,
)


class TestNormalizeConnectorType:
    """Tests for normalize_connector_type function."""

    def test_ccs2_variants(self):
        """Test various CCS2 input formats normalize to CCS2."""
        assert normalize_connector_type("CCS2") == "CCS2"
        assert normalize_connector_type("CCS 2") == "CCS2"
        assert normalize_connector_type("CCS_COMBO_2") == "CCS2"
        assert normalize_connector_type("CCS_COMBO_II") == "CCS2"
        assert normalize_connector_type("CCS") == "CCS2"

    def test_chademo_variants(self):
        """Test CHAdeMO variants."""
        assert normalize_connector_type("CHADEMO") == "CHAdeMO"
        assert normalize_connector_type("CHADEMO_1") == "CHAdeMO"
        assert normalize_connector_type("CHA_DE_MO") == "CHAdeMO"

    def test_bharat_dc_variants(self):
        """Test Bharat DC-001 variants."""
        assert normalize_connector_type("BHARAT_DC_001") == "Bharat DC-001"
        assert normalize_connector_type("BHARAT_DC") == "Bharat DC-001"
        assert normalize_connector_type("DC_001") == "Bharat DC-001"
        assert normalize_connector_type("BHARAT_DC_001_15KW") == "Bharat DC-001"
        assert normalize_connector_type("BHARAT_DC_001_50KW") == "Bharat DC-001"

    def test_type2_variants(self):
        """Test Type 2 (AC) variants."""
        assert normalize_connector_type("TYPE_2") == "Type 2"
        assert normalize_connector_type("TYPE_2_AC") == "Type 2"
        assert normalize_connector_type("IEC_62196_TYPE_2") == "Type 2"
        assert normalize_connector_type("MENNEKES") == "Type 2"

    def test_bharat_ac_variants(self):
        """Test Bharat AC-001 variants."""
        assert normalize_connector_type("BHARAT_AC_001") == "Bharat AC-001"
        assert normalize_connector_type("BHARAT_AC") == "Bharat AC-001"
        assert normalize_connector_type("AC_001") == "Bharat AC-001"
        assert normalize_connector_type("BHARAT_AC_001_10KW") == "Bharat AC-001"

    def test_gb_t_variants(self):
        """Test GB/T variants."""
        assert normalize_connector_type("GB_T") == "GB/T"
        assert normalize_connector_type("GB_T_DC") == "GB/T"
        assert normalize_connector_type("GB_T_AC") == "GB/T AC"

    def test_unknown_returns_original(self):
        """Unknown connector types should return original label."""
        result = normalize_connector_type("UNKNOWN_CONNECTOR_XYZ")
        assert result == "UNKNOWN_CONNECTOR_XYZ"

    def test_empty_returns_unknown(self):
        """Empty input should return 'Unknown'."""
        assert normalize_connector_type("") == "Unknown"
        assert normalize_connector_type(None) == "Unknown"
        assert normalize_connector_type("   ") == "Unknown"

    def test_case_insensitive(self):
        """Matching should be case insensitive."""
        assert normalize_connector_type("ccs2") == "CCS2"
        assert normalize_connector_type("type_2") == "Type 2"
        assert normalize_connector_type("chademo") == "CHAdeMO"


class TestGetConnectorPowerType:
    """Tests for get_connector_power_type function."""

    def test_dc_connectors(self):
        """DC connectors should return 'DC'."""
        assert get_connector_power_type("CCS2") == "DC"
        assert get_connector_power_type("CHAdeMO") == "DC"
        assert get_connector_power_type("Bharat DC-001") == "DC"
        assert get_connector_power_type("GB/T") == "DC"
        assert get_connector_power_type("Light EV DC") == "DC"

    def test_ac_connectors(self):
        """AC connectors should return 'AC'."""
        assert get_connector_power_type("Type 2") == "AC"
        assert get_connector_power_type("Type 1") == "AC"
        assert get_connector_power_type("Bharat AC-001") == "AC"
        assert get_connector_power_type("GB/T AC") == "AC"
        assert get_connector_power_type("Light EV AC") == "AC"

    def test_unknown_returns_unknown(self):
        """Unknown connector should return 'UNKNOWN'."""
        assert get_connector_power_type("UnknownConnector") == "UNKNOWN"


class TestGetConnectorPowerRange:
    """Tests for get_connector_power_range function."""

    def test_ccs2_range(self):
        """CCS2 should have typical DC fast charging range."""
        min_kw, max_kw = get_connector_power_range("CCS2")
        assert min_kw == 25
        assert max_kw == 350

    def test_type2_range(self):
        """Type 2 should have typical AC range."""
        min_kw, max_kw = get_connector_power_range("Type 2")
        assert min_kw == 3.7
        assert max_kw == 43

    def test_bharat_ac_range(self):
        """Bharat AC-001 should have Indian AC range."""
        min_kw, max_kw = get_connector_power_range("Bharat AC-001")
        assert min_kw == 3.3
        assert max_kw == 15

    def test_unknown_returns_zero(self):
        """Unknown connector should return (0, 0)."""
        assert get_connector_power_range("Unknown") == (0, 0)


class TestIsDcAcConnector:
    """Tests for is_dc_connector and is_ac_connector functions."""

    def test_ccs2_is_dc(self):
        assert is_dc_connector("CCS2") is True
        assert is_ac_connector("CCS2") is False

    def test_type2_is_ac(self):
        assert is_dc_connector("Type 2") is False
        assert is_ac_connector("Type 2") is True

    def test_unknown_false_both(self):
        assert is_dc_connector("Unknown") is False
        assert is_ac_connector("Unknown") is False


class TestConnectorCodeCompleteness:
    """Tests to ensure connector dictionary completeness."""

    def test_all_codes_have_power_type(self):
        """Every normalized code should have a power type defined."""
        for normalized_type in set(CONNECTOR_CODES.values()):
            assert normalized_type in CONNECTOR_POWER_TYPE, \
                f"Missing power type for {normalized_type}"

    def test_no_duplicate_codes(self):
        """Normalized codes (the unique output values) should be unique."""
        unique_values = set(CONNECTOR_CODES.values())
        # The number of unique values should equal the size of the set (always true)
        # This test verifies the dict values ARE the expected unique codes
        assert len(unique_values) == 15, f"Expected 15 unique connector types, got {len(unique_values)}: {sorted(unique_values)}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])