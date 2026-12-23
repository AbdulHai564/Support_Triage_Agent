from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase
from config import *

engine=create_engine(DB_URL,pool_pre_ping=True)

SessionLocal=sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)

class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as db:
        yield db
