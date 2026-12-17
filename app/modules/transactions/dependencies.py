from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.accounts.dependencies import get_account_service
from app.modules.accounts.service import AccountService
from app.modules.assignments.dependencies import get_assignment_service
from app.modules.assignments.service import AssignmentService
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.service import TransactionService
from app.modules.transactions.service_impl import TransactionServiceImpl
from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


# makes a new transaction repo for each request
def get_transaction_repository(db: Session = Depends(get_db)) -> TransactionRepository:
    return TransactionRepository(db)


# makes a new transaction service for each request
def get_transaction_service(
    transaction_repository: TransactionRepository = Depends(get_transaction_repository),
    account_service: AccountService = Depends(get_account_service),
    user_service: UserService = Depends(get_user_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
    db: Session = Depends(get_db),
) -> TransactionService:
    return TransactionServiceImpl(
        transaction_repository,
        account_service,
        user_service,
        assignment_service,
        db,
    )
