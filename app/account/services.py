import bcrypt, hashlib, secrets, re
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from fastapi import Request, Response, Depends, HTTPException
from app.account.models import User, UserSession,Category
from app.account.schemas import Kind
from app.database import get_db
from app.shared import *



COOKIE_NAME = "session_id"
COOKIE_MAX_AGE = 7 * 24 * 3600
SESSION_TTL = timedelta(days=7)
IS_PROD = False

# password rules
def hash_password(password: str) -> bytes:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    print(type(hashed))
    return hashed

def verify_password(password: str, hashed: bytes) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed)
    except (ValueError, TypeError):
        return False

#user methods
def get_user_by_username(db: Session, username: str) -> User | None:
    stmt = select(User).where(User.username == username)
    return db.scalars(stmt).one_or_none()

def authenticate(db: Session, username: str, password: str) -> User | None:
    user = get_user_by_username(db, username)
    if user is None or not verify_password(password, user.hashed):
        return None
    user.last_login = datetime.now(timezone.utc).date()
    db.commit()
    return user
def sign_up_check(email:str,repassword:str,password:str,net_worth:int)-> bool:
    if len(password.strip())<2 or len(password.strip())>28:
        return False
    if net_worth < 0:
        return False
    if password != repassword:
        return False
    email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    match = re.match(email_re,email)
    if match==None:
        return False
    return True

    
def create_user(db, *, username, email, password, net_worth=0, **profile) -> User:

    user = User(username=username, email=email,
                hashed=hash_password(password),
                net_worth=net_worth,
                last_login=datetime.now(timezone.utc).date(),
                **profile)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

#session methods

def create_session(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    db.add(UserSession(
        user_id=user.id,
        token_hash=hashlib.sha256(token.encode()).hexdigest(),
        expires_at=datetime.now(timezone.utc) + SESSION_TTL,
    ))
    db.commit()
    return token

def set_session_cookie(resp: Response, token: str) -> None:
    resp.set_cookie(COOKIE_NAME, token,
                    httponly=True, secure=IS_PROD,
                    samesite="strict", max_age=COOKIE_MAX_AGE)

def clear_session_cookie(resp: Response) -> None:
    resp.delete_cookie(COOKIE_NAME)

#dependencies

def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
    ) ->User | None:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()
    stmt = select(UserSession).where(UserSession.token_hash == token_hash, UserSession.expires_at > datetime.now(timezone.utc))
    user_session = db.scalars(stmt).one_or_none()

    if not user_session:
        return None

    return db.get(User, user_session.user_id)
def require_user(user: User | None = Depends(get_current_user)) -> User:
    if user is None:
        raise HTTPException(307, headers={"Location": "/account/login"})
    return user
def available(session, user, type_):
    return session.query(Category).filter(
        Category.type == type_,
        or_(Category.user_id == user.id, Category.user_id.is_(None)),
    ).order_by(Category.user_id.nulls_first(), Category.name).all()


def add_category(category:str,ctype:Kind,db:Session=Depends(get_db), user: User = Depends(require_user))->None:
    type_cast = {1:"income",0:"expense"}
    user.categories.append(Category(name=category,type=type_cast[ctype]))
    db.commit()