# Database integrity

Tables:
- users: customer identity and password hash
- accounts: account owner, currency and current balance
- transactions: transfer ledger and unique idempotency key

Invariants:
- successful transfer debits and credits the same amount
- rejected transfer does not change balances
- successful transfer creates one ledger row
- idempotency keys are unique
- users only access their own accounts

Use PostgreSQL to learn realistic row locking. SQLite is for fast local tests and does not provide equivalent row-level locking.
