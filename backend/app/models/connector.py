from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Connector(Base):
    __tablename__ = "connectors"

    id = Column(Integer, primary_key=True, index=True)
    evse_id = Column(Integer, ForeignKey("evses.id"), nullable=False, index=True)

    source_connector_type = Column(String(100), nullable=True)
    normalised_connector_type = Column(String(50), nullable=False, index=True)  # CCS2, Type 2, CHAdeMO, Bharat AC-001, etc.
    format = Column(String(50), nullable=True)  # CABLE, SOCKET
    power_type = Column(String(10), nullable=False, index=True)  # AC, DC

    max_voltage = Column(Float, nullable=True)
    max_amperage = Column(Float, nullable=True)
    max_electric_power_kw = Column(Float, nullable=True, index=True)

    tariff_id = Column(Integer, ForeignKey("tariffs.id"), nullable=True)
    status = Column(String(50), default="UNKNOWN")  # AVAILABLE, OCCUPIED, OUT_OF_SERVICE, UNKNOWN
    last_updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    evse = relationship("EVSE", back_populates="connectors")
    tariff = relationship("Tariff", back_populates="connectors")
