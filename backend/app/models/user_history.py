"""
用户历史 ORM 模型。
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.db.base import Base


class BehaviorType(str, enum.Enum):
    """用户行为类型。"""
    BROWSE = "browse"     # 浏览
    WATCH = "watch"       # 观看
    COLLECT = "collect"   # 想看
    FAVORITE = "favorite" # 收藏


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
    user: Mapped["User"] = relationship("User", backref="behaviors")
    movie: Mapped["Movie"] = relationship("Movie", backref="behaviors")

    # 添加复合索引，优化查询性能
    __table_args__ = (
        Index("idx_user_behavior_type", "user_id", "behavior_type"),
        Index("idx_user_movie_behavior", "user_id", "movie_id", "behavior_type", unique=True),
        Index("idx_user_behavior_time", "user_id", "behavior_type", "create_time"),
    )

    def __repr__(self) -> str:
        return f"<UserBehavior(id={self.id}, user_id={self.user_id}, behavior='{self.behavior_type.value}')>"
