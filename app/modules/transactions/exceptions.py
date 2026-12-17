from app.core.exceptions import DBMSException


class TransactionNotFoundException(DBMSException):
    def __init__(self, message: str = "transaction not found"):
        super().__init__(message, status_code=404)


class InvalidTransactionAmountException(DBMSException):
    def __init__(self, message: str = "transaction amount must be strictly positive"):
        super().__init__(message, status_code=400)


class WithdrawalLimitExceededException(DBMSException):
    def __init__(self, message: str = "withdrawal limit exceeded"):
        super().__init__(message, status_code=400)


class InvalidTransferException(DBMSException):
    def __init__(self, message: str = "invalid transfer between accounts"):
        super().__init__(message, status_code=400)
