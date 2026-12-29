from ast import For
from typing import Literal
from fastapi import APIRouter, Request, Depends,Form, Query, HTTPException
from sqlalchemy.orm import Session
from app.account.models import User
from app.database import get_db
from app.account.services import require_user
from app.report.services import make_report,balance_over_time
from app.ledger.services import date_convertor
from fastapi.templating import Jinja2Templates

fronts = Jinja2Templates(directory="app/fronts")
reporter = APIRouter(prefix="/report")


@reporter.get("")
def get_report(
    request: Request,
    type: Literal["monthly", "annual", "net"] | None=None,
    months: int | None = Query(None, ge=1, le=12),
    year: int | None = Query(None, ge=1300, le=1600),
    date: str | None = None,
    user: User= Depends(require_user),
    db: Session = Depends(get_db),
):
    if type is None:
        return fronts.TemplateResponse(
            request,
            "report.html",
            {"request": request, "user": user, "type": -1}
        )
    q = {"year":year}
    if type=="monthly":
        q["month"]=months    
    if type == "net":
        if date is None or months is not None or year is not None:
            raise HTTPException(400, "Invalid net report parameters")
        try:
            gdate = date_convertor(date)
        except (ValueError, TypeError):
            raise HTTPException(400, "Invalid date")
        report = balance_over_time(
            db, user, gdate["date"]
        )
        charts = {
        "chart1": report.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        )
        }
    else:
        charts =make_report(user.id,db,type,**q)
    
    return fronts.TemplateResponse(
        request,
        "report.html",
        {
            "request": request,
            "user": user,
            "type": {"monthly": 1, "annual": 2, "net": 3}[type],
            **charts
        }
    )
@reporter.post("/select")
def select_report_type(
    request:Request,
    type: str= Form(...),
    user= Depends(require_user)):
    return fronts.TemplateResponse(request,"report.html", {"request":request, "user": user, "type" : type})