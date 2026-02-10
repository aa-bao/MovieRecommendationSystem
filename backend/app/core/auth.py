"""
认证工具。
处理密码哈希和 JWT 令牌生成/验证。
"""
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from jose import JWTError, jwt

from app.config import settings


def hash_password(password: str) -> str:
    """使用 bcrypt 哈希密码。"""
    # bcrypt 有 72 字节的限制，直接截断即可
    password_bytes = password[:72].encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码与哈希是否匹配。"""
    # 必须与 hash_password 一样截断到 72 字符
    password_bytes = plain_password[:72].encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建 JWT 访问令牌。"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # 使用新的配置结构
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt.access_token_expire_minutes)

    print(f"[JWT] Creating token with exp: {expire}")  # 调试
    print(f"[JWT] Token lifetime: {settings.jwt.access_token_expire_minutes} minutes")  # 调试

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt.jwt_secret_key, algorithm=settings.jwt.jwt_algorithm)

    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """验证并解码 JWT 令牌。"""
    try:
        print(f"[JWT] Decoding token...")  # 调试
        print(f"[JWT] Algorithm: {settings.jwt.jwt_algorithm}")  # 调试
        print(f"[JWT] Token preview: {token[:20]}...")  # 调试
        payload = jwt.decode(token, settings.jwt.jwt_secret_key, algorithms=[settings.jwt.jwt_algorithm])
        print(f"[JWT] Token valid, payload: {payload}")  # 调试
        return payload
    except JWTError as e:
        print(f"[JWT] Token validation failed: {e}")  # 调试
        return None
