from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, BigInteger, DATE,LargeBinary, ForeignKey, Integer, Date
from app.base import base
from datetime import date,datetime

class User(base):
    __tablename__ = "users"
    extend_existing=True
    id : Mapped[int] = mapped_column(primary_key=True)

    first : Mapped[str] = mapped_column(String(50),nullable=False)
    last : Mapped[str] = mapped_column(String(50),nullable=False)
    username : Mapped[str] = mapped_column(String(40),nullable=False)
    email : Mapped[str] = mapped_column(String(200),nullable=False)
    password : Mapped[str] = mapped_column(String(255),nullable=False)
    net_worth : Mapped[int] = mapped_column(BigInteger,nullable=False)
    hashed : Mapped[bytes] = mapped_column(LargeBinary)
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
    
class UserSession(base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer,primary_key=True)

    user_id: Mapped[int] = mapped_column(Integer,
        ForeignKey("users.id"),
        index=True
    )

    token_hash: Mapped[str] = mapped_column(
        unique=True,
        index=True
    )

    expires_at: Mapped[datetime] = mapped_column(Date)