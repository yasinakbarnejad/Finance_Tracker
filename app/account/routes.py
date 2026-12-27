from fastapi import Request, APIRouter, Form, Depends
from sqlalchemy.orm import Session
from app.account.services import authenticate, get_current_user, sign_up_check
from app.database import get_db
from app.account.routes import *
from templating import Jinja2Templates
from responses import  RedirectResponse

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
    token = account.create_session(db, user)
    resp = RedirectResponse("/home", 303)
    account.set_session_cookie(resp, token)
    return resp


