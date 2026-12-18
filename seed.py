from decimal import Decimal

from app.core.database import SessionLocal
from app.modules.accounts.models import AccountType
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.schemas import AccountCreate
from app.modules.accounts.service_impl import AccountServiceImpl
from app.modules.assignments.repository import AssignmentRepository
from app.modules.assignments.schemas import AssignmentCreate
from app.modules.assignments.service_impl import AssignmentServiceImpl
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepositCreate,
    TransferCreate,
    WithdrawalCreate,
)
from app.modules.transactions.service_impl import TransactionServiceImpl
from app.modules.users.models import RoleName
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate
from app.modules.users.service_impl import UserServiceImpl


# fills the database with sample users accounts assignments and transactions
def seed_database():
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        user_service = UserServiceImpl(user_repo, db)
        assignment_service = AssignmentServiceImpl(
            AssignmentRepository(db), user_service, db
        )
        account_service = AccountServiceImpl(
            AccountRepository(db), user_service, assignment_service, db
        )
        transaction_service = TransactionServiceImpl(
            TransactionRepository(db), account_service, user_service, assignment_service, db
        )

        # skip seeding if sample data already exists
        if user_repo.get_by_email("admin@finbank.ma") is not None:
            print("database already seeded")
            return

        client_role = user_repo.get_role_by_name(RoleName.CLIENT)
        manager_role = user_repo.get_role_by_name(RoleName.GESTIONNAIRE)
        admin_role = user_repo.get_role_by_name(RoleName.ADMIN)

        # create admin managers and clients
        user_service.create_user(
            UserCreate(
                name="Abdellah",
                lastname="Idfath",
                email="admin@finbank.ma",
                idrole=admin_role.id,
            )
        )
        manager_one = user_service.create_user(
            UserCreate(
                name="Karim",
                lastname="Tazi",
                email="karim.tazi@finbank.ma",
                idrole=manager_role.id,
            )
        )
        manager_two = user_service.create_user(
            UserCreate(
                name="Nadia",
                lastname="Fassi",
                email="nadia.fassi@finbank.ma",
                idrole=manager_role.id,
            )
        )
        client_one = user_service.create_user(
            UserCreate(
                name="Ali",
                lastname="Benali",
                email="ali.benali@finbank.ma",
                idrole=client_role.id,
            )
        )
        client_two = user_service.create_user(
            UserCreate(
                name="Sara",
                lastname="Idrissi",
                email="sara.idrissi@finbank.ma",
                idrole=client_role.id,
            )
        )
        client_three = user_service.create_user(
            UserCreate(
                name="Youssef",
                lastname="Alami",
                email="youssef.alami@finbank.ma",
                idrole=client_role.id,
            )
        )

        # assign clients to account managers
        assignment_service.assign_client(
            AssignmentCreate(idclient=client_one.id, idmanager=manager_one.id)
        )
        assignment_service.assign_client(
            AssignmentCreate(idclient=client_two.id, idmanager=manager_one.id)
        )
        assignment_service.assign_client(
            AssignmentCreate(idclient=client_three.id, idmanager=manager_two.id)
        )

        # create checking and savings accounts for clients
        ali_checking = account_service.create_account(
            AccountCreate(account_type=AccountType.COURANT, iduser=client_one.id)
        )
        ali_savings = account_service.create_account(
            AccountCreate(account_type=AccountType.EPARGNE, iduser=client_one.id)
        )
        sara_checking = account_service.create_account(
            AccountCreate(account_type=AccountType.COURANT, iduser=client_two.id)
        )
        youssef_checking = account_service.create_account(
            AccountCreate(account_type=AccountType.COURANT, iduser=client_three.id)
        )

        # create sample deposits withdrawals and a transfer
        transaction_service.deposit(
            DepositCreate(
                idaccount=ali_checking.id,
                amount=Decimal("8500.00"),
                reason="monthly salary",
            )
        )
        transaction_service.withdraw(
            WithdrawalCreate(
                idaccount=ali_checking.id,
                amount=Decimal("1200.00"),
                reason="atm withdrawal",
            )
        )
        transaction_service.transfer(
            TransferCreate(
                idsource_account=ali_checking.id,
                iddestination_account=ali_savings.id,
                amount=Decimal("2500.00"),
                reason="monthly savings",
            )
        )
        transaction_service.deposit(
            DepositCreate(
                idaccount=sara_checking.id,
                amount=Decimal("4200.00"),
                reason="initial deposit",
            )
        )
        transaction_service.withdraw(
            WithdrawalCreate(
                idaccount=sara_checking.id,
                amount=Decimal("400.00"),
                reason="groceries",
            )
        )
        transaction_service.deposit(
            DepositCreate(
                idaccount=youssef_checking.id,
                amount=Decimal("1500.00"),
                reason="cash deposit",
            )
        )

        print("seeded users accounts assignments and transactions")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
