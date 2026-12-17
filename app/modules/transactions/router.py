from datetime import datetime
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import PaginatedResponse
from app.modules.transactions.dependencies import get_transaction_service
from app.modules.transactions.models import TransactionType
from app.modules.transactions.schemas import (
    DepositCreate,
    TransactionResponse,
    TransferCreate,
    WithdrawalCreate,
)
from app.modules.transactions.service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


# deposit money into an active account
@router.post(
    "/deposit",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Make a deposit",
)
def make_deposit(
    dto: DepositCreate,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    return transaction_service.deposit(dto)


# withdraw money from an active account within limits
@router.post(
    "/withdraw",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Make a withdrawal",
)
def make_withdrawal(
    dto: WithdrawalCreate,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    return transaction_service.withdraw(dto)


# transfer money between two active accounts of the same client
@router.post(
    "/transfer",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Make an internal transfer",
)
def make_transfer(
    dto: TransferCreate,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    return transaction_service.transfer(dto)


# list filter sort and paginate transaction history
@router.get(
    "",
    response_model=PaginatedResponse[TransactionResponse],
    summary="List transactions with filters and sorting",
)
def list_transactions(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    account_id: int | None = Query(default=None),
    client_id: int | None = Query(default=None),
    manager_id: int | None = Query(default=None),
    transaction_type: TransactionType | None = Query(default=None, alias="type"),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    min_amount: Decimal | None = Query(default=None, ge=0),
    max_amount: Decimal | None = Query(default=None, ge=0),
    sort_by: Literal["date", "amount"] = Query(default="date"),
    sort_order: Literal["asc", "desc"] = Query(default="desc"),
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    return transaction_service.list_transactions(
        page=page,
        size=size,
        account_id=account_id,
        client_id=client_id,
        manager_id=manager_id,
        transaction_type=transaction_type,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
        sort_by=sort_by,
        sort_order=sort_order,
    )


# get one transaction by id
@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Get transaction by ID",
)
def get_transaction(
    transaction_id: int,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    return transaction_service.get_transaction(transaction_id)
