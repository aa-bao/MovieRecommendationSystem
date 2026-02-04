"""
数据库基础配置。
提供基础 ORM 类和数据库引擎。
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


# 创建异步引擎
engine = create_async_engine(
    settings.database_url,
    echo=False,  # 设置为 True 以启用 SQL 查询日志
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)


class Base(AsyncAttrs, DeclarativeBase):
    """所有 ORM 模型的基类。"""
    pass
