"""
数据库初始化脚本。

用于创建数据库表和初始化数据。
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.base import engine, Base
from app.models.movie import Movie
from app.models.banner import Banner
from app.models.user import User
from app.models.rating import Rating
from app.models.user_history import UserHistory
from app.models.recommendation import Recommendation
from app.models.recommendation_task import RecommendationTask


async def init_database():
    """初始化数据库 - 创建所有表。"""
    print("开始初始化数据库...")

    try:
        # 创建所有表
        async with engine.begin() as conn:
            # 检查 banners 表是否存在，如果不存在则创建
            # 使用 run_sync 来执行同步操作
            await conn.run_sync(Base.metadata.create_all)
        print("数据库表创建成功")

        print("数据库初始化完成！")

    except Exception as e:
        print(f"数据库初始化失败: {str(e)}")


async def drop_banner_columns_from_movie():
    """从 movies 表中删除轮播图相关字段。"""
    print("开始从 movies 表中删除轮播图字段...")

    try:
        async with engine.begin() as conn:
            # 检查并删除轮播图相关字段
            # 注意：这些操作在不同的数据库中可能需要调整
            # 这里以 MySQL 为例

            # 删除 is_banner 字段
            await conn.execute(
                "ALTER TABLE movies DROP COLUMN IF EXISTS is_banner"
            )

            # 删除 banner_order 字段
            await conn.execute(
                "ALTER TABLE movies DROP COLUMN IF EXISTS banner_order"
            )

            # 删除 banner_image 字段
            await conn.execute(
                "ALTER TABLE movies DROP COLUMN IF EXISTS banner_image"
            )

        print("轮播图字段删除成功")

    except Exception as e:
        print(f"删除轮播图字段失败: {str(e)}")


if __name__ == "__main__":
    # 运行初始化
    asyncio.run(init_database())
    # 运行删除字段操作
    asyncio.run(drop_banner_columns_from_movie())
