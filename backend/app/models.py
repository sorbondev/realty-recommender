"""ORM-модели предметной области «недвижимость».

Модель данных отражает основные сущности рекомендательного сервиса:
пользователь, объект недвижимости, история просмотров, избранное и
сохранённые предпочтения пользователя.
"""
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    views = relationship("ViewHistory", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    preference = relationship("UserPreference", back_populates="user", uselist=False,
                              cascade="all, delete-orphan")


class Property(Base):
    """Объект недвижимости, сдаваемый/продаваемый."""
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    deal_type = Column(String(20), default="rent")     # rent | sale
    property_type = Column(String(30), default="flat") # flat | room | house | commercial
    price = Column(Float, nullable=False, index=True)
    rooms = Column(Integer, default=1, index=True)
    area = Column(Float, default=0.0)                   # площадь, м²
    floor = Column(Integer, default=1)
    city = Column(String(80), default="", index=True)
    address = Column(String(255), default="")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    metro = Column(String(80), default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    views = relationship("ViewHistory", back_populates="property", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="property", cascade="all, delete-orphan")


class ViewHistory(Base):
    """Факт просмотра объекта пользователем — основа для анализа поведения."""
    __tablename__ = "view_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), index=True)
    # Неявная оценка интереса: 1 — просмотр, выше — повторные/долгие просмотры.
    weight = Column(Float, default=1.0)
    viewed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="views")
    property = relationship("Property", back_populates="views")


class Favorite(Base):
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "property_id", name="uix_user_property"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="favorites")
    property = relationship("Property", back_populates="favorites")


class UserPreference(Base):
    """Явные предпочтения пользователя (фильтр по умолчанию для подбора)."""
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    deal_type = Column(String(20), default="rent")
    property_type = Column(String(30), default="")
    price_min = Column(Float, default=0.0)
    price_max = Column(Float, default=0.0)
    rooms = Column(Integer, default=0)
    city = Column(String(80), default="")
    # «Якорная» точка интереса для геопространственного поиска.
    center_lat = Column(Float, default=0.0)
    center_lon = Column(Float, default=0.0)
    radius_km = Column(Float, default=5.0)

    user = relationship("User", back_populates="preference")
