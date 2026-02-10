"""
应用程序配置（兼容层）。

此文件保留用于向后兼容，实际配置在 config/settings.py 中。
"""
from app.config.settings import settings

__all__ = ["settings"]
