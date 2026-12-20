from sqlalchemy import Integer, String, DATE
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import  Integer, String, Text

from app.base import Base
from datetime import datetime

class UserS(Base):
    __tablename__ = "user"

    id = Mapped[int] = mapped_column(primary_key=True)

    first : Mapped[str] = mapped_column(String(50),nullable=False)
    last : Mapped[str] = mapped_column(String(50),nullable=False)
    username : Mapped[str] = mapped_column(String(20),nullable=False)
    password : Mapped[str] = mapped_column(String(120),nullable=False)
    liquid : Mapped[int] = mapped_column(Integer,nullable=False)
    net_worth : Mapped[int] = mapped_column(Integer,nullable=False)
    
    last_login : Mapped[datetime] = mapped_column(DATE,nullable=True)



