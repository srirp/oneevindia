"""
Seed Indian Electric Vehicles Master Dataset.

Populates the `vehicles` table with specifications for popular Indian EVs across categories
(Cars, Two-wheelers, Commercial vehicles).
"""

import os
import sys
from datetime import datetime
from sqlalchemy.orm import Session

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine, Base
from app.models.vehicle import Vehicle

INDIAN_EV_MASTER_DATA = [
    # --- Cars / Passenger Vehicles ---
    {
        "manufacturer": "Tata Motors",
        "model": "Nexon EV",
        "model_year": 2024,
        "variant": "Medium Range (MR)",
        "vehicle_category": "car",
        "battery_capacity_kwh": 30.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 3.3,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 30.0,
        "specification_source_url": "https://ev.tatamotors.com/nexon/ev.html",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Tata Motors",
        "model": "Nexon EV",
        "model_year": 2024,
        "variant": "Long Range (LR)",
        "vehicle_category": "car",
        "battery_capacity_kwh": 40.5,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.2,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 50.0,
        "specification_source_url": "https://ev.tatamotors.com/nexon/ev.html",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Tata Motors",
        "model": "Punch EV",
        "model_year": 2024,
        "variant": "Long Range",
        "vehicle_category": "car",
        "battery_capacity_kwh": 35.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.2,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 50.0,
        "specification_source_url": "https://ev.tatamotors.com/punch/ev.html",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Tata Motors",
        "model": "Tiago EV",
        "model_year": 2024,
        "variant": "Long Range",
        "vehicle_category": "car",
        "battery_capacity_kwh": 24.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.2,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 25.0,
        "specification_source_url": "https://ev.tatamotors.com/tiago/ev.html",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Tata Motors",
        "model": "Curvv EV",
        "model_year": 2024,
        "variant": "55 kWh",
        "vehicle_category": "car",
        "battery_capacity_kwh": 55.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.2,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 70.0,
        "specification_source_url": "https://ev.tatamotors.com/curvv/ev.html",
        "verified_at": datetime(2024, 8, 1)
    },
    {
        "manufacturer": "MG Motor",
        "model": "Windsor EV",
        "model_year": 2024,
        "variant": "38 kWh",
        "vehicle_category": "car",
        "battery_capacity_kwh": 38.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.4,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 45.0,
        "specification_source_url": "https://www.mgmotor.co.in/vehicles/windsor-ev",
        "verified_at": datetime(2024, 9, 1)
    },
    {
        "manufacturer": "MG Motor",
        "model": "ZS EV",
        "model_year": 2024,
        "variant": "Exclusive Plus",
        "vehicle_category": "car",
        "battery_capacity_kwh": 50.3,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.4,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 50.0,
        "specification_source_url": "https://www.mgmotor.co.in/vehicles/zsev",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "MG Motor",
        "model": "Comet EV",
        "model_year": 2024,
        "variant": "Fast Charge",
        "vehicle_category": "car",
        "battery_capacity_kwh": 17.3,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.4,
        "dc_connector": None,
        "dc_max_power_kw": None,
        "specification_source_url": "https://www.mgmotor.co.in/vehicles/comet-ev",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Mahindra",
        "model": "XUV400 EV",
        "model_year": 2024,
        "variant": "EL Pro (39.4 kWh)",
        "vehicle_category": "car",
        "battery_capacity_kwh": 39.4,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.2,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 50.0,
        "specification_source_url": "https://mahindraelectricautomobile.com/xuv400",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Mahindra",
        "model": "XEV 9e",
        "model_year": 2025,
        "variant": "79 kWh",
        "vehicle_category": "car",
        "battery_capacity_kwh": 79.0,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 11.0,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 175.0,
        "specification_source_url": "https://mahindraelectricautomobile.com/xev9e",
        "verified_at": datetime(2024, 11, 1)
    },
    {
        "manufacturer": "Hyundai",
        "model": "Ioniq 5",
        "model_year": 2024,
        "variant": "RWD",
        "vehicle_category": "car",
        "battery_capacity_kwh": 72.6,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 11.0,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 240.0,
        "specification_source_url": "https://www.hyundai.com/in/en/find-a-car/ioniq-5/highlights",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "BYD",
        "model": "Atto 3",
        "model_year": 2024,
        "variant": "Extended Range",
        "vehicle_category": "car",
        "battery_capacity_kwh": 60.48,
        "ac_connector": "Type 2",
        "ac_max_power_kw": 7.0,
        "dc_connector": "CCS2",
        "dc_max_power_kw": 80.0,
        "specification_source_url": "https://www.bydauto.in/atto3",
        "verified_at": datetime(2024, 6, 1)
    },

    # --- Two-Wheelers ---
    {
        "manufacturer": "Ather Energy",
        "model": "450X",
        "model_year": 2024,
        "variant": "3.7 kWh",
        "vehicle_category": "two_wheeler",
        "battery_capacity_kwh": 3.7,
        "ac_connector": "Light EV AC",
        "ac_max_power_kw": 0.8,
        "dc_connector": "Light EV DC",
        "dc_max_power_kw": 3.3,
        "specification_source_url": "https://www.atherenergy.com/450x",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "Ola Electric",
        "model": "S1 Pro",
        "model_year": 2024,
        "variant": "Gen 2",
        "vehicle_category": "two_wheeler",
        "battery_capacity_kwh": 4.0,
        "ac_connector": "Light EV AC",
        "ac_max_power_kw": 0.75,
        "dc_connector": "Light EV DC",
        "dc_max_power_kw": 3.0,
        "specification_source_url": "https://olaelectric.com/s1-pro",
        "verified_at": datetime(2024, 6, 1)
    },
    {
        "manufacturer": "TVS",
        "model": "iQube",
        "model_year": 2024,
        "variant": "ST (5.1 kWh)",
        "vehicle_category": "two_wheeler",
        "battery_capacity_kwh": 5.1,
        "ac_connector": "Light EV AC",
        "ac_max_power_kw": 0.95,
        "dc_connector": None,
        "dc_max_power_kw": None,
        "specification_source_url": "https://www.tvsmotor.com/iqube",
        "verified_at": datetime(2024, 6, 1)
    }
]


def seed_vehicles():
    """Seed the vehicles table with master data."""
    print("Seeding vehicle master database...")
    db = SessionLocal()
    try:
        created_count = 0
        updated_count = 0

        for v_data in INDIAN_EV_MASTER_DATA:
            existing = db.query(Vehicle).filter(
                Vehicle.manufacturer == v_data["manufacturer"],
                Vehicle.model == v_data["model"],
                Vehicle.variant == v_data["variant"]
            ).first()

            if existing:
                for key, val in v_data.items():
                    setattr(existing, key, val)
                updated_count += 1
            else:
                vehicle = Vehicle(**v_data)
                db.add(vehicle)
                created_count += 1

        db.commit()
        print(f"Vehicle seeding complete: {created_count} created, {updated_count} updated.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding vehicles: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_vehicles()
