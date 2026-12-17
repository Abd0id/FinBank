from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

from app.core.pagination import PaginatedResponse
from app.modules.transactions.models import TransactionType
from app.modules.transactions.schemas import (
    DepositCreate,
    TransactionResponse,
    TransferCreate,
    WithdrawalCreate,
)


# abstract contract for transaction service
class TransactionService(ABC):
    @abstractmethod
    def deposit(self, dto: DepositCreate) -> TransactionResponse:
        pass

    @abstractmethod
    def withdraw(self, dto: WithdrawalCreate) -> TransactionResponse:
        pass

    @abstractmethod
    def transfer(self, dto: TransferCreate) -> TransactionResponse:
        pass

    @abstractmethod
    def get_transaction(self, transaction_id: int) -> TransactionResponse:
        pass

    @abstractmethod
    def list_transactions(
        self,
        page: int = 1,
        size: int = 10,
        account_id: int | None = None,
        client_id: int | None = None,
        manager_id: int | None = None,
        transaction_type: TransactionType | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
        sort_by: str = "date",
        sort_order: str = "desc",
    ) -> PaginatedResponse[TransactionResponse]:
        pass
