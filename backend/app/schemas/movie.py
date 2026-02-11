"""
电影相关模式。
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional


class MovieResponse(BaseModel):
    """电影响应模式。"""

    id: int = Field(..., description="电影 ID")
    title_cn: Optional[str] = Field(None, description="中文标题")
    title_en: Optional[str] = Field(None, description="英文标题")
    poster_image: Optional[str] = Field(None, description="海报图 URL")
    banner_image: Optional[str] = Field(None, description="轮播图 URL")
    director: Optional[str] = Field(None, description="导演名称")
    writer: Optional[str] = Field(None, description="编剧")
    actors: Optional[str] = Field(None, description="演员（逗号分隔）")
    description: Optional[str] = Field(None, description="电影描述")
    release_year: Optional[int] = Field(None, description="上映年份")
    country: Optional[str] = Field(None, description="制片国家/地区")
    language: Optional[str] = Field(None, description="语言")
    duration: Optional[int] = Field(None, description="片长（分钟）")
    avg_rating: float = Field(..., description="平均评分")
    categories: List[str] = Field(default_factory=list, description="电影分类")

    @field_validator('categories', mode='before')
    @classmethod
    def serialize_categories(cls, v):
        if not v:
            return []
        # 如果是对象列表（ORM 模型），提取 name
        if isinstance(v, list) and v:
            # 检查第一个元素是否是字符串
            if isinstance(v[0], str):
                return v
            # 检查是否有 name 属性
            if hasattr(v[0], 'name'):
                return [c.name for c in v]
            # 处理可能是 SQLALchemy InstrumentedList 或其他类似列表的情况
            try:
                 return [c.name for c in v]
            except:
                 pass
        return v

    class Config:
        from_attributes = True

class MovieListResponse(BaseModel):
    """分页电影列表响应模式。"""

    items: List[MovieResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

    class Config:
        from_attributes = True


class MovieCreate(BaseModel):
    """电影创建模式（管理员使用）。"""

    title_cn: str = Field(..., min_length=1, max_length=200, description="中文标题")
    title_en: Optional[str] = Field(None, max_length=200, description="英文标题")
    poster_image: Optional[str] = Field(None, max_length=500, description="海报图 URL")
    banner_image: Optional[str] = Field(None, max_length=500, description="轮播图 URL")
    director: Optional[str] = Field(None, max_length=100, description="导演名称")
    writer: Optional[str] = Field(None, max_length=500, description="编剧")
    actors: Optional[str] = Field(None, max_length=500, description="演员（逗号分隔）")
    description: Optional[str] = Field(None, description="电影描述")
    release_year: Optional[int] = Field(None, ge=1900, le=2100, description="上映年份")
    country: Optional[str] = Field(None, max_length=255, description="制片国家/地区")
    language: Optional[str] = Field(None, max_length=255, description="语言")
    duration: Optional[int] = Field(None, ge=0, description="片长（分钟）")
    avg_rating: Optional[float] = Field(0.0, ge=0, le=5, description="平均评分")
    categories: Optional[List[str]] = Field(default_factory=list, description="电影分类列表")


class MovieUpdate(BaseModel):
    """电影更新模式（管理员使用）。"""

    title_cn: Optional[str] = Field(None, min_length=1, max_length=200, description="中文标题")
    title_en: Optional[str] = Field(None, max_length=200, description="英文标题")
    poster_image: Optional[str] = Field(None, max_length=500, description="海报图 URL")
    banner_image: Optional[str] = Field(None, max_length=500, description="轮播图 URL")
    director: Optional[str] = Field(None, max_length=100, description="导演名称")
    writer: Optional[str] = Field(None, max_length=500, description="编剧")
    actors: Optional[str] = Field(None, max_length=500, description="演员（逗号分隔）")
    description: Optional[str] = Field(None, description="电影描述")
    release_year: Optional[int] = Field(None, ge=1900, le=2100, description="上映年份")
    country: Optional[str] = Field(None, max_length=255, description="制片国家/地区")
    language: Optional[str] = Field(None, max_length=255, description="语言")
    duration: Optional[int] = Field(None, ge=0, description="片长（分钟）")
    avg_rating: Optional[float] = Field(None, ge=0, le=5, description="平均评分")
    categories: Optional[List[str]] = Field(None, description="电影分类列表")
