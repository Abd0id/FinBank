from app.modules.assignments.models import Assignment
from app.modules.assignments.schemas import (
    AssignmentCreate,
    AssignmentResponse,
    AssignmentUpdate,
)


# turns the create schema into an assignment model
def to_entity(dto: AssignmentCreate) -> Assignment:
    return Assignment(**dto.model_dump())


# copies only the fields that were sent onto the assignment
def update_entity(assignment: Assignment, dto: AssignmentUpdate) -> Assignment:
    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(assignment, field, value)
    return assignment


# turns the assignment model into the response schema
def to_response(assignment: Assignment) -> AssignmentResponse:
    return AssignmentResponse.model_validate(assignment)
