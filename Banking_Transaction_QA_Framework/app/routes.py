from decimal import Decimal
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import current_user
from app.models import Account, Transaction, User
from app.schemas import (AccountCreateRequest, AccountResponse, LoginRequest, RegisterRequest,
                         TokenResponse, TransactionResponse, TransferRequest, TransferResponse)
from app.security import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/v1")

@router.post("/auth/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email}

@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_token(str(user.id)))

@router.post("/accounts", response_model=AccountResponse, status_code=201)
def create_account(payload: AccountCreateRequest, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    if payload.currency not in {"INR", "USD", "EUR"}:
        raise HTTPException(status_code=422, detail="Unsupported currency")
    account = Account(owner_id=user.id, currency=payload.currency, balance=payload.initial_deposit)
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

@router.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account(account_id: int, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if account is None or account.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Account not found")
    return account

@router.post("/transfers", response_model=TransferResponse, status_code=201)
def transfer(payload: TransferRequest,
             idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=8, max_length=100),
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    existing = db.scalar(select(Transaction).where(Transaction.idempotency_key == idempotency_key))
    if existing:
        same = (existing.from_account_id == payload.from_account_id
                and existing.to_account_id == payload.to_account_id
                and existing.amount == payload.amount and existing.currency == payload.currency)
        if not same:
            raise HTTPException(status_code=409, detail="Idempotency key already used with different request")
        return TransferResponse(transaction_id=existing.id, from_account_id=existing.from_account_id,
                                to_account_id=existing.to_account_id, amount=existing.amount,
                                currency=existing.currency, status=existing.status)
    if payload.from_account_id == payload.to_account_id:
        raise HTTPException(status_code=422, detail="Source and destination accounts must differ")
    # PostgreSQL honors FOR UPDATE; SQLite is used only for lightweight local tests.
    source = db.scalar(select(Account).where(Account.id == payload.from_account_id).with_for_update())
    destination = db.scalar(select(Account).where(Account.id == payload.to_account_id).with_for_update())
    if source is None or source.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Source account not found")
    if destination is None:
        raise HTTPException(status_code=404, detail="Destination account not found")
    if source.currency != destination.currency or source.currency != payload.currency:
        raise HTTPException(status_code=422, detail="Account and transfer currencies must match")
    if source.balance < payload.amount:
        raise HTTPException(status_code=422, detail="Insufficient funds")
    source.balance = Decimal(source.balance) - payload.amount
    destination.balance = Decimal(destination.balance) + payload.amount
    row = Transaction(from_account_id=source.id, to_account_id=destination.id,
                      amount=payload.amount, currency=payload.currency,
                      status="CONFIRMED", idempotency_key=idempotency_key)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate request detected")
    db.refresh(row)
    return TransferResponse(transaction_id=row.id, from_account_id=source.id,
                            to_account_id=destination.id, amount=row.amount,
                            currency=row.currency, status=row.status)

@router.get("/accounts/{account_id}/transactions", response_model=list[TransactionResponse])
def history(account_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if account is None or account.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Account not found")
    return db.scalars(select(Transaction).where(
        (Transaction.from_account_id == account_id) | (Transaction.to_account_id == account_id)
    ).order_by(Transaction.id.desc())).all()
