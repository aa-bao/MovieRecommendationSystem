"""
跨端点使用的通用模式。
"""
from typing import Generic, TypeVar, List
from pydantic import BaseModel, Field


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """通用分页响应包装器。"""

    items: List[T] = Field(..., description="当前页的项目列表")
    total: int = Field(..., description="项目总数")
    page: int = Field(..., description="当前页码（从 1 开始）")
    page_size: int = Field(..., description="每页项目数")
    total_pages: int = Field(..., description="总页数")

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """标准错误响应。"""

    error: str = Field(..., description="错误信息")
    detail: str | None = Field(None, description="详细错误信息")
