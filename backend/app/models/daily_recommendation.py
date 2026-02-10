"""
每日推荐缓存表
用于存储离线计算的推荐结果
"""
from datetime import date
from sqlalchemy import Column, Integer, Float, Date, String, Index
from sqlalchemy.orm import relationship

from app.db.base import Base


class DailyRecommendation(Base):
    """每日推荐缓存表"""
    __tablename__ = "daily_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)
    movie_id = Column(Integer, nullable=False)
    # 注意：rank 是 MySQL 保留字，需要用反引号
    rank = Column("rank", Integer, nullable=False)  # 推荐排序（1-10）
    predicted_score = Column(Float, nullable=True)  # 预测评分
    model_version = Column(String(50), nullable=False)  # 使用的模型版本
    recommendation_date = Column(Date, nullable=False, index=True)
    created_at = Column(Date, nullable=False, default=date.today)

    __table_args__ = (
        Index('idx_user_date', 'user_id', 'recommendation_date'),
    )
