from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService
from app.modules.users.service_impl import UserServiceImpl


# makes a new user repo for each request
def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


# makes a new user service for each request
def get_user_service(
    user_repository: UserRepository = Depends(get_user_repository),
    db: Session = Depends(get_db),
) -> UserService:
    return UserServiceImpl(user_repository, db)
