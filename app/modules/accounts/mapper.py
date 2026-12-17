from decimal import Decimal

from app.modules.accounts.models import Account
from app.modules.accounts.schemas import AccountCreate, AccountResponse, AccountUpdate


# turns the create schema into an account model
def to_entity(dto: AccountCreate, account_number: str) -> Account:
    return Account(
        **dto.model_dump(),
        account_number=account_number,
        balance=Decimal("0.00"),
    )


# copies only the fields that were sent onto the account
def update_entity(account: Account, dto: AccountUpdate) -> Account:
    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(account, field, value)
    return account


# turns the account model into the response schema
def to_response(account: Account) -> AccountResponse:
    return AccountResponse.model_validate(account)
