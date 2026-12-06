from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, and_
from fastapi import APIRouter, Depends, HTTPException, Query, status
from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
from geoalchemy2 import Geometry
from app.core.database import get_db
from app.models.station import Station
from app.models.evse import EVSE
from app.models.connector import Connector
from app.models.vehicle import Vehicle
from app.models.operator import Operator
from app.schemas.station import StationResponse, StationFilterParams

router = APIRouter()


@router.get("/stations", response_model=List[StationResponse])
def get_stations(
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
    radius_km: float = Query(10.0, ge=0.1, le=500.0),
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    operator_id: Optional[int] = Query(None),
    connector_type: Optional[str] = Query(None),
    power_type: Optional[str] = Query(None),
    min_power_kw: Optional[float] = Query(None),
    vehicle_id: Optional[int] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Get charging stations with optional filters and geographic search.

    - Use `lat`, `lon`, `radius_km` for nearby search (PostGIS required)
    - Use `city` or `state` for text-based search
    - Use `vehicle_id` to filter by vehicle compatibility

    Note: `vehicle_id` narrows results to stations that have a connector of
    one of the vehicle's types. Individual connectors that are underpowered
    for the vehicle are still returned but flagged via `is_compatible`.
    """
    query = db.query(Station).options(
        joinedload(Station.operator),
        joinedload(Station.evses).joinedload(EVSE.connectors)
    )

    # Geographic search using PostGIS
    if lat is not None and lon is not None:
        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
        radius_meters = radius_km * 1000
        query = query.filter(ST_DWithin(Station.geom, point, radius_meters))

    # Text-based location filters
    if city:
        query = query.filter(Station.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(Station.state.ilike(f"%{state}%"))

    # Operator filter
    if operator_id:
        query = query.filter(Station.operator_id == operator_id)

    # Look up vehicle once (used for SQL filter + per-station compatibility info)
    vehicle = None
    if vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()

    # All connector-level filters are combined into a SINGLE join to avoid
    # duplicate joins (which multiply rows or raise cartesian-product errors).
    connector_conditions = []
    if connector_type:
        connector_conditions.append(
            Connector.normalised_connector_type.ilike(f"%{connector_type}%")
        )
    if power_type:
        connector_conditions.append(Connector.power_type.ilike(power_type))
    if min_power_kw is not None:
        connector_conditions.append(Connector.max_electric_power_kw >= min_power_kw)

    if vehicle:
        vehicle_conditions = build_vehicle_connector_conditions(vehicle)
        if vehicle_conditions:
            connector_conditions.append(or_(*vehicle_conditions))

    if connector_conditions:
        query = (
            query.join(Station.evses)
            .join(EVSE.connectors)
            .filter(and_(*connector_conditions))
            .distinct()
        )

    # Execute query
    stations = query.offset(offset).limit(limit).all()

    # Convert to response with compatibility info
    results = []
    for station in stations:
        response = station_to_response(station, vehicle)
        results.append(response)

    return results


def build_vehicle_connector_conditions(vehicle: Vehicle) -> list:
    """Build SQL conditions matching connectors the vehicle can physically plug into."""
    conditions = []

    # AC compatibility
    if vehicle.ac_connector and vehicle.ac_max_power_kw:
        conditions.append(
            (Connector.normalised_connector_type.ilike(vehicle.ac_connector))
            & (Connector.power_type == "AC")
        )

    # DC compatibility
    if vehicle.dc_connector and vehicle.dc_max_power_kw:
        conditions.append(
            (Connector.normalised_connector_type.ilike(vehicle.dc_connector))
            & (Connector.power_type == "DC")
        )

    return conditions


def station_to_response(station: Station, vehicle: Optional[Vehicle]) -> StationResponse:
    """Convert Station model to StationResponse with compatibility info."""
    # Build evse list with connectors
    evse_responses = []
    is_compatible = None
    compatibility_reason = None

    if vehicle is not None:
        is_compatible, compatibility_reason = check_vehicle_compatibility(vehicle, station)

    for evse in station.evses:
        connector_responses = []
        for connector in evse.connectors:
            connector_responses.append({
                "id": connector.id,
                "evse_id": connector.evse_id,
                "source_connector_type": connector.source_connector_type,
                "normalised_connector_type": connector.normalised_connector_type,
                "format": connector.format,
                "power_type": connector.power_type,
                "max_voltage": connector.max_voltage,
                "max_amperage": connector.max_amperage,
                "max_electric_power_kw": connector.max_electric_power_kw,
                "status": connector.status,
                "last_updated_at": connector.last_updated_at
            })

        evse_responses.append({
            "id": evse.id,
            "operator_evse_id": evse.operator_evse_id,
            "status": evse.status,
            "max_power_kw": evse.max_power_kw,
            "last_status_update": evse.last_status_update,
            "connectors": connector_responses
        })

    operator_response = None
    if station.operator:
        operator_response = {
            "id": station.operator.id,
            "name": station.operator.name,
            "website": station.operator.website,
            "api_status": station.operator.api_status
        }

    return StationResponse(
        id=station.id,
        name=station.name,
        address=station.address,
        city=station.city,
        state=station.state,
        postal_code=station.postal_code,
        latitude=station.latitude,
        longitude=station.longitude,
        opening_hours=station.opening_hours,
        operator_id=station.operator_id,
        operator=operator_response,
        source_id=station.source_id,
        source_record_id=station.source_record_id,
        source_updated_at=station.source_updated_at,
        fetched_at=station.fetched_at,
        verified_at=station.verified_at,
        data_quality_status=station.data_quality_status,
        evses=evse_responses,
        is_compatible=is_compatible,
        compatibility_reason=compatibility_reason
    )


def check_vehicle_compatibility(vehicle: Vehicle, station: Station) -> tuple:
    """Check if a vehicle is compatible with a station's connectors."""
    if not station.evses:
        return False, "No EVSE data available"

    compatible_connectors = []
    incompatible_reasons = []

    for evse in station.evses:
        for connector in evse.connectors:
            # AC compatibility check
            if vehicle.ac_connector and vehicle.ac_max_power_kw:
                if connector.normalised_connector_type.upper() == vehicle.ac_connector.upper():
                    if connector.power_type == "AC":
                        if connector.max_electric_power_kw and connector.max_electric_power_kw >= vehicle.ac_max_power_kw:
                            compatible_connectors.append(f"AC: {connector.normalised_connector_type} @ {connector.max_electric_power_kw}kW")
                        elif not connector.max_electric_power_kw:
                            compatible_connectors.append(f"AC: {connector.normalised_connector_type} (power unknown)")
                        else:
                            incompatible_reasons.append(f"AC connector {connector.normalised_connector_type} max {connector.max_electric_power_kw}kW < vehicle needs {vehicle.ac_max_power_kw}kW")

            # DC compatibility check
            if vehicle.dc_connector and vehicle.dc_max_power_kw:
                if connector.normalised_connector_type.upper() == vehicle.dc_connector.upper():
                    if connector.power_type == "DC":
                        if connector.max_electric_power_kw and connector.max_electric_power_kw >= vehicle.dc_max_power_kw:
                            compatible_connectors.append(f"DC: {connector.normalised_connector_type} @ {connector.max_electric_power_kw}kW")
                        elif not connector.max_electric_power_kw:
                            compatible_connectors.append(f"DC: {connector.normalised_connector_type} (power unknown)")
                        else:
                            incompatible_reasons.append(f"DC connector {connector.normalised_connector_type} max {connector.max_electric_power_kw}kW < vehicle needs {vehicle.dc_max_power_kw}kW")

    if compatible_connectors:
        return True, f"Compatible: {', '.join(compatible_connectors)}"

    if incompatible_reasons:
        return False, f"Incompatible: {'; '.join(incompatible_reasons)}"

    return False, "No matching connector type found"


@router.get("/stations/{station_id}", response_model=StationResponse)
def get_station(station_id: int, db: Session = Depends(get_db)):
    """Get detailed information for a specific station."""
    station = db.query(Station).options(
        joinedload(Station.operator),
        joinedload(Station.evses).joinedload(EVSE.connectors)
    ).filter(Station.id == station_id).first()

    if not station:
        raise HTTPException(status_code=404, detail="Station not found")

    return station_to_response(station, None)


@router.get("/operators")
def get_operators(db: Session = Depends(get_db)):
    """Get list of all operators."""
    operators = db.query(Operator).all()
    return [
        {
            "id": op.id,
            "name": op.name,
            "website": op.website,
            "api_status": op.api_status,
            "ocpi_support_status": op.ocpi_support_status
        }
        for op in operators
    ]


@router.get("/connectors")
def get_connector_types(db: Session = Depends(get_db)):
    """Get list of all unique normalized connector types."""
    connectors = db.query(Connector.normalised_connector_type).distinct().all()
    return [c[0] for c in connectors if c[0]]
