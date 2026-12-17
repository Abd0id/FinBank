from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, build_paginated_response
from app.modules.users import mapper
from app.modules.users.exceptions import (
    EmailAlreadyExistsException,
    RoleNotFoundException,
    UserBlockedException,
    UserNotFoundException,
)
from app.modules.users.models import User, UserStatus
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse, UserUpdate
from app.modules.users.service import UserService

logger = get_logger(__name__)


# user service implementation
class UserServiceImpl(UserService):
    def __init__(self, user_repository: UserRepository, db: Session):
        self.user_repository = user_repository
        self.db = db

    # get the user orm model or raise 404
    def get_user_entity(self, user_id: int) -> User:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        return user

    # make sure the user exists and is not blocked
    def ensure_active_user(self, user_id: int) -> User:
        user = self.get_user_entity(user_id)
        if user.status == UserStatus.BLOCKED:
            raise UserBlockedException()
        return user

    # create a new user after checking role and unique email
    def create_user(self, dto: UserCreate) -> UserResponse:
        role = self.user_repository.get_role_by_id(dto.idrole)
        if role is None:
            raise RoleNotFoundException()

        existing_user = self.user_repository.get_by_email(dto.email)
        if existing_user is not None:
            raise EmailAlreadyExistsException()

        try:
            user = mapper.to_entity(dto)
            self.user_repository.create(user)
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"created user id={user.id} email={user.email}")
            return mapper.to_response(user)
        except Exception:
            self.db.rollback()
            raise

    # get one user by id
    def get_user(self, user_id: int) -> UserResponse:
        user = self.get_user_entity(user_id)
        return mapper.to_response(user)

    # list users with search filters and pagination
    def list_users(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        status: UserStatus | None = None,
        idrole: int | None = None,
    ) -> PaginatedResponse[UserResponse]:
        users, total = self.user_repository.list_users(
            page=page,
            size=size,
            search=search,
            status=status,
            idrole=idrole,
        )
        items = [mapper.to_response(user) for user in users]
        return build_paginated_response(items, total, page, size)

    # list a specific set of users like a managers assigned clients
    def list_users_by_ids(
        self,
        user_ids: list[int],
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ) -> PaginatedResponse[UserResponse]:
        users, total = self.user_repository.list_users(
            page=page,
            size=size,
            search=search,
            user_ids=user_ids,
        )
        items = [mapper.to_response(user) for user in users]
        return build_paginated_response(items, total, page, size)

    # update user info and keep email unique
    def update_user(self, user_id: int, dto: UserUpdate) -> UserResponse:
        user = self.get_user_entity(user_id)

        if dto.email is not None and dto.email != user.email:
            existing_user = self.user_repository.get_by_email(dto.email)
            if existing_user is not None:
                raise EmailAlreadyExistsException()

        try:
            mapper.update_entity(user, dto)
            self.user_repository.update(user)
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"updated user id={user.id}")
            return mapper.to_response(user)
        except Exception:
            self.db.rollback()
            raise

    # block or unblock a user
    def set_user_status(self, user_id: int, status: UserStatus) -> UserResponse:
        user = self.get_user_entity(user_id)
        try:
            user.status = status
            self.user_repository.update(user)
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"changed user id={user.id} status to {status.value}")
            return mapper.to_response(user)
        except Exception:
            self.db.rollback()
            raise

    # list all available roles
    def list_roles(self) -> list[RoleResponse]:
        roles = self.user_repository.get_all_roles()
        return [mapper.role_to_response(role) for role in roles]
