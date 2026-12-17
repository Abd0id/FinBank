from datetime import date, datetime, time
from decimal import Decimal
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.transactions.models import (
    Deposit,
    Transaction,
    TransactionType,
    Transfer,
    Withdrawal,
)


# handles db queries for transactions
class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    # find one transaction by id
    def get_by_id(self, transaction_id: int) -> Transaction | None:
        return self.db.get(Transaction, transaction_id)

    # sum all withdrawals made on an account for a given day
    def get_daily_withdrawn_total(
        self, account_id: int, target_date: date
    ) -> Decimal:
        start_of_day = datetime.combine(target_date, time.min)
        end_of_day = datetime.combine(target_date, time.max)
        query = (
            select(func.coalesce(func.sum(Transaction.amount), Decimal("0.00")))
            .join(Withdrawal, Withdrawal.idtransaction == Transaction.id)
            .where(
                Withdrawal.idaccount == account_id,
                Transaction.type == TransactionType.RETRAIT,
                Transaction.date >= start_of_day,
                Transaction.date <= end_of_day,
            )
        )
        return self.db.execute(query).scalar_one()

    # filter sort and paginate transactions including transfers on both accounts
    def list_transactions(
        self,
        page: int = 1,
        size: int = 10,
        account_ids: list[int] | None = None,
        transaction_type: TransactionType | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
        sort_by: str = "date",
        sort_order: str = "desc",
    ) -> tuple[list[Transaction], int]:
        if account_ids is not None and len(account_ids) == 0:
            return [], 0

        query = select(Transaction)

        if account_ids is not None:
            deposit_ids = select(Deposit.idtransaction).where(
                Deposit.idaccount.in_(account_ids)
            )
            withdrawal_ids = select(Withdrawal.idtransaction).where(
                Withdrawal.idaccount.in_(account_ids)
            )
            transfer_ids = select(Transfer.idtransaction).where(
                or_(
                    Transfer.idsource_account.in_(account_ids),
                    Transfer.iddestination_account.in_(account_ids),
                )
            )
            query = query.where(
                or_(
                    Transaction.id.in_(deposit_ids),
                    Transaction.id.in_(withdrawal_ids),
                    Transaction.id.in_(transfer_ids),
                )
            )

        if transaction_type is not None:
            query = query.where(Transaction.type == transaction_type)

        if date_from is not None:
            query = query.where(Transaction.date >= date_from)

        if date_to is not None:
            query = query.where(Transaction.date <= date_to)

        if min_amount is not None:
            query = query.where(Transaction.amount >= min_amount)

        if max_amount is not None:
            query = query.where(Transaction.amount <= max_amount)

        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar_one()

        sort_column = Transaction.amount if sort_by == "amount" else Transaction.date
        order_clause = sort_column.asc() if sort_order == "asc" else sort_column.desc()

        offset = (page - 1) * size
        items_query = query.order_by(order_clause).offset(offset).limit(size)
        transactions = list(self.db.execute(items_query).scalars().all())
        return transactions, total

    # add a transaction row to the session
    def create_transaction(self, transaction: Transaction) -> Transaction:
        self.db.add(transaction)
        self.db.flush()
        return transaction

    # add a deposit row to the session
    def create_deposit(self, deposit: Deposit) -> Deposit:
        self.db.add(deposit)
        self.db.flush()
        return deposit

    # add a withdrawal row to the session
    def create_withdrawal(self, withdrawal: Withdrawal) -> Withdrawal:
        self.db.add(withdrawal)
        self.db.flush()
        return withdrawal

    # add a transfer row to the session
    def create_transfer(self, transfer: Transfer) -> Transfer:
        self.db.add(transfer)
        self.db.flush()
        return transfer

    # commit the whole atomic operation
    def commit(self, transaction: Transaction) -> Transaction:
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    # rollback everything if any step failed
    def rollback(self) -> None:
        self.db.rollback()
