"""
Unit tests for vehicle compatibility logic (pure Python, no DB required).

Tests check_vehicle_compatibility from both API route modules.
"""

import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.api.v1.stations import check_vehicle_compatibility as check_stations
from app.api.v1.vehicles import check_vehicle_compatibility as check_vehicles


def make_vehicle(
    ac_connector="Type 2",
    ac_max_power_kw=7.2,
    dc_connector="CCS2",
    dc_max_power_kw=50.0,
):
    return SimpleNamespace(
        ac_connector=ac_connector,
        ac_max_power_kw=ac_max_power_kw,
        dc_connector=dc_connector,
        dc_max_power_kw=dc_max_power_kw,
    )


def make_connector(
    normalised_connector_type="CCS2",
    power_type="DC",
    max_electric_power_kw=60.0,
):
    return SimpleNamespace(
        normalised_connector_type=normalised_connector_type,
        power_type=power_type,
        max_electric_power_kw=max_electric_power_kw,
    )


def make_station(connectors):
    """Make a fake station with one EVSE holding the given connectors."""
    if connectors is None:
        return SimpleNamespace(evses=[])
    evse = SimpleNamespace(connectors=connectors)
    return SimpleNamespace(evses=[evse])


class TestVehicleCompatibility(unittest.TestCase):
    """Tests for check_vehicle_compatibility (both implementations)."""

    def setUp(self):
        # Both route modules duplicate this logic; verify they stay in sync.
        self.implementations = [
            ("stations", check_stations),
            ("vehicles", check_vehicles),
        ]

    def test_compatible_dc(self):
        vehicle = make_vehicle()
        station = make_station([make_connector("CCS2", "DC", 60.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")
            self.assertIn("DC: CCS2", reason)

    def test_compatible_ac(self):
        vehicle = make_vehicle()
        station = make_station([make_connector("Type 2", "AC", 11.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")
            self.assertIn("AC: Type 2", reason)

    def test_compatible_dc_underpowered_vehicle_side(self):
        """Station CCS2 @ 30kW vs vehicle needing 50kW -> incompatible."""
        vehicle = make_vehicle(dc_max_power_kw=50.0)
        station = make_station([make_connector("CCS2", "DC", 30.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertFalse(compatible, f"{name} should be incompatible")
            self.assertIn("Incompatible", reason)

    def test_power_unknown_treated_compatible(self):
        """Connector with unknown power is given benefit of the doubt."""
        vehicle = make_vehicle()
        station = make_station([make_connector("CCS2", "DC", None)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")
            self.assertIn("power unknown", reason)

    def test_no_evse(self):
        vehicle = make_vehicle()
        station = make_station(None)
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertFalse(compatible)
            self.assertIn("No EVSE", reason)

    def test_no_matching_connector_type(self):
        vehicle = make_vehicle()
        station = make_station([make_connector("CHAdeMO", "DC", 50.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertFalse(compatible)
            self.assertIn("No matching connector type", reason)

    def test_power_type_mismatch_not_compatible(self):
        """GB/T AC connector must not satisfy a GB/T DC vehicle condition."""
        vehicle = make_vehicle(
            ac_connector=None, ac_max_power_kw=None,
            dc_connector="GB/T", dc_max_power_kw=50.0,
        )
        # A GB/T connector labelled AC: connector-type matches but power_type doesn't
        station = make_station([make_connector("GB/T", "AC", 11.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertFalse(compatible, f"{name} should not match AC GB/T for DC vehicle")

    def test_ac_underpowered_station_side(self):
        """Station Type 2 @ 3.3kW vs vehicle needing 7.2kW AC -> incompatible."""
        vehicle = make_vehicle(dc_connector=None, dc_max_power_kw=None, ac_max_power_kw=7.2)
        station = make_station([make_connector("Type 2", "AC", 3.3)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertFalse(compatible, f"{name} should be incompatible")

    def test_ac_exact_power_is_compatible(self):
        """Boundary: station power == vehicle requirement -> compatible."""
        vehicle = make_vehicle(dc_connector=None, dc_max_power_kw=None, ac_max_power_kw=7.2)
        station = make_station([make_connector("Type 2", "AC", 7.2)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")

    def test_compatible_with_multiple_connectors(self):
        """Station with AC + DC connectors, vehicle matches DC."""
        vehicle = make_vehicle()
        station = make_station([
            make_connector("Type 2", "AC", 3.3),   # underpowered AC
            make_connector("CCS2", "DC", 100.0),   # good DC
        ])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")
            self.assertIn("DC: CCS2", reason)

    def test_case_insensitive_matching(self):
        vehicle = make_vehicle()
        station = make_station([make_connector("ccs2", "DC", 60.0)])
        for name, fn in self.implementations:
            compatible, reason = fn(vehicle, station)
            self.assertTrue(compatible, f"{name}: {reason}")


if __name__ == "__main__":
    unittest.main()