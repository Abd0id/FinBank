from app.core.exceptions import DBMSException


class UserNotFoundException(DBMSException):
    def __init__(self, message: str = "user not found"):
        super().__init__(message, status_code=404)


class RoleNotFoundException(DBMSException):
    def __init__(self, message: str = "role not found"):
        super().__init__(message, status_code=404)


class EmailAlreadyExistsException(DBMSException):
    def __init__(self, message: str = "email is already in use"):
        super().__init__(message, status_code=409)


class UserBlockedException(DBMSException):
    def __init__(self, message: str = "blocked user cannot perform actions"):
        super().__init__(message, status_code=403)
