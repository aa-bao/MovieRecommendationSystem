"""
服务层

包含业务逻辑和第三方服务集成
"""
from app.services.recommendation.offline_recommendation import OfflineRecommendationService
from app.services.training_service import training_service, train_model
from app.services.rating_service import rating_service
from app.services.recommendation_service import recommendation_service
from app.services.user_service import user_service
from app.services.comment_service import comment_service
from app.services.auth_service import auth_service
from app.services.movie_service import movie_service
from app.services.user_behavior_service import user_behavior_service
from app.services.admin_service import admin_service

__all__ = [
    "OfflineRecommendationService",
    "training_service",
    "train_model",
    "rating_service",
    "recommendation_service",
    "user_service",
    "comment_service",
    "auth_service",
    "movie_service",
    "user_behavior_service",
    "admin_service",
]
