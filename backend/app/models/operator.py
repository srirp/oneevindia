from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Operator(Base):
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    website = Column(String(512), nullable=True)
    support_url = Column(String(512), nullable=True)
    api_status = Column(String(50), default="unknown")  # unknown, public, partner-only, unavailable
    ocpi_support_status = Column(String(50), default="unknown")
    notes = Column(Text, nullable=True)

    stations = relationship("Station", back_populates="operator")
    tariffs = relationship("Tariff", back_populates="operator")
