from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.service import AccountService
from app.modules.accounts.service_impl import AccountServiceImpl
from app.modules.assignments.dependencies import get_assignment_service
from app.modules.assignments.service import AssignmentService
from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


# makes a new account repo for each request
def get_account_repository(db: Session = Depends(get_db)) -> AccountRepository:
    return AccountRepository(db)


# makes a new account service for each request
def get_account_service(
    account_repository: AccountRepository = Depends(get_account_repository),
    user_service: UserService = Depends(get_user_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
    db: Session = Depends(get_db),
) -> AccountService:
    return AccountServiceImpl(account_repository, user_service, assignment_service, db)
