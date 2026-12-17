import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# checking or savings account type
class AccountType(str, enum.Enum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


# active or blocked account status
class AccountStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"


# bank account table
class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    account_number: Mapped[str] = mapped_column(
        String(34), unique=True, nullable=False
    )
    balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )
    account_type: Mapped[AccountType] = mapped_column(
        Enum(AccountType, name="accounttype", native_enum=False),
        nullable=False,
    )
    status: Mapped[AccountStatus] = mapped_column(
        Enum(AccountStatus, name="accountstatus", native_enum=False),
        nullable=False,
        default=AccountStatus.ACTIVE,
    )
    opening_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )
    iduser: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    owner = relationship("User")
