from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class VehicleBase(BaseModel):
    manufacturer: str
    model: str
    model_year: Optional[int] = None
    variant: Optional[str] = None
    vehicle_category: str = "car"
    battery_capacity_kwh: Optional[float] = None
    ac_connector: Optional[str] = None
    ac_max_power_kw: Optional[float] = None
    dc_connector: Optional[str] = None
    dc_max_power_kw: Optional[float] = None
    specification_source_url: Optional[str] = None


class VehicleCreate(VehicleBase):
    pass


class VehicleResponse(VehicleBase):
    id: int
    verified_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
