import jdatetime
import json
import secrets
import hashlib
from datetime import datetime, timezone,timedelta
from app.models import UserSession

def date_convertor(jdate):
    year, month, day = map(int, jdate.split("/"))
    jalali_date = jdatetime.date(year, month, day)
    return jalali_date.togregorian()
def get_jdate():
    return  jdatetime.date.today().month, jdatetime.date.today().year
def get_names():
    with open("app/data/investment.json", "r") as file:
        name_dict = json.load(file)
    investments = name_dict["items"]
    names = [item["name"] for item in investments]
    name_dict = {"names" : names}
    with open("data/names.json","w") as file:
        json.dump(name_dict, file, indent=2)
def create_session(db, user):

    token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    session = UserSession(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=7)
    )

    db.add(session)
    db.commit()

    return token