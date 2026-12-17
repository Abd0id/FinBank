from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.assignments.models import Assignment


# handles db queries for client assignments
class AssignmentRepository:
    def __init__(self, db: Session):
        self.db = db

    # find one assignment by id
    def get_by_id(self, assignment_id: int) -> Assignment | None:
        return self.db.get(Assignment, assignment_id)

    # find the assignment of a specific client
    def get_by_client_id(self, client_id: int) -> Assignment | None:
        query = select(Assignment).where(Assignment.idclient == client_id)
        return self.db.execute(query).scalar_one_or_none()

    # get all client ids assigned to a manager
    def get_client_ids_by_manager(self, manager_id: int) -> list[int]:
        query = select(Assignment.idclient).where(Assignment.idmanager == manager_id)
        return list(self.db.execute(query).scalars().all())

    # list assignments with optional manager filter and pagination
    def list_assignments(
        self,
        page: int = 1,
        size: int = 10,
        manager_id: int | None = None,
    ) -> tuple[list[Assignment], int]:
        query = select(Assignment)

        if manager_id is not None:
            query = query.where(Assignment.idmanager == manager_id)

        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar_one()

        offset = (page - 1) * size
        items_query = (
            query.order_by(Assignment.assignment_date.desc()).offset(offset).limit(size)
        )
        assignments = list(self.db.execute(items_query).scalars().all())
        return assignments, total

    # save a new assignment in the db
    def create(self, assignment: Assignment) -> Assignment:
        self.db.add(assignment)
        self.db.commit()
        self.db.refresh(assignment)
        return assignment

    # save changes on an existing assignment
    def update(self, assignment: Assignment) -> Assignment:
        self.db.commit()
        self.db.refresh(assignment)
        return assignment
