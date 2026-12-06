from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class StationReport(Base):
    __tablename__ = "station_reports"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=False, index=True)
    report_type = Column(String(50), nullable=False)  # broken, occupied, inaccessible, closed, incorrect_details
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    moderation_status = Column(String(50), default="pending", index=True)  # pending, approved, rejected

    station = relationship("Station", back_populates="reports")
