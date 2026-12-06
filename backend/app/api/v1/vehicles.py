from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.database import get_db
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleResponse
from app.schemas.station import StationResponse
# check_vehicle_compatibility re-exported for backwards compatibility (used by tests)
from app.api.v1.stations import search_stations, check_vehicle_compatibility  # noqa: F401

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
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    radius_km: float = Query(50.0, ge=0.1, le=500.0),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Get stations compatible with a specific vehicle."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    return search_stations(
        db, lat=lat, lon=lon, radius_km=radius_km,
        vehicle=vehicle, limit=limit, offset=offset,
    )
