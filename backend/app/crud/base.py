"""
基础 CRUD 类。

提供通用的数据库操作接口，使用泛型支持所有模型。
"""
from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from pydantic import BaseModel
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    基础 CRUD 类，包含默认操作。

    Generic 类型参数:
        ModelType: 传递给此 CRUD 的 SQLAlchemy 模型类
        CreateSchemaType: 用于创建的 Pydantic 模型
        UpdateSchemaType: 用于更新的 Pydantic 模型
    """

    def __init__(self, model: Type[ModelType]):
        """
        初始化 CRUD 对象。

        Args:
            model: SQLAlchemy 模型类
        """
        self.model = model

    async def get(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        """
        根据 ID 获取记录。

        Args:
            db: 数据库会话
            id: 记录 ID

        Returns:
            模型实例或 None
        """
        stmt = select(self.model).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None
    ) -> List[ModelType]:
        """
        获取多条记录（分页）。

        Args:
            db: 数据库会话
            skip: 跳过的记录数
            limit: 返回的记录数限制
            order_by: 排序字段

        Returns:
            模型实例列表
        """
        stmt = select(self.model)
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        stmt = stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: CreateSchemaType
    ) -> ModelType:
        """
        创建新记录。

        Args:
            db: 数据库会话
            obj_in: 创建数据的 Pydantic 模型

        Returns:
            创建的模型实例
        """
        obj_in_data = obj_in.model_dump() if hasattr(obj_in, 'model_dump') else obj_in
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """
        更新现有记录。

        Args:
            db: 数据库会话
            db_obj: 要更新的数据库对象
            obj_in: 更新数据的 Pydantic 模型或字典

        Returns:
            更新后的模型实例
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        """
        删除记录。

        Args:
            db: 数据库会话
            id: 记录 ID

        Returns:
            被删除的模型实例或 None
        """
        obj = await self.get(db, id)
        if obj:
            await db.delete(obj)
            await db.commit()
        return obj

    async def count(self, db: AsyncSession, *, filters: List[Any] = None) -> int:
        """
        统计记录数量。

        Args:
            db: 数据库会话
            filters: 过滤条件列表

        Returns:
            记录总数
        """
        from sqlalchemy import func

        stmt = select(func.count()).select_from(self.model)
        if filters:
            for filter_condition in filters:
                stmt = stmt.where(filter_condition)

        result = await db.execute(stmt)
        return result.scalar()

    async def exists(self, db: AsyncSession, *, id: int) -> bool:
        """
        检查记录是否存在。

        Args:
            db: 数据库会话
            id: 记录 ID

        Returns:
            记录是否存在
        """
        stmt = select(self.model.id).where(self.model.id == id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def get_by_ids(
        self,
        db: AsyncSession,
        *,
        ids: List[Any]
    ) -> List[ModelType]:
        """
        根据 ID 列表获取多条记录。

        Args:
            db: 数据库会话
            ids: ID 列表

        Returns:
            模型实例列表
        """
        if not ids:
            return []
        stmt = select(self.model).where(self.model.id.in_(ids))
        result = await db.execute(stmt)
        return list(result.scalars().all())
