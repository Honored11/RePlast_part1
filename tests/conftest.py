import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.stores import deliveries, stock, bales, wallets, auth

@pytest.fixture(autouse=True)
def reset_memory():
    deliveries.records.clear(); stock.quantities.clear(); stock.applied_adjustments.clear(); bales.records.clear()
    wallets.balances.clear(); wallets.payouts.clear(); wallets.applied_credits.clear()
    auth.users_by_email.clear(); auth.sessions.clear()
    yield

@pytest.fixture
def client(): return TestClient(app)
