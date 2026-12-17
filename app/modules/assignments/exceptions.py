from app.core.exceptions import DBMSException


class AssignmentNotFoundException(DBMSException):
    def __init__(self, message: str = "assignment not found"):
        super().__init__(message, status_code=404)


class ClientAlreadyAssignedException(DBMSException):
    def __init__(self, message: str = "client already has an account manager"):
        super().__init__(message, status_code=409)


class InvalidAssignmentRoleException(DBMSException):
    def __init__(self, message: str = "invalid role for client or manager"):
        super().__init__(message, status_code=400)


class ManagerBlockedException(DBMSException):
    def __init__(self, message: str = "account manager is blocked"):
        super().__init__(message, status_code=400)


class ClientNotAssignedToManagerException(DBMSException):
    def __init__(self, message: str = "client is not assigned to this manager"):
        super().__init__(message, status_code=403)
