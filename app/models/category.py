from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import  Integer, String, Index,CheckConstraint, text

from app.base import base


class Category(base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, 
                    ForeignKey("users.id", ondelete="CASCADE"),
                    nullable=True,
                    index=True)   
    type: Mapped[int] = mapped_column(String, nullable=False)      
    name: Mapped[int] = mapped_column(String, nullable=False)

    user = relationship("UserS", back_populates="categories")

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