"""
评论相关模式。
"""
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.user import UserResponse


class CommentCreate(BaseModel):
    """创建评论模式。"""

    movie_id: int = Field(..., description="电影 ID")
    content: str = Field(..., min_length=1, max_length=5000, description="评论内容")


class CommentUpdate(BaseModel):
    """更新评论模式。"""

    content: str = Field(..., min_length=1, max_length=5000, description="评论内容")


class CommentResponse(BaseModel):
    """评论响应模式。"""

    id: int
    user_id: int
    movie_id: int
    content: str
    create_time: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True

class CommentListResponse(BaseModel):
    items: list[CommentResponse]
    total: int
    page: int
    page_size: int
