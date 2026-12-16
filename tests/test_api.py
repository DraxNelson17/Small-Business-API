import pytest

from app import create_app
from app.extensions import db
from config import TestConfig


@pytest.fixture()
def client():
    app = create_app(TestConfig)
    with app.app_context():
        yield app.test_client()
        db.drop_all()


@pytest.fixture()
def auth(client):
    creds = {"email": "owner@shop.com", "password": "supersecret1"}
    client.post("/auth/register", json=creds)
    token = client.post("/auth/login", json=creds).get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_and_login(client):
    creds = {"email": "a@b.com", "password": "longenough1"}
    assert client.post("/auth/register", json=creds).status_code == 201
    assert client.post("/auth/register", json=creds).status_code == 409
    assert client.post("/auth/login", json=creds).status_code == 200
    bad = client.post("/auth/login", json={**creds, "password": "nope-nope"})
    assert bad.status_code == 401


def test_register_validation(client):
    r = client.post("/auth/register", json={"email": "not-an-email", "password": "short"})
    assert r.status_code == 400
    assert "email" in r.get_json()["error"]["details"]
    assert "password" in r.get_json()["error"]["details"]


def test_endpoints_require_token(client):
    assert client.get("/customers").status_code == 401
    assert client.get("/products", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_customer_crud(client, auth):
    r = client.post("/customers", json={"name": "Thandi", "email": "t@x.com"}, headers=auth)
    assert r.status_code == 201
    cid = r.get_json()["id"]

    assert client.post("/customers", json={"name": "Dup", "email": "t@x.com"}, headers=auth).status_code == 409
    assert client.get(f"/customers/{cid}", headers=auth).get_json()["name"] == "Thandi"

    r = client.put(f"/customers/{cid}", json={"phone": "0821234567"}, headers=auth)
    assert r.get_json()["phone"] == "0821234567"

    assert client.delete(f"/customers/{cid}", headers=auth).status_code == 204
    assert client.get(f"/customers/{cid}", headers=auth).status_code == 404


def test_product_crud_and_validation(client, auth):
    r = client.post("/products", json={"name": "Tea", "price": 49.99, "stock": 5}, headers=auth)
    assert r.status_code == 201
    assert r.get_json()["price"] == 49.99
    pid = r.get_json()["id"]

    assert client.post("/products", json={"name": "Bad", "price": -1}, headers=auth).status_code == 400

    r = client.put(f"/products/{pid}", json={"price": 59.5}, headers=auth)
    assert r.get_json()["price"] == 59.5

    r = client.get("/products?q=tea", headers=auth)
    assert r.get_json()["total"] == 1


def test_swagger_docs_load(client):
    assert client.get("/docs/").status_code == 200
    spec = client.get("/apispec_1.json").get_json()
    assert "/customers" in spec["paths"]
