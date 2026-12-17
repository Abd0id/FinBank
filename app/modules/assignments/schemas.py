from datetime import datetime
from pydantic import BaseModel, ConfigDict


# shared fields for assignment schemas
class AssignmentBase(BaseModel):
    idclient: int
    idmanager: int


# data needed to assign a client to a manager
class AssignmentCreate(AssignmentBase):
    pass


# data needed to reassign a client to another manager
class AssignmentUpdate(BaseModel):
    idmanager: int


# assignment data returned by the api
class AssignmentResponse(AssignmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assignment_date: datetime
