from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import PaginatedResponse
from app.modules.users.dependencies import get_user_service
from app.modules.users.models import UserStatus
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse, UserUpdate
from app.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


# list all available roles
@router.get("/roles", response_model=list[RoleResponse], summary="List all roles")
def list_roles(user_service: UserService = Depends(get_user_service)):
    return user_service.list_roles()


# create a new user client manager or admin
@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a user",
)
def create_user(
    dto: UserCreate,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.create_user(dto)


# list all users with search filters and pagination
@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List users with search and filters",
)
def list_users(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    user_status: UserStatus | None = Query(default=None, alias="status"),
    idrole: int | None = Query(default=None),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.list_users(
        page=page,
        size=size,
        search=search,
        status=user_status,
        idrole=idrole,
    )


# get one user by id
@router.get("/{user_id}", response_model=UserResponse, summary="Get user by ID")
def get_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_user(user_id)


# update user details
@router.patch("/{user_id}", response_model=UserResponse, summary="Update user info")
def update_user(
    user_id: int,
    dto: UserUpdate,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.update_user(user_id, dto)


# block a user account
@router.patch(
    "/{user_id}/block", response_model=UserResponse, summary="Block a user"
)
def block_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.set_user_status(user_id, UserStatus.BLOCKED)


# unblock a user account
@router.patch(
    "/{user_id}/unblock", response_model=UserResponse, summary="Unblock a user"
)
def unblock_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
):
    return user_service.set_user_status(user_id, UserStatus.ACTIVE)
