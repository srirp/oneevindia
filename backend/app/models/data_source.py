from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    source_url = Column(String(1024), nullable=True)
    licence = Column(String(255), nullable=True)
    terms_url = Column(String(1024), nullable=True)
    refresh_frequency = Column(String(50), nullable=True)  # daily, weekly, static, realtime
    last_successful_fetch_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    stations = relationship("Station", back_populates="data_source")
