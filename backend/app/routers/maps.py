"""Маршруты интеграции с Яндекс.Картами."""
from fastapi import APIRouter

from app.services.yandex_maps import geocode, map_config

router = APIRouter(prefix="/api/maps", tags=["maps"])


@router.get("/config")
def get_map_config():
    """Конфигурация карты для фронтенда (режим live/demo, центр, зум)."""
    return map_config()


@router.get("/geocode")
def geocode_address(address: str):
    """Геокодировать адрес (в демо-режиме возвращается заглушка координат)."""
    return geocode(address)
