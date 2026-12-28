from fastapi import APIRouter,Request, Form, Depends
import fastapi
from sqlalchemy.orm import Session
from app.database import get_db
from app.account.services import require_user
from investment.services import execute
from investment.schema import Action,TradeError
from fastapi.responses import  RedirectResponse
from fastapi.templating import Jinja2Templates

fronts = Jinja2Templates(directory="app/fronts")
trader = APIRouter(prefix="/investment")

@trader.post("/trade")
def trade(request:Request,
          id: int = Form(...),
          quantity: int = Form(...),
          action: int = Form(...),
          db: Session = Depends(get_db),
          user= Depends(require_user)):
    try:
        execute(db, user, asset_id=id, quantity=quantity,
                       action=Action(action))
    except TradeError as e:
        db.rollback()
        return fronts.TemplateResponse(request, "investment.html",
                                       {"request": request, "user": user, "error": str(e)})
    return RedirectResponse("/home", status_code=303)