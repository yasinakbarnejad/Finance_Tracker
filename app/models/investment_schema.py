from sqlalchemy import Integer, NUMERIC, DATE,BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Integer, String, Text

from app.base import base
from datetime import datetime

class InvestmentS(base):
    __tablename__ = "investment"

    id : Mapped[int] = mapped_column(primary_key=True)

    stock : Mapped[int] = mapped_column(Integer)
    value : Mapped[int] = mapped_column(BigInteger)
    spent : Mapped[int] = mapped_column(BigInteger)
    
    name : Mapped[str] = mapped_column(String(200))

    price : Mapped[int] = mapped_column(BigInteger)
    