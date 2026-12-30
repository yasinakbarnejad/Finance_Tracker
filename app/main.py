import fastapi
from datetime import datetime, timezone
from app.database import get_db
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select, or_
from fastapi.staticfiles import StaticFiles

import os
from sqlalchemy.orm import Session
from app.account.services import require_user
from app.account.routes import account
from app.ledger.routes import ledger
from app.investment.routes import trader
from app.report.routes import reporter

fronts = Jinja2Templates(directory="app/fronts")
app = fastapi.FastAPI(version="2.0.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
os.makedirs("app/data/trans", exist_ok=True)
#route connections
app.include_router(account)
app.include_router(ledger)
app.include_router(trader)
app.include_router(reporter)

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