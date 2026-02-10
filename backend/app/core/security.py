"""
安全工具。

处理密码哈希和验证，从 auth.py 提取以便服务层使用。
"""
from app.core.auth import hash_password, verify_password

# 统一的安全函数接口
get_password_hash = hash_password
check_password = verify_password

__all__ = [
    "get_password_hash",
    "check_password",
    "verify_password",
]
