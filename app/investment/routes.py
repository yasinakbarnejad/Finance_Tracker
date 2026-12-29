from fastapi import APIRouter,Request, Form, Depends
import fastapi
from sqlalchemy.orm import Session
from app.database import get_db
from app.account.services import require_user
from app.investment.services import execute, make_investment_response,search_investment
from app.investment.schema import Action,TradeError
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

@trader.get("/")
def investment_page(request: fastapi.Request, error: str | None = None,user= fastapi.Depends(require_user)):
    return fronts.TemplateResponse(
        request,"investment.html", {"request":request,"user": user,"error":error}
    )  

@trader.post("/investments")
def search(
    request: fastapi.Request,
    investment: str = fastapi.Form(...),
    user= fastapi.Depends(require_user),
    db: Session= fastapi.Depends(get_db)
):
    

    matches = search_investment(db,investment)
    resualt = []
    for investment_block in matches:
        invest= next((invest for invest in user.investments if investment_block.id==invest.asset_id),None)
        stat = {}
        if invest!=None:
            stat.update({"quantity":invest.quantity,"spent":invest.quantity*invest.purchase_price})
            print('and')
        print(stat)
        bought = make_investment_response(db,investment_block.id,investment_block.name,**stat)
        resualt.append(bought)
    return  fronts.TemplateResponse(request,"investment.html", {
                "request":request,
                "user":user,
                "error": "",
                "investments":resualt
                })
