from sqlalchemy import Integer, DATE,BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Integer, String

from app.base import base
from datetime import datetime

class Transaction(base):
    __tablename__ = "transaction"

    id : Mapped[int] = mapped_column(primary_key=True)

    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"))

    date : Mapped[datetime] = mapped_column(DATE,nullable=False)
    amount : Mapped[int] = mapped_column(BigInteger,nullable=False)
    
    category : Mapped[str] = mapped_column(String(120),nullable=False)

    type : Mapped[int] = mapped_column(Integer)

    month: Mapped[int] = mapped_column(Integer)
    year: Mapped[int] = mapped_column(Integer)

    def __repr__(self):
        return f"id : {self.id}, user_id : {self.user_id}, {self.type}{self.amount}"


