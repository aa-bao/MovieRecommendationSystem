"""
分类 ORM 模型。
"""
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Category(Base):
    """分类表，用于电影分类。"""

    __tablename__ = "movie_categories_rel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    movie_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    # 数据库中的列名是 category_name
    name: Mapped[str] = mapped_column("category_name", String(50), nullable=False)

    # 关系
    movie: Mapped["Movie"] = relationship("Movie", back_populates="categories")

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, movie_id={self.movie_id}, name='{self.name}')>"
