from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator

class RegisterRequest(BaseModel):
    email: str = Field(min_length=6, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    @field_validator("email")
    @classmethod
    def valid_email(cls, value):
        value = value.strip().lower()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return value

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class AccountCreateRequest(BaseModel):
    currency: str = Field(default="INR", min_length=3, max_length=3)
    initial_deposit: Decimal = Field(default=Decimal("0.00"), ge=0, le=999999999999)
    @field_validator("currency")
    @classmethod
    def currency_upper(cls, value):
        return value.upper()

class AccountResponse(BaseModel):
    id: int
    owner_id: int
    currency: str
    balance: Decimal
    model_config = ConfigDict(from_attributes=True)

class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: Decimal = Field(gt=0, le=999999999999)
    currency: str = Field(min_length=3, max_length=3)
    @field_validator("currency")
    @classmethod
    def currency_upper(cls, value):
        return value.upper()

class TransferResponse(BaseModel):
    transaction_id: int
    from_account_id: int
    to_account_id: int
    amount: Decimal
    currency: str
    status: str

class TransactionResponse(BaseModel):
    id: int
    from_account_id: int
    to_account_id: int
    amount: Decimal
    currency: str
    status: str
    idempotency_key: str
