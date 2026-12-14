import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app  # noqa: E402
from version import APP_VERSION  # noqa: E402

client = app.test_client()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert APP_VERSION in r.get_json()["version"]


def test_index_shows_version():
    assert APP_VERSION in client.get("/").get_data(as_text=True)


def test_add_and_list_items():
    assert client.post("/api/items", json={"name": "a"}).status_code == 201
    assert "a" in client.get("/api/items").get_json()


def test_add_item_validation():
    assert client.post("/api/items", json={}).status_code == 400


def test_metrics_endpoint():
    client.get("/health")
    body = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in body
