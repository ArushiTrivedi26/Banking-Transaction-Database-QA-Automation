def test_health_response_shape(client):
    body = client.get("/health").json()
    assert body == {"status":"ok", "service":"banking-transaction-demo"}

def test_openapi_document_contains_transfer_endpoint(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/api/v1/transfers" in response.json()["paths"]
