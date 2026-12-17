import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# types of money operations
class TransactionType(str, enum.Enum):
    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT = "VIREMENT"


# main transaction table
class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType, name="transactiontype", native_enum=False),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)


# deposit details linked to a transaction and an account
class Deposit(Base):
    __tablename__ = "deposits"

    idtransaction: Mapped[int] = mapped_column(
        ForeignKey("transactions.id"), primary_key=True, nullable=False
    )
    idaccount: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    transaction = relationship("Transaction")
    account = relationship("Account")


# withdrawal details linked to a transaction and an account
class Withdrawal(Base):
    __tablename__ = "withdrawals"

    idtransaction: Mapped[int] = mapped_column(
        ForeignKey("transactions.id"), primary_key=True, nullable=False
    )
    idaccount: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    transaction = relationship("Transaction")
    account = relationship("Account")


# transfer details linked to a transaction and source plus destination accounts
class Transfer(Base):
    __tablename__ = "transfers"

    idtransaction: Mapped[int] = mapped_column(
        ForeignKey("transactions.id"), primary_key=True, nullable=False
    )
    idsource_account: Mapped[int] = mapped_column(
        ForeignKey("accounts.id"), nullable=False
    )
    iddestination_account: Mapped[int] = mapped_column(
        ForeignKey("accounts.id"), nullable=False
    )

    transaction = relationship("Transaction")
    source_account = relationship("Account", foreign_keys=[idsource_account])
    destination_account = relationship("Account", foreign_keys=[iddestination_account])
