"""
推荐 ORM 模型。
"""
from datetime import datetime
from sqlalchemy import Integer, Float, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Recommendation(Base):
    """推荐表，用于存储预计算的推荐结果。"""

    __tablename__ = "recommendations"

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
    predicted_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    # 关系
    user: Mapped["User"] = relationship("User", backref="recommendations")
    movie: Mapped["Movie"] = relationship("Movie", backref="recommendations")

    # 唯一约束：每个用户-电影对只能有一条推荐记录
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uk_user_movie"),
    )

    def __repr__(self) -> str:
        return f"<Recommendation(id={self.id}, user_id={self.user_id}, movie_id={self.movie_id}, score={self.predicted_score})>"
