import fastapi
from datetime import datetime, timezone
from app.database import get_db
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select, or_
from fastapi.staticfiles import StaticFiles
import app.util as util
import os
import app.report as reportm
from sqlalchemy.orm import Session
import hashlib
import bcrypt
from app.account.services import require_user
from app.account.routes import account
from app.ledger.routes import ledger
from app.investment.routes import trader

fronts = Jinja2Templates(directory="app/fronts")
app = fastapi.FastAPI(version="2.0.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
os.makedirs("app/data/trans", exist_ok=True)
#route connections
app.include_router(account)
app.include_router(ledger)
app.include_router(trader)

#*****************************************
#                HELPERS                 *
#*****************************************


def make_report(user_id, db,rtype, **kwrg):
    if rtype==1:
        return reportm.Monthly(user_id,db, **kwrg)
    elif rtype==2:
        return reportm.Annual(user_id,db,**kwrg)
    elif rtype==3:
        return reportm.Net(user_id,db,**kwrg)
#*************************************
#               REPORT               *
#*************************************


@app.get("/api/monthlychart")
def get_monthly_chart(request:fastapi.Request,
          months: str = fastapi.Query(...),
          user= fastapi.Depends(require_user),
          db: Session = fastapi.Depends(get_db)):
    month_num= int(months)
    if not user:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    report = make_report(user.id,db,1,month=month_num)
    return fronts.TemplateResponse(
    request,
    "report.html",
    {
        "request": request,
        "chart1": report.first.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        ),
        "chart2": report.second.to_html(
            full_html=False,
            include_plotlyjs=False
        ),
        "chart3": report.third.to_html(
            full_html=False,
            include_plotlyjs=False
        ),
        "user": user
    }
)
@app.get("/api/annualchart")
def get_annual_chart(request:fastapi.Request,
          year: str = fastapi.Query(...),
          user= fastapi.Depends(require_user),
          db: Session = fastapi.Depends(get_db)):
    year_num= int(year)
    if not user:
            return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    report = make_report(user.id,db,2,year=year_num)
    return fronts.TemplateResponse(
    request,
    "report.html",
    {
        "request": request,
        "chart1": report.first.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        ),
        "chart2": report.second.to_html(
            full_html=False,
            include_plotlyjs=False
        ),
        "chart3": report.third.to_html(
            full_html=False,
            include_plotlyjs=False
        ),
        "user": user
    }
)
@app.get("/api/netchart")
def get_net_chart(request:fastapi.Request,
          date: str = fastapi.Query(...),
          user= fastapi.Depends(require_user),
          db: Session = fastapi.Depends(get_db)):
    if not user:
            return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    gdate = util.date_convertor(date)
    report = make_report(user.id,db,3,date=gdate,net_worth=user.net_worth)
    return fronts.TemplateResponse(
    request,
    "report.html",
    {
        "request": request,
        "chart1": report.first.to_html(
            full_html=False,
            include_plotlyjs=True
        ),
        "user":user
    }
)

@app.post("/select", response_class=HTMLResponse,)
def select_report_type(
    request:fastapi.Request,
    type: str= fastapi.Form(...),
    user= fastapi.Depends(require_user)):
    if not type:
        type_num = -1
    else:
        type_num = int(type)
    return fronts.TemplateResponse(request,"report.html", {"request":request, "user": user, "type" : type_num})

#*********************
#      GET PAGES     *
#*********************
@app.get("/" , response_class=HTMLResponse)
def home(request: fastapi.Request):
    return fronts.TemplateResponse(request,"main.html",
    {
        "response" : "success"
    })


@app.get("/contact", response_class=HTMLResponse)
def contact_page(request: fastapi.Request, error: str | None = None,user= fastapi.Depends(require_user)):
    return fronts.TemplateResponse(request,"contactus.html",
    {
        "request" : request,
        "user" : user
    })
@app.get("/report", response_class=HTMLResponse)
def report_page(request: fastapi.Request, error: str | None = None,user= fastapi.Depends(require_user)):
    return fronts.TemplateResponse(request,"report.html",
    {
        "request" : request,
        "user" :  user,
        "type" : -1
    })





#*******************************
#          INVESTMENT          *
#*******************************

   

#*****************
#    CATEGORY    *
#*****************








