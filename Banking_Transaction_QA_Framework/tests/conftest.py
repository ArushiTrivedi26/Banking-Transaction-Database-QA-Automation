import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    app.state.testing_session_factory = TestingSession
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    del app.state.testing_session_factory
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture()
def customer(client):
    client.post("/api/v1/auth/register", json={"email": "customer@example.test",
                                                "password": "DemoPass123"})
    token = client.post("/api/v1/auth/login", json={"email": "customer@example.test",
                                                     "password": "DemoPass123"}).json()["access_token"]
    return {"token": token, "headers": {"Authorization": f"Bearer {token}"}}

@pytest.fixture()
def two_accounts(client, customer):
    h = customer["headers"]
    a = client.post("/api/v1/accounts", headers=h,
                    json={"currency": "INR", "initial_deposit": "50000.00"})
    b = client.post("/api/v1/accounts", headers=h,
                    json={"currency": "INR", "initial_deposit": "10000.00"})
    assert a.status_code == b.status_code == 201
    return a.json(), b.json()
