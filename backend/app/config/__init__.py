"""
配置模块

包含应用配置、模型配置等
"""
from app.config.settings import settings, get_settings
from app.config.models import (
    MODEL_DIR,
    STACKING_MODEL_PATH,
    FEATURE_COLUMNS_PATH,
    TORCH_MODEL_PATH,
    ENCODERS_PATH,
    MODEL_INFO,
    RECOMMENDATION_CONFIG,
)

__all__ = [
    "settings",
    "get_settings",
    "MODEL_DIR",
    "STACKING_MODEL_PATH",
    "FEATURE_COLUMNS_PATH",
    "TORCH_MODEL_PATH",
    "ENCODERS_PATH",
    "MODEL_INFO",
    "RECOMMENDATION_CONFIG",
]
