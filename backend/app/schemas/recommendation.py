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


class ModelStatus(BaseModel):
    """模型状态信息。"""
    model_file: bool = Field(..., description="模型文件是否存在")
    encoder_file: bool = Field(..., description="编码器文件是否存在")
    all_files_exist: bool = Field(..., description="所有文件是否完整")


class ModelInfo(BaseModel):
    """模型信息。"""
    type: str = Field(..., description="模型类型")
    name: str = Field(..., description="模型名称")
    description: str = Field(..., description="模型描述")
    version: str = Field(..., description="模型版本")
    status: ModelStatus = Field(..., description="模型状态")
    is_default: bool = Field(..., description="是否为默认模型")


class TaskStatus(BaseModel):
    """任务状态。"""
    pending: str = "pending"
    running: str = "running"
    completed: str = "completed"
    failed: str = "failed"


class RecommendationTaskResponse(BaseModel):
    """推荐任务响应。"""
    task_id: str = Field(..., description="任务 ID")
    model_type: str = Field(..., description="使用的模型类型")
    status: str = Field(..., description="任务状态")
    start_time: str = Field(..., description="任务开始时间")
    end_time: str | None = Field(None, description="任务结束时间")
    progress: int = Field(..., description="任务进度百分比")
    total_users: int = Field(..., description="总用户数")
    processed_users: int = Field(..., description="已处理用户数")
    error_message: str | None = Field(None, description="错误信息")

    class Config:
        from_attributes = True
