"""
应用程序配置管理。
从环境变量加载配置并提供默认值。
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用程序配置。"""

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), "..", ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # 数据库配置
    database_url: str

    # JWT 配置
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7天（7 * 24 * 60）

    # 模型配置
    svd_model_path: str = "model/SVD_model_pytorch.pth"

    # 推荐配置
    min_ratings_for_recommendation: int = 5
    default_recommendation_count: int = 10

    # 导入配置
    import_batch_size: int = 10000

    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True


# 全局配置实例
settings = Settings()
