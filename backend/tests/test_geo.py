"""Тесты геопространственного поиска."""
from types import SimpleNamespace

from app.services.geo import distance_km, within_radius


def test_distance_known_pair():
    # Две точки в центре Москвы на удалении ~7–8 км.
    d = distance_km(55.751244, 37.617300, 55.703304, 37.530856)
    assert 7 < d < 9


def test_within_radius_filters_and_sorts():
    items = [
        SimpleNamespace(id=1, latitude=55.7510, longitude=37.6170),  # близко
        SimpleNamespace(id=2, latitude=55.9000, longitude=37.9000),  # далеко
        SimpleNamespace(id=3, latitude=55.7520, longitude=37.6180),  # близко
    ]
    res = within_radius(items, 55.7512, 37.6173, radius_km=5)
    ids = [obj.id for obj, _ in res]
    assert 2 not in ids
    assert ids[0] == 1  # ближайший первым
