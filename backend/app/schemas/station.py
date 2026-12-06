from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime
from app.schemas.connector import ConnectorResponse


class EVSEResponse(BaseModel):
    id: int
    operator_evse_id: Optional[str] = None
    status: str
    max_power_kw: Optional[float] = None
    last_status_update: Optional[datetime] = None
    connectors: List[ConnectorResponse] = []

    model_config = ConfigDict(from_attributes=True)


class OperatorResponse(BaseModel):
    id: int
    name: str
    website: Optional[str] = None
    api_status: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class StationBase(BaseModel):
    name: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: float
    longitude: float
    opening_hours: Optional[str] = None


class StationCreate(StationBase):
    operator_id: Optional[int] = None
    source_id: Optional[int] = None
    source_record_id: Optional[str] = None


class StationResponse(StationBase):
    id: int
    operator_id: Optional[int] = None
    operator: Optional[OperatorResponse] = None
    source_id: Optional[int] = None
    source_record_id: Optional[str] = None
    source_updated_at: Optional[datetime] = None
    fetched_at: datetime
    verified_at: Optional[datetime] = None
    data_quality_status: str
    evses: List[EVSEResponse] = []

    # Computed compatibility flag (used when filtering by vehicle)
    is_compatible: Optional[bool] = None
    compatibility_reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class StationFilterParams(BaseModel):
    lat: Optional[float] = None
    lon: Optional[float] = None
    radius_km: Optional[float] = Field(default=10.0, ge=0.1, le=500.0)
    city: Optional[str] = None
    state: Optional[str] = None
    operator_id: Optional[int] = None
    connector_type: Optional[str] = None
    power_type: Optional[str] = None  # AC or DC
    min_power_kw: Optional[float] = None
    vehicle_id: Optional[int] = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
