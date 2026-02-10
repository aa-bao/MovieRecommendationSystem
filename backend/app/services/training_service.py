"""
模型训练服务。

负责协调推荐模型的训练流程。
"""
import logging
from pathlib import Path
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings

logger = logging.getLogger(__name__)


class TrainingService:
    """模型训练业务逻辑服务。"""

    def __init__(self):
        self.model_dir = Path(settings.svd_model_path).parent
        self.is_training = False

    async def train_model(self) -> Dict[str, Any]:
        """
        训练协同过滤模型。

        Returns:
            包含训练结果的字典
        """
        if self.is_training:
            logger.warning("模型训练已在进行中，跳过本次调度")
            return {"status": "skipped", "reason": "already_training"}

        self.is_training = True
        logger.info("开始模型训练...")

        try:
            # 导入训练逻辑（应该在 scripts/ 或 ml/ 中）
            # 这是一个占位符 - 实际实现取决于你的训练代码
            from scripts.train_cf_model import main as train_main

            result = await train_main()

            logger.info(f"模型训练完成: {result}")
            return {
                "status": "success",
                "model_version": result.get("version"),
                "metrics": result.get("metrics", {})
            }
        except ImportError:
            # 如果训练脚本不存在，记录警告但不中断服务
            logger.warning("训练脚本未找到，请创建 scripts/train_cf_model.py")
            return {
                "status": "pending",
                "reason": "training_script_not_found"
            }
        except Exception as e:
            logger.error(f"模型训练失败: {e}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e)
            }
        finally:
            self.is_training = False

    async def refresh_recommendations_cache(self) -> Dict[str, Any]:
        """
        刷新 daily_recommendations 缓存表。

        Returns:
            包含缓存刷新结果的字典
        """
        logger.info("开始刷新推荐缓存...")

        try:
            # 导入离线推荐任务
            from scripts.offline_recommendation_job import generate_daily_recommendations

            result = await generate_daily_recommendations()

            logger.info(f"缓存刷新完成: {result}")
            return {
                "status": "success",
                "users_updated": result.get("user_count", 0)
            }
        except ImportError:
            logger.warning("离线推荐脚本未找到")
            return {
                "status": "pending",
                "reason": "offline_job_script_not_found"
            }
        except Exception as e:
            logger.error(f"缓存刷新失败: {e}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e)
            }

    async def get_training_status(self) -> Dict[str, Any]:
        """获取当前训练状态。"""
        return {
            "is_training": self.is_training,
            "model_dir": str(self.model_dir),
            "model_exists": Path(settings.svd_model_path).exists()
        }


# 单例实例
training_service = TrainingService()


# 供调度器使用的便捷函数
async def train_model():
    """APScheduler 调用的便捷函数。"""
    return await training_service.train_model()
