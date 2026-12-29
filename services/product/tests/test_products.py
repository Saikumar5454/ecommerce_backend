import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services import s3

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestSession = sessionmaker(bind=engine)


def override_db():
    with TestSession() as db:
        yield db


@pytest.fixture
def client():
    """Each test gets an empty in-memory database."""
    Base.metadata.create_all(engine)
    app.dependency_overrides[get_db] = override_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def add_product(client, **overrides):
    data = {"name": "Mug", "price": "199.00", "stock": 5, **overrides}
    return client.post("/api/products", json=data)


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_and_get_product(client):
    created = add_product(client, description="Ceramic mug")
    assert created.status_code == 201

    res = client.get(f"/api/products/{created.json()['id']}")
    assert res.status_code == 200
    assert res.json()["name"] == "Mug"
    assert res.json()["description"] == "Ceramic mug"
    assert res.json()["price"] == "199.00"
    assert res.json()["image_url"] is None


def test_missing_product(client):
    assert client.get("/api/products/999").status_code == 404


@pytest.mark.parametrize(
    "bad_field",
    [{"name": ""}, {"price": -1}, {"price": 0}, {"stock": -5}],
)
def test_invalid_input_is_rejected(client, bad_field):
    assert add_product(client, **bad_field).status_code == 422


def test_pagination(client):
    for name in ["One", "Two", "Three"]:
        add_product(client, name=name)

    res = client.get("/api/products?skip=1&limit=1")
    assert [p["name"] for p in res.json()] == ["Two"]  # newest first
    assert client.get("/api/products?limit=101").status_code == 422


def test_upload_without_bucket(client, monkeypatch):
    monkeypatch.setattr(settings, "s3_bucket", "")
    res = client.post("/api/products/upload-url", json={"content_type": "image/png"})
    assert res.status_code == 503


def test_upload_unsupported_type(client, monkeypatch):
    monkeypatch.setattr(settings, "s3_bucket", "test-bucket")
    res = client.post("/api/products/upload-url", json={"content_type": "application/pdf"})
    assert res.status_code == 400


def test_upload_url_success(client, monkeypatch):
    fake = {"key": "images/products/a.png", "url": "https://example.com", "fields": {}}
    monkeypatch.setattr(settings, "s3_bucket", "test-bucket")
    monkeypatch.setattr(s3, "create_upload", lambda content_type: fake)  # no real AWS call

    res = client.post("/api/products/upload-url", json={"content_type": "image/png"})
    assert res.status_code == 200
    assert res.json() == fake