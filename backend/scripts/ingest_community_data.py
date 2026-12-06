"""
Community EV Charging Dataset Ingestion Script.

Source: https://github.com/reclaimchennai/india-ev-charging-dataset

This script handles ingestion of the community-maintained dataset from GitHub.
The dataset typically includes multiple source feeds combined.
"""

import os
import sys
import httpx
import pandas as pd
from datetime import datetime
from io import StringIO
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2 import WKTElement

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine, Base
from app.models import (
    Operator, DataSource, Station, EVSE, Connector
)
from app.utils.connector_normalizer import (
    normalize_connector_type,
    get_connector_power_type,
)


# Community Dataset Configuration
COMMUNITY_SOURCE_NAME = "Community India EV Charging Dataset (GitHub)"
COMMUNITY_SOURCE_URL = "https://github.com/reclaimchennai/india-ev-charging-dataset"
COMMUNITY_DATA_URL = "https://raw.githubusercontent.com/reclaimchennai/india-ev-charging-dataset/main/data/charging_stations.csv"


def get_or_create_data_source(db: Session) -> DataSource:
    """Get or create the community data source record."""
    source = db.query(DataSource).filter(DataSource.name == COMMUNITY_SOURCE_NAME).first()
    if not source:
        source = DataSource(
            name=COMMUNITY_SOURCE_NAME,
            source_url=COMMUNITY_SOURCE_URL,
            licence="Check repository LICENSE file",
            terms_url=f"{COMMUNITY_SOURCE_URL}/blob/main/LICENSE",
            refresh_frequency="community_updates",
            notes="Community-maintained aggregated dataset from multiple sources"
        )
        db.add(source)
        db.commit()
        db.refresh(source)
    return source


def normalize_operator_name(name: str) -> str:
    """Normalize operator names for consistent matching."""
    if not name:
        return "Unknown"

    normalizations = {
        "TATA POWER": "Tata Power EZ Charge",
        "TATA POWER EZ CHARGE": "Tata Power EZ Charge",
        "CHARGEZONE": "ChargeZone",
        "CHARGE ZONE": "ChargeZone",
        "JIO-BP": "Jio-bp Pulse",
        "JIO BP": "Jio-bp Pulse",
        "JIO BP PULSE": "Jio-bp Pulse",
        "BPCL": "BPCL eDrive",
        "BPCL EDRIVE": "BPCL eDrive",
        "HPCL": "HP e-Charge",
        "HPCL E-CHARGE": "HP e-Charge",
        "IONAGE": "IONAGE",
        "STATIQ": "Statiq",
        "BOLT": "Bolt.Earth",
        "BOLT.EARTH": "Bolt.Earth",
        "KAZAM": "Kazam",
        "ELECTRICPE": "ElectricPe",
        "ATHER": "Ather Grid",
        "ATHER GRID": "Ather Grid",
        "PLUGONE": "PlugOne",
        "PLUG SHARE": "PlugShare",
        "CHARGEINDIA": "ChargeIndia",
        "ZEON": "Zeon Charging",
        "MG MOTOR": "MG eHUB",
        "MG EHUB": "MG eHUB",
    }

    cleaned = name.strip().upper()
    return normalizations.get(cleaned, name.strip())


def get_or_create_operator(db: Session, name: str) -> Operator:
    """Get or create operator with normalized name."""
    norm_name = normalize_operator_name(name)
    operator = db.query(Operator).filter(Operator.name == norm_name).first()
    if not operator:
        operator = Operator(
            name=norm_name,
            api_status="unknown",
            ocpi_support_status="unknown"
        )
        db.add(operator)
        db.commit()
        db.refresh(operator)
    return operator


def parse_coordinates(lat_str, lon_str):
    """Parse latitude/longitude to float."""
    try:
        lat = float(lat_str) if lat_str and str(lat_str).strip() else None
        lon = float(lon_str) if lon_str and str(lon_str).strip() else None
        return lat, lon
    except (ValueError, TypeError):
        return None, None


def parse_power_kw(power_val):
    """Parse power value to float kW."""
    if power_val is None or (isinstance(power_val, str) and not power_val.strip()):
        return None
    try:
        if isinstance(power_val, str):
            cleaned = power_val.replace("kW", "").replace("KW", "").replace("kw", "").strip()
            return float(cleaned) if cleaned else None
        return float(power_val)
    except (ValueError, TypeError):
        return None


def parse_connector_count(count_val):
    """Parse connector count to integer."""
    if count_val is None:
        return 1
    try:
        return int(float(str(count_val).strip()))
    except (ValueError, TypeError):
        return 1


import re


def parse_connectors_field(value, default_power=None):
    """Parse 'CCS2@60kW; Type2@7kW; Type2x2' into [(type, power_kw), ...]."""
    if value is None or pd.isna(value) or not str(value).strip():
        return []
    specs = []
    for part in str(value).split(';'):
        part = part.strip()
        if not part:
            continue
        count = 1
        m = re.match(r'^(.*?)x(\d+)$', part)
        if m:
            part, count = m.group(1).strip(), int(m.group(2))
        power = default_power
        if '@' in part:
            part, p = part.split('@', 1)
            pm = re.search(r'[\d.]+', p)
            power = float(pm.group()) if pm else default_power
        specs.extend([(part.strip() or "Unknown", power)] * min(count, 20))
    return specs


def ingest_community_csv(file_path: str = None, url: str = None):
    """Main ingestion function for community dataset."""
    print(f"Starting Community dataset ingestion...")

    db = SessionLocal()
    try:
        # Get or create data source
        data_source = get_or_create_data_source(db)

        # Read data
        if file_path:
            print(f"Reading local file: {file_path}")
            df = pd.read_csv(file_path)
        elif url:
            print(f"Downloading from URL: {url}")
            response = httpx.get(url, timeout=60, follow_redirects=True)
            response.raise_for_status()
            df = pd.read_csv(StringIO(response.text))
        else:
            # Try default URL
            print(f"Downloading from default URL: {COMMUNITY_DATA_URL}")
            response = httpx.get(COMMUNITY_DATA_URL, timeout=60, follow_redirects=True)
            response.raise_for_status()
            df = pd.read_csv(StringIO(response.text))

        print(f"Read {len(df)} rows from source")
        print(f"Columns: {list(df.columns)}")

        # Standardize column names (community dataset columns may vary)
        column_mapping = {
            'station_name': 'station_name',
            'name': 'station_name',
            'operator_name': 'operator_name',
            'operator': 'operator_name',
            'cpo': 'operator_name',
            'state': 'state',
            'city': 'city',
            'address': 'address',
            'latitude': 'latitude',
            'longitude': 'longitude',
            'lat': 'latitude',
            'lon': 'longitude',
            'lng': 'longitude',
            'connector_type': 'connector_type',
            'connector': 'connector_type',
            'charger_type': 'connector_type',
            'power_kw': 'power_kw',
            'power': 'power_kw',
            'max_power_kw': 'power_kw',
            'capacity_kw': 'power_kw',
            'connector_count': 'connector_count',
            'num_connectors': 'connector_count',
            'source': 'source_feed',
            'source_feed': 'source_feed',
            'last_updated': 'source_updated_at',
            'updated_at': 'source_updated_at',
        }

        # Rename columns that exist
        rename_dict = {k: v for k, v in column_mapping.items() if k in df.columns}
        df = df.rename(columns=rename_dict)

        stats = {
            'total_rows': len(df),
            'stations_created': 0,
            'stations_updated': 0,
            'stations_skipped': 0,
            'errors': 0
        }

        for idx, row in df.iterrows():
            try:
                # Parse required fields
                station_name = str(row.get('station_name', '')).strip() if pd.notna(row.get('station_name')) else f"Station_{idx}"
                operator_name = str(row.get('operator_name', '')).strip() if pd.notna(row.get('operator_name')) else "Unknown"
                latitude, longitude = parse_coordinates(
                    row.get('latitude'), row.get('longitude')
                )

                if latitude is None or longitude is None:
                    stats['stations_skipped'] += 1
                    continue

                # Validate coordinates are in India bounds
                if not (6.0 <= latitude <= 38.0 and 68.0 <= longitude <= 98.0):
                    stats['stations_skipped'] += 1
                    continue

                # Get or create operator
                operator = get_or_create_operator(db, operator_name)

                # Source record ID - try to use a unique identifier from the row
                source_record_id = str(row.get('source_record_id', row.get('id', idx)))

                # Check for existing station
                existing = db.query(Station).filter(
                    Station.source_id == data_source.id,
                    Station.source_record_id == source_record_id
                ).first()

                if not existing:
                    # Also check by name + operator + approximate location
                    existing = db.query(Station).filter(
                        Station.name == station_name,
                        Station.operator_id == operator.id,
                        func.abs(Station.latitude - latitude) < 0.001,
                        func.abs(Station.longitude - longitude) < 0.001
                    ).first()

                if existing:
                    stats['stations_updated'] += 1
                    station = existing
                else:
                    stats['stations_created'] += 1
                    station = Station(
                        name=station_name,
                        operator_id=operator.id,
                        source_id=data_source.id,
                        source_record_id=source_record_id,
                    )
                    db.add(station)

                # Update station fields
                station.name = station_name
                station.operator_id = operator.id
                station.address = str(row.get('address', '')).strip() if pd.notna(row.get('address')) else None
                station.city = str(row.get('city', '')).strip() if pd.notna(row.get('city')) else None
                station.state = str(row.get('state', '')).strip() if pd.notna(row.get('state')) else None
                station.latitude = latitude
                station.longitude = longitude
                station.geom = WKTElement(f'POINT({longitude} {latitude})', srid=4326)
                station.fetched_at = datetime.utcnow()
                station.data_quality_status = "LISTED_AVAILABILITY_UNKNOWN"

                # Parse source_updated_at if available
                if 'source_updated_at' in row and pd.notna(row['source_updated_at']):
                    try:
                        station.source_updated_at = pd.to_datetime(row['source_updated_at'])
                    except:
                        pass

                # Handle connectors
                # Dataset format: "CCS2@60kW; Type2@7kW; Type2x2" (type[@power][xCount])
                power_kw = parse_power_kw(row.get('power_kw'))
                connector_specs = parse_connectors_field(row.get('connectors'), power_kw)
                if not connector_specs:
                    raw = str(row.get('connector_type', '')).strip() if pd.notna(row.get('connector_type')) else "Unknown"
                    connector_specs = [(raw, power_kw)] * parse_connector_count(row.get('connector_count'))

                # Create or update EVSE
                if not station.evses:
                    evse = EVSE(
                        station=station,
                        operator_evse_id=f"{source_record_id}_EVSE1",
                        max_power_kw=power_kw,
                        status="UNKNOWN"
                    )
                    db.add(evse)
                    db.flush()
                else:
                    evse = station.evses[0]
                    evse.max_power_kw = power_kw
                    # Replace connectors so re-running the ingest doesn't duplicate them
                    evse.connectors.clear()
                    db.flush()

                # Create connectors
                for raw_type, spec_power in connector_specs:
                    normalised = normalize_connector_type(raw_type)
                    db.add(Connector(
                        evse_id=evse.id,
                        source_connector_type=raw_type,
                        normalised_connector_type=normalised,
                        power_type=get_connector_power_type(normalised),
                        max_electric_power_kw=spec_power,
                        status="UNKNOWN"
                    ))

                # Commit per row so a failing row's rollback can't discard earlier rows
                db.commit()
                processed = stats['stations_created'] + stats['stations_updated']
                if processed % 100 == 0:
                    print(f"Processed {processed} stations...")

            except Exception as e:
                stats['errors'] += 1
                print(f"Error processing row {idx}: {e}")
                db.rollback()
                continue

        # Final commit
        db.commit()

        # Update data source fetch timestamp
        data_source.last_successful_fetch_at = datetime.utcnow()
        db.commit()

        print("\n=== Ingestion Complete ===")
        print(f"Total rows: {stats['total_rows']}")
        print(f"Stations created: {stats['stations_created']}")
        print(f"Stations updated: {stats['stations_updated']}")
        print(f"Stations skipped (invalid coords): {stats['stations_skipped']}")
        print(f"Errors: {stats['errors']}")

    finally:
        db.close()


def run_deduplication_report():
    """Report on potential duplicate stations across sources."""
    db = SessionLocal()
    try:
        print("\n=== Cross-Source Deduplication Analysis ===")

        # Find stations with similar names and coordinates across different sources
        from sqlalchemy import func

        # Get all stations with source info
        stations = db.query(Station).join(DataSource).all()
        print(f"Total stations: {len(stations)}")

        # Group by rounded coordinates (0.001 degree ~ 100m)
        coord_groups = {}
        for s in stations:
            if s.latitude and s.longitude:
                key = (round(s.latitude, 3), round(s.longitude, 3))
                if key not in coord_groups:
                    coord_groups[key] = []
                coord_groups[key].append(s)

        duplicates = {k: v for k, v in coord_groups.items() if len(v) > 1}
        print(f"\nPotential duplicate coordinate groups: {len(duplicates)}")

        for coords, stations_list in list(duplicates.items())[:20]:
            print(f"  Coords {coords}: {len(stations_list)} stations")
            for s in stations_list:
                print(f"    - {s.name} ({s.data_source.name if s.data_source else 'No source'}) [{s.operator.name if s.operator else 'No operator'}]")

        # Name similarity check
        print("\nStations with identical names across sources:")
        name_groups = {}
        for s in stations:
            key = s.name.strip().lower()
            if key not in name_groups:
                name_groups[key] = []
            name_groups[key].append(s)

        name_dupes = {k: v for k, v in name_groups.items() if len(v) > 1}
        for name, stations_list in list(name_dupes.items())[:20]:
            sources = set(s.data_source.name if s.data_source else 'None' for s in stations_list)
            if len(sources) > 1:
                print(f"  '{name}' appears in {len(sources)} sources: {sources}")

    finally:
        db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Ingest Community EV Charging Dataset")
    parser.add_argument("--file", help="Path to local CSV file")
    parser.add_argument("--url", help="URL to CSV file")
    parser.add_argument("--dedupe-report", action="store_true", help="Run deduplication report only")

    args = parser.parse_args()

    if args.dedupe_report:
        run_deduplication_report()
    else:
        ingest_community_csv(file_path=args.file, url=args.url)
        run_deduplication_report()
