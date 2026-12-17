import enum
from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# user roles in the system
class RoleName(str, enum.Enum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"


# active or blocked user status
class UserStatus(str, enum.Enum):
    BLOCKED = "BLOCKED"
    ACTIVE = "ACTIVE"


# role table
class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    name: Mapped[RoleName] = mapped_column(
        Enum(RoleName, name="rolename", native_enum=False),
        nullable=False,
        unique=True,
    )

    users: Mapped[list["User"]] = relationship(back_populates="role")


# user table
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    lastname: Mapped[str] = mapped_column(String(30), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus, name="userstatus", native_enum=False),
        nullable=False,
        default=UserStatus.ACTIVE,
    )
    idrole: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    role: Mapped["Role"] = relationship(back_populates="users")
