from sqlalchemy import select
from app.main import app
from app.models import Transaction

def test_transfer_creates_one_ledger_row(client, customer, two_accounts):
    a,b = two_accounts
    response = client.post("/api/v1/transfers",
        headers={**customer["headers"], "Idempotency-Key":"db-check-key-0001"},
        json={"from_account_id":a["id"], "to_account_id":b["id"],
              "amount":"250.00", "currency":"INR"})
    assert response.status_code == 201
    db = app.state.testing_session_factory()
    try:
        rows = db.scalars(select(Transaction).where(
            Transaction.idempotency_key == "db-check-key-0001")).all()
        assert len(rows) == 1
        assert str(rows[0].amount) == "250.00"
        assert rows[0].status == "CONFIRMED"
    finally:
        db.close()

def test_transaction_history_returns_transfer(client, customer, two_accounts):
    a,b = two_accounts
    client.post("/api/v1/transfers",
        headers={**customer["headers"], "Idempotency-Key":"history-check-key-01"},
        json={"from_account_id":a["id"], "to_account_id":b["id"],
              "amount":"100.00", "currency":"INR"})
    response = client.get(f"/api/v1/accounts/{a['id']}/transactions",
                          headers=customer["headers"])
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["amount"] == "100.00"
