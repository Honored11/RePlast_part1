from uuid import uuid4

from fastapi.testclient import TestClient

from app.microservices.authentication import app as authentication_app
from app.microservices.deliveries import app as deliveries_app
from app.microservices.inventory import app as inventory_app
from app.microservices.wallet import app as wallet_app
from app.stores import stock, wallets


def test_service_apis_are_separated():
    assert TestClient(authentication_app).get("/api/v1/deleveries").status_code == 404
    assert TestClient(deliveries_app).get("/api/v1/auth/me").status_code == 404
    assert TestClient(inventory_app).get(f"/api/v1/wallets/{uuid4()}").status_code == 404
    assert TestClient(wallet_app).get("/api/v1/stock").status_code == 404


def test_internal_stock_adjustment_is_idempotent():
    point_id = uuid4()
    payload = {
        "adjustment_id": "delivery-line-1",
        "buy_back_point_id": str(point_id),
        "material_type": "PET",
        "weight_kg": 10,
    }
    client = TestClient(inventory_app)

    assert client.post("/api/v1/internal/stock/adjustments", json=payload).status_code == 204
    assert client.post("/api/v1/internal/stock/adjustments", json=payload).status_code == 204

    assert stock.quantities[(point_id, "PET")] == 10


def test_internal_wallet_credit_is_idempotent():
    collector_id = uuid4()
    payload = {"delivery_id": str(uuid4()), "amount_xaf": 3000}
    client = TestClient(wallet_app)

    assert client.post(f"/api/v1/internal/wallets/{collector_id}/credits", json=payload).status_code == 204
    assert client.post(f"/api/v1/internal/wallets/{collector_id}/credits", json=payload).status_code == 204

    assert wallets.balances[collector_id] == 3000
