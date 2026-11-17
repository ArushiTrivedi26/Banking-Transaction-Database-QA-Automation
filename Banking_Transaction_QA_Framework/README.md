# Banking Transaction & Database QA Automation Framework

A local learning project that tests a simulated banking API. It covers API testing, business rules, database integrity, idempotency, authorization, contract checks, load testing, reports and CI.

**Safety:** fake accounts and fake money only. This is not connected to a real bank and is not production banking software.

## Quick start
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API documentation.

## Run tests
```bash
pytest
pytest --html=reports/pytest-report.html --self-contained-html
```

## What is included
- FastAPI demo banking service: register, login, create account, check balance, transfer and transaction history.
- JWT authentication and account-owner authorization.
- SQLAlchemy models with SQLite default and PostgreSQL support.
- Atomic transfer flow, balance validation and idempotency-key protection.
- Pytest + HTTPX tests for positive, negative, edge, security and database cases.
- Pydantic validation and OpenAPI contract smoke test.
- Optional Schemathesis contract testing.
- Locust load-test starter.
- Allure and pytest-html report support.
- Docker Compose PostgreSQL, Dockerfile, GitHub Actions and Jenkinsfile.

## PostgreSQL
```bash
docker compose up -d db
```
Set `DATABASE_URL=postgresql+psycopg://qa_user:qa_password@localhost:5432/banking_qa` in `.env`, then start the app. SQLite is the default for quick local tests.

## Example manual flow
1. POST `/api/v1/auth/register` with `{"email":"arushi@example.test","password":"DemoPass123"}`.
2. POST `/api/v1/auth/login`, copy `access_token`.
3. POST `/api/v1/accounts` with bearer token and `{"currency":"INR","initial_deposit":"50000.00"}`.
4. Create another user/account, then POST `/api/v1/transfers` with header `Idempotency-Key: transfer-demo-001` and body containing `from_account_id`, `to_account_id`, `amount`, `currency`.

## Test coverage
Valid transfer; insufficient funds; zero/negative amount; same-account transfer; currency mismatch; unknown destination; duplicate idempotency key; conflicting reuse of key; invalid login; duplicate registration; missing authentication; cross-user account access; database ledger row; transaction history; response schema; health check.

## Optional tools
```bash
pip install -r requirements-contract.txt
schemathesis run http://127.0.0.1:8000/openapi.json

pip install -r requirements-performance.txt
locust -f performance/locustfile.py --host http://127.0.0.1:8000
```
For Locust, set `LOCUST_EMAIL`, `LOCUST_PASSWORD`, and `LOCUST_ACCOUNT_ID`.

## Important limitations
This is an educational starter, not a certified financial system. It omits real payment rails, KYC/AML, regulatory controls, production key management, external payment reconciliation and complete distributed concurrency controls. Use PostgreSQL to study row locking; SQLite does not behave the same way.
