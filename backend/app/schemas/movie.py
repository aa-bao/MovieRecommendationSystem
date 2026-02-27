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
    rating: Optional[dict] = Field(None, description="评分数据（JSON格式）")
    genres: Optional[List[str]] = Field(None, description="电影类型（如：['剧情', '动画', '奇幻']）")
    video_urls: Optional[List[dict]] = Field(None, description="视频播放链接（JSON格式），结构：[{platform: 'tencent', name: '腾讯视频', url: '...'}, ...]")

    @field_validator("genres", mode="before")
    def parse_genres(cls, v):
        if isinstance(v, str):
            # 去除可能存在的空格并分割类型字符串（如 "动画 / 喜剧 / 冒险" 或 "动画/喜剧/冒险"）
            return [genre.strip() for genre in v.split("/") if genre.strip()]
        elif isinstance(v, list):
            # 如果已经是列表类型，直接返回
            return v
        elif v is None:
            # 如果是 None，返回 None
            return None
        else:
            # 其他类型，抛出异常
            raise ValueError("genres 字段必须是字符串或列表类型")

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
    rating: Optional[dict] = Field(None, description="评分数据（JSON格式）")
    genres: Optional[str] = Field(None, max_length=255, description="电影类型（如：剧情/动画/奇幻）")
    video_urls: Optional[List[dict]] = Field(None, description="视频播放链接（JSON格式），结构：[{platform: 'tencent', name: '腾讯视频', url: '...'}, ...]")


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
    rating: Optional[dict] = Field(None, description="评分数据（JSON格式）")
    genres: Optional[str] = Field(None, max_length=255, description="电影类型（如：剧情/动画/奇幻）")
    video_urls: Optional[List[dict]] = Field(None, description="视频播放链接（JSON格式），结构：[{platform: 'tencent', name: '腾讯视频', url: '...'}, ...]")
