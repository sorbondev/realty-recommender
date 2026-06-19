"""Pydantic-схемы (DTO) для валидации запросов и сериализации ответов API."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Property ----------
class PropertyBase(BaseModel):
    title: str
    description: str = ""
    deal_type: str = "rent"
    property_type: str = "flat"
    price: float = Field(gt=0)
    rooms: int = Field(default=1, ge=0)
    area: float = Field(default=0.0, ge=0)
    floor: int = 1
    city: str = ""
    address: str = ""
    latitude: float
    longitude: float
    metro: str = ""


class PropertyCreate(PropertyBase):
    pass


class PropertyOut(PropertyBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool
    created_at: datetime


class PropertyWithScore(PropertyOut):
    """Объект с предсказанной оценкой релевантности (для выдачи рекомендаций)."""
    score: float = 0.0
    distance_km: Optional[float] = None
    reason: str = ""


# ---------- User ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    created_at: datetime


# ---------- Views / Favorites ----------
class ViewCreate(BaseModel):
    user_id: int
    property_id: int
    weight: float = 1.0


class FavoriteCreate(BaseModel):
    user_id: int
    property_id: int


# ---------- Preferences ----------
class PreferenceIn(BaseModel):
    deal_type: str = "rent"
    property_type: str = ""
    price_min: float = 0.0
    price_max: float = 0.0
    rooms: int = 0
    city: str = ""
    center_lat: float = 0.0
    center_lon: float = 0.0
    radius_km: float = 5.0


class PreferenceOut(PreferenceIn):
    model_config = ConfigDict(from_attributes=True)
    user_id: int


# ---------- Search ----------
class SearchQuery(BaseModel):
    deal_type: Optional[str] = None
    property_type: Optional[str] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    rooms: Optional[int] = None
    city: Optional[str] = None
    # Геопространственная фильтрация: центр + радиус, км.
    center_lat: Optional[float] = None
    center_lon: Optional[float] = None
    radius_km: Optional[float] = None
    limit: int = 50
