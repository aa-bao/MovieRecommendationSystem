"""
CRUD 层（数据访问层）

包含所有数据库操作，提供清晰的增删改查接口。
"""
from app.crud.rating_crud import rating_crud
from app.crud.movie_crud import movie_crud
from app.crud.daily_recommendation_crud import daily_recommendation_crud
from app.crud.user_crud import user_crud
from app.crud.comment_crud import comment_crud

__all__ = [
    "rating_crud",
    "movie_crud",
    "daily_recommendation_crud",
    "user_crud",
    "comment_crud",
]
