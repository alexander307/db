from datetime import datetime
from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    String,
    TIMESTAMP,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    login: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )

    password: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(20), unique=True, nullable=True, index=True
    )

    last_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    first_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    middle_name: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    birth_date: Mapped[datetime | None] = mapped_column(
        Date, nullable=True, index=True
    )

    avatar_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=text("1")
    )

    role: Mapped[str] = mapped_column(
        String(20), default="user", server_default=text("'user'")
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now(),
    )

    last_login_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP, nullable=True
    )
