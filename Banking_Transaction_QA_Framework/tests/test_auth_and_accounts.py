def test_register_and_login_success(client):
    assert client.post("/api/v1/auth/register", json={"email":"new@example.test",
           "password":"StrongPass123"}).status_code == 201
    login = client.post("/api/v1/auth/login", json={"email":"new@example.test",
                         "password":"StrongPass123"})
    assert login.status_code == 200 and login.json()["token_type"] == "bearer"

def test_duplicate_email_rejected(client):
    data = {"email":"duplicate@example.test", "password":"StrongPass123"}
    assert client.post("/api/v1/auth/register", json=data).status_code == 201
    assert client.post("/api/v1/auth/register", json=data).status_code == 409

def test_wrong_password_rejected(client):
    client.post("/api/v1/auth/register", json={"email":"wrong@example.test",
                       "password":"StrongPass123"})
    response = client.post("/api/v1/auth/login", json={"email":"wrong@example.test",
                                "password":"BadPassword123"})
    assert response.status_code == 401

def test_account_requires_authentication(client):
    assert client.post("/api/v1/accounts", json={"currency":"INR"}).status_code == 401

def test_user_cannot_read_another_users_account(client, two_accounts):
    client.post("/api/v1/auth/register", json={"email":"other@example.test",
                       "password":"OtherPass123"})
    token = client.post("/api/v1/auth/login", json={"email":"other@example.test",
                            "password":"OtherPass123"}).json()["access_token"]
    response = client.get(f"/api/v1/accounts/{two_accounts[0]['id']}",
                          headers={"Authorization":f"Bearer {token}"})
    assert response.status_code == 404
