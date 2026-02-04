"""
用户历史 ORM 模型。
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.db.base import Base


class BehaviorType(str, enum.Enum):
    """用户行为类型。"""
    CLICK = "click"       # 点击
    BROWSE = "browse"     # 浏览
    WATCH = "watch"       # 观看
    COLLECT = "collect"   # 收藏


class UserHistory(Base):
    """用户历史表，用于追踪用户行为。"""

    __tablename__ = "user_histories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    movie_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False
    )
    behavior_type: Mapped[BehaviorType] = mapped_column(
        SQLEnum(BehaviorType, values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
        index=True
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # 关系
    user: Mapped["User"] = relationship("User", backref="histories")
    movie: Mapped["Movie"] = relationship("Movie", backref="histories")

    def __repr__(self) -> str:
        return f"<UserHistory(id={self.id}, user_id={self.user_id}, behavior='{self.behavior_type.value}')>"
