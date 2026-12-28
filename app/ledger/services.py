import jdatetime
from enum import IntEnum
from sqlalchemy.orm import Session
from app.ledger.models import Transaction

#date methods

def date_convertor(jdate:str)->dict:
    year, month, day = map(int, jdate.split("/"))
    jalali_date = jdatetime.date(year, month, day)
    return {"date":jalali_date.togregorian(),"month":month,"year":year}

def get_jdate()->tuple[int,int]:
    return  jdatetime.date.today().month, jdatetime.date.today().year

#transaction methods
class Kind(IntEnum):
    OUT = 0     
    IN  = 1     

def delta(kind: Kind, amount: int) -> int:
    return amount if kind == Kind.IN else -amount

def record(db: Session, user: User, *, kind: Kind, amount: int,
           category: str, date, month: int, year: int) -> Transaction:
    tx = Transaction(amount=amount, category=category, type=int(kind),
                     date=date, month=month, year=year)
    user.transactions.append(tx)
    user.net_worth += delta(kind, amount)
    db.commit()
    db.refresh(user)
    return tx