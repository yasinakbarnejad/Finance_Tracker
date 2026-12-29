from fastapi import APIRouter,Request, Form, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.account.services import require_user
from app.ledger.services import date_convertor,record
from app.account.schemas import Kind
from fastapi.responses import  RedirectResponse

ledger = APIRouter(
    prefix="/ledger"
)

@ledger.post("/income")
def income(
          amount: int = Form(...),
          category: str = Form(...),
          date: str = Form(...),
          db: Session= Depends(get_db),
          user= Depends(require_user)):
    
    date_tuple = date_convertor(date)
    record(db,user,kind=Kind.IN,amount=amount,category=category,**date_tuple)
    return RedirectResponse("/account",status_code=303)

@ledger.post("/expense")
def expense(
          amount: int = Form(...),
          category: str = Form(...),
          date: str = Form(...),
          db: Session = Depends(get_db),
          user= Depends(require_user)):
    date_tuple = date_convertor(date)
    record(db,user,kind=Kind.OUT,amount=amount,category=category,**date_tuple)
    return RedirectResponse("/account",status_code=303)
    