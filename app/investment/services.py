from fastapi import Depends
import jdatetime
from sqlalchemy.orm import Session
from app.database import get_db
from app.investment.schema import Action,TradeError
from app.investment.models import InvestmentHolding,InvestmentBase,InvestmentPrice,InvestmentResponse
from app.account.models import User
from app.account.schemas import Kind
from app.ledger.services import record
from sqlalchemy import select
from datetime import datetime,timezone

SEARCH_LIMIT = 10
#date method
def get_jdate()->dict[str,int]:
    return  {"month":jdatetime.date.today().month,"year": jdatetime.date.today().year}

def get_price(db: Session,asset_id: int)->InvestmentPrice:
    price = db.scalars(
            select(InvestmentPrice).where(InvestmentPrice.asset_id == asset_id).order_by(InvestmentPrice.fetched_at.desc())
        ).limit(1).first()
    if price is None:
        raise TradeError("no price for this asset")
    return price
def validate_investment(quantity:int,action:Action)->None:
    if quantity <= 0:
            raise TradeError("quantity must be positive")
    if action not in (Action.BUY, Action.SELL):
        raise TradeError("invalid action")
def search_investment(db:Session,name:str)->list[InvestmentBase]:
    stmt = select(InvestmentBase).where(InvestmentBase.name.contains(name)).limit(SEARCH_LIMIT)
    matches = list(db.scalars(stmt).all())
    return matches
def make_investment_response(db:Session,id:int,name:str,*,quantity:int=0,spent:int=0)->InvestmentResponse:
    return InvestmentResponse(id,name,quantity,spent,get_price(db,id))

def execute(db: Session, user: User, *, asset_id: int,
            quantity: int, action: Action) -> None:  
    validate_investment(quantity,action)
    price_row = get_price(db,asset_id)
    price = price_row.price

    holding = next((hold for hold in user.investments if hold.asset_id == asset_id), None)
    jdate = get_jdate()
    now = datetime.now(timezone.utc)

    if action == Action.BUY:
        if holding is None:
            holding = InvestmentHolding(asset_id=asset_id, user_id=user.id,
                                        quantity=0, purchase_price=0)
            user.investments.append(holding)
        holding.purchase_price =(holding.purchase_price*holding.quantity + price * quantity)/(holding.quantity + quantity)
        holding.quantity += quantity
        record(db, user, kind=Kind.OUT, amount=price * quantity,
                      category="investment", date=now, **jdate)
    else:  
        if holding is None or holding.quantity < quantity:
            raise TradeError("not enough stocks")       
        holding.quantity -= quantity
        record(db, user, kind=Kind.IN, amount=price * quantity,
                      category="investment", date=now, **jdate)

    db.commit() 