"""
用户相关 schema。
"""
from datetime import datetime
from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    """用户注册/创建。"""

    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")


class UserLogin(BaseModel):
    """用户登录。"""

    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserResponse(BaseModel):
    """用户信息响应。"""

    id: int = Field(..., description="用户 ID")
    username: str = Field(..., description="用户名")
    avatar: str | None = Field(None, description="头像 URL")
    create_time: datetime = Field(..., description="注册时间")
    is_admin: bool = Field(False, description="是否管理员")
    is_active: bool = Field(True, description="是否激活")

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """管理员更新用户。"""

    username: str | None = Field(None, min_length=3, max_length=50, description="用户名")
    avatar: str | None = Field(None, description="头像 URL")
    is_admin: bool | None = Field(None, description="是否管理员")
    is_active: bool | None = Field(None, description="是否激活")

    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    """用户更新个人资料。"""

    username: str | None = Field(None, min_length=3, max_length=50, description="用户名")
    avatar: str | None = Field(None, description="头像 URL")


class AdminUserCreate(BaseModel):
    """管理员创建用户。"""

    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    avatar: str | None = Field(None, description="头像 URL")
    is_admin: bool = Field(False, description="是否管理员")
    is_active: bool = Field(True, description="是否激活")


class PasswordUpdate(BaseModel):
    """密码更新请求。"""

    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., min_length=6, max_length=100, description="新密码")


class AdminUserListResponse(BaseModel):
    """管理员用户列表项。"""

    id: int
    username: str
    avatar: str | None
    create_time: datetime
    is_admin: bool
    is_active: bool
    ratings_count: int = Field(default=0, description="评分数量")
    behaviors_count: int = Field(default=0, description="行为记录数量")

    class Config:
        from_attributes = True


class Token(BaseModel):
    """认证令牌响应。"""

    access_token: str = Field(..., description="JWT 访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    user: UserResponse = Field(..., description="用户信息")
