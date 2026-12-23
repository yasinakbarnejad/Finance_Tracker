from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import  Integer, String, BigInteger, DATE

from app.base import base
from datetime import date

from app.models import transaction

class UserS(base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)

    first : Mapped[str] = mapped_column(String(50),nullable=False)
    last : Mapped[str] = mapped_column(String(50),nullable=False)
    username : Mapped[str] = mapped_column(String(40),nullable=False)
    email : Mapped[str] = mapped_column(String(200),nullable=False)
    password : Mapped[str] = mapped_column(String(120),nullable=False)
    net_worth : Mapped[int] = mapped_column(BigInteger,nullable=False)
    
    last_login : Mapped[date] = mapped_column(DATE,nullable=True)

    transactions : Mapped[list["TransactionS"]] = relationship()

