"""
Recommendation related schemas.
"""
from pydantic import BaseModel, Field


class RecommendationResponse(BaseModel):
    """Recommendation response schema."""

    movie_id: int = Field(..., description="Movie ID")
    title_cn: str | None = Field(None, description="Chinese title")
    title_en: str | None = Field(None, description="English title")
    poster_image: str | None = Field(None, description="Poster image URL")
    banner_image: str | None = Field(None, description="Banner image URL")
    predicted_score: float | None = Field(None, description="Predicted score")
    reason: str | None = Field(None, description="Recommendation reason")
    avg_rating: float | None = Field(None, description="Actual average rating")
    description: str | None = Field(None, description="Movie description")
    release_year: int | None = Field(None, description="Release year")
    actors: str | None = Field(None, description="Actors")

    # Backward compatibility
    @property
    def cover_image(self) -> str | None:
        """Backward compatibility property, returns poster image."""
        return self.poster_image

    class Config:
        from_attributes = True


class ModelStatus(BaseModel):
    """Model status info."""
    model_file: bool = Field(..., description="Whether model file exists")
    encoder_file: bool = Field(..., description="Whether encoder file exists")
    all_files_exist: bool = Field(..., description="Whether all files are complete")


class ModelInfo(BaseModel):
    """Model info."""
    type: str = Field(..., description="Model type")
    name: str = Field(..., description="Model name")
    description: str = Field(..., description="Model description")
    version: str = Field(..., description="Model version")
    status: ModelStatus = Field(..., description="Model status")
    is_default: bool = Field(..., description="Whether it is default model")


class TaskStatus(BaseModel):
    """Task status."""
    pending: str = "pending"
    running: str = "running"
    completed: str = "completed"
    failed: str = "failed"


class RecommendationTaskResponse(BaseModel):
    """Recommendation task response."""
    task_id: str = Field(..., description="Task ID")
    model_type: str = Field(..., description="Model type used")
    status: str = Field(..., description="Task status")
    start_time: str = Field(..., description="Task start time")
    end_time: str | None = Field(None, description="Task end time")
    progress: int = Field(..., description="Task progress percentage")
    total_users: int = Field(..., description="Total users count")
    processed_users: int = Field(..., description="Processed users count")
    error_message: str | None = Field(None, description="Error message")

    class Config:
        from_attributes = True
