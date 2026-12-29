import os

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.account.models import *
from app.investment.models import *
from app.ledger.models import *
from app.base import base

from collections.abc import Generator

from dotenv import load_dotenv,find_dotenv

load_dotenv(find_dotenv())

DB_URL = os.getenv("DATABASE_URL")

if (not DB_URL):
    raise RuntimeError("the env variable was not found")

engine = create_engine(
    DB_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False
)

def init_db():
    base.metadata.create_all(bind=engine)
def get_db()->Generator[Session,None,None]:
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
