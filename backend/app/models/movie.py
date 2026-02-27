"""
电影 ORM 模型。
"""
from sqlalchemy import String, Integer, Text
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Movie(Base):
    """电影表，用于存储电影元数据。"""

    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title_cn: Mapped[str | None] = mapped_column(String(255), nullable=True)
    title_en: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # 图片字段
    poster_image: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="海报图（窄高型）- 用于电影卡片封面"
    )
    banner_image: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="轮播图/横幅图（扁长型）- 用于首页轮播"
    )

    director: Mapped[str | None] = mapped_column(String(255), nullable=True)
    writer: Mapped[str | None] = mapped_column(String(500), nullable=True, comment="编剧")
    actors: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    country: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="制片国家/地区")
    language: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="语言")
    duration: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="片长（分钟）")
    rating: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="评分数据（JSON格式）")
    genres: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="电影类型（如：剧情/动画/奇幻）")
    video_urls: Mapped[list[dict] | None] = mapped_column(JSON, nullable=True, comment="视频播放链接（JSON格式，数组）")

    # 关系
    ratings: Mapped[list["Rating"]] = relationship(
        "Rating", back_populates="movie", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Movie(id={self.id}, title_en='{self.title_en}')>"
