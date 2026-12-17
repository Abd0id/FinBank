from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


# base class for all sqlalchemy models
class Base(DeclarativeBase):
    pass


# connect to postgres using the url from env
engine = create_engine(settings.DATABASE_URL)

# factory to make a new db session
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# gives a fresh db session for each request and closes it after
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
