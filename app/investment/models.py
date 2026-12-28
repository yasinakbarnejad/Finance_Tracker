from sqlalchemy import Integer,BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Integer, String, Date

from app.base import base
from datetime import datetime

class InvestmentBase(base):
    __tablename__ = "investment_assets"

    id : Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(200),nullable=False)
    fund_type : Mapped[int] = mapped_column(String(200),nullable=True)

    manager: Mapped[str] = mapped_column(String(200),nullable=True)

    def __repr__(self):
        return self.name
class InvestmentHolding(base):
    __tablename__ = "investment_holding"

    id : Mapped[int] = mapped_column(primary_key=True)
    asset_id : Mapped[int] = mapped_column(ForeignKey("investment_assets.id"))
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"))

    quantity: Mapped[int] = mapped_column(Integer)
    purchase_price: Mapped[int] = mapped_column(BigInteger)
class InvestmentPrice(base):
    __tablename__ = "investment_price"

    id : Mapped[int] = mapped_column(primary_key=True)
    asset_id : Mapped[int] = mapped_column(ForeignKey("investment_assets.id"))

    price: Mapped[int] = mapped_column(BigInteger)

    fetched_at : Mapped[datetime] = mapped_column(Date) 
class InvestmentResponse:
    def __init__(self,asset_id,name,stocks=0,bought=False,value=0,spent=0,):
        self.stocks = stocks
        self.id = asset_id
        self.bought = bought
        self.value = value
        self.spent = spent
        self.name = name
        self.price = 0