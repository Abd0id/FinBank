from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.users.models import Role, RoleName, User, UserStatus


# handles db queries for users and roles
class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    # find one user by id
    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    # find one user by email
    def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return self.db.execute(query).scalar_one_or_none()

    # find one role by id
    def get_role_by_id(self, role_id: int) -> Role | None:
        return self.db.get(Role, role_id)

    # find one role by name
    def get_role_by_name(self, role_name: RoleName) -> Role | None:
        query = select(Role).where(Role.name == role_name)
        return self.db.execute(query).scalar_one_or_none()

    # get all roles in the db
    def get_all_roles(self) -> list[Role]:
        query = select(Role).order_by(Role.id)
        return list(self.db.execute(query).scalars().all())

    # search filter and paginate users
    def list_users(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        status: UserStatus | None = None,
        idrole: int | None = None,
        user_ids: list[int] | None = None,
    ) -> tuple[list[User], int]:
        if user_ids is not None and len(user_ids) == 0:
            return [], 0

        query = select(User)

        if user_ids is not None:
            query = query.where(User.id.in_(user_ids))

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    User.name.ilike(pattern),
                    User.lastname.ilike(pattern),
                    User.email.ilike(pattern),
                )
            )

        if status is not None:
            query = query.where(User.status == status)

        if idrole is not None:
            query = query.where(User.idrole == idrole)

        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar_one()

        offset = (page - 1) * size
        items_query = query.order_by(User.id.desc()).offset(offset).limit(size)
        users = list(self.db.execute(items_query).scalars().all())
        return users, total

    # save a new user in the db
    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    # save changes on an existing user
    def update(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return user
