import json
from app import app

def test_index_page():
    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert b"GIF Shop" in res.data

def test_api_gifs():
    client = app.test_client()
    res = client.get("/api/gifs")
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert {"id", "name", "price", "url"}.issubset(set(data[0].keys()))

def test_cart_flow():
    client = app.test_client()
    # Start empty
    res = client.get("/api/cart")
    assert res.status_code == 200
    assert res.get_json()["items"] == []

    # Add an item
    res = client.post("/api/cart/add", json={"id": 1, "qty": 2})
    assert res.status_code == 200

    # Validate cart has qty 2
    res = client.get("/api/cart")
    payload = res.get_json()
    assert payload["items"][0]["qty"] == 2

    # Remove
    res = client.post("/api/cart/remove", json={"id": 1})
    assert res.status_code == 200
    res = client.get("/api/cart")
    assert res.get_json()["items"] == []
