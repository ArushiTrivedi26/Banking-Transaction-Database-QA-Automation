# Architecture

```text
Pytest + HTTPX
      |
      v
 FastAPI routes
      |
      v
Validation + transfer business rules
      |
      v
 SQLAlchemy transaction layer
      |
      v
SQLite (local) / PostgreSQL (Docker)
```

Tests override the database dependency and use an isolated SQLite database, so they do not touch the developer's local data.
