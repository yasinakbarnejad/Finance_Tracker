import fastapi
from datetime import datetime
from app.database import base, engine, get_db
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse , JSONResponse
import uvicorn
from sqlalchemy import select
from fastapi.encoders import jsonable_encoder
from app.models.user import User
from app.models.transaction import Transaction
from fastapi.staticfiles import StaticFiles
import app.util as util
from app.models.investment import Investment
from app.models import *
import os
from sqlalchemy.orm import Session,selectinload

fronts = Jinja2Templates(directory="app/fronts")
app = fastapi.FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
os.makedirs("app/data/trans", exist_ok=True)

main_user = None
@app.get("/" , response_class=HTMLResponse)
def home(request: fastapi.Request):
    return fronts.TemplateResponse(request,"main.html",
    {
        "response" : "success"
    })
@app.get("/home")
def main(request: fastapi.Request):
    return fronts.TemplateResponse(request,"main.html",
    {
        "request" : request,
        "user" : main_user
    })

@app.get("/contact", response_class=HTMLResponse)
def contact_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(request,"contactus.html",
    {
        "request" : request,
        "user" : main_user
    })
@app.get("/report", response_class=HTMLResponse)
def report_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(request,"report.html",
    {
        "request" : request,
        "user" : main_user,
        "type" : -1
    })
@app.get("/login", response_class=HTMLResponse)
def login_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"login.html", {"user": None, "error": error}
    )
@app.get("/investment", response_class=HTMLResponse)
def investment_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"investment.html", {"request":request,"user": main_user,"error":error}
    )  
@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"signup.html", {"user": None, "error": error}
    )
@app.get("/setting", response_class=HTMLResponse)
def setting_page(request: fastapi.Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"setting.html", {"user": main_user, "error": error}
    )
@app.post("/select", response_class=HTMLResponse)
def select_report_type(
    request:fastapi.Request,
    type: str= fastapi.Form(...)):
    if not type:
        type_num = -1
    else:
        type_num = int(type)
    return fronts.TemplateResponse(request,"report.html", {"request":request, "user":main_user, "type" : type_num})
@app.post("/investment/investments", response_class=HTMLResponse)
def search(
    request: fastapi.Request,
    investment: str = fastapi.Form(...)
):
    Investment.fetch()
    limit = 10
    matches = Investment.search_investment(investment)

    if len(matches)>limit:
        return fronts.TemplateResponse(request,"investment.html", {
            "request":request,
            "user":main_user,
            "error":"Please be more specific",
            "investments":[]
            })
    resualt = []
    for investment_block in matches:
        bought= next((invest for invest in main_user.investments if investment_block["name"]==invest.name),None)
        if bought==None:
            bought = Investment(investment_block["name"])
        bought.find_price(investment_block.get("cancelNav",-1))
        resualt.append(bought)
    print(resualt)
    return  fronts.TemplateResponse(request,"investment.html", {
                "request":request,
                "user":main_user,
                "error": "",
                "investments":resualt
                })
@app.post("/save")
def save(request:fastapi.Request,
          ctype: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          db: Session = fastapi.Depends(get_db)):
    main_user.categories.append(Category(name=category,type=ctype))
    
    return RedirectResponse("/setting", status_code=303)
@app.post("/trade")
def trade(request:fastapi.Request,
          amount: int = fastapi.Form(...),
          name: str = fastapi.Form(...),
          action: int = fastapi.Form(...),
          db: Session = fastapi.Depends(get_db)):
    investment = next((item for item in main_user.investments if item.name==name),None)
    if investment:
        if(action==1):
            investment.buy(amount,investment.price)
        elif (investment.stocks<amount):
            return fronts.TemplateResponse(
                request,"investment.html", {"user": main_user, "error": "not enough stocks"})
        else:
            investment.sell(amount,investment.price)
    
    else:
        investment = Investment(name)
        matches = Investment.search_investment(name)
        investment_block = matches[0]
        investment.find_price(investment_block.get("cancelNav",-1))
        if(action==1):
            investment.buy(amount,investment.price)
        else:
            return fronts.TemplateResponse(
                request,"investment.html", {"user": main_user, "error": "not enough stocks"})
              
        main_user.investments.append(investment)
    stmt = select(UserS).where(UserS.id == main_user.id)
    user = db.execute(stmt).scalar()
    month, year = util.get_jdate()
    user.transactions.append(TransactionS(amount=amount*investment.price,type=1-action,category="investment",date=datetime.date.today()),month=month,year=year)
    db.commit()
    db.refresh(user)
    return fronts.TemplateResponse(
        request,"main.html", {"user": main_user, "error": ""}
    )   
@app.post("/income")
def income(request:fastapi.Request,
          amount: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          date: str = fastapi.Form(...)):
    
    year, month, day = map(int, date.split("/"))
    gregorian_date = util.date_convertor(date)
    
    try:
        new_trans = Transaction(amount, category,1, gregorian_date, month,year)
    except Exception as e:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error":repr(e)})
    if not main_user:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    main_user.action(new_trans)
    return fronts.TemplateResponse(request,"main.html", {"request":request, "user":main_user})
@app.post("/expense")
def expense(request:fastapi.Request,
          amount: int = fastapi.Form(...),
          category: str = fastapi.Form(...),
          date: str = fastapi.Form(...)):
    
    year, month, _ = map(int, date.split("/"))
    gregorian_date = util.date_convertor(date)
    
    try:
        new_trans = Transaction(amount, category,-1, gregorian_date, month, year)
    except Exception as e:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error":repr(e)})
    if not main_user:
        return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    main_user.action(new_trans)
    return fronts.TemplateResponse(request,"main.html", {"request":request, "user":main_user})
@app.post("/login")
def login(request:fastapi.Request,
          username: str = fastapi.Form(...),
          password: str = fastapi.Form(...),
          db:Session= fastapi.Depends(get_db)):
    if (not username or not password):
        return fronts.TemplateResponse(request,"login.html", {"request":request, "error":"invalid input"})
    stmt = select(UserS).where(UserS.username==username)
    user = db.scalars(stmt).one_or_none()
    if not user:
        return fronts.TemplateResponse(request,"login.html", {"request":request, "error":"user is not found"})
    if user.password != password:
        return fronts.TemplateResponse(request,"login.html", {"request":request, "error":"password is wrong"})
    global main_user
    main_user = User(user.first,user.last,user.username,user.password,user.net_worth,[])
    return RedirectResponse("/home", status_code=303)
@app.post("/api/monthlychart")
def get_monthly_chart(request:fastapi.Request,
          months: str = fastapi.Form(...)):
    month_num= int(months)
    if not main_user:
            return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    report = main_user.make_report(1,month=month_num)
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
        "user": main_user
    }
)
@app.post("/api/annualchart")
def get_monthly_chart(request:fastapi.Request,
          year: str = fastapi.Form(...)):
    year_num= int(year)
    if not main_user:
            return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    report = main_user.make_report(2,year=year_num)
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
        "user": main_user
    }
)
@app.post("/api/netchart")
def get_monthly_chart(request:fastapi.Request,
          date: str = fastapi.Form(...)):
    if not main_user:
            return fronts.TemplateResponse(request,"main.html", {"request":request, "error": "no users logged in"})
    gdate = util.date_convertor(date)
    report = main_user.make_report(3,date=gdate,net_worth=main_user.net_worth)
    return fronts.TemplateResponse(
    request,
    "report.html",
    {
        "request": request,
        "chart1": report.first.to_html(
            full_html=False,
            include_plotlyjs=True
        ),
        "user":main_user
    }
)
@app.post("/signup")
def signup(request:fastapi.Request,
          fname: str = fastapi.Form(...),
          sname: str = fastapi.Form(...),
          username: str = fastapi.Form(...),
          repassword: str = fastapi.Form(...),
          password: str = fastapi.Form(...),
          net_worth: int = fastapi.Form(...),
          db: Session= fastapi.Depends(get_db)):
    
    if (net_worth < 0):
        return fronts.TemplateResponse(request,"signup.html", {"request":request, "error":"your net worth cant be negative"})
    if password != repassword:
            return fronts.TemplateResponse(request,"signup.html", {"request":request, "error":"passwords dont match"})
    stmt = select(UserS).where(UserS.username==username)
    user = db.scalars(stmt).one_or_none()
    if user:
        return fronts.TemplateResponse(request,"signup.html", {"request":request, "error":"user already exists"})
    
    global main_user
    main_user = User(fname,sname,username,password,net_worth)
    db.add(user:=UserS(first=fname,last=sname,username=username,password=password,net_worth=net_worth,last_login=datetime.today().date()))
    db.commit()
    db.refresh(user)
    return RedirectResponse("/home", status_code=303)

