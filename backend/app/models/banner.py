"""
轮播图 ORM 模型。

单独的轮播图表，用于管理首页轮播图展示。
轮播图使用电影的海报作为展示图片，而非单独上传。
"""
from sqlalchemy import Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Banner(Base):
    """轮播图表，用于管理首页轮播图配置。"""

    __tablename__ = "banners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # 关联到电影ID
    movie_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("movies.id"),
        nullable=False,
        unique=True,
        comment="关联的电影ID"
    )

    # 轮播图配置字段
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
        comment="是否启用轮播图"
    )
    banner_order: Mapped[int] = mapped_column(
        default=0,
        nullable=False,
        comment="轮播图排序顺序，数字越小越靠前"
    )

    # 关系
    movie: Mapped["Movie"] = relationship(
        "Movie", backref="banner", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Banner(id={self.id}, movie_id={self.movie_id}, order={self.banner_order})>"
