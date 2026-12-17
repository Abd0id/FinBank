from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.accounts.models import Account, AccountStatus, AccountType
from app.modules.users.models import User


# handles db queries for bank accounts
class AccountRepository:
    def __init__(self, db: Session):
        self.db = db

    # find one account by id
    def get_by_id(self, account_id: int) -> Account | None:
        return self.db.get(Account, account_id)

    # find and lock one account row for atomic balance updates
    def get_by_id_for_update(self, account_id: int) -> Account | None:
        query = select(Account).where(Account.id == account_id).with_for_update()
        return self.db.execute(query).scalar_one_or_none()

    # find one account by its number
    def get_by_account_number(self, account_number: str) -> Account | None:
        query = select(Account).where(Account.account_number == account_number)
        return self.db.execute(query).scalar_one_or_none()

    # check if a user already owns an account of a given type
    def get_by_user_and_type(
        self, user_id: int, account_type: AccountType
    ) -> Account | None:
        query = select(Account).where(
            Account.iduser == user_id,
            Account.account_type == account_type,
        )
        return self.db.execute(query).scalar_one_or_none()

    # get all accounts owned by one user
    def get_by_user_id(self, user_id: int) -> list[Account]:
        query = select(Account).where(Account.iduser == user_id).order_by(Account.id)
        return list(self.db.execute(query).scalars().all())

    # get all account ids owned by a list of users
    def get_ids_by_user_ids(self, user_ids: list[int]) -> list[int]:
        if len(user_ids) == 0:
            return []
        query = select(Account.id).where(Account.iduser.in_(user_ids))
        return list(self.db.execute(query).scalars().all())

    # search filter and paginate accounts
    def list_accounts(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        account_type: AccountType | None = None,
        status: AccountStatus | None = None,
        user_id: int | None = None,
        user_ids: list[int] | None = None,
    ) -> tuple[list[Account], int]:
        if user_ids is not None and len(user_ids) == 0:
            return [], 0

        query = select(Account).join(User, Account.iduser == User.id)

        if user_id is not None:
            query = query.where(Account.iduser == user_id)

        if user_ids is not None:
            query = query.where(Account.iduser.in_(user_ids))

        if account_type is not None:
            query = query.where(Account.account_type == account_type)

        if status is not None:
            query = query.where(Account.status == status)

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    Account.account_number.ilike(pattern),
                    User.name.ilike(pattern),
                    User.lastname.ilike(pattern),
                    User.email.ilike(pattern),
                )
            )

        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar_one()

        offset = (page - 1) * size
        items_query = query.order_by(Account.id.desc()).offset(offset).limit(size)
        accounts = list(self.db.execute(items_query).scalars().all())
        return accounts, total

    # save a new account in the db
    def create(self, account: Account) -> Account:
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account

    # save changes on an existing account
    def update(self, account: Account) -> Account:
        self.db.commit()
        self.db.refresh(account)
        return account

    # send pending balance changes to db without committing yet
    def flush(self) -> None:
        self.db.flush()
