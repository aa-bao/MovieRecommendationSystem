"""
用户行为相关模式。
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.user_history import BehaviorType
from app.schemas.movie import MovieResponse


class UserHistoryCreate(BaseModel):
    """创建用户行为模式。"""

    movie_id: int = Field(..., description="电影 ID")
    behavior_type: BehaviorType = Field(..., description="行为类型")


class UserHistoryResponse(BaseModel):
    """用户行为响应模式。"""

    id: int
    user_id: int
    movie_id: int
    behavior_type: BehaviorType
    create_time: datetime
    movie: Optional[MovieResponse] = None

    class Config:
        from_attributes = True


class UserHistoryListResponse(BaseModel):
    """分页的用户行为列表响应。"""
    items: list[UserHistoryResponse]
    total: int
    page: int
    page_size: int
