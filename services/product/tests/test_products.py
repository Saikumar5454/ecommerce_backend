from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
TestSession = sessionmaker(bind=engine)


def override_db():
    with TestSession() as db:
        yield db


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


def test_create_and_list_product():
    res = client.post("/api/products", json={"name": "Mug", "price": "199.00", "stock": 5})
    assert res.status_code == 201
    assert client.get("/api/products").json()[0]["name"] == "Mug"


def test_missing_product():
    assert client.get("/api/products/999").status_code == 404
