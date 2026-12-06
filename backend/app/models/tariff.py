from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class Tariff(Base):
    __tablename__ = "tariffs"

    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True, index=True)
    currency = Column(String(10), default="INR")
    price_components_json = Column(JSON, nullable=True)
    source_updated_at = Column(DateTime, nullable=True)
    fetched_at = Column(DateTime, nullable=True)

    operator = relationship("Operator", back_populates="tariffs")
    connectors = relationship("Connector", back_populates="tariff")
