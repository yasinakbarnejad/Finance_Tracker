from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, BigInteger, DATE,LargeBinary, ForeignKey, Integer, DateTime,Index,CheckConstraint, text
from app.base import base
from datetime import date,datetime

class User(base):
    __tablename__ = "users"
    extend_existing=True
    id : Mapped[int] = mapped_column(primary_key=True)

    first : Mapped[str] = mapped_column(String(50),nullable=False)
    last : Mapped[str] = mapped_column(String(50),nullable=False)
    username : Mapped[str] = mapped_column(String(40),unique=True,nullable=False)
    email : Mapped[str] = mapped_column(String(200),unique=True,nullable=False)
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

    expires_at: Mapped[datetime] = mapped_column(DateTime)


class Category(base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, 
                    ForeignKey("users.id", ondelete="CASCADE"),
                    nullable=True,
                    index=True)   
    type: Mapped[int] = mapped_column(String, nullable=False)      
    name: Mapped[int] = mapped_column(String, nullable=False)

    user = relationship("User", back_populates="categories")

    __table_args__ = (
        CheckConstraint("type IN ('expense','income')", name="ck_category_type"),

        Index(
            "uq_user_category_name",
            "user_id", "type", text("lower(name)"),
            unique=True,
            postgresql_where=text("user_id IS NOT NULL"),
        ),

        Index(
            "uq_default_category_name",
            "type", text("lower(name)"),
            unique=True,
            postgresql_where=text("user_id IS NULL"),
        ),
    )
    def __repr__(self):
        return self.name
    @classmethod
    def defaults(cls, session, type_):
        return session.query(cls).filter(
            cls.user_id.is_(None), cls.type == type_
        ).all()