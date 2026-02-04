"""
数据库会话管理。
提供用于数据库操作的异步会话工厂。
"""
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.db.base import engine


# 创建异步会话工厂
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)
