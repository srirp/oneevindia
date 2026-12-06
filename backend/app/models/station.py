from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
from app.core.database import Base


class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True, index=True)

    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True, index=True)
    state = Column(String(100), nullable=True, index=True)
    postal_code = Column(String(20), nullable=True)

    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    geom = Column(Geometry(geometry_type="POINT", srid=4326), nullable=True, index=True)

    opening_hours = Column(String(255), nullable=True)

    # Provenance and data quality
    source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True, index=True)
    source_record_id = Column(String(255), nullable=True, index=True)
    source_updated_at = Column(DateTime, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    verified_at = Column(DateTime, nullable=True)

    # Status:
    # 'LIVE_VERIFIED', 'LISTED_AVAILABILITY_UNKNOWN', 'REPORTED_UNAVAILABLE', 'COMMUNITY_REPORTED_ISSUE', 'STALE_DATA'
    data_quality_status = Column(
        String(50),
        default="LISTED_AVAILABILITY_UNKNOWN",
        nullable=False,
        index=True
    )

    # Relationships
    operator = relationship("Operator", back_populates="stations")
    data_source = relationship("DataSource", back_populates="stations")
    evses = relationship("EVSE", back_populates="station", cascade="all, delete-orphan")
    reports = relationship("StationReport", back_populates="station", cascade="all, delete-orphan")
