"""
推荐服务模块

包含离线推荐生成、实时推荐预测等功能
"""
from app.services.recommendation.offline_recommendation import OfflineRecommendationService

__all__ = [
    "OfflineRecommendationService",
]
