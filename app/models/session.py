from app.base import base
from sqlalchemy import ForeignKey, Integer, Date
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
class UserSession(base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer,primary_key=True)

    user_id: Mapped[int] = mapped_column(Integer,
        ForeignKey("users.id"),
        index=True
    )

    token_hash: Mapped[str] = mapped_column(
        unique=True,
        index=True
    )

    expires_at: Mapped[datetime] = mapped_column(Date)