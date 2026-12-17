from pydantic import BaseModel, ConfigDict, Field

from app.modules.users.models import RoleName, UserStatus


# role data returned by the api
class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: RoleName


# shared fields for user schemas
class UserBase(BaseModel):
    name: str = Field(min_length=2, max_length=30)
    lastname: str = Field(min_length=2, max_length=50)
    email: str = Field(min_length=5, max_length=100)


# data needed to create a user
class UserCreate(UserBase):
    idrole: int


# data allowed when updating a user
class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=30)
    lastname: str | None = Field(default=None, min_length=2, max_length=50)
    email: str | None = Field(default=None, min_length=5, max_length=100)
    status: UserStatus | None = None


# user data returned by the api
class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: UserStatus
    idrole: int
