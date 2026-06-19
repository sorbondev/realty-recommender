"""Геопространственный поиск.

Расстояние между двумя точками по координатам вычисляется с помощью
geopy.distance.geodesic (модель эллипсоида WGS-84). Это позволяет
фильтровать объекты по радиусу вокруг выбранной пользователем точки без
СУБД-расширений уровня PostGIS.

Если в продакшене подключается PostGIS, тот же интерфейс можно заменить на
SQL-запрос с оператором ST_DWithin без изменения вызывающего кода.
"""
from typing import Iterable

from geopy.distance import geodesic


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Расстояние между двумя географическими точками в километрах."""
    result_km: float = geodesic((lat1, lon1), (lat2, lon2)).km
    return result_km


def within_radius(items: Iterable, center_lat: float, center_lon: float,
                  radius_km: float) -> list[tuple[object, float]]:
    """Отфильтровать объекты, попадающие в радиус, и вернуть их с расстоянием.

    :param items: объекты с атрибутами latitude / longitude
    :return: список кортежей (объект, расстояние_км), отсортированный по близости
    """
    result: list[tuple[object, float]] = []
    for item in items:
        d: float = distance_km(center_lat, center_lon, item.latitude, item.longitude)
        if d <= radius_km:
            result.append((item, round(d, 3)))
    result.sort(key=lambda pair: pair[1])
    return result
