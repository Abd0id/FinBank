from datetime import datetime
from decimal import Decimal

from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, build_paginated_response
from app.modules.accounts.exceptions import AccountBlockedException
from app.modules.accounts.models import AccountStatus
from app.modules.accounts.service import AccountService
from app.modules.assignments.service import AssignmentService
from app.modules.transactions import mapper
from app.modules.transactions.exceptions import (
    InvalidTransactionAmountException,
    InvalidTransferException,
    TransactionNotFoundException,
    WithdrawalLimitExceededException,
)
from app.modules.transactions.models import (
    Deposit,
    TransactionType,
    Transfer,
    Withdrawal,
)
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepositCreate,
    TransactionResponse,
    TransferCreate,
    WithdrawalCreate,
)
from app.modules.transactions.service import TransactionService
from app.modules.users.service import UserService

logger = get_logger(__name__)


# transaction service implementation
class TransactionServiceImpl(TransactionService):
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        account_service: AccountService,
        user_service: UserService,
        assignment_service: AssignmentService,
    ):
        self.transaction_repository = transaction_repository
        self.account_service = account_service
        self.user_service = user_service
        self.assignment_service = assignment_service

    # make sure the amount is strictly positive
    def _ensure_positive_amount(self, amount: Decimal) -> None:
        if amount <= Decimal("0.00"):
            raise InvalidTransactionAmountException()

    # deposit money into an active account atomically
    def deposit(self, dto: DepositCreate) -> TransactionResponse:
        self._ensure_positive_amount(dto.amount)
        try:
            account = self.account_service.get_account_entity(
                dto.idaccount, for_update=True
            )
            if account.status == AccountStatus.BLOCKED:
                raise AccountBlockedException()
            self.user_service.ensure_active_user(account.iduser)

            self.account_service.adjust_balance(account, dto.amount)

            transaction = mapper.deposit_to_entity(dto)
            self.transaction_repository.create_transaction(transaction)
            self.transaction_repository.create_deposit(
                Deposit(idtransaction=transaction.id, idaccount=account.id)
            )
            saved_transaction = self.transaction_repository.commit(transaction)
            logger.info(
                f"deposit tx={saved_transaction.id} account={account.id} amount={dto.amount}"
            )
            return mapper.to_response(saved_transaction)
        except Exception:
            self.transaction_repository.rollback()
            raise

    # withdraw money within per operation and daily limits atomically
    def withdraw(self, dto: WithdrawalCreate) -> TransactionResponse:
        self._ensure_positive_amount(dto.amount)
        try:
            account = self.account_service.get_account_entity(
                dto.idaccount, for_update=True
            )
            if account.status == AccountStatus.BLOCKED:
                raise AccountBlockedException()
            self.user_service.ensure_active_user(account.iduser)

            limits = self.account_service.get_withdrawal_limits(account.account_type)
            if dto.amount > limits["max_per_operation"]:
                raise WithdrawalLimitExceededException(
                    f"max withdrawal per operation for {account.account_type.value} is {limits['max_per_operation']} MAD"
                )

            today_total = self.transaction_repository.get_daily_withdrawn_total(
                account.id, datetime.now().date()
            )
            if today_total + dto.amount > limits["max_per_day"]:
                raise WithdrawalLimitExceededException(
                    f"daily withdrawal limit of {limits['max_per_day']} MAD exceeded for {account.account_type.value}"
                )

            self.account_service.adjust_balance(account, -dto.amount)

            transaction = mapper.withdrawal_to_entity(dto)
            self.transaction_repository.create_transaction(transaction)
            self.transaction_repository.create_withdrawal(
                Withdrawal(idtransaction=transaction.id, idaccount=account.id)
            )
            saved_transaction = self.transaction_repository.commit(transaction)
            logger.info(
                f"withdrawal tx={saved_transaction.id} account={account.id} amount={dto.amount}"
            )
            return mapper.to_response(saved_transaction)
        except Exception:
            self.transaction_repository.rollback()
            raise

    # transfer money between two active accounts owned by the same client atomically
    def transfer(self, dto: TransferCreate) -> TransactionResponse:
        self._ensure_positive_amount(dto.amount)
        if dto.idsource_account == dto.iddestination_account:
            raise InvalidTransferException(
                "source and destination accounts must be different"
            )

        try:
            # lock accounts in sorted order to avoid deadlocks
            ordered_ids = sorted([dto.idsource_account, dto.iddestination_account])
            locked_accounts = {}
            for target_id in ordered_ids:
                locked_accounts[target_id] = self.account_service.get_account_entity(
                    target_id, for_update=True
                )

            source_account = locked_accounts[dto.idsource_account]
            destination_account = locked_accounts[dto.iddestination_account]

            if (
                source_account.status == AccountStatus.BLOCKED
                or destination_account.status == AccountStatus.BLOCKED
            ):
                raise AccountBlockedException()

            if source_account.iduser != destination_account.iduser:
                raise InvalidTransferException(
                    "transfers are only allowed between accounts of the same client"
                )

            self.user_service.ensure_active_user(source_account.iduser)

            self.account_service.adjust_balance(source_account, -dto.amount)
            self.account_service.adjust_balance(destination_account, dto.amount)

            transaction = mapper.transfer_to_entity(dto)
            self.transaction_repository.create_transaction(transaction)
            self.transaction_repository.create_transfer(
                Transfer(
                    idtransaction=transaction.id,
                    idsource_account=source_account.id,
                    iddestination_account=destination_account.id,
                )
            )
            saved_transaction = self.transaction_repository.commit(transaction)
            logger.info(
                f"transfer tx={saved_transaction.id} from={source_account.id} to={destination_account.id} amount={dto.amount}"
            )
            return mapper.to_response(saved_transaction)
        except Exception:
            self.transaction_repository.rollback()
            raise

    # get one transaction by id
    def get_transaction(self, transaction_id: int) -> TransactionResponse:
        transaction = self.transaction_repository.get_by_id(transaction_id)
        if transaction is None:
            raise TransactionNotFoundException()
        return mapper.to_response(transaction)

    # list transactions with filters by account client manager type period amount and sorting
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
        account_ids = None
        if account_id is not None:
            self.account_service.get_account_entity(account_id)
            account_ids = [account_id]
        elif client_id is not None:
            self.user_service.get_user_entity(client_id)
            account_ids = self.account_service.get_account_ids_by_user_ids([client_id])
        elif manager_id is not None:
            client_ids = self.assignment_service.get_manager_client_ids(manager_id)
            account_ids = self.account_service.get_account_ids_by_user_ids(client_ids)

        transactions, total = self.transaction_repository.list_transactions(
            page=page,
            size=size,
            account_ids=account_ids,
            transaction_type=transaction_type,
            date_from=date_from,
            date_to=date_to,
            min_amount=min_amount,
            max_amount=max_amount,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        items = [mapper.to_response(transaction) for transaction in transactions]
        return build_paginated_response(items, total, page, size)
