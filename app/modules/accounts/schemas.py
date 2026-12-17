from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict

from app.modules.accounts.models import AccountStatus, AccountType


# shared fields for account schemas
class AccountBase(BaseModel):
    account_type: AccountType


# data needed to open a new account
class AccountCreate(AccountBase):
    iduser: int


# only status can be updated on an account
class AccountUpdate(BaseModel):
    status: AccountStatus | None = None


# account data returned by the api
class AccountResponse(AccountBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_number: str
    balance: Decimal
    status: AccountStatus
    opening_date: datetime
    iduser: int
