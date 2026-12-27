import fastapi
from datetime import datetime, timezone
from app.database import get_db
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select, or_
from fastapi.staticfiles import StaticFiles
import app.util as util
from app.models import *
import os
import app.report as reportm
from sqlalchemy.orm import Session
import hashlib
import bcrypt
from sqlalchemy.exc import IntegrityError

fronts = Jinja2Templates(directory="app/fronts")
app = fastapi.FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
os.makedirs("app/data/trans", exist_ok=True)

#*****************************************
#                HELPERS                 *
#*****************************************
def available(session, user, type_):
    return session.query(Category).filter(
        Category.type == type_,
        or_(Category.user_id == user.id, Category.user_id.is_(None)),
    ).order_by(Category.user_id.nulls_first(), Category.name).all()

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
          user: User = fastapi.Depends(get_current_user),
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
          user: User = fastapi.Depends(get_current_user),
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
          user: User = fastapi.Depends(get_current_user),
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
    user: User = fastapi.Depends(get_current_user)):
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
@app.get("/home")
def main(request: fastapi.Request,
         user: User = fastapi.Depends(get_current_user),
         db: Session = fastapi.Depends(get_db)):
    return fronts.TemplateResponse(request,"main.html",
    {
        "request" : request,
        "user" : user,
        "ecat" : available(db,user,"expense"),
        "icat" : available(db,user,"income")
    })

@app.get("/contact", response_class=HTMLResponse)
def contact_page(request: fastapi.Request, error: str | None = None,user: User = fastapi.Depends(get_current_user)):
    return fronts.TemplateResponse(request,"contactus.html",
    {
        "request" : request,
        "user" : user
    })
@app.get("/report", response_class=HTMLResponse)
def report_page(request: fastapi.Request, error: str | None = None,user: User = fastapi.Depends(get_current_user)):
    return fronts.TemplateResponse(request,"report.html",
    {
        "request" : request,
        "user" :  user,
        "type" : -1
    })
@app.get("/login", response_class=HTMLResponse)
def login_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"login.html", {"user": None, "error": error}
    )
@app.get("/investment", response_class=HTMLResponse)
def investment_page(request: fastapi.Request, error: str | None = None,user: User = fastapi.Depends(get_current_user)):
    return fronts.TemplateResponse(
        request,"investment.html", {"request":request,"user": user,"error":error}
    )  
@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"signup.html", {"user": None, "error": error}
    )
@app.get("/setting", response_class=HTMLResponse)
def setting_page(request: fastapi.Request, error: str | None = None,
                 user: User = fastapi.Depends(get_current_user),
                 db : Session = fastapi.Depends(get_db)):
    return fronts.TemplateResponse(
        request,"setting.html", {"user": user, "error": error,
                "ecat" : available(db,user,"expense"),
                "icat" : available(db,user,"income")}
    )

#*******************************
#          INVESTMENT          *
#*******************************
@app.post("/investment/investments", response_class=HTMLResponse)
def search(
    request: fastapi.Request,
    investment: str = fastapi.Form(...),
    user: User = fastapi.Depends(get_current_user),
    db: Session= fastapi.Depends(get_db)
):
    limit = 10
    stmt = select(InvestmentBase).where(InvestmentBase.name.contains(investment))
    matches = db.scalars(stmt).all()

    if len(matches)>limit:
        return fronts.TemplateResponse(request,"investment.html", {
            "request":request,
            "user":get_current_user(request),
            "error":"Please be more specific",
            "investments":[]
            })
    resualt = []
    for investment_block in matches:
        invest= next((invest for invest in user.investments if investment_block.id==invest.asset_id),None)
        bought = InvestmentResponse(investment_block.id,investment_block.name)
        price_query = select(InvestmentPrice).where(InvestmentPrice.asset_id==investment_block.id)
        price = db.scalars(price_query).one_or_none().price
        if invest!=None:
            bought = InvestmentResponse(investment_block.id,investment_block.name,invest.quantity,True,price*invest.quantity,invest.quantity*invest.purchase_price)
        bought.price = price
        resualt.append(bought)
    return  fronts.TemplateResponse(request,"investment.html", {
                "request":request,
                "user":user,
                "error": "",
                "investments":resualt
                })

@app.post("/trade")
def trade(request:fastapi.Request,
          id: int = fastapi.Form(...),
          quantity: int = fastapi.Form(...),
          action: int = fastapi.Form(...),
          db: Session = fastapi.Depends(get_db),
          user: User = fastapi.Depends(get_current_user)):
    investment:InvestmentHolding = next((item for item in user.investments if item.asset_id == id),None)
    price_query = select(InvestmentPrice).where(InvestmentPrice.asset_id== id)
    price = db.scalars(price_query).one_or_none().price 
    month, year = util.get_jdate()
    if investment:
        if(action==1):
            user.transactions.append(Transaction(category="investment",amount=price*quantity,type=0,date=datetime.today(),month=month,year=year))
            user.net_worth-= price*quantity
            investment.purchase_price = (investment.purchase_price*investment.quantity + price*quantity)/(investment.quantity+quantity)
            investment.quantity+=quantity
            db.commit()
        elif (investment.quantity<quantity):
            return fronts.TemplateResponse(
                request,"investment.html", {"user": user, "error": "not enough stocks"})
        else:
            user.transactions.append(Transaction(category="investment",amount=price*quantity,type=1,date=datetime.today(),month=month,year=year))
            user.net_worth+=price*quantity
            investment.quantity-=quantity
            db.commit()
    else:
        if(action==1):
            user.transactions.append(Transaction(category="investment",amount=price*quantity,type=0,date=datetime.today(),month=month,year=year))
            user.net_worth-=price*quantity
            db.commit()
        else:
            return fronts.TemplateResponse(
                request,"investment.html", {"user": user, "error": "not enough stocks"})
              
        user.investments.append(InvestmentHolding(asset_id= id,user_id = user.id, quantity=quantity,purchase_price=price))
        db.commit()
    return fronts.TemplateResponse(
        request,"main.html", {"user": user, "error": ""}
    )   

#*****************
#    CATEGORY    *
#*****************

@app.post("/save")
def save(request:fastapi.Request,
          ctype: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          db: Session = fastapi.Depends(get_db),user: User = fastapi.Depends(get_current_user)):
    type_cast = {1:"income",0:"expense"}
    user.categories.append(Category(name=category,type=type_cast[ctype]))
    db.commit()
    return RedirectResponse("/setting", status_code=303)


@app.post("/income")
def income(request:fastapi.Request,
          amount: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          date: str = fastapi.Form(...),
          db: Session= fastapi.Depends(get_db),
          user: User = fastapi.Depends(get_current_user)):
    
    year, month, day = map(int, date.split("/"))
    gregorian_date = util.date_convertor(date)
    try:
        new_trans = Transaction(amount=amount,category=category,type=1, date=gregorian_date, month=month,year=year)
    except Exception as e:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error":repr(e)})
    
    if not user:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    user.transactions.append(new_trans)
    user.net_worth+=amount
    db.commit()
    return RedirectResponse("/home",status_code=303)
@app.post("/expense")
def expense(request:fastapi.Request,
          amount: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          date: str = fastapi.Form(...),
          db: Session = fastapi.Depends(get_db),
          user: User = fastapi.Depends(get_current_user)):
    
    year, month, _ = map(int, date.split("/"))
    gregorian_date = util.date_convertor(date)
    try:
        new_trans = Transaction(amount=amount,category=category,type=0, date=gregorian_date, month=month,year=year)
    except Exception as e:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error":repr(e)})
    if not user:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    user.transactions.append(new_trans)
    user.net_worth-=amount
    db.commit()
    return RedirectResponse("/home",status_code=303)



