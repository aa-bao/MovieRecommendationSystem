"""
评论 ORM 模型。
"""
from datetime import datetime
from sqlalchemy import Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Comment(Base):
    """评论表，用于存储用户对电影的文本评论（区别于评分）。"""

    __tablename__ = "comments"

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
        nullable=False,
        index=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # 关系
    user: Mapped["User"] = relationship("User", backref="comments")
    movie: Mapped["Movie"] = relationship("Movie", backref="comments")

    def __repr__(self) -> str:
        return f"<Comment(id={self.id}, user_id={self.user_id}, movie_id={self.movie_id})>"
