from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import PaginatedResponse
from app.modules.accounts.dependencies import get_account_service
from app.modules.accounts.models import AccountStatus, AccountType
from app.modules.accounts.schemas import AccountCreate, AccountResponse
from app.modules.accounts.service import AccountService

router = APIRouter(prefix="/accounts", tags=["Accounts"])


# create a checking or savings account for a client
@router.post(
    "",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a bank account",
)
def create_account(
    dto: AccountCreate,
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.create_account(dto)


# list search and filter accounts for admin or manager scope
@router.get(
    "",
    response_model=PaginatedResponse[AccountResponse],
    summary="List accounts with search and filters",
)
def list_accounts(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    account_type: AccountType | None = Query(default=None),
    account_status: AccountStatus | None = Query(default=None, alias="status"),
    user_id: int | None = Query(default=None),
    manager_id: int | None = Query(default=None),
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.list_accounts(
        page=page,
        size=size,
        search=search,
        account_type=account_type,
        status=account_status,
        user_id=user_id,
        manager_id=manager_id,
    )


# view all accounts and balances belonging to a client
@router.get(
    "/clients/{client_id}",
    response_model=list[AccountResponse],
    summary="List accounts of a client",
)
def list_client_accounts(
    client_id: int,
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.list_client_accounts(client_id)


# get one account by id
@router.get(
    "/{account_id}", response_model=AccountResponse, summary="Get account by ID"
)
def get_account(
    account_id: int,
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.get_account(account_id)


# block a bank account
@router.patch(
    "/{account_id}/block",
    response_model=AccountResponse,
    summary="Block an account",
)
def block_account(
    account_id: int,
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.set_account_status(account_id, AccountStatus.BLOCKED)


# unblock a bank account
@router.patch(
    "/{account_id}/unblock",
    response_model=AccountResponse,
    summary="Unblock an account",
)
def unblock_account(
    account_id: int,
    account_service: AccountService = Depends(get_account_service),
):
    return account_service.set_account_status(account_id, AccountStatus.ACTIVE)
