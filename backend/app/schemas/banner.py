"""
轮播图相关模式。
"""
from pydantic import BaseModel, Field
from typing import Optional


class BannerBase(BaseModel):
    """轮播图基础模式。"""
    movie_id: int = Field(..., description="关联的电影ID")
    is_active: bool = Field(True, description="是否启用轮播图")
    banner_order: int = Field(0, ge=0, description="轮播图排序顺序，数字越小越靠前")


class BannerCreate(BannerBase):
    """轮播图创建模式。"""
    pass


class BannerUpdate(BaseModel):
    """轮播图更新模式。"""
    is_active: Optional[bool] = Field(None, description="是否启用轮播图")
    banner_order: Optional[int] = Field(None, ge=0, description="轮播图排序顺序，数字越小越靠前")


class BannerResponse(BaseModel):
    """轮播图响应模式。"""
    id: int = Field(..., description="轮播图ID")
    movie_id: int = Field(..., description="关联的电影ID")
    is_active: bool = Field(..., description="是否启用轮播图")
    banner_order: int = Field(..., description="轮播图排序顺序")

    # 电影信息（用于展示）
    title_cn: Optional[str] = Field(None, description="电影中文标题")
    title_en: Optional[str] = Field(None, description="电影英文标题")
    banner_image: Optional[str] = Field(None, description="电影轮播图URL")
    release_year: Optional[int] = Field(None, description="上映年份")
    director: Optional[str] = Field(None, description="导演")

    class Config:
        from_attributes = True


class BannerListResponse(BaseModel):
    """分页轮播图列表响应模式。"""
    items: list[BannerResponse]
    total: int
    page: int
    page_size: int

    class Config:
        from_attributes = True
