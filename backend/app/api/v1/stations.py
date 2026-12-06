import math
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, and_, cast
from fastapi import APIRouter, Depends, HTTPException, Query, status
from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
from geoalchemy2 import Geography
from app.core.database import get_db
from app.models.station import Station
from app.models.evse import EVSE
from app.models.connector import Connector
from app.models.vehicle import Vehicle
from app.models.operator import Operator
from app.schemas.station import StationResponse

router = APIRouter()


def search_stations(
    db: Session,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    radius_km: float = 10.0,
    city: Optional[str] = None,
    state: Optional[str] = None,
    operator_id: Optional[int] = None,
    connector_type: Optional[str] = None,
    power_type: Optional[str] = None,
    min_power_kw: Optional[float] = None,
    vehicle: Optional[Vehicle] = None,
    limit: int = 50,
    offset: int = 0,
    available_only: bool = False,
) -> List[StationResponse]:
    """Shared station search used by /stations and /vehicles/{id}/compatible-stations."""
    query = db.query(Station).options(
        joinedload(Station.operator),
        joinedload(Station.evses).joinedload(EVSE.connectors)
    )

    order_by = [Station.id]

    # Geographic search using PostGIS
    if lat is not None and lon is not None:
        # Cheap, index-friendly bounding-box prefilter on plain lat/lon columns
        lat_delta = radius_km / 111.0
        lon_delta = radius_km / (111.0 * max(math.cos(math.radians(lat)), 0.01))
        query = query.filter(
            Station.latitude.between(lat - lat_delta, lat + lat_delta),
            Station.longitude.between(lon - lon_delta, lon + lon_delta),
        )
        # Exact distance filter. geometry(4326) distances are in degrees, so cast to
        # geography to get metres.
        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
        query = query.filter(
            ST_DWithin(
                cast(Station.geom, Geography),
                cast(point, Geography),
                radius_km * 1000,
            )
        )
        order_by = [func.ST_Distance(cast(Station.geom, Geography), cast(point, Geography)), Station.id]

    # Text-based location filters
    if city:
        query = query.filter(Station.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(Station.state.ilike(f"%{state}%"))
    if operator_id:
        query = query.filter(Station.operator_id == operator_id)
    if available_only:
        # Hide stations known to be broken/unavailable; unknown status stays visible.
        query = query.filter(
            Station.data_quality_status.notin_(
                ["REPORTED_UNAVAILABLE", "COMMUNITY_REPORTED_ISSUE", "STALE_DATA"]
            )
        )

    # Connector-level filters, combined into one subquery (no row multiplication,
    # no DISTINCT needed, so ORDER BY distance works).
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
        else:
            # Vehicle has no usable charging spec: nothing can be compatible
            return []

    if connector_conditions:
        matching = (
            db.query(EVSE.station_id)
            .join(Connector, Connector.evse_id == EVSE.id)
            .filter(and_(*connector_conditions))
        )
        query = query.filter(Station.id.in_(matching.scalar_subquery()))

    stations = query.order_by(*order_by).offset(offset).limit(limit).all()
    return [station_to_response(s, vehicle) for s in stations]


@router.get("/stations", response_model=List[StationResponse])
def get_stations(
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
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
    available_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    """
    Get charging stations with optional filters and geographic search.

    - Use `lat`, `lon`, `radius_km` for nearby search (nearest first)
    - Use `city` or `state` for text-based search
    - Use `vehicle_id` to filter by vehicle compatibility
    """
    vehicle = None
    if vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if not vehicle:
            raise HTTPException(status_code=404, detail="Vehicle not found")

    return search_stations(
        db, lat, lon, radius_km, city, state, operator_id,
        connector_type, power_type, min_power_kw, vehicle, limit, offset,
        available_only,
    )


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
                if (connector.normalised_connector_type or "").upper() == vehicle.ac_connector.upper():
                    if connector.power_type == "AC":
                        if connector.max_electric_power_kw and connector.max_electric_power_kw >= vehicle.ac_max_power_kw:
                            compatible_connectors.append(f"AC: {connector.normalised_connector_type} @ {connector.max_electric_power_kw}kW")
                        elif not connector.max_electric_power_kw:
                            compatible_connectors.append(f"AC: {connector.normalised_connector_type} (power unknown)")
                        else:
                            incompatible_reasons.append(f"AC connector {connector.normalised_connector_type} max {connector.max_electric_power_kw}kW < vehicle needs {vehicle.ac_max_power_kw}kW")

            # DC compatibility check
            if vehicle.dc_connector and vehicle.dc_max_power_kw:
                if (connector.normalised_connector_type or "").upper() == vehicle.dc_connector.upper():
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
