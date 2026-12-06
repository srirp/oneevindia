from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.database import get_db
from app.models.vehicle import Vehicle
from app.models.station import Station
from app.models.evse import EVSE
from app.models.connector import Connector
from app.schemas.vehicle import VehicleCreate, VehicleResponse
from app.schemas.station import StationResponse

router = APIRouter()


@router.get("/vehicles", response_model=List[VehicleResponse])
def get_vehicles(
    manufacturer: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    vehicle_category: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Get list of vehicles with optional filters."""
    query = db.query(Vehicle)

    if manufacturer:
        query = query.filter(Vehicle.manufacturer.ilike(f"%{manufacturer}%"))
    if model:
        query = query.filter(Vehicle.model.ilike(f"%{model}%"))
    if vehicle_category:
        query = query.filter(Vehicle.vehicle_category == vehicle_category)

    vehicles = query.offset(offset).limit(limit).all()
    return vehicles


@router.post("/vehicles", response_model=VehicleResponse, status_code=201)
def create_vehicle(
    vehicle: VehicleCreate,
    db: Session = Depends(get_db),
):
    """Create a new vehicle record."""
    db_vehicle = Vehicle(**vehicle.model_dump())
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    """Get a specific vehicle by ID."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.get("/vehicles/{vehicle_id}/compatible-stations", response_model=List[StationResponse])
def get_compatible_stations(
    vehicle_id: int,
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
    radius_km: float = Query(50.0, ge=0.1, le=500.0),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Get stations compatible with a specific vehicle."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    query = db.query(Station).options(
        joinedload(Station.operator),
        joinedload(Station.evses).joinedload(EVSE.connectors)
    )

    # Geographic search
    if lat is not None and lon is not None:
        from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
        radius_meters = radius_km * 1000
        query = query.filter(ST_DWithin(Station.geom, point, radius_meters))

    # Apply compatibility filter
    from sqlalchemy import or_

    conditions = []
    if vehicle.ac_connector and vehicle.ac_max_power_kw:
        conditions.append(
            (Connector.normalised_connector_type.ilike(vehicle.ac_connector)) &
            (Connector.power_type == "AC")
        )
    if vehicle.dc_connector and vehicle.dc_max_power_kw:
        conditions.append(
            (Connector.normalised_connector_type.ilike(vehicle.dc_connector)) &
            (Connector.power_type == "DC")
        )

    if conditions:
        query = query.join(Station.evses).join(EVSE.connectors).filter(
            or_(*conditions)
        ).distinct()

    stations = query.offset(offset).limit(limit).all()

    # Convert with compatibility info
    results = []
    for station in stations:
        response = station_to_response(station, vehicle)
        results.append(response)

    return results


def station_to_response(station: Station, vehicle: Vehicle) -> StationResponse:
    """Convert Station model to StationResponse with compatibility info."""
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
