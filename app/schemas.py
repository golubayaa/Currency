from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class CurrencyBase(BaseModel):
    valute_id: Optional[str] = None
    num_code: Optional[str] = None
    char_code: str
    nominal: int
    name: str
    value: float
    previous: Optional[float] = None


class CurrencyCreate(CurrencyBase):
    pass


class CurrencyUpdate(BaseModel):
    valute_id: Optional[str] = None
    num_code: Optional[str] = None
    char_code: Optional[str] = None
    nominal: Optional[int] = None
    name: Optional[str] = None
    value: Optional[float] = None
    previous: Optional[float] = None


class CurrencyRead(CurrencyBase):
    id: int
    fetch_id: Optional[int] = None
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class FetchRecordRead(BaseModel):
    id: int
    source: str
    payload: Any
    fetched_at: Optional[datetime]

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    nats_connected: bool
    background_running: bool
    last_fetch: Optional[FetchRecordRead] = None
    last_fetch_error: Optional[str] = None

    class Config:
        from_attributes = True
