from sqlalchemy import Column, Integer, String, Float, DateTime
from app.core.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    manufacturer = Column(String(100), nullable=False, index=True)
    model = Column(String(100), nullable=False, index=True)
    model_year = Column(Integer, nullable=True)
    variant = Column(String(100), nullable=True)
    vehicle_category = Column(String(50), default="car", index=True)  # car, two_wheeler, three_wheeler, bus, commercial

    battery_capacity_kwh = Column(Float, nullable=True)
    ac_connector = Column(String(50), nullable=True)  # e.g., Type 2
    ac_max_power_kw = Column(Float, nullable=True)
    dc_connector = Column(String(50), nullable=True)  # e.g., CCS2
    dc_max_power_kw = Column(Float, nullable=True)

    specification_source_url = Column(String(1024), nullable=True)
    verified_at = Column(DateTime, nullable=True)
