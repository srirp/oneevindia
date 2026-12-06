from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class ConnectorBase(BaseModel):
    source_connector_type: Optional[str] = None
    normalised_connector_type: str
    format: Optional[str] = None
    power_type: str
    max_voltage: Optional[float] = None
    max_amperage: Optional[float] = None
    max_electric_power_kw: Optional[float] = None
    status: Optional[str] = "UNKNOWN"


class ConnectorCreate(ConnectorBase):
    evse_id: int


class ConnectorResponse(ConnectorBase):
    id: int
    evse_id: int
    last_updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
