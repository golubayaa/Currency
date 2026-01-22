from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    JSON,
    Float,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db import Base


class Currency(Base):
    __tablename__ = "currencies"

    id = Column(Integer, primary_key=True, index=True)
    fetch_id = Column(Integer, ForeignKey("fetch_records.id", ondelete="CASCADE"), nullable=True)
    valute_id = Column(String(50), nullable=True)
    num_code = Column(String(20), nullable=True)
    char_code = Column(String(10), nullable=False, index=True)
    nominal = Column(Integer, nullable=False, default=1)
    name = Column(String(255), nullable=False)
    value = Column(Float, nullable=False)
    previous = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    fetch = relationship("FetchRecord", back_populates="currencies")

    __table_args__ = (
        UniqueConstraint("fetch_id", "char_code", name="uix_fetch_char"),
    )


class FetchRecord(Base):
    __tablename__ = "fetch_records"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(255), nullable=False)
    payload = Column(JSON, nullable=True)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())

    # relationship to currencies
    currencies = relationship("Currency", back_populates="fetch", cascade="all, delete-orphan")
