from abc import ABC, abstractmethod

from app.core.pagination import PaginatedResponse
from app.modules.users.models import User, UserStatus
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse, UserUpdate


# abstract contract for user service
class UserService(ABC):
    @abstractmethod
    def get_user_entity(self, user_id: int):
        pass

    @abstractmethod
    def ensure_active_user(self, user_id: int):
        pass

    @abstractmethod
    def create_user(self, dto: UserCreate):
        pass

    @abstractmethod
    def get_user(self, user_id: int):
        pass

    @abstractmethod
    def list_users(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        status: UserStatus | None = None,
        idrole: int | None = None,
    ):
        pass

    @abstractmethod
    def list_users_by_ids(
        self,
        user_ids: list[int],
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ):
        pass

    @abstractmethod
    def update_user(self, user_id: int, dto: UserUpdate):
        pass

    @abstractmethod
    def set_user_status(self, user_id: int, status: UserStatus):
        pass

    @abstractmethod
    def list_roles(self):
        pass
