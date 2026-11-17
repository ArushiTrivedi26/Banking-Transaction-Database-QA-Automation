def do_transfer(client, headers, source, destination, amount="5000.00",
                key="transfer-key-0001", currency="INR"):
    return client.post("/api/v1/transfers",
        headers={**headers, "Idempotency-Key":key},
        json={"from_account_id":source["id"], "to_account_id":destination["id"],
              "amount":amount, "currency":currency})

def test_valid_transfer_updates_both_balances(client, customer, two_accounts):
    a,b = two_accounts
    response = do_transfer(client, customer["headers"], a, b)
    assert response.status_code == 201
    assert response.json()["status"] == "CONFIRMED"
    assert client.get(f"/api/v1/accounts/{a['id']}", headers=customer["headers"]).json()["balance"] == "45000.00"
    assert client.get(f"/api/v1/accounts/{b['id']}", headers=customer["headers"]).json()["balance"] == "15000.00"

def test_insufficient_funds_does_not_change_balance(client, customer, two_accounts):
    a,b = two_accounts
    response = do_transfer(client, customer["headers"], a, b, "999999", "insufficient-key-01")
    assert response.status_code == 422
    assert client.get(f"/api/v1/accounts/{a['id']}", headers=customer["headers"]).json()["balance"] == "50000.00"

def test_same_account_transfer_rejected(client, customer, two_accounts):
    a,_ = two_accounts
    assert do_transfer(client, customer["headers"], a, a, key="same-account-key-01").status_code == 422

def test_zero_and_negative_amount_rejected(client, customer, two_accounts):
    a,b = two_accounts
    assert do_transfer(client, customer["headers"], a, b, "0", "zero-amount-key-01").status_code == 422
    assert do_transfer(client, customer["headers"], a, b, "-1", "negative-amount-key-01").status_code == 422

def test_duplicate_idempotency_key_does_not_double_transfer(client, customer, two_accounts):
    a,b = two_accounts
    first = do_transfer(client, customer["headers"], a, b, key="duplicate-key-0001")
    second = do_transfer(client, customer["headers"], a, b, key="duplicate-key-0001")
    assert first.status_code == 201 and second.status_code == 200
    assert first.json()["transaction_id"] == second.json()["transaction_id"]
    assert client.get(f"/api/v1/accounts/{a['id']}", headers=customer["headers"]).json()["balance"] == "45000.00"

def test_idempotency_key_reuse_with_different_amount_rejected(client, customer, two_accounts):
    a,b = two_accounts
    do_transfer(client, customer["headers"], a, b, "1000", "reused-key-0001")
    assert do_transfer(client, customer["headers"], a, b, "2000", "reused-key-0001").status_code == 409

def test_currency_mismatch_rejected(client, customer, two_accounts):
    a,b = two_accounts
    assert do_transfer(client, customer["headers"], a, b, currency="USD",
                       key="currency-key-0001").status_code == 422

def test_unknown_destination_rejected(client, customer, two_accounts):
    a,_ = two_accounts
    assert do_transfer(client, customer["headers"], a, {"id":999999},
                       key="unknown-destination-01").status_code == 404
