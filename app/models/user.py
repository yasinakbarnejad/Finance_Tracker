from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, BigInteger, DATE,LargeBinary

from app.base import base
from datetime import date

class User(base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)

    first : Mapped[str] = mapped_column(String(50),nullable=False)
    last : Mapped[str] = mapped_column(String(50),nullable=False)
    username : Mapped[str] = mapped_column(String(40),nullable=False)
    email : Mapped[str] = mapped_column(String(200),nullable=False)
    password : Mapped[bytes] = mapped_column(LargeBinary,nullable=False)
    net_worth : Mapped[int] = mapped_column(BigInteger,nullable=False)
    
    last_login : Mapped[date] = mapped_column(DATE,nullable=True)

    transactions : Mapped[list["Transaction"]] = relationship("Transaction")
    investments : Mapped[list["InvestmentHolding"]] = relationship("InvestmentHolding")

    categories = relationship(
        "Category",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    Ecategories = relationship(
        "Category",
        primaryjoin="and_(User.id == Category.user_id, Category.type == 'expense')",
        viewonly=True,
    )
    Icategories = relationship(
        "Category",
        primaryjoin="and_(User.id == Category.user_id, Category.type == 'income')",
        viewonly=True,
    )
    
