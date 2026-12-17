from app.modules.users.models import Role, User
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse, UserUpdate


# turns the create schema into a user model
def to_entity(dto: UserCreate):
    return User(**dto.model_dump())


# copies only the fields that were sent onto the user
def update_entity(user: User, dto: UserUpdate):
    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(user, field, value)
    return user


# turns the user model into the response schema
def to_response(user: User):
    return UserResponse.model_validate(user)


# turns the role model into the response schema
def role_to_response(role: Role):
    return RoleResponse.model_validate(role)
