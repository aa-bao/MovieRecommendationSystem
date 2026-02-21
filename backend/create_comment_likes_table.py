"""
脚本：创建缺失的 comment_likes 表
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.db.base import Base
from app.models.comment_like import CommentLike
from app.config.settings import get_settings

async def create_tables():
    """创建数据库表"""
    settings = get_settings()
    engine = create_async_engine(settings.database.database_url, echo=True)

    async with engine.begin() as conn:
        print("开始检查并创建 comment_likes 表...")

        # 直接尝试创建表，使用 checkfirst=True 会自动检查
        await conn.run_sync(Base.metadata.create_all, checkfirst=True)

        print("comment_likes 表创建成功")
        print("操作完成")

if __name__ == "__main__":
    try:
        asyncio.run(create_tables())
    except Exception as e:
        print(f"错误: {e}")
