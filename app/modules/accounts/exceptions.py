from app.core.exceptions import DBMSException


class AccountNotFoundException(DBMSException):
    def __init__(self, message: str = "account not found"):
        super().__init__(message, status_code=404)


class AccountAlreadyExistsException(DBMSException):
    def __init__(self, message: str = "client already has an account of this type"):
        super().__init__(message, status_code=409)


class InvalidAccountOwnerException(DBMSException):
    def __init__(self, message: str = "only clients can own bank accounts"):
        super().__init__(message, status_code=400)


class AccountBlockedException(DBMSException):
    def __init__(self, message: str = "blocked account cannot perform or receive operations"):
        super().__init__(message, status_code=403)


class InsufficientBalanceException(DBMSException):
    def __init__(self, message: str = "insufficient account balance"):
        super().__init__(message, status_code=400)
