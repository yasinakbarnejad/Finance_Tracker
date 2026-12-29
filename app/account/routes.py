from venv import create

from fastapi import Request, APIRouter, Form, Depends
from sqlalchemy.orm import Session
from app.account.models import User
from app.account.services import authenticate, create_session, create_user, set_session_cookie, sign_up_check, require_user,available,add_category
from app.database import get_db
from app.account.routes import *
from fastapi.templating import Jinja2Templates
from fastapi.responses import  RedirectResponse
from sqlalchemy.exc import IntegrityError


fronts = Jinja2Templates(directory="app/fronts")
account = APIRouter(
    prefix="/account",
    tags=["account"],
)


@account.post("/login")
def login(request:Request,
          username: str = Form(...),
          password: str = Form(...),
          db:Session= Depends(get_db)):
    
    user = authenticate(db,username,password)
    if user==None:
        return fronts.TemplateResponse(request,"login.html", {"request":request, "error":"invalid username or password"})
    token = create_session(db, user)
    resp = RedirectResponse("/account", 303)
    set_session_cookie(resp, token)
    return resp

@account.post("/signup")
def signup(request: Request,
          fname: str = Form(...),
          sname: str = Form(...),
          username: str = Form(...),
          email: str = Form(...),
          repassword: str = Form(...),
          password: str = Form(...),
          net_worth: int = Form(...),
          db: Session= Depends(get_db)):
    
    if not sign_up_check(email,repassword,password,net_worth):
        return fronts.TemplateResponse(request,"signup.html", {"request":request, "error":"invalid email or password"})
    
    try:
        user = create_user(db,username=username, email=email,
                                password=password, net_worth=net_worth,
                                first=fname, last=sname)
    except IntegrityError:
        db.rollback()
        return fronts.TemplateResponse(request, "signup.html",
            {"request": request, "error": "username or email already taken"})
    
    token = create_session(db, user)
    resp = RedirectResponse("/account", 303)
    set_session_cookie(resp, token)
    return resp
@account.get("/login")
def login_page(request: Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"login.html", {"user": None, "error": error}
    )
@account.get("/signup")
def signup_page(request: Request, error: str | None = None):
    return fronts.TemplateResponse(
        request,"signup.html", {"user": None, "error": error}
    )

@account.post("/save")
def save(request:Request,
          ctype: int = Form(...),
          name: str = Form(...),
          db: Session = Depends(get_db),user: User= Depends(require_user)):
    add_category()
    return RedirectResponse("/account/setting", status_code=303)

@account.get("/")
def main(request: Request,
         user= Depends(require_user),
         db: Session = Depends(get_db)):
    
    return fronts.TemplateResponse(request,"main.html",
    {
        "request" : request,
        "user" : user,
        "ecat" : available(db,user,"expense"),
        "icat" : available(db,user,"income")
    })

@account.get("/setting")
def setting_page(request: Request, error: str | None = None,
                 user= Depends(require_user),
                 db : Session = Depends(get_db)):
    return fronts.TemplateResponse(
        request,"setting.html", {"user": user, "error": error,
                "ecat" : available(db,user,"expense"),
                "icat" : available(db,user,"income")}
    )