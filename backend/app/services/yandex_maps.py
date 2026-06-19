"""Интеграция с Яндекс.Картами.

Модуль инкапсулирует работу с Геокодером Яндекс.Карт. Если API-ключ не задан
(переменная YANDEX_MAPS_API_KEY пуста), сервис переходит в ДЕМО-РЕЖИМ и
возвращает детерминированную заглушку координат, рассчитанную из строки
адреса. Это позволяет запускать и демонстрировать систему без платного ключа.

Чтобы включить реальное геокодирование, достаточно указать ключ в .env —
код вызова при этом не меняется.
"""
import hashlib

import httpx

from app.config import settings

GEOCODER_URL: str = "https://geocode-maps.yandex.ru/1.x/"

# Приблизительный «бокс» Москвы для генерации правдоподобных демо-координат.
_DEMO_LAT_RANGE: tuple[float, float] = (55.70, 55.85)
_DEMO_LON_RANGE: tuple[float, float] = (37.45, 37.75)


def _demo_coordinates(address: str) -> tuple[float, float]:
    """Детерминированная заглушка: одинаковый адрес → одинаковые координаты."""
    digest: str = hashlib.md5(address.encode("utf-8"), usedforsecurity=False).hexdigest()
    a: float = int(digest[:8], 16) / 0xFFFFFFFF
    b: float = int(digest[8:16], 16) / 0xFFFFFFFF
    lat: float = _DEMO_LAT_RANGE[0] + a * (_DEMO_LAT_RANGE[1] - _DEMO_LAT_RANGE[0])
    lon: float = _DEMO_LON_RANGE[0] + b * (_DEMO_LON_RANGE[1] - _DEMO_LON_RANGE[0])
    return round(lat, 6), round(lon, 6)


def geocode(address: str) -> dict:
    """Вернуть координаты адреса.

    :return: {"lat": float, "lon": float, "mode": "live"|"demo", "address": str}
    """
    if not settings.yandex_maps_api_key:
        lat: float
        lon: float
        lat, lon = _demo_coordinates(address)
        return {"lat": lat, "lon": lon, "mode": "demo", "address": address}

    params: dict = {"apikey": settings.yandex_maps_api_key, "geocode": address,
                    "format": "json"}
    try:
        resp: httpx.Response = httpx.get(GEOCODER_URL, params=params, timeout=5.0)
        resp.raise_for_status()
        data: dict = resp.json()
        pos: str = (data["response"]["GeoObjectCollection"]["featureMember"][0]
                    ["GeoObject"]["Point"]["pos"])
        lon, lat = (float(x) for x in pos.split())
        return {"lat": lat, "lon": lon, "mode": "live", "address": address}
    except Exception:
        # Деградация до демо-режима при недоступности сервиса — система не падает.
        lat, lon = _demo_coordinates(address)
        return {"lat": lat, "lon": lon, "mode": "demo", "address": address}


def map_config() -> dict:
    """Конфигурация для фронтенда: режим карты и наличие ключа."""
    return {
        "has_api_key": bool(settings.yandex_maps_api_key),
        "mode": "live" if settings.yandex_maps_api_key else "demo",
        "default_center": {"lat": 55.751244, "lon": 37.618423},  # центр Москвы
        "default_zoom": 11,
    }
