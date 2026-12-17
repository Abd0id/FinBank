from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.assignments.repository import AssignmentRepository
from app.modules.assignments.service import AssignmentService
from app.modules.assignments.service_impl import AssignmentServiceImpl
from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


# makes a new assignment repo for each request
def get_assignment_repository(db: Session = Depends(get_db)) -> AssignmentRepository:
    return AssignmentRepository(db)


# makes a new assignment service for each request
def get_assignment_service(
    assignment_repository: AssignmentRepository = Depends(get_assignment_repository),
    user_service: UserService = Depends(get_user_service),
    db: Session = Depends(get_db),
) -> AssignmentService:
    return AssignmentServiceImpl(assignment_repository, user_service, db)
