"""
评论点赞 ORM 模型。
"""
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class CommentLike(Base):
    """评论点赞表，记录用户对评论的点赞关系。"""

    __tablename__ = "comment_likes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    rating_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("ratings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # 复合唯一索引，防止用户对同一评论重复点赞
    __table_args__ = (
        UniqueConstraint('user_id', 'rating_id', name='_user_comment_unique'),
    )

    def __repr__(self) -> str:
        return f"<CommentLike(id={self.id}, user_id={self.user_id}, rating_id={self.rating_id})>"
