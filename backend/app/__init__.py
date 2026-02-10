"""
电影推荐系统后端。

分层架构：
- api/          API 路由层（HTTP 请求/响应处理）
- services/     业务逻辑层（业务规则和流程编排）
- crud/         数据访问层（数据库操作）
- models/       ORM 模型层（数据库表映射）
- schemas/      模式定义层（Pydantic 验证模型）
- core/         核心基础设施（认证、安全、推荐引擎）
- db/           数据库管理（连接池、会话工厂）
- config/       配置管理（环境变量、应用设置）
"""
# 延迟导入以避免循环依赖
__all__ = [
    "config",
    "db",
    "models",
    "schemas",
    "core",
    "services",
    "crud",
    "api",
]
