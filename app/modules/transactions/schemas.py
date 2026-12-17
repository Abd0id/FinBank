from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.modules.transactions.models import TransactionType


# data needed to make a deposit
class DepositCreate(BaseModel):
    idaccount: int
    amount: Decimal = Field(gt=0)
    reason: str | None = Field(default=None, max_length=255)


# data needed to make a withdrawal
class WithdrawalCreate(BaseModel):
    idaccount: int
    amount: Decimal = Field(gt=0)
    reason: str | None = Field(default=None, max_length=255)


# data needed to transfer money between two accounts
class TransferCreate(BaseModel):
    idsource_account: int
    iddestination_account: int
    amount: Decimal = Field(gt=0)
    reason: str | None = Field(default=None, max_length=255)


# transaction data returned by the api
class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: TransactionType
    amount: Decimal
    date: datetime
    reason: str | None
