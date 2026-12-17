from abc import ABC, abstractmethod
from decimal import Decimal

from app.core.pagination import PaginatedResponse
from app.modules.accounts.models import Account, AccountStatus, AccountType
from app.modules.accounts.schemas import AccountCreate, AccountResponse


# abstract contract for account service
class AccountService(ABC):
    @abstractmethod
    def get_account_entity(
        self, account_id: int, for_update: bool = False
    ) -> Account:
        pass

    @abstractmethod
    def get_withdrawal_limits(self, account_type: AccountType) -> dict[str, Decimal]:
        pass

    @abstractmethod
    def adjust_balance(self, account: Account, amount_delta: Decimal) -> Account:
        pass

    @abstractmethod
    def get_account_ids_by_user_ids(self, user_ids: list[int]) -> list[int]:
        pass

    @abstractmethod
    def create_account(self, dto: AccountCreate) -> AccountResponse:
        pass

    @abstractmethod
    def get_account(self, account_id: int) -> AccountResponse:
        pass

    @abstractmethod
    def list_client_accounts(self, client_id: int) -> list[AccountResponse]:
        pass

    @abstractmethod
    def list_accounts(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        account_type: AccountType | None = None,
        status: AccountStatus | None = None,
        user_id: int | None = None,
        manager_id: int | None = None,
    ) -> PaginatedResponse[AccountResponse]:
        pass

    @abstractmethod
    def set_account_status(
        self, account_id: int, status: AccountStatus
    ) -> AccountResponse:
        pass
