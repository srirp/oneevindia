"""
BEE (Bureau of Energy Efficiency) EV Charging Station Data Ingestion Script.

This script downloads and imports the official BEE EV charging station dataset.
Source: https://beeindia.gov.in/show_content.php?lang=1&level=2&lid=67&ls_id=345

Data is typically available as CSV/Excel. The script handles:
- Downloading the dataset
- Normalizing column names
- Connector type normalization
- Operator name normalization
- Duplicate detection
- Data quality assessment
"""

import os
import sys
import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2 import WKTElement

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine, Base
from app.models import (
    Operator, DataSource, Station, EVSE, Connector, Tariff
)
from app.utils.connector_normalizer import (
    normalize_connector_type,
    get_connector_power_type,
    ALL_CONNECTOR_TYPES
)


# BEE Data Source Configuration
BEE_SOURCE_NAME = "BEE India Official Dataset"
BEE_SOURCE_URL = "https://beeindia.gov.in/show_content.php?lang=1&level=2&lid=67&ls_id=345"
BEE_DATA_URL = "https://beeindia.gov.in/sites/default/files/2024-07/EV_Charging_Stations_June2024.xlsx"  # Check for latest


def get_or_create_data_source(db: Session) -> DataSource:
    """Get or create the BEE data source record."""
    source = db.query(DataSource).filter(DataSource.name == BEE_SOURCE_NAME).first()
    if not source:
        source = DataSource(
            name=BEE_SOURCE_NAME,
            source_url=BEE_SOURCE_URL,
            licence="Government of India - Check terms of use",
            terms_url=BEE_SOURCE_URL,
            refresh_frequency="periodic",
            notes="Official BEE EV public charging station dataset"
        )
        db.add(source)
        db.commit()
        db.refresh(source)
    return source


def normalize_operator_name(name: str) -> str:
    """Normalize operator names for consistent matching."""
    if not name:
        return "Unknown"

    # Common operator name normalizations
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


def parse_coordinates(lat_str: str, lon_str: str) -> tuple:
    """Parse latitude/longitude strings to float."""
    try:
        lat = float(lat_str) if lat_str else None
        lon = float(lon_str) if lon_str else None
        return lat, lon
    except (ValueError, TypeError):
        return None, None


def parse_power_kw(power_str: str) -> float:
    """Parse power string to float kW."""
    if not power_str:
        return None
    try:
        # Handle various formats: "50 kW", "50kW", "50", "50.0"
        cleaned = str(power_str).replace("kW", "").replace("KW", "").replace("kw", "").strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def parse_connector_count(count_str: str) -> int:
    """Parse connector count to integer."""
    if not count_str:
        return 1
    try:
        return int(float(str(count_str).strip()))
    except (ValueError, TypeError):
        return 1


def ingest_bee_excel(file_path: str):
    """Main ingestion function for BEE Excel/CSV data."""
    print(f"Starting BEE data ingestion from: {file_path}")

    db = SessionLocal()
    try:
        # Get or create data source
        data_source = get_or_create_data_source(db)

        # Read Excel file
        print("Reading data file...")
        df = pd.read_excel(file_path) if file_path.endswith(('.xlsx', '.xls')) else pd.read_csv(file_path)
        print(f"Read {len(df)} rows from source")

        # Print column names for debugging
        print(f"Columns: {list(df.columns)}")

        # Standardize column names (BEE dataset may have varying column names)
        column_mapping = {
            'Station Name': 'station_name',
            'Station_Name': 'station_name',
            'Name': 'station_name',
            'Charging Point Operator': 'operator_name',
            'Operator': 'operator_name',
            'CPO': 'operator_name',
            'State': 'state',
            'City': 'city',
            'Address': 'address',
            'Latitude': 'latitude',
            'Longitude': 'longitude',
            'Lat': 'latitude',
            'Lon': 'longitude',
            'Charger Type': 'charger_type',
            'Connector Type': 'connector_type',
            'Connector': 'connector_type',
            'Charging Capacity (kW)': 'power_kw',
            'Power (kW)': 'power_kw',
            'Capacity': 'power_kw',
            'Number of Connectors': 'connector_count',
            'Connectors': 'connector_count',
        }

        # Rename columns
        df = df.rename(columns=column_mapping)

        # Ensure required columns exist
        required_cols = ['station_name', 'latitude', 'longitude']
        for col in required_cols:
            if col not in df.columns:
                print(f"Warning: Required column '{col}' not found in dataset")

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

                # Validate coordinates are in India bounds (roughly)
                if not (6.0 <= latitude <= 38.0 and 68.0 <= longitude <= 98.0):
                    stats['stations_skipped'] += 1
                    continue

                # Get or create operator
                operator = get_or_create_operator(db, operator_name)

                # Check for existing station (by source_record_id or name+operator+coords)
                source_record_id = str(idx)  # Use row index as fallback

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

                # Handle connectors
                connector_type_raw = str(row.get('connector_type', '')).strip() if pd.notna(row.get('connector_type')) else "Unknown"
                power_kw = parse_power_kw(row.get('power_kw'))
                connector_count = parse_connector_count(row.get('connector_count'))

                # Normalize connector type
                normalised_connector = normalize_connector_type(connector_type_raw)
                power_type = get_connector_power_type(normalised_connector)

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
                for i in range(connector_count):
                    connector = Connector(
                        evse_id=evse.id,
                        source_connector_type=connector_type_raw,
                        normalised_connector_type=normalised_connector,
                        power_type=power_type,
                        max_electric_power_kw=power_kw,
                        status="UNKNOWN"
                    )
                    db.add(connector)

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


def run_data_quality_report():
    """Generate a data quality report after ingestion."""
    db = SessionLocal()
    try:
        print("\n=== Data Quality Report ===")

        total_stations = db.query(Station).count()
        print(f"Total stations in database: {total_stations}")

        # By source
        from sqlalchemy import func
        source_stats = db.query(
            DataSource.name,
            func.count(Station.id).label('count')
        ).join(Station).group_by(DataSource.name).all()
        print("\nStations by source:")
        for name, count in source_stats:
            print(f"  {name}: {count}")

        # Stations with valid coordinates
        valid_coords = db.query(Station).filter(
            Station.latitude.isnot(None),
            Station.longitude.isnot(None)
        ).count()
        print(f"\nStations with valid coordinates: {valid_coords} ({valid_coords/total_stations*100:.1f}%)")

        # Stations with connector data
        stations_with_connectors = db.query(Station).join(EVSE).join(Connector).distinct().count()
        print(f"Stations with connector data: {stations_with_connectors} ({stations_with_connectors/total_stations*100:.1f}%)")

        # Stations with power data
        stations_with_power = db.query(Station).join(EVSE).filter(EVSE.max_power_kw.isnot(None)).distinct().count()
        print(f"Stations with power data: {stations_with_power} ({stations_with_power/total_stations*100:.1f}%)")

        # Connector type distribution
        connector_stats = db.query(
            Connector.normalised_connector_type,
            func.count(Connector.id).label('count')
        ).group_by(Connector.normalised_connector_type).order_by(func.count(Connector.id).desc()).all()
        print("\nConnector type distribution:")
        for conn_type, count in connector_stats:
            print(f"  {conn_type}: {count}")

        # Operator distribution
        operator_stats = db.query(
            Operator.name,
            func.count(Station.id).label('count')
        ).join(Station).group_by(Operator.name).order_by(func.count(Station.id).desc()).limit(20).all()
        print("\nTop 20 operators by station count:")
        for name, count in operator_stats:
            print(f"  {name}: {count}")

        # State distribution
        state_stats = db.query(
            Station.state,
            func.count(Station.id).label('count')
        ).filter(Station.state.isnot(None)).group_by(Station.state).order_by(func.count(Station.id).desc()).limit(15).all()
        print("\nTop 15 states by station count:")
        for state, count in state_stats:
            print(f"  {state}: {count}")

    finally:
        db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Ingest BEE EV Charging Station Data")
    parser.add_argument("file", nargs="?", help="Path to BEE data file (Excel/CSV)")
    parser.add_argument("--report-only", action="store_true", help="Only run data quality report")
    parser.add_argument("--download", action="store_true", help="Attempt to download latest BEE dataset")

    args = parser.parse_args()

    if args.report_only:
        run_data_quality_report()
    elif args.file:
        ingest_bee_excel(args.file)
        run_data_quality_report()
    elif args.download:
        print("Download functionality not implemented yet.")
        print(f"Please manually download from: {BEE_SOURCE_URL}")
        print(f"Expected file URL: {BEE_DATA_URL}")
    else:
        print("Usage:")
        print("  python ingest_bee_data.py <file_path>          # Ingest data file")
        print("  python ingest_bee_data.py --report-only        # Run quality report only")
        print("  python ingest_bee_data.py --download           # Info on downloading data")
