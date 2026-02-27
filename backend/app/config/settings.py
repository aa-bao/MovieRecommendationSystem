import os
from functools import lru_cache
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator


class BaseConfig(BaseSettings):
    """基础配置类"""

    model_config = SettingsConfigDict(
        env_file=[".env.local", ".env"],
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


class DatabaseConfig(BaseConfig):
    """数据库配置"""
    database_url: str = Field(
        default="mysql+aiomysql://root:123456@localhost:3306/movie_recommendation?charset=utf8mb4",
        description="数据库连接 URL"
    )

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        valid_prefixes = (
            "postgresql://",
            "postgresql+asyncpg://",
            "mysql://",
            "mysql+aiomysql://",
            "mysql+pymysql://",
        )
        if not any(v.startswith(prefix) for prefix in valid_prefixes):
            raise ValueError("数据库 URL 必须使用 MySQL ")
        return v


class JWTConfig(BaseConfig):
    """JWT 配置"""
    jwt_secret_key: str = Field(..., min_length=32, description="JWT 密钥")
    jwt_algorithm: str = Field(default="HS256", description="JWT 算法")
    access_token_expire_minutes: int = Field(
        default=10080,
        description="访问令牌过期时间（分钟），默认7天"
    )


class ModelConfig(BaseConfig):
    """机器学习模型配置。"""
    model_dir: str = Field(default="backend/app/models/ml", description="模型目录")
    svd_model_filename: str = Field(default="SVD_model_pytorch.pth", description="SVD 模型文件名")
    encoders_filename: str = Field(default="encoders.pkl", description="编码器文件名")
    ncf_model_filename: str = Field(default="NCF_model.pth", description="NCF 模型文件名")
    ncf_encoders_filename: str = Field(default="ncf_encoders.pkl", description="NCF 编码器文件名")
    ncf_model_optimized_filename: str = Field(default="NCF_model_optimized.pth", description="优化后的NCF模型文件名")
    ncf_encoders_optimized_filename: str = Field(default="ncf_encoders_optimized.pkl", description="优化后的NCF编码器文件名")
    stacking_ensemble_filename: str = Field(default="stacking_ensemble_pre.pkl", description="Stacking集成模型文件名")
    feature_columns_filename: str = Field(default="feature_columns_enhanced.pkl", description="特征列配置文件名")
    xgboost_enhanced_filename: str = Field(default="xgboost_enhanced_pre.pkl", description="增强版XGBoost模型文件名")
    lightgbm_enhanced_filename: str = Field(default="lightgbm_enhanced_pre.txt", description="增强版LightGBM模型文件名")
    catboost_enhanced_filename: str = Field(default="catboost_enhanced_pre.cbm", description="增强版CatBoost模型文件名")

    @property
    def svd_model_path(self) -> str:
        """获取 SVD 模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.svd_model_filename)

    @property
    def encoders_path(self) -> str:
        """获取编码器完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.encoders_filename)

    @property
    def ncf_model_path(self) -> str:
        """获取 NCF 模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.ncf_model_filename)

    @property
    def ncf_encoders_path(self) -> str:
        """获取 NCF 编码器完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.ncf_encoders_filename)

    @property
    def ncf_model_optimized_path(self) -> str:
        """获取优化后的NCF模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.ncf_model_optimized_filename)

    @property
    def ncf_encoders_optimized_path(self) -> str:
        """获取优化后的NCF编码器完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "torch", self.ncf_encoders_optimized_filename)

    @property
    def stacking_ensemble_path(self) -> str:
        """获取 Stacking 集成模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "enhanced", self.stacking_ensemble_filename)

    @property
    def feature_columns_path(self) -> str:
        """获取特征列配置完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "enhanced", self.feature_columns_filename)

    @property
    def xgboost_enhanced_path(self) -> str:
        """获取增强版XGBoost模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "enhanced", self.xgboost_enhanced_filename)

    @property
    def lightgbm_enhanced_path(self) -> str:
        """获取增强版LightGBM模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "enhanced", self.lightgbm_enhanced_filename)

    @property
    def catboost_enhanced_path(self) -> str:
        """获取增强版CatBoost模型完整路径。"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_dir, "app", "models", "ml", "enhanced", self.catboost_enhanced_filename)


class RecommendationConfig(BaseConfig):
    """推荐系统配置。"""
    min_ratings_for_recommendation: int = Field(
        default=5,
        description="生成推荐所需的最小评分数"
    )
    default_recommendation_count: int = Field(
        default=10,
        description="默认推荐数量"
    )
    max_recommendation_count: int = Field(
        default=50,
        description="最大推荐数量"
    )
    # 新增配置项
    default_model: str = Field(
        default="stacking",
        description="默认推荐模型 (svd/stacking/xgboost/lightgbm/catboost)"
    )
    model_options: List[str] = Field(
        default=["svd", "stacking", "xgboost", "lightgbm", "catboost"],
        description="支持的模型列表"
    )
    recommendation_task_queue: str = Field(
        default="recommendation_tasks",
        description="推荐任务队列名称"
    )
    task_timeout: int = Field(
        default=3600,
        description="推荐任务超时时间（秒）"
    )


class ServerConfig(BaseConfig):
    """服务器配置"""
    host: str = Field(default="0.0.0.0", description="服务器主机")
    port: int = Field(default=8000, description="服务器端口")
    reload: bool = Field(default=True, description="是否启用热重载")


class ImportConfig(BaseConfig):
    """数据导入配置"""
    import_batch_size: int = Field(default=10000, description="批量导入大小")


class Settings(BaseConfig):
    """
    应用程序总配置
    组合所有子配置模块
    """
    # 子配置
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    jwt: JWTConfig = Field(default_factory=JWTConfig)
    models: ModelConfig = Field(default_factory=ModelConfig)
    recommendations: RecommendationConfig = Field(default_factory=RecommendationConfig)
    server: ServerConfig = Field(default_factory=ServerConfig)
    imports: ImportConfig = Field(default_factory=ImportConfig)

    # 构造函数
    def __init__(self, **data):
        import os
        database_url = os.getenv("DATABASE_URL")
        if database_url and "database" not in data:
            data["database"] = DatabaseConfig(database_url=database_url)

        super().__init__(**data)

    # 向后兼容
    @property
    def database_url(self) -> str:
        return self.database.database_url

    @property
    def svd_model_path(self) -> str:
        return self.models.svd_model_path

    @property
    def encoders_path(self) -> str:
        return self.models.encoders_path

    @property
    def ncf_model_path(self) -> str:
        return self.models.ncf_model_path

    @property
    def ncf_encoders_path(self) -> str:
        return self.models.ncf_encoders_path

    @property
    def ncf_model_optimized_path(self) -> str:
        return self.models.ncf_model_optimized_path

    @property
    def ncf_encoders_optimized_path(self) -> str:
        return self.models.ncf_encoders_optimized_path

    @property
    def stacking_ensemble_path(self) -> str:
        return self.models.stacking_ensemble_path

    @property
    def feature_columns_path(self) -> str:
        return self.models.feature_columns_path

    @property
    def xgboost_enhanced_path(self) -> str:
        return self.models.xgboost_enhanced_path

    @property
    def lightgbm_enhanced_path(self) -> str:
        return self.models.lightgbm_enhanced_path

    @property
    def catboost_enhanced_path(self) -> str:
        return self.models.catboost_enhanced_path

    @property
    def jwt_secret_key(self) -> str:
        return self.jwt.jwt_secret_key

    @property
    def host(self) -> str:
        return self.server.host

    @property
    def port(self) -> int:
        return self.server.port

    @property
    def reload(self) -> bool:
        return self.server.reload


@lru_cache()
def get_settings() -> Settings:
    """
    获取缓存的配置实例。

    使用 lru_cache 确保配置只加载一次。
    """
    return Settings()


# 全局配置实例
settings = get_settings()
