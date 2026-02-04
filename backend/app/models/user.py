"""
用户 ORM 模型。
"""
from datetime import datetime
from sqlalchemy import String, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """用户表，用于认证和用户管理。"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否为管理员")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, comment="账号是否激活")

    def __repr__(self) -> str:
        admin_status = "Admin" if self.is_admin else "User"
        return f"<User(id={self.id}, username='{self.username}', role={admin_status})>"
