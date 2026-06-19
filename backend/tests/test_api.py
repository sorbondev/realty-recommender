"""Интеграционные тесты REST API через TestClient."""


def _make_property(client, **kw):
    payload = {
        "title": "Тестовая квартира", "deal_type": "rent", "property_type": "flat",
        "price": 50000, "rooms": 2, "area": 55, "city": "Москва",
        "latitude": 55.75, "longitude": 37.62,
    }
    payload.update(kw)
    return client.post("/api/properties", json=payload).json()


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_create_and_get_property(client):
    prop = _make_property(client)
    assert prop["id"] > 0
    got = client.get(f"/api/properties/{prop['id']}")
    assert got.status_code == 200
    assert got.json()["title"] == "Тестовая квартира"


def test_geo_search(client):
    _make_property(client, latitude=55.7510, longitude=37.6170)   # центр
    _make_property(client, latitude=55.9000, longitude=37.9000)   # далеко
    resp = client.post("/api/properties/search", json={
        "center_lat": 55.7512, "center_lon": 37.6173, "radius_km": 5,
    })
    assert resp.status_code == 200
    assert len(resp.json()) == 1  # только объект в радиусе


def test_recommendation_flow(client):
    u1 = client.post("/api/users", json={"name": "U1", "email": "u1@e.com"}).json()
    u2 = client.post("/api/users", json={"name": "U2", "email": "u2@e.com"}).json()
    p1 = _make_property(client)
    p2 = _make_property(client, title="Вторая")
    # Оба пользователя смотрят p1 и p2; третий пользователь — только p1.
    for u in (u1, u2):
        for p in (p1, p2):
            client.post("/api/views", json={"user_id": u["id"], "property_id": p["id"]})
    u3 = client.post("/api/users", json={"name": "U3", "email": "u3@e.com"}).json()
    client.post("/api/views", json={"user_id": u3["id"], "property_id": p1["id"]})

    rec = client.get(f"/api/recommendations/{u3['id']}")
    assert rec.status_code == 200
    ids = [r["id"] for r in rec.json()]
    assert p2["id"] in ids  # коллаборативная фильтрация предлагает p2
