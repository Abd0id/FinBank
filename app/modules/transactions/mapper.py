from app.modules.transactions.models import Transaction, TransactionType
from app.modules.transactions.schemas import (
    DepositCreate,
    TransactionResponse,
    TransferCreate,
    WithdrawalCreate,
)


# turns a deposit request into a transaction model
def deposit_to_entity(dto: DepositCreate):
    return Transaction(
        type=TransactionType.DEPOT,
        **dto.model_dump(exclude={"idaccount"}),
    )


# turns a withdrawal request into a transaction model
def withdrawal_to_entity(dto: WithdrawalCreate):
    return Transaction(
        type=TransactionType.RETRAIT,
        **dto.model_dump(exclude={"idaccount"}),
    )


# turns a transfer request into a transaction model
def transfer_to_entity(dto: TransferCreate):
    return Transaction(
        type=TransactionType.VIREMENT,
        **dto.model_dump(exclude={"idsource_account", "iddestination_account"}),
    )


# turns the transaction model into the response schema
def to_response(transaction: Transaction):
    return TransactionResponse.model_validate(transaction)
