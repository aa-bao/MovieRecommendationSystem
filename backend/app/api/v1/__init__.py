"""
API v1 路由

版本化的 API 端点
"""
from app.api.v1.auth import router as auth_router
from app.api.v1.movies import router as movies_router
from app.api.v1.ratings import router as ratings_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.users import router as users_router
from app.api.v1.user_behavior import router as user_behavior_router
from app.api.v1.admin import router as admin_router
from app.api.v1.comment_likes import router as comment_likes_router
from app.api.v1.banners import router as banners_router
from app.api.v1.recommendation_admin import router as recommendation_admin_router
