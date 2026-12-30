import jdatetime
from sqlalchemy.orm import Session
from app.account.models import User
from app.ledger.models import Transaction
from app.account.schemas import Kind

#date methods

def date_convertor(jdate:str)->dict:
    year, month, day = map(int, jdate.split("/"))
    jalali_date = jdatetime.date(year, month, day)
    return {"date":jalali_date.togregorian(),"month":month,"year":year}

#transaction methods

def delta(kind: Kind, amount: int) -> int:
    return amount if kind == Kind.IN else -amount

def record(db: Session, user: User, *, kind: Kind, amount: int,
           category: str, date, month: int, year: int) -> Transaction:
    tx = Transaction(amount=amount, category=category, type=int(kind),
                     date=date, month=month, year=year)
    if amount <= 0:
        raise ValueError("Amount must be positive")
    user.transactions.append(tx)
    user.net_worth += delta(kind, amount)
    db.commit()
    db.refresh(user)
    return tx