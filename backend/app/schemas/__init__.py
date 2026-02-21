"""
用于请求/响应验证的 Pydantic 模式。
"""
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.schemas.movie import MovieResponse, MovieListResponse
from app.schemas.rating import RatingCreate, RatingResponse
from app.schemas.recommendation import RecommendationResponse
from app.schemas.user_behavior import UserHistoryCreate, UserHistoryResponse
from app.schemas.common import PaginatedResponse

__all__ = [
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "MovieResponse",
    "MovieListResponse",
    "RatingCreate",
    "RatingResponse",
    "RecommendationResponse",
    "UserHistoryCreate",
    "UserHistoryResponse",
    "PaginatedResponse",
]
