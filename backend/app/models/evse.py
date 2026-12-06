from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class EVSE(Base):
    __tablename__ = "evses"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=False, index=True)
    operator_evse_id = Column(String(255), nullable=True, index=True)
    status = Column(String(50), default="UNKNOWN")  # AVAILABLE, OCCUPIED, OUT_OF_SERVICE, UNKNOWN
    max_power_kw = Column(Float, nullable=True)
    last_status_update = Column(DateTime, nullable=True)

    station = relationship("Station", back_populates="evses")
    connectors = relationship("Connector", back_populates="evse", cascade="all, delete-orphan")
