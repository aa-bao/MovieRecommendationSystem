"""
SQLAlchemy ORM 模型。
"""
from app.models.user import User
from app.models.movie import Movie
from app.models.category import Category
from app.models.rating import Rating
from app.models.user_history import UserHistory
from app.models.recommendation import Recommendation
from app.models.comment import Comment
from app.models.daily_recommendation import DailyRecommendation

__all__ = [
    "User",
    "Movie",
    "Category",
    "Rating",
    "UserHistory",
    "Recommendation",
    "Comment",
    "DailyRecommendation",
]
