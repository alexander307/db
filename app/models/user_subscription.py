from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import BigInteger, ForeignKey, String, TIMESTAMP, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class SubscriptionStatus(str, PyEnum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class UserSubscription(Base):
    __tablename__ = "user_subscriptions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    plan_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("subscription_plans.id", ondelete="CASCADE"), nullable=False
    )
    start_date: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now()
    )
    end_date: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False)
    status: Mapped[SubscriptionStatus] = mapped_column(
        String(20),
        default=SubscriptionStatus.ACTIVE,
        server_default=text("'active'"),
    )

    # Relationships
    user: Mapped["User"] = relationship()  # noqa: F821
    product: Mapped["Product"] = relationship(back_populates="user_subscriptions")
    plan: Mapped["SubscriptionPlan"] = relationship(back_populates="user_subscriptions")
