"""
机器学习模型配置

定义模型文件路径和参数
"""
from pathlib import Path
from app.config import settings

# 获取 app 目录
APP_DIR = Path(__file__).parent.parent

# 模型文件目录
MODEL_DIR = APP_DIR / "models" / "ml"

# Stacking Ensemble 模型配置
STACKING_MODEL_DIR = MODEL_DIR / "stacking"
STACKING_MODEL_PATH = str(STACKING_MODEL_DIR / "stacking_ensemble_pre.pkl")
FEATURE_COLUMNS_PATH = str(STACKING_MODEL_DIR / "feature_columns_enhanced.pkl")

# Torch 模型配置
TORCH_MODEL_DIR = MODEL_DIR / "torch"
TORCH_MODEL_PATH = str(TORCH_MODEL_DIR / "SVD_model_pytorch.pth")
ENCODERS_PATH = str(TORCH_MODEL_DIR / "encoders.pkl")

# 模型元信息
MODEL_INFO = {
    "stacking_ensemble_v3": {
        "name": "Stacking Ensemble V3",
        "description": "融合 Torch CF + XGBoost + LightGBM + CatBoost",
        "features": 247,
        "rmse": 0.2487,
        "model_files": {
            "stacking": "stacking_ensemble_pre.pkl",
            "features": "feature_columns_enhanced.pkl",
            "torch": "torch/SVD_model_pytorch.pth",
            "encoders": "torch/encoders.pkl",
        }
    }
}

# 推荐配置
RECOMMENDATION_CONFIG = {
    "default_top_n": 10,
    "default_model_version": "stacking_ensemble_v3",
    "cache_model_in_memory": True,
}
