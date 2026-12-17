from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# links a client to their account manager
class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    idclient: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False
    )
    idmanager: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    assignment_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )

    client = relationship("User", foreign_keys=[idclient])
    manager = relationship("User", foreign_keys=[idmanager])
