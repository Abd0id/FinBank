import secrets
from decimal import Decimal
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, build_paginated_response
from app.modules.accounts import mapper
from app.modules.accounts.exceptions import (
    AccountAlreadyExistsException,
    AccountNotFoundException,
    InsufficientBalanceException,
    InvalidAccountOwnerException,
)
from app.modules.accounts.models import Account, AccountStatus, AccountType
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.schemas import AccountCreate, AccountResponse, AccountUpdate
from app.modules.accounts.service import AccountService
from app.modules.assignments.service import AssignmentService
from app.modules.users.models import RoleName
from app.modules.users.service import UserService

logger = get_logger(__name__)

# centralized withdrawal limits in mad for each account type
WITHDRAWAL_LIMITS: dict[AccountType, dict[str, Decimal]] = {
    AccountType.COURANT: {
        "max_per_operation": Decimal("2000.00"),
        "max_per_day": Decimal("5000.00"),
    },
    AccountType.EPARGNE: {
        "max_per_operation": Decimal("500.00"),
        "max_per_day": Decimal("1000.00"),
    },
}


# account service implementation
class AccountServiceImpl(AccountService):
    def __init__(
        self,
        account_repository: AccountRepository,
        user_service: UserService,
        assignment_service: AssignmentService,
        db: Session,
    ):
        self.account_repository = account_repository
        self.user_service = user_service
        self.assignment_service = assignment_service
        self.db = db

    # generate a unique account number starting with fb
    def _generate_account_number(self) -> str:
        while True:
            digits = ""
            for digit_index in range(12):
                digits += secrets.choice("0123456789")
            candidate = f"FB{digits}"
            if self.account_repository.get_by_account_number(candidate) is None:
                return candidate

    # get the account orm model or raise 404
    def get_account_entity(
        self, account_id: int, for_update: bool = False
    ) -> Account:
        if for_update:
            account = self.account_repository.get_by_id_for_update(account_id)
        else:
            account = self.account_repository.get_by_id(account_id)
        if account is None:
            raise AccountNotFoundException()
        return account

    # return the withdrawal rules for checking or savings
    def get_withdrawal_limits(self, account_type: AccountType) -> dict[str, Decimal]:
        return WITHDRAWAL_LIMITS[account_type]

    # change an account balance inside an active transaction without overdraft
    def adjust_balance(self, account: Account, amount_delta: Decimal) -> Account:
        new_balance = account.balance + amount_delta
        if new_balance < Decimal("0.00"):
            raise InsufficientBalanceException()
        account.balance = new_balance
        self.account_repository.flush()
        return account

    # get account ids belonging to a list of users
    def get_account_ids_by_user_ids(self, user_ids: list[int]) -> list[int]:
        return self.account_repository.get_ids_by_user_ids(user_ids)

    # open a new checking or savings account for an active client
    def create_account(self, dto: AccountCreate) -> AccountResponse:
        owner = self.user_service.ensure_active_user(dto.iduser)
        if owner.role.name != RoleName.CLIENT:
            raise InvalidAccountOwnerException()

        existing = self.account_repository.get_by_user_and_type(
            dto.iduser, dto.account_type
        )
        if existing is not None:
            raise AccountAlreadyExistsException()

        try:
            account_number = self._generate_account_number()
            account = mapper.to_entity(dto, account_number)
            self.account_repository.create(account)
            self.db.commit()
            self.db.refresh(account)
            logger.info(
                f"created account id={account.id} number={account.account_number}"
            )
            return mapper.to_response(account)
        except Exception:
            self.db.rollback()
            raise

    # get one account by id
    def get_account(self, account_id: int) -> AccountResponse:
        account = self.get_account_entity(account_id)
        return mapper.to_response(account)

    # list all accounts owned by one client
    def list_client_accounts(self, client_id: int) -> list[AccountResponse]:
        self.user_service.get_user_entity(client_id)
        accounts = self.account_repository.get_by_user_id(client_id)
        return [mapper.to_response(account) for account in accounts]

    # search filter and paginate accounts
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
        user_ids = None
        if manager_id is not None:
            user_ids = self.assignment_service.get_manager_client_ids(manager_id)

        accounts, total = self.account_repository.list_accounts(
            page=page,
            size=size,
            search=search,
            account_type=account_type,
            status=status,
            user_id=user_id,
            user_ids=user_ids,
        )
        items = [mapper.to_response(account) for account in accounts]
        return build_paginated_response(items, total, page, size)

    # block or unblock an account
    def set_account_status(
        self, account_id: int, status: AccountStatus
    ) -> AccountResponse:
        account = self.get_account_entity(account_id)
        try:
            mapper.update_entity(account, AccountUpdate(status=status))
            self.account_repository.update(account)
            self.db.commit()
            self.db.refresh(account)
            logger.info(
                f"changed account id={account.id} status to {status.value}"
            )
            return mapper.to_response(account)
        except Exception:
            self.db.rollback()
            raise
