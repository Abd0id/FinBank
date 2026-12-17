from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import PaginatedResponse
from app.modules.assignments.dependencies import get_assignment_service
from app.modules.assignments.schemas import (
    AssignmentCreate,
    AssignmentResponse,
    AssignmentUpdate,
)
from app.modules.assignments.service import AssignmentService
from app.modules.users.schemas import UserResponse, UserUpdate

router = APIRouter(prefix="/assignments", tags=["Assignments"])


# assign a client to an active account manager
@router.post(
    "",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Assign a client to a manager",
)
def assign_client(
    dto: AssignmentCreate,
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.assign_client(dto)


# list all assignments with optional manager filter
@router.get(
    "",
    response_model=PaginatedResponse[AssignmentResponse],
    summary="List assignments",
)
def list_assignments(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    manager_id: int | None = Query(default=None),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.list_assignments(
        page=page, size=size, manager_id=manager_id
    )


# get the current assignment of one client
@router.get(
    "/clients/{client_id}",
    response_model=AssignmentResponse,
    summary="Get client assignment",
)
def get_client_assignment(
    client_id: int,
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.get_client_assignment(client_id)


# reassign a client to a new active account manager
@router.put(
    "/clients/{client_id}",
    response_model=AssignmentResponse,
    summary="Reassign a client to another manager",
)
def reassign_client(
    client_id: int,
    dto: AssignmentUpdate,
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.reassign_client(client_id, dto)


# list all clients assigned to a specific manager
@router.get(
    "/managers/{manager_id}/clients",
    response_model=PaginatedResponse[UserResponse],
    summary="List clients assigned to a manager",
)
def list_manager_clients(
    manager_id: int,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.list_manager_clients(
        manager_id=manager_id,
        page=page,
        size=size,
        search=search,
    )


# let a manager update info of one of their assigned clients
@router.patch(
    "/managers/{manager_id}/clients/{client_id}",
    response_model=UserResponse,
    summary="Update an assigned client as a manager",
)
def update_assigned_client(
    manager_id: int,
    client_id: int,
    dto: UserUpdate,
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    return assignment_service.update_assigned_client(manager_id, client_id, dto)
