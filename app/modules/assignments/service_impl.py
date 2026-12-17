from datetime import datetime
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, build_paginated_response
from app.modules.assignments import mapper
from app.modules.assignments.exceptions import (
    AssignmentNotFoundException,
    ClientAlreadyAssignedException,
    ClientNotAssignedToManagerException,
    InvalidAssignmentRoleException,
    ManagerBlockedException,
)
from app.modules.assignments.repository import AssignmentRepository
from app.modules.assignments.schemas import (
    AssignmentCreate,
    AssignmentResponse,
    AssignmentUpdate,
)
from app.modules.assignments.service import AssignmentService
from app.modules.users.models import RoleName, UserStatus
from app.modules.users.schemas import UserResponse, UserUpdate
from app.modules.users.service import UserService

logger = get_logger(__name__)


# assignment service implementation
class AssignmentServiceImpl(AssignmentService):
    def __init__(
        self,
        assignment_repository: AssignmentRepository,
        user_service: UserService,
        db: Session,
    ):
        self.assignment_repository = assignment_repository
        self.user_service = user_service
        self.db = db

    # check that client has client role and manager is an active gestionnaire
    def _validate_client_and_manager(self, client_id: int, manager_id: int) -> None:
        client = self.user_service.get_user_entity(client_id)
        if client.role.name != RoleName.CLIENT:
            raise InvalidAssignmentRoleException("user is not a client")

        manager = self.user_service.get_user_entity(manager_id)
        if manager.role.name != RoleName.GESTIONNAIRE:
            raise InvalidAssignmentRoleException("user is not an account manager")
        if manager.status == UserStatus.BLOCKED:
            raise ManagerBlockedException()

    # assign a client to an active account manager
    def assign_client(self, dto: AssignmentCreate) -> AssignmentResponse:
        self._validate_client_and_manager(dto.idclient, dto.idmanager)

        existing = self.assignment_repository.get_by_client_id(dto.idclient)
        if existing is not None:
            raise ClientAlreadyAssignedException()

        try:
            assignment = mapper.to_entity(dto)
            self.assignment_repository.create(assignment)
            self.db.commit()
            self.db.refresh(assignment)
            logger.info(
                f"assigned client id={dto.idclient} to manager id={dto.idmanager}"
            )
            return mapper.to_response(assignment)
        except Exception:
            self.db.rollback()
            raise

    # change the account manager of an already assigned client
    def reassign_client(
        self, client_id: int, dto: AssignmentUpdate
    ) -> AssignmentResponse:
        assignment = self.assignment_repository.get_by_client_id(client_id)
        if assignment is None:
            raise AssignmentNotFoundException()

        self._validate_client_and_manager(client_id, dto.idmanager)

        try:
            mapper.update_entity(assignment, dto)
            assignment.assignment_date = datetime.now()
            self.assignment_repository.update(assignment)
            self.db.commit()
            self.db.refresh(assignment)
            logger.info(
                f"reassigned client id={client_id} to manager id={dto.idmanager}"
            )
            return mapper.to_response(assignment)
        except Exception:
            self.db.rollback()
            raise

    # get the current assignment of a client
    def get_client_assignment(self, client_id: int) -> AssignmentResponse:
        assignment = self.assignment_repository.get_by_client_id(client_id)
        if assignment is None:
            raise AssignmentNotFoundException()
        return mapper.to_response(assignment)

    # get all client ids belonging to a manager
    def get_manager_client_ids(self, manager_id: int) -> list[int]:
        return self.assignment_repository.get_client_ids_by_manager(manager_id)

    # check if a client belongs to a given manager
    def is_client_assigned_to_manager(self, client_id: int, manager_id: int) -> bool:
        assignment = self.assignment_repository.get_by_client_id(client_id)
        if assignment is None:
            return False
        return assignment.idmanager == manager_id

    # list clients assigned to a manager with search and pagination
    def list_manager_clients(
        self,
        manager_id: int,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ) -> PaginatedResponse[UserResponse]:
        manager = self.user_service.ensure_active_user(manager_id)
        if manager.role.name != RoleName.GESTIONNAIRE:
            raise InvalidAssignmentRoleException("user is not an account manager")

        client_ids = self.assignment_repository.get_client_ids_by_manager(manager_id)
        return self.user_service.list_users_by_ids(
            user_ids=client_ids,
            page=page,
            size=size,
            search=search,
        )

    # list all assignments with pagination
    def list_assignments(
        self,
        page: int = 1,
        size: int = 10,
        manager_id: int | None = None,
    ) -> PaginatedResponse[AssignmentResponse]:
        assignments, total = self.assignment_repository.list_assignments(
            page=page,
            size=size,
            manager_id=manager_id,
        )
        items = [mapper.to_response(assignment) for assignment in assignments]
        return build_paginated_response(items, total, page, size)

    # let an active manager update info of one of their assigned clients
    def update_assigned_client(
        self, manager_id: int, client_id: int, dto: UserUpdate
    ) -> UserResponse:
        manager = self.user_service.ensure_active_user(manager_id)
        if manager.role.name != RoleName.GESTIONNAIRE:
            raise InvalidAssignmentRoleException("user is not an account manager")

        if not self.is_client_assigned_to_manager(client_id, manager_id):
            raise ClientNotAssignedToManagerException()

        return self.user_service.update_user(client_id, dto)
