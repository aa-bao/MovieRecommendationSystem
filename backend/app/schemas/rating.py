"""
评分相关模式。
"""
from pydantic import BaseModel, Field


class RatingCreate(BaseModel):
    """创建评分模式。"""

    movie_id: int = Field(..., description="电影 ID")
    rating: float = Field(..., ge=0.0, le=5.0, description="评分（0-5）")
    comment: str = Field(default="", max_length=5000, description="评论内容")


class RatingUpdate(BaseModel):
    """更新评分模式。"""

    rating: float = Field(None, ge=0.0, le=5.0, description="评分（0-5）")
    comment: str = Field(None, max_length=5000, description="评论内容")


class RatingResponse(BaseModel):
    """评分响应模式。"""

    id: int
    user_id: int
    movie_id: int
    rating: float
    comment: str
    is_approved: bool = True
    like_count: int
    timestamp: int | None
    movie_title: str | None = Field(None, alias="movie_title")
    movie_poster: str | None = Field(None, alias="movie_poster")

    class Config:
        from_attributes = True
        populate_by_name = True

