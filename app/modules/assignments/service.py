from abc import ABC, abstractmethod

from app.core.pagination import PaginatedResponse
from app.modules.assignments.schemas import (
    AssignmentCreate,
    AssignmentResponse,
    AssignmentUpdate,
)
from app.modules.users.schemas import UserResponse, UserUpdate


# abstract contract for assignment service
class AssignmentService(ABC):
    @abstractmethod
    def assign_client(self, dto: AssignmentCreate) -> AssignmentResponse:
        pass

    @abstractmethod
    def reassign_client(
        self, client_id: int, dto: AssignmentUpdate
    ) -> AssignmentResponse:
        pass

    @abstractmethod
    def get_client_assignment(self, client_id: int) -> AssignmentResponse:
        pass

    @abstractmethod
    def get_manager_client_ids(self, manager_id: int) -> list[int]:
        pass

    @abstractmethod
    def is_client_assigned_to_manager(self, client_id: int, manager_id: int) -> bool:
        pass

    @abstractmethod
    def list_manager_clients(
        self,
        manager_id: int,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ) -> PaginatedResponse[UserResponse]:
        pass

    @abstractmethod
    def list_assignments(
        self,
        page: int = 1,
        size: int = 10,
        manager_id: int | None = None,
    ) -> PaginatedResponse[AssignmentResponse]:
        pass

    @abstractmethod
    def update_assigned_client(
        self, manager_id: int, client_id: int, dto: UserUpdate
    ) -> UserResponse:
        pass
