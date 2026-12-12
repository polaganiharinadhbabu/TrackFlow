
from sqlalchemy import (
    Column, Integer, String,
    Boolean, DateTime, CheckConstraint, func
)

from app.database.postgres import Base


class User(Base):

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('customer', 'partner', 'admin')",
            name="check_user_role"
        ),
    )

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(String(255), nullable=False)

    phone = Column(String(20))

    role = Column(
        String(20),
        default="customer",
        nullable=False
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
