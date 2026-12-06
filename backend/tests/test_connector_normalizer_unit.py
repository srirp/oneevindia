"""
Test runner for connector_normalizer using standard library unittest.
Requires zero external dependencies.
"""

import os
import sys
import unittest

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils.connector_normalizer import (
    normalize_connector_type,
    get_connector_power_type,
    get_connector_power_range,
    is_dc_connector,
    is_ac_connector,
    CONNECTOR_CODES,
    CONNECTOR_POWER_TYPE,
)


class TestNormalizeConnectorType(unittest.TestCase):
    def test_ccs2_variants(self):
        self.assertEqual(normalize_connector_type("CCS2"), "CCS2")
        self.assertEqual(normalize_connector_type("CCS 2"), "CCS2")
        self.assertEqual(normalize_connector_type("CCS_COMBO_2"), "CCS2")
        self.assertEqual(normalize_connector_type("CCS_COMBO_II"), "CCS2")
        self.assertEqual(normalize_connector_type("CCS"), "CCS2")

    def test_chademo_variants(self):
        self.assertEqual(normalize_connector_type("CHADEMO"), "CHAdeMO")
        self.assertEqual(normalize_connector_type("CHADEMO_1"), "CHAdeMO")
        self.assertEqual(normalize_connector_type("CHA_DE_MO"), "CHAdeMO")

    def test_bharat_dc_variants(self):
        self.assertEqual(normalize_connector_type("BHARAT_DC_001"), "Bharat DC-001")
        self.assertEqual(normalize_connector_type("BHARAT_DC"), "Bharat DC-001")
        self.assertEqual(normalize_connector_type("DC_001"), "Bharat DC-001")
        self.assertEqual(normalize_connector_type("BHARAT_DC_001_15KW"), "Bharat DC-001")
        self.assertEqual(normalize_connector_type("BHARAT_DC_001_50KW"), "Bharat DC-001")

    def test_type2_variants(self):
        self.assertEqual(normalize_connector_type("TYPE_2"), "Type 2")
        self.assertEqual(normalize_connector_type("TYPE_2_AC"), "Type 2")
        self.assertEqual(normalize_connector_type("IEC_62196_TYPE_2"), "Type 2")
        self.assertEqual(normalize_connector_type("MENNEKES"), "Type 2")

    def test_bharat_ac_variants(self):
        self.assertEqual(normalize_connector_type("BHARAT_AC_001"), "Bharat AC-001")
        self.assertEqual(normalize_connector_type("BHARAT_AC"), "Bharat AC-001")
        self.assertEqual(normalize_connector_type("AC_001"), "Bharat AC-001")
        self.assertEqual(normalize_connector_type("BHARAT_AC_001_10KW"), "Bharat AC-001")

    def test_gb_t_variants(self):
        self.assertEqual(normalize_connector_type("GB_T"), "GB/T")
        self.assertEqual(normalize_connector_type("GB_T_DC"), "GB/T")
        self.assertEqual(normalize_connector_type("GB_T_AC"), "GB/T AC")

    def test_unknown_returns_original(self):
        self.assertEqual(normalize_connector_type("UNKNOWN_CONNECTOR_XYZ"), "UNKNOWN_CONNECTOR_XYZ")

    def test_empty_returns_unknown(self):
        self.assertEqual(normalize_connector_type(""), "Unknown")
        self.assertEqual(normalize_connector_type(None), "Unknown")
        self.assertEqual(normalize_connector_type("   "), "Unknown")

    def test_case_insensitive(self):
        self.assertEqual(normalize_connector_type("ccs2"), "CCS2")
        self.assertEqual(normalize_connector_type("type_2"), "Type 2")
        self.assertEqual(normalize_connector_type("chademo"), "CHAdeMO")


class TestGetConnectorPowerType(unittest.TestCase):
    def test_dc_connectors(self):
        self.assertEqual(get_connector_power_type("CCS2"), "DC")
        self.assertEqual(get_connector_power_type("CHAdeMO"), "DC")
        self.assertEqual(get_connector_power_type("Bharat DC-001"), "DC")
        self.assertEqual(get_connector_power_type("GB/T"), "DC")
        self.assertEqual(get_connector_power_type("Light EV DC"), "DC")

    def test_ac_connectors(self):
        self.assertEqual(get_connector_power_type("Type 2"), "AC")
        self.assertEqual(get_connector_power_type("Type 1"), "AC")
        self.assertEqual(get_connector_power_type("Bharat AC-001"), "AC")
        self.assertEqual(get_connector_power_type("GB/T AC"), "AC")
        self.assertEqual(get_connector_power_type("Light EV AC"), "AC")

    def test_unknown_returns_unknown(self):
        self.assertEqual(get_connector_power_type("UnknownConnector"), "UNKNOWN")


class TestGetConnectorPowerRange(unittest.TestCase):
    def test_ccs2_range(self):
        min_kw, max_kw = get_connector_power_range("CCS2")
        self.assertEqual(min_kw, 25)
        self.assertEqual(max_kw, 350)

    def test_type2_range(self):
        min_kw, max_kw = get_connector_power_range("Type 2")
        self.assertEqual(min_kw, 3.7)
        self.assertEqual(max_kw, 43)

    def test_bharat_ac_range(self):
        min_kw, max_kw = get_connector_power_range("Bharat AC-001")
        self.assertEqual(min_kw, 3.3)
        self.assertEqual(max_kw, 15)

    def test_unknown_returns_zero(self):
        self.assertEqual(get_connector_power_range("Unknown"), (0, 0))


class TestIsDcAcConnector(unittest.TestCase):
    def test_ccs2_is_dc(self):
        self.assertTrue(is_dc_connector("CCS2"))
        self.assertFalse(is_ac_connector("CCS2"))

    def test_type2_is_ac(self):
        self.assertFalse(is_dc_connector("Type 2"))
        self.assertTrue(is_ac_connector("Type 2"))

    def test_unknown_false_both(self):
        self.assertFalse(is_dc_connector("Unknown"))
        self.assertFalse(is_ac_connector("Unknown"))


class TestConnectorCodeCompleteness(unittest.TestCase):
    def test_all_codes_have_power_type(self):
        for normalized_type in set(CONNECTOR_CODES.values()):
            self.assertIn(
                normalized_type,
                CONNECTOR_POWER_TYPE,
                f"Missing power type for {normalized_type}"
            )


if __name__ == "__main__":
    unittest.main()