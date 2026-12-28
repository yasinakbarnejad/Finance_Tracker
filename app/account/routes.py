from venv import create

from fastapi import Request, APIRouter, Form, Depends
from sqlalchemy.orm import Session
from app.account.services import authenticate, create_session, create_user, get_current_user, hash_password, set_session_cookie, sign_up_check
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
    resp = RedirectResponse("/home", 303)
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
    resp = RedirectResponse("/home", status_code=303)
    resp.set_cookie("session_id", token, httponly=True, secure=False,
                    samesite="strict", max_age=7*24*60*60)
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