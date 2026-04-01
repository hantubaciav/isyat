"""Data models for API responses."""
from typing import List, Optional
from datetime import date
from pydantic import BaseModel, Field
from decimal import Decimal

class OhlcvRecord(BaseModel):
    """Raw API response record."""
    HGDG_TARIH: str = Field(..., alias="HGDG_TARIH")
    HGDG_AOF: Decimal = Field(..., alias="HGDG_AOF")  # Open
    HGDG_MIN: Decimal = Field(..., alias="HGDG_MIN")  # Low
    HGDG_MAX: Decimal = Field(..., alias="HGDG_MAX")  # High
    HGDG_KAPANIS: Decimal = Field(..., alias="HGDG_KAPANIS")  # Close
    HGDG_HACIM: Optional[int] = Field(None, alias="HGDG_HACIM")  # Volume

class ApiResponse(BaseModel):
    """Complete API response."""
    ok: bool
    errorCode: int
    errorDescription: Optional[str] = None
    transactionId: Optional[str] = None
    value: List[OhlcvRecord] = []