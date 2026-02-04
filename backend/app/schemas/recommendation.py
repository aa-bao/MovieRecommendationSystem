"""
推荐相关模式。
"""
from pydantic import BaseModel, Field


class RecommendationResponse(BaseModel):
    """推荐响应模式。"""

    movie_id: int = Field(..., description="电影 ID")
    title_cn: str | None = Field(None, description="中文标题")
    title_en: str | None = Field(None, description="英文标题")
    poster_image: str | None = Field(None, description="海报图 URL（窄高型）")
    banner_image: str | None = Field(None, description="轮播图 URL（扁长型）")
    predicted_score: float | None = Field(None, description="预测评分")
    reason: str | None = Field(None, description="推荐理由")
    avg_rating: float = Field(..., description="实际平均评分")
    description: str | None = Field(None, description="电影简介")
    release_year: int | None = Field(None, description="上映年份")

    # 向后兼容
    @property
    def cover_image(self) -> str | None:
        """向后兼容的属性，返回海报图。"""
        return self.poster_image

    class Config:
        from_attributes = True
