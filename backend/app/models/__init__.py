"""
SQLAlchemy ORM 模型。
"""
from app.models.user import User
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.user_history import UserHistory
from app.models.recommendation import Recommendation

__all__ = [
    "User",
    "Movie",
    "Rating",
    "UserHistory",
    "Recommendation",
]
