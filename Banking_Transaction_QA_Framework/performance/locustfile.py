import os
from locust import HttpUser, between, task

class BankingUser(HttpUser):
    wait_time = between(1, 3)
    def on_start(self):
        email = os.getenv("LOCUST_EMAIL", "load-user@example.test")
        password = os.getenv("LOCUST_PASSWORD", "DemoPass123")
        self.client.post("/api/v1/auth/register", json={"email":email, "password":password})
        login = self.client.post("/api/v1/auth/login",
                                 json={"email":email, "password":password})
        self.token = login.json().get("access_token") if login.status_code == 200 else None
        self.headers = {"Authorization":f"Bearer {self.token}"} if self.token else {}

    @task(3)
    def health(self):
        self.client.get("/health", name="GET /health")

    @task(2)
    def openapi(self):
        self.client.get("/openapi.json", name="GET /openapi.json")

    @task(1)
    def account_balance(self):
        account_id = os.getenv("LOCUST_ACCOUNT_ID")
        if account_id and self.token:
            self.client.get(f"/api/v1/accounts/{account_id}", headers=self.headers,
                            name="GET /accounts/{id}")
