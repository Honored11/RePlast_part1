def test_register_login_and_current_user(client):
    registered = client.post("/api/v1/auth/register", json={
        "email": "collector@example.com", "password": "StrongPass123",
        "full_name": "Test Collector", "role": "COLLECTOR"})
    assert registered.status_code == 201
    assert "password_hash" not in registered.json()
    login = client.post("/api/v1/auth/login", json={
        "email": "COLlector@example.com", "password": "StrongPass123"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "collector@example.com"

def test_authentication_rejects_wrong_password_and_missing_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "operator@example.com", "password": "StrongPass123",
        "full_name": "Test Operator", "role": "OPERATOR"})
    bad = client.post("/api/v1/auth/login", json={
        "email": "operator@example.com", "password": "WrongPass123"})
    assert bad.status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401
