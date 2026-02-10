# 电影推荐系统 (Movie Recommendation System) 技术文档

> **面向 AI 编码助手的详细技术文档**
> 本文档提供完整的项目架构、API 接口、数据库设计及开发指南，专为 Claude Code 等 AI 编码助手优化。

> **版本**: 2.0.0
> **最后更新**: 2026-02-11
> **重大更新**: 架构重构，采用分层架构，迁移至 PyTorch 模型

---

## 目录

1. [项目概述](#1-项目概述)
2. [技术栈详解](#2-技术栈详解)
3. [项目结构](#3-项目结构)
4. [数据库设计](#4-数据库设计)
5. [核心模块详解](#5-核心模块详解)
6. [API 接口文档](#6-api-接口文档)
7. [前端架构](#7-前端架构)
8. [环境配置](#8-环境配置)
9. [开发指南](#9-开发指南)
10. [部署指南](#10-部署指南)
11. [版本更新日志](#11-版本更新日志)

---

## 1. 项目概述

### 1.1 系统简介

电影推荐系统是一个基于 **前后端分离架构** 的全栈应用，核心功能是使用 **SVD (Singular Value Decomposition)** 协同过滤算法实现个性化电影推荐。

### 1.2 核心特性

| 特性 | 描述 |
|------|------|
| **个性化推荐** | 基于 SVD 算法分析用户历史评分，预测用户对未观看电影的喜好程度 |
| **冷启动处理** | 新用户自动降级为基于平均评分的热门电影推荐 |
| **用户行为追踪** | 记录用户点击、浏览、收藏等行为，用于未来优化推荐算法 |
| **完整的 CMS** | 管理员可管理用户、电影、评论，查看系统统计数据 |
| **JWT 认证** | 无状态的 Token 认证机制，支持 7 天有效期 |
| **异步架构** | 后端采用 FastAPI + Async SQLAlchemy，支持高并发 |

### 1.3 推荐算法流程

```
用户请求推荐
    ↓
检查每日推荐缓存表 (daily_recommendations)
    ↓
缓存命中且是今天？
    ├─ 是 → 返回缓存的推荐结果
    │
    └─ 否 → 检查用户认证状态
            ↓
          已认证？
            ├─ 是 → 检查用户评分数量 >= 5？
            │         ↓
            │       是 → 检查 SVD 模型可用？
            │                ↓
            │              是 → 使用 PyTorch SVD 预测评分
            │              否 → 热门电影推荐
            │         否 → 热门电影推荐（冷启动）
            │
            └─ 否 → 热门电影推荐
```

### 1.4 v2.0 架构升级

| 特性 | v1.0 | v2.0 |
|------|------|------|
| **架构模式** | 单层 API | 三层分层架构 (API → Service → CRUD) |
| **ML 框架** | scikit-surprise | PyTorch |
| **模型文件** | `movie_svd_model.pkl` | `SVD_model_pytorch.pth` |
| **配置管理** | 单文件 `config.py` | 模块化 `config/` 目录 |
| **推荐缓存** | 实时计算 | 每日预计算缓存表 |
| **定时任务** | 无 | APScheduler 每日自动训练 |
| **API 版本** | 无版本控制 | `/api/v1` 前缀 |

---

## 2. 技术栈详解

### 2.1 后端技术栈

| 技术 | 版本 | 用途 | 说明 |
|------|------|------|------|
| **Python** | 3.10+ | 运行环境 | 推荐使用 3.11 或 3.10 |
| **FastAPI** | >=0.109.0 | Web 框架 | 高性能异步框架，自动生成 OpenAPI 文档 |
| **SQLAlchemy** | >=2.0.25 | ORM | 异步 ORM，支持类型提示 |
| **aiomysql** | >=0.2.0 | MySQL 驱动 | 异步 MySQL 驱动 |
| **aiosqlite** | - | SQLite 驱动 | 开发环境默认数据库 |
| **Pydantic** | >=2.5.3 | 数据验证 | 使用 v2 版本，基于 Pydantic-settings |
| **python-jose** | >=3.3.0 | JWT 处理 | 支持 HS256 算法 |
| **bcrypt** | >=4.0.0 | 密码哈希 | 安全的密码加密 |
| **PyTorch** | >=2.0.0 | 深度学习框架 | 用于自定义 SVD 矩阵分解模型 |
| **APScheduler** | >=3.10.0 | 定时任务调度 | 每日自动训练模型 |
| **pandas** | >=2.1.4 | 数据处理 | 用于数据导入和预处理 |
| **numpy** | >=1.26.4 | 数值计算 | 模型训练依赖 |
| **uvicorn** | >=0.27.0 | ASGI 服务器 | 生产级服务器 |
| **alembic** | >=1.13.1 | 数据库迁移 | 数据库版本管理工具 |

### 2.2 前端技术栈

| 技术 | 版本 | 用途 | 说明 |
|------|------|------|------|
| **Vue** | ^3.4.15 | 前端框架 | 使用 Composition API |
| **Vite** | ^5.0.11 | 构建工具 | 快速的开发服务器和构建 |
| **Vue Router** | ^4.2.5 | 路由管理 | 支持路由守卫和懒加载 |
| **Pinia** | ^2.1.7 | 状态管理 | Vue 官方推荐的状态管理库 |
| **Element Plus** | ^2.5.4 | UI 组件库 | 支持 Dark Mode |
| **Axios** | ^1.6.5 | HTTP 客户端 | 基于 Promise 的 HTTP 库 |
| **Vite Inspector** | ^5.3.2 | 开发工具 | 组件检查器 |

---

## 3. 项目结构

### 3.1 完整目录树

```text
MovieRecommendationSystem/
├── backend/                          # 后端工程
│   ├── app/
│   │   ├── api/                      # API 路由层 (薄层，仅处理 HTTP)
│   │   │   ├── deps.py               # API 依赖注入 (认证、数据库)
│   │   │   ├── uploads.py            # 文件上传接口
│   │   │   └── v1/                   # API v1 版本
│   │   │       ├── __init__.py
│   │   │       ├── admin.py          # 管理员接口
│   │   │       ├── auth.py           # 认证接口
│   │   │       ├── comments.py       # 评论接口
│   │   │       ├── movies.py         # 电影接口
│   │   │       ├── ratings.py        # 评分接口
│   │   │       ├── recommendations.py # 推荐接口
│   │   │       ├── user_behavior.py  # 用户行为接口
│   │   │       └── users.py          # 用户接口
│   │   ├── config/                   # 配置管理 (模块化)
│   │   │   ├── __init__.py
│   │   │   ├── models.py             # 模型配置
│   │   │   └── settings.py           # 主配置类 (Database/JWT/Model/Server/Import)
│   │   ├── core/                     # 核心业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # JWT 加密解密、密码哈希
│   │   │   ├── recommendation.py     # 推荐引擎 (PyTorch SVD 模型)
│   │   │   └── security.py           # 安全工具函数
│   │   ├── crud/                     # 数据访问层 (CRUD 操作)
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # 基础 CRUD 类
│   │   │   ├── comment_crud.py       # 评论 CRUD
│   │   │   ├── daily_recommendation_crud.py # 每日推荐缓存 CRUD
│   │   │   ├── movie_crud.py         # 电影 CRUD
│   │   │   ├── rating_crud.py        # 评分 CRUD
│   │   │   └── user_crud.py          # 用户 CRUD
│   │   ├── db/                       # 数据库层
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # SQLAlchemy DeclarativeBase
│   │   │   └── session.py            # AsyncSession 工厂
│   │   ├── models/                   # ORM 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── category.py           # 电影分类关联表
│   │   │   ├── comment.py            # 评论表
│   │   │   ├── daily_recommendation.py # 每日推荐缓存表 (新增)
│   │   │   ├── movie.py              # 电影表
│   │   │   ├── ml/                   # 机器学习模型目录 (新增)
│   │   │   ├── rating.py             # 评分表
│   │   │   ├── recommendation.py     # 推荐缓存表
│   │   │   ├── user.py               # 用户表
│   │   │   └── user_history.py       # 用户行为表
│   │   ├── schemas/                  # Pydantic 数据模式 (DTOs)
│   │   │   ├── __init__.py
│   │   │   ├── comment.py            # 评论请求/响应
│   │   │   ├── movie.py              # 电影请求/响应
│   │   │   ├── rating.py             # 评分请求/响应
│   │   │   ├── recommendation.py     # 推荐响应
│   │   │   └── user.py               # 用户请求/响应
│   │   ├── services/                 # 业务逻辑服务层 (新增)
│   │   │   ├── __init__.py
│   │   │   ├── admin_service.py      # 管理员服务
│   │   │   ├── auth_service.py       # 认证服务
│   │   │   ├── comment_service.py    # 评论服务
│   │   │   ├── movie_service.py      # 电影服务
│   │   │   ├── rating_service.py     # 评分服务
│   │   │   ├── recommendation_service.py # 推荐服务
│   │   │   ├── training_service.py   # 模型训练服务 (新增)
│   │   │   ├── user_behavior_service.py # 用户行为服务
│   │   │   └── user_service.py       # 用户服务
│   │   ├── uploads/                  # 静态资源存储 (自动创建)
│   │   ├── config.py                 # 全局配置 (向后兼容，指向 config/settings.py)
│   │   ├── dependencies.py           # FastAPI 依赖注入 (指向 api/deps.py)
│   │   └── main.py                   # 应用入口 (CORS、中间件、路由、定时任务)
│   ├── data/                         # 初始数据集
│   │   ├── raw/                      # 原始 CSV 数据
│   │   │   ├── movies.csv            # 电影元数据
│   │   │   └── ratings.csv           # 用户评分数据
│   │   └── processed/                # 处理后的训练数据
│   ├── model/                        # 机器学习模型
│   │   ├── SVD_model_pytorch.pth     # PyTorch SVD 模型 (新格式)
│   │   └── encoders.pkl              # 用户/电影 ID 编码器
│   ├── scripts/                      # 训练脚本
│   │   └── train_model.py            # PyTorch 模型训练脚本
│   ├── trainModelCode.zip            # 训练代码压缩包
│   ├── .env                          # 环境变量配置 (不提交到 Git)
│   ├── .env.example                  # 环境变量示例
│   └── requirements.txt              # Python 依赖清单
│
├── frontend/                         # 前端工程
│   ├── public/                       # 静态资源
│   │   └── favicon.ico
│   ├── src/
│   │   ├── api/                      # Axios API 封装
│   │   │   ├── admin.js              # 管理员接口
│   │   │   ├── auth.js               # 认证接口
│   │   │   ├── comments.js           # 评论接口
│   │   │   ├── movies.js             # 电影接口
│   │   │   ├── ratings.js            # 评分接口
│   │   │   ├── recommendations.js    # 推荐接口
│   │   │   ├── user_behavior.js      # 行为追踪接口
│   │   │   └── users.js              # 用户接口
│   │   ├── assets/                   # 静态资源
│   │   │   └── main.css              # 全局样式
│   │   ├── components/               # 公共组件
│   │   │   ├── CommentForm.vue       # 评论表单
│   │   │   ├── CommentList.vue       # 评论列表
│   │   │   ├── ImageUpload.vue       # 图片上传组件
│   │   │   ├── MovieCard.vue         # 电影卡片
│   │   │   └── RatingStars.vue       # 评分星级组件
│   │   ├── composables/              # Vue Composables
│   │   │   └── useImageUrl.js        # 图片 URL 处理
│   │   ├── layouts/                  # 布局组件
│   │   │   └── AdminLayout.vue       # 后台管理布局
│   │   ├── router/                   # 路由配置
│   │   │   └── index.js              # 路由定义和守卫
│   │   ├── store/                    # Pinia Store
│   │   │   ├── auth.js               # 认证状态管理
│   │   │   ├── movies.js             # 电影状态管理
│   │   │   └── user.js               # 用户状态管理
│   │   ├── views/                    # 页面视图
│   │   │   ├── admin/                # 后台管理页面
│   │   │   │   ├── CommentsView.vue  # 评论管理
│   │   │   │   ├── DashboardView.vue # 数据概览
│   │   │   │   ├── MoviesView.vue    # 电影管理
│   │   │   │   ├── RatingsView.vue   # 评分管理
│   │   │   │   └── UsersView.vue     # 用户管理
│   │   │   ├── AuthView.vue          # 登录/注册页
│   │   │   ├── HomeView.vue          # 首页
│   │   │   ├── MovieDetailView.vue   # 电影详情页
│   │   │   ├── MoviesView.vue        # 电影列表页
│   │   │   ├── ProfileView.vue       # 个人中心
│   │   │   └── RecommendationsView.vue # 推荐页面
│   │   ├── App.vue                   # 根组件
│   │   └── main.js                   # 应用入口
│   ├── .env                          # 前端环境变量
│   ├── index.html                    # HTML 模板
│   ├── package.json                  # NPM 配置
│   └── vite.config.js                # Vite 配置
│
├── .gitignore                        # Git 忽略规则
├── README.md                         # 项目简介
└── project_readme.md                 # 本技术文档
```

### 3.2 关键文件说明

| 文件路径 | 作用 |
|----------|------|
| `backend/app/main.py` | FastAPI 应用入口，配置 CORS、中间件、路由注册、定时任务调度器 |
| `backend/app/config/settings.py` | 模块化配置管理 (Database/JWT/Model/Server/Import) |
| `backend/app/api/deps.py` | API 依赖注入：数据库会话、用户认证 |
| `backend/app/core/recommendation.py` | PyTorch SVD 推荐引擎实现，处理冷启动 |
| `backend/app/services/training_service.py` | 模型训练服务，定时任务调用 |
| `backend/app/crud/base.py` | 基础 CRUD 操作类，提供通用的数据库操作方法 |
| `backend/app/db/session.py` | 异步数据库 Session 工厂 |
| `frontend/src/router/index.js` | Vue Router 配置，包含认证守卫 |
| `frontend/src/store/auth.js` | Pinia 认证状态管理，处理登录/注册/Token |

### 3.3 分层架构说明

v2.0 采用三层架构，职责分离：

| 层级 | 目录 | 职责 | 特点 |
|------|------|------|------|
| **API 层** | `app/api/v1/` | 处理 HTTP 请求/响应，参数验证 | 薄层，不包含业务逻辑 |
| **服务层** | `app/services/` | 实现核心业务逻辑 | 可复用，独立于 HTTP |
| **CRUD 层** | `app/crud/` | 数据库访问操作 | 通用的增删改查 |

#### 调用流程示例

```python
# API 层 (app/api/v1/movies.py)
@router.get("/{movie_id}")
async def get_movie(
    movie_id: int,
    db: AsyncSession = Depends(get_db)
):
    # 仅处理 HTTP，调用服务层
    return await movie_service.get_movie(db, movie_id)

# 服务层 (app/services/movie_service.py)
async def get_movie(db: AsyncSession, movie_id: int):
    # 业务逻辑，调用 CRUD 层
    movie = await movie_crud.get(db, id=movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")
    # 可以添加更多业务逻辑...
    return movie

# CRUD 层 (app/crud/movie_crud.py)
class MovieCRUD(BaseCRUD[Movie, ...]):
    # 纯数据库操作
    async def get(self, db: AsyncSession, id: int) -> Optional[Movie]:
        return await db.get(Movie, id)
```

---

## 4. 数据库设计

系统基于 SQLAlchemy ORM 定义了 **7 张核心数据表**。

### 4.1 `users` (用户表)

存储用户基本信息及权限状态。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 用户唯一标识 |
| `username` | String(50) | Unique, Not Null, Index | 登录用户名 |
| `password` | String(255) | Not Null | 加密后的密码哈希 (BCrypt) |
| `avatar` | String(255) | Nullable | 用户头像文件名 |
| `create_time` | DateTime | Default: UTC Now | 注册时间 |
| `is_admin` | Boolean | Default: False | 是否为管理员 |
| `is_active` | Boolean | Default: True | 账号是否激活 |

**ORM 模型文件**: `backend/app/models/user.py`

### 4.2 `movies` (电影表)

存储电影的元数据。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK | 电影唯一标识 (通常对应数据集 ID) |
| `title_cn` | String(255) | Nullable | 中文标题 |
| `title_en` | String(255) | Nullable | 英文标题 |
| `poster_image` | String(500) | Nullable | 竖版海报图片路径 |
| `banner_image` | String(500) | Nullable | 横版 Banner 图片路径 |
| `director` | String(255) | Nullable | 导演 |
| `actors` | Text | Nullable | 演员列表 (文本格式) |
| `description` | Text | Nullable | 剧情简介 |
| `release_year` | Integer | Nullable | 上映年份 |
| `avg_rating` | Float | Default: 0.0 | 平均评分 (定期更新或触发更新) |

**关系**:
- `categories`: 一对多关系到 Category (级联删除)
- `ratings`: 一对多关系到 Rating (级联删除)

**ORM 模型文件**: `backend/app/models/movie.py`

### 4.3 `ratings` (评分/评论表)

存储用户对电影的评分和文字评论，是推荐算法的核心数据源。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `user_id` | Integer | FK(users.id), Index | 关联用户 (级联删除) |
| `movie_id` | Integer | FK(movies.id), Index | 关联电影 (级联删除) |
| `rating` | Float | Not Null | 评分 (1.0 - 5.0) |
| `comment` | Text | Default: "" | 文字评论 |
| `like_count` | Integer | Default: 0 | 评论点赞数 |
| `timestamp` | BigInteger | Nullable | 评分时间戳 (Unix) |

**关系**:
- `user`: 多对一关系到 User
- `movie`: 多对一关系到 Movie

**ORM 模型文件**: `backend/app/models/rating.py`

### 4.4 `comments` (评论表)

独立的评论系统，支持更灵活的评论管理。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `user_id` | Integer | FK(users.id) | 关联用户 |
| `movie_id` | Integer | FK(movies.id) | 关联电影 |
| `content` | Text | Not Null | 评论内容 |
| `create_time` | DateTime | Default: UTC Now | 创建时间 |

**ORM 模型文件**: `backend/app/models/comment.py`

### 4.5 `categories` (分类关联表)

电影与分类的一对多关系表。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `movie_id` | Integer | FK(movies.id), Index | 关联电影 (级联删除) |
| `name` | String(50) | Not Null | 分类名称 (如 Action, Comedy) |

**ORM 模型文件**: `backend/app/models/category.py`

### 4.6 `recommendations` (推荐缓存表)

存储预计算的推荐结果，用于快速响应用户请求。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `user_id` | Integer | FK(users.id), Index | 关联用户 (级联删除) |
| `movie_id` | Integer | FK(movies.id) | 推荐的电影 (级联删除) |
| `predicted_score` | Float | Nullable | 算法预测评分 |
| `reason` | String(500) | Nullable | 推荐理由 |
| `update_time` | DateTime | AutoUpdate | 计算时间 |
| `Constraint` | Unique | (user_id, movie_id) | 每个用户对每部电影只有一条推荐 |

**ORM 模型文件**: `backend/app/models/recommendation.py`

### 4.7 `user_histories` (用户行为表)

记录用户的隐式反馈行为。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `user_id` | Integer | FK(users.id), Index | 关联用户 (级联删除) |
| `movie_id` | Integer | FK(movies.id) | 关联电影 (级联删除) |
| `behavior_type` | Enum | Not Null, Index | `click`, `browse`, `watch`, `collect` |
| `create_time` | DateTime | Default: UTC Now | 行为发生时间 |
| `stay_time` | DateTime | Nullable | 停留时间 |

**ORM 模型文件**: `backend/app/models/user_history.py`

### 4.8 `daily_recommendations` (每日推荐缓存表)

存储每日预计算的推荐结果，提升推荐响应速度。

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | Integer | PK, AutoInc | 记录 ID |
| `user_id` | Integer | Not Null, Index | 关联用户 ID |
| `movie_id` | Integer | Not Null | 推荐的电影 ID |
| `rank` | Integer | Not Null | 推荐排序 (1-10) |
| `predicted_score` | Float | Nullable | 预测评分 |
| `model_version` | String(50) | Not Null | 使用的模型版本 |
| `recommendation_date` | Date | Not Null, Index | 推荐日期 |
| `created_at` | Date | Default: Today | 创建时间 |

**索引**:
- `idx_user_date`: (user_id, recommendation_date) 组合索引

**ORM 模型文件**: `backend/app/models/daily_recommendation.py`
**CRUD 文件**: `backend/app/crud/daily_recommendation_crud.py`

### 4.9 ER 图

```
users (1) ----< (N) ratings >---- (1) movies
  |                                  |
  |--< user_histories >---------------|
  |                                  |
  |--< recommendations >--------------|
  |                                  |
  |--< daily_recommendations >--------|

movies (1) ----< (N) categories
movies (1) ----< (N) comments
```

**注意**: `daily_recommendations` 表为 v2.0 新增，用于存储每日预计算的推荐结果。

---

## 5. 核心模块详解

### 5.1 认证模块 (Authentication)

**代码位置**: `backend/app/core/auth.py`, `backend/app/api/auth.py`

#### 功能说明

- **注册**: 校验用户名唯一性，密码使用 `bcrypt` 算法哈希存储
- **登录**: 验证成功后颁发 JWT (JSON Web Token)，有效期默认 7 天 (`access_token_expire_minutes=10080`)
- **鉴权**: 所有受保护接口通过 `app.dependencies.get_current_user` 依赖进行 Token 验证

#### JWT 配置

```python
# backend/app/config.py
jwt_secret_key: str                    # JWT 签名密钥
jwt_algorithm: str = "HS256"           # 加密算法
access_token_expire_minutes: int = 10080  # 7天
```

#### 认证流程

```python
# 1. 用户注册
POST /api/v1/auth/register
Body: { "username": "...", "password": "..." }
Response: { "access_token": "...", "user": {...} }

# 2. 用户登录
POST /api/v1/auth/login
Body: { "username": "...", "password": "..." }
Response: { "access_token": "...", "user": {...} }

# 3. 访问受保护接口
GET /api/v1/users/me
Headers: { "Authorization": "Bearer <token>" }
```

#### 依赖注入

```python
# backend/app/dependencies.py

async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> User:
    """获取当前认证用户，未认证抛出 401"""

async def get_current_user_optional(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """可选认证，未认证返回 None"""

async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前管理员用户，非管理员抛出 403"""
```

### 5.2 推荐引擎 (Recommendation Engine)

**代码位置**: `backend/app/core/recommendation.py`, `backend/app/services/recommendation_service.py`

#### 类结构

```python
class RecommendationEngine:
    """基于 PyTorch SVD 的推荐引擎"""

    def __init__(self, model_path: str, encoders_path: str)
    async def initialize(self) -> None
    async def get_user_rating_count(self, session, user_id) -> int
    async def get_watched_movies(self, session, user_id) -> set[int]
    async def get_all_movies(self, session) -> dict[int, Movie]
    async def get_popular_movies(self, session, limit) -> List[RecommendationResponse]
    async def get_recommendations(self, session, user_id, n) -> List[RecommendationResponse]

class RecommendationService:
    """推荐服务层，封装缓存逻辑"""

    async def get_recommendations(self, db, user_id, count) -> List[RecommendationResponse]
    async def get_daily_recommendations(self, db, user_id) -> Optional[List[DailyRecommendation]]
```

#### 推荐逻辑流程

1. **每日缓存检查**: 首先检查 `daily_recommendations` 表是否有今日的缓存
2. **缓存命中**: 直接返回缓存的推荐结果
3. **模型初始化**: 应用启动时从 `model/SVD_model_pytorch.pth` 加载 PyTorch 模型
4. **冷启动检查**: 用户评分数量 < 5 时，返回热门电影
5. **SVD 预测**: 对用户未观看的电影，使用 PyTorch SVD 模型预测评分
6. **结果排序**: 按预测评分降序返回 Top-N

#### PyTorch 模型架构

```python
# 简化的矩阵分解模型
class MatrixFactorization(nn.Module):
    def __init__(self, num_users, num_items, embedding_dim=50):
        super().__init__()
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.item_embedding = nn.Embedding(num_items, embedding_dim)
        self.user_bias = nn.Embedding(num_users, 1)
        self.item_bias = nn.Embedding(num_items, 1)

    def forward(self, user_ids, item_ids):
        # 用户和物品的嵌入向量
        user_emb = self.user_embedding(user_ids)
        item_emb = self.item_embedding(item_ids)

        # 预测评分 = 用户嵌入 · 物品嵌入 + 用户偏置 + 物品偏置
        dot_product = (user_emb * item_emb).sum(dim=1)
        return dot_product + self.user_bias(user_ids).squeeze() + self.item_bias(item_ids).squeeze()
```

#### 配置参数

```python
# backend/app/config/models.py
model_dir: str = "model"
svd_model_filename: str = "SVD_model_pytorch.pth"  # PyTorch 模型
encoders_filename: str = "encoders.pkl"            # ID 编码器

# backend/app/config/settings.py (RecommendationConfig)
min_ratings_for_recommendation: int = 5  # 最低评分数
default_recommendation_count: int = 10   # 默认推荐数量
max_recommendation_count: int = 50       # 最大推荐数量
```

### 5.3 电影浏览模块 (Movie Browsing)

**代码位置**: `backend/app/api/movies.py`

#### 查询功能

- **分页**: `page`, `page_size` (默认 20, 最大 100)
- **搜索**: `search` 参数匹配中英文标题、导演、演员
- **筛选**: 按分类 (`category`) 和最低评分 (`min_rating`)
- **关联数据**: 自动聚合每部电影的分类信息

#### API 示例

```bash
# 获取电影列表
GET /api/movies/?page=1&page_size=20&search=inception&min_rating=4.0

# 获取电影详情
GET /api/movies/123

# 获取热门电影
GET /api/movies/trending/hot?limit=10
```

### 5.4 模型训练服务 (Model Training Service)

**代码位置**: `backend/app/services/training_service.py`

#### 定时任务调度

使用 APScheduler 实现每日自动模型训练：

```python
# backend/app/main.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()

# 每日 00:00 执行模型训练
scheduler.add_job(
    train_model,
    CronTrigger(hour=0, minute=0),
    id="train_model_daily"
)
```

#### 训练流程

1. **数据加载**: 从数据库加载所有评分数据
2. **数据预处理**: 用户 ID 和电影 ID 编码
3. **模型训练**: PyTorch SVD 训练
4. **模型保存**: 保存 `SVD_model_pytorch.pth`
5. **推荐预计算**: 为所有活跃用户生成今日推荐，存入 `daily_recommendations` 表

#### 训练脚本

```bash
# 手动触发模型训练
cd backend
python -m app.services.training_service
```

### 5.5 用户行为追踪 (User Behavior)

**代码位置**: `backend/app/api/user_behavior.py`

#### 行为类型

| 类型 | 说明 |
|------|------|
| `click` | 点击电影卡片 |
| `browse` | 浏览电影详情 |
| `watch` | 观看电影 |
| `collect` | 收藏电影 |

#### API 示例

```bash
# 上报用户行为
POST /api/behavior/
Body: {
  "movie_id": 123,
  "behavior_type": "click",
  "stay_time": 30
}

# 获取行为统计
GET /api/behavior/stats
Response: {
  "click": 50,
  "browse": 30,
  "watch": 10,
  "collect": 5
}
```

### 5.5 后台管理模块 (Admin Dashboard)

**代码位置**: `backend/app/api/admin.py`

#### 权限要求

所有管理接口需要管理员权限 (`is_admin=True`)

#### 功能模块

- **数据统计**: 用户数、电影数、评论数、近期活跃趋势、热门电影榜单
- **用户管理**: 增删改查用户信息，重置用户状态
- **电影管理**: 完整的 CMS 功能，上传海报/Banner，管理分类关联
- **评论管理**: 内容审核与删除

---

## 6. API 接口文档

完整的 API 文档可通过访问 `http://localhost:8000/docs` (Swagger UI) 或 `http://localhost:8000/redoc` (ReDoc) 查看。

> **注意**: v2.0 所有 API 端点添加了 `/api/v1` 前缀以支持版本控制。

### 6.1 认证接口 (`/api/v1/auth`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/register` | 用户注册 | 否 |
| POST | `/login` | 用户登录 | 否 |
| POST | `/verify-token` | 验证 Token 有效性 | 是 |

#### 注册请求示例

```json
POST /api/v1/auth/register
{
  "username": "newuser",
  "password": "password123"
}

Response 201:
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "newuser",
    "is_admin": false,
    "avatar": null
  }
}
```

### 6.2 用户接口 (`/api/v1/users`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | `/me` | 获取当前用户信息 | 是 |
| PUT | `/me` | 更新个人资料 | 是 |
| PUT | `/me/password` | 修改密码 | 是 |

### 6.3 电影接口 (`/api/v1/movies`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | `/` | 获取电影列表 | 否 |
| GET | `/{id}` | 获取电影详情 | 否 |
| GET | `/trending/hot` | 获取热门电影 | 否 |

#### 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `page` | int | 1 | 页码 |
| `page_size` | int | 20 | 每页数量 (1-100) |
| `search` | string | null | 搜索关键词 |
| `category` | string | null | 分类筛选 |
| `min_rating` | float | null | 最低评分 (0-5) |

### 6.4 推荐接口 (`/api/v1/recommendations`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | `/` | 智能推荐 | 可选 |
| GET | `/popular` | 热门推荐 | 否 |

#### 推荐响应结构

```json
[
  {
    "movie_id": 123,
    "title_cn": "盗梦空间",
    "title_en": "Inception",
    "poster_image": "/uploads/posters/123.jpg",
    "predicted_score": 4.5,
    "reason": "基于您的观看历史",
    "avg_rating": 4.8
  }
]
```

### 6.5 评分接口 (`/api/v1/ratings`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/` | 发表/更新评分 | 是 |
| GET | `/movie/{movie_id}` | 获取电影评论列表 | 否 |
| DELETE | `/{rating_id}` | 删除评论 | 是 |

### 6.6 评论接口 (`/api/v1/comments`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/` | 发表评论 | 是 |
| GET | `/movie/{movie_id}` | 获取电影评论 | 否 |
| DELETE | `/{comment_id}` | 删除评论 | 是 |

### 6.7 用户行为接口 (`/api/v1/behavior`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/` | 上报用户行为 | 是 |
| GET | `/` | 获取行为历史 | 是 |
| GET | `/stats` | 获取行为统计 | 是 |

### 6.8 文件上传接口 (`/api/uploads`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/` | 上传文件 | 是 |

### 6.9 管理员接口 (`/api/v1/admin`)

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| GET | `/stats/overview` | 系统概览数据 | 管理员 |
| GET | `/users` | 获取用户列表 | 管理员 |
| PUT | `/users/{id}` | 更新用户 | 管理员 |
| DELETE | `/users/{id}` | 删除用户 | 管理员 |
| GET | `/movies` | 获取电影列表 | 管理员 |
| POST | `/movies` | 创建电影 | 管理员 |
| PUT | `/movies/{id}` | 更新电影 | 管理员 |
| DELETE | `/movies/{id}` | 删除电影 | 管理员 |
| GET | `/ratings` | 获取评分列表 | 管理员 |
| DELETE | `/ratings/{id}` | 删除评分 | 管理员 |

---

## 7. 前端架构

### 7.1 路由配置

**代码位置**: `frontend/src/router/index.js`

#### 路由表

| 路径 | 名称 | 组件 | 认证要求 |
|------|------|------|----------|
| `/` | Home | HomeView.vue | 否 |
| `/auth` | Auth | AuthView.vue | 否 (已认证重定向) |
| `/movies` | Movies | MoviesView.vue | 否 |
| `/movies/:id` | MovieDetail | MovieDetailView.vue | 否 |
| `/recommendations` | Recommendations | RecommendationsView.vue | 是 |
| `/profile` | Profile | ProfileView.vue | 是 |
| `/admin` | AdminDashboard | AdminLayout + DashboardView.vue | 管理员 |
| `/admin/users` | AdminUsers | AdminLayout + UsersView.vue | 管理员 |
| `/admin/movies` | AdminMovies | AdminLayout + MoviesView.vue | 管理员 |
| `/admin/ratings` | AdminRatings | AdminLayout + RatingsView.vue | 管理员 |
| `/admin/comments` | AdminComments | AdminLayout + CommentsView.vue | 管理员 |

#### 路由守卫

```javascript
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // 等待认证初始化
  if (!authStore.initialized) {
    await authStore.initAuth()
  }

  // 检查认证要求
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/auth')
    return
  }

  // 检查管理员权限
  if (to.meta.requiresAdmin && !authStore.user?.is_admin) {
    next('/')
    return
  }

  // 已认证用户重定向
  if (to.name === 'Auth' && authStore.isAuthenticated) {
    next('/')
    return
  }

  next()
})
```

### 7.2 状态管理 (Pinia)

#### auth Store

**代码位置**: `frontend/src/store/auth.js`

```javascript
export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const token = ref(null)
  const loading = ref(false)
  const initialized = ref(false)

  // Getters
  const isAuthenticated = computed(() => !!token.value)

  // Actions
  const initAuth = async () => { /* ... */ }
  const register = async (credentials) => { /* ... */ }
  const login = async (credentials) => { /* ... */ }
  const logout = () => { /* ... */ }
  const verifyToken = async () => { /* ... */ }

  return {
    user, token, loading, initialized,
    isAuthenticated,
    initAuth, register, login, logout, verifyToken
  }
})
```

#### movies Store

**代码位置**: `frontend/src/store/movies.js`

```javascript
export const useMoviesStore = defineStore('movies', () => {
  const movies = ref([])
  const currentMovie = ref(null)
  const loading = ref(false)

  const fetchMovies = async (params) => { /* ... */ }
  const fetchMovie = async (id) => { /* ... */ }

  return { movies, currentMovie, loading, fetchMovies, fetchMovie }
})
```

### 7.3 API 封装

所有 API 请求通过 `src/api/` 目录下的模块进行封装，使用 Axios 实例。

#### 认证 API 示例

```javascript
// frontend/src/api/auth.js
import axios from 'axios'

const api = axios.create({
  baseURL: '/api'
})

// 请求拦截器：自动添加 Token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  verifyToken: () => api.post('/auth/verify-token')
}
```

### 7.4 公共组件

#### MovieCard.vue

电影卡片组件，用于展示电影信息。

**Props**:
- `movie`: Object - 电影数据
- `showRating`: Boolean - 是否显示评分

#### RatingStars.vue

交互式评分组件。

**Props**:
- `modelValue`: Number - 当前评分 (v-model)
- `readonly`: Boolean - 是否只读
- `size`: String - 星星大小

#### ImageUpload.vue

图片上传组件。

**Props**:
- `modelValue`: String - 当前图片 URL (v-model)
- `accept`: String - 接受的文件类型

**Events**:
- `update:modelValue`: 图片上传成功后触发

---

## 8. 环境配置

### 8.1 后端环境变量

**文件位置**: `backend/.env`

```bash
# 数据库配置
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/movie_recommendation?charset=utf8mb4
# 开发环境可使用 SQLite:
# DATABASE_URL=sqlite+aiosqlite:///./movie.db

# JWT 配置
JWT_SECRET_KEY=your-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7天

# 模型配置
MODEL_DIR=model
SVD_MODEL_FILENAME=SVD_model_pytorch.pth
ENCODERS_FILENAME=encoders.pkl

# 推荐配置
MIN_RATINGS_FOR_RECOMMENDATION=5
DEFAULT_RECOMMENDATION_COUNT=10
MAX_RECOMMENDATION_COUNT=50

# 导入配置
IMPORT_BATCH_SIZE=10000

# 服务器配置
HOST=0.0.0.0
PORT=8000
RELOAD=True
```

### 8.2 前端环境变量

**文件位置**: `frontend/.env`

```bash
# API 基础 URL (开发环境通过 Vite 代理)
VITE_API_BASE_URL=/api
```

### 8.3 Vite 配置

**文件位置**: `frontend/vite.config.js`

```javascript
export default defineConfig({
  plugins: [vue(), VueInspector()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

---

## 9. 开发指南

### 9.1 后端开发

#### 项目初始化

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
copy .env.example .env
# 编辑 .env 文件，设置数据库连接等

# 启动开发服务器
python -m app.main
```

#### 数据库初始化

```python
# 创建数据库表
from app.db.base import Base
from app.db.session import async_engine

async def init_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
```

#### 测试

```bash
# 运行测试
pytest

# 运行特定测试文件
pytest tests/test_auth.py

# 带覆盖率报告
pytest --cov=app --cov-report=html
```

#### 代码规范

- 使用 **类型提示** (Type Hints)
- 使用 **async/await** 处理异步操作
- 使用 **Pydantic** 进行数据验证
- 遵循 **PEP 8** 代码风格

#### 示例：添加新 API

```python
# backend/app/api/example.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db

router = APIRouter()

@router.get("/example")
async def example_endpoint(db: AsyncSession = Depends(get_db)):
    """示例接口"""
    return {"message": "Hello World"}

# 在 main.py 中注册
app.include_router(router, prefix="/api/example", tags=["示例"])
```

### 9.2 前端开发

#### 项目初始化

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览生产构建
npm run preview
```

#### 组件开发

使用 **Composition API** 和 `<script setup>` 语法：

```vue
<template>
  <div class="my-component">
    <h1>{{ title }}</h1>
    <button @click="handleClick">点击</button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const title = ref('Hello World')

const handleClick = () => {
  console.log('Button clicked')
}
</script>

<style scoped>
.my-component {
  /* 组件样式 */
}
</style>
```

#### API 调用

```javascript
import { ref } from 'vue'
import { moviesApi } from '@/api/movies'

export function useMovies() {
  const movies = ref([])
  const loading = ref(false)

  const fetchMovies = async (params) => {
    loading.value = true
    try {
      const response = await moviesApi.list(params)
      movies.value = response.data.items
    } finally {
      loading.value = false
    }
  }

  return { movies, loading, fetchMovies }
}
```

### 9.3 调试技巧

#### 后端调试

- 使用 `/docs` 端点测试 API
- 查看 `uvicorn` 控制台输出
- 使用 `print()` 或 `logging` 模块输出调试信息

#### 前端调试

- 使用 **Vue DevTools** 浏览器扩展
- 使用 `vite-plugin-vue-inspector` 组件检查器
- 使用浏览器开发者工具查看网络请求

---

## 10. 部署指南

### 10.1 生产环境检查清单

- [ ] 修改 `JWT_SECRET_KEY` 为强随机密钥
- [ ] 使用 MySQL 而非 SQLite
- [ ] 设置 `RELOAD=False`
- [ ] 配置 CORS 允许的生产域名
- [ ] 启用 HTTPS
- [ ] 配置静态文件 CDN (可选)
- [ ] 设置数据库备份策略

### 10.2 Docker 部署 (推荐)

#### 后端 Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "app.main"]
```

#### 前端 Dockerfile

```dockerfile
# frontend/Dockerfile
FROM node:20-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
```

#### Docker Compose

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: your_password
      MYSQL_DATABASE: movie_recommendation
    volumes:
      - mysql_data:/var/lib/mysql

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - mysql
    environment:
      DATABASE_URL: mysql+aiomysql://root:your_password@mysql:3306/movie_recommendation

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  mysql_data:
```

### 10.3 传统部署

#### 后端部署

```bash
# 使用 systemd 管理
sudo nano /etc/systemd/system/movie-api.service

[Unit]
Description=Movie Recommendation API
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/movie-recommendation/backend
ExecStart=/var/www/movie-recommendation/backend/venv/bin/python -m app.main
Restart=always

[Install]
WantedBy=multi-user.target

# 启动服务
sudo systemctl start movie-api
sudo systemctl enable movie-api
```

#### 前端部署

```bash
# 构建前端
cd frontend
npm run build

# 使用 nginx 托管
sudo nano /etc/nginx/sites-available/movie-recommendation

server {
    listen 80;
    server_name your-domain.com;

    root /var/www/movie-recommendation/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# 启用站点
sudo ln -s /etc/nginx/sites-available/movie-recommendation /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 11. 版本更新日志

### v2.0.0 (2026-02-11) - 架构重构

#### 重大变更

**架构升级**
- ✨ 采用三层分层架构 (API → Service → CRUD)
- ✨ 新增服务层 `app/services/` 封装业务逻辑
- ✨ 新增 CRUD 层 `app/crud/` 统一数据访问
- ✨ 配置管理模块化 `app/config/` 支持多环境

**机器学习升级**
- 🔄 从 scikit-surprise 迁移至 PyTorch
- 🔄 模型文件从 `movie_svd_model.pkl` 更改为 `SVD_model_pytorch.pth`
- ✨ 新增每日推荐缓存表 `daily_recommendations`
- ✨ 新增 APScheduler 定时任务调度器
- ✨ 每日 00:00 自动训练模型并更新缓存

**API 版本控制**
- ✨ 所有 API 端点添加 `/api/v1` 前缀
- ✨ 支持未来 API 版本演进

**代码组织**
- 🔄 API 路由移至 `app/api/v1/` 目录
- 🔄 依赖注入统一至 `app/api/deps.py`
- ❌ 移除 `app/utils/` 目录
- ✨ 新增 `app/models/ml/` 机器学习模型目录

#### 文件变更

| 类型 | 旧路径 | 新路径/状态 |
|------|--------|-------------|
| API 路由 | `app/api/*.py` | `app/api/v1/*.py` |
| 配置 | `app/config.py` | `app/config/` 目录 |
| 依赖注入 | `app/dependencies.py` | `app/api/deps.py` |
| 服务层 | - | `app/services/` (新增) |
| CRUD 层 | - | `app/crud/` (新增) |
| ML 模型 | `model/movie_svd_model.pkl` | `model/SVD_model_pytorch.pth` |

#### 兼容性说明

- **向后兼容**: `app/config.py` 和 `app/dependencies.py` 保留为别名指向新位置
- **数据库**: 新增 `daily_recommendations` 表，需要数据库迁移
- **前端**: API 调用需要更新为 `/api/v1` 前缀

### v1.0.0 - 初始版本

- ✨ 基于 scikit-surprise 的 SVD 推荐算法
- ✨ FastAPI + Vue 3 前后端分离架构
- ✨ JWT 认证和权限管理
- ✨ 完整的电影、评分、评论管理
- ✨ 用户行为追踪
- ✨ 后台管理系统

---

## 附录

### A. 常见问题

#### Q1: 如何从 v1.0 升级到 v2.0？

**步骤**:

1. **更新依赖**:
   ```bash
   cd backend
   pip install torch apscheduler
   ```

2. **数据库迁移**:
   ```sql
   CREATE TABLE daily_recommendations (
       id INTEGER PRIMARY KEY AUTO_INCREMENT,
       user_id INTEGER NOT NULL,
       movie_id INTEGER NOT NULL,
       `rank` INTEGER NOT NULL,
       predicted_score FLOAT,
       model_version VARCHAR(50) NOT NULL,
       recommendation_date DATE NOT NULL,
       created_at DATE DEFAULT (CURRENT_DATE),
       INDEX idx_user_date (user_id, recommendation_date)
   );
   ```

3. **更新前端 API 调用**:
   - 将所有 `/api/` 替换为 `/api/v1/`

4. **训练新模型**:
   ```bash
   cd backend
   python -m app.services.training_service
   ```

#### Q2: Python 版本兼容性

**问题**: v2.0 使用 PyTorch，对 Python 版本有要求

**解决方案**: 推荐使用 Python 3.10 或 3.11

#### Q3: JWT Token 过期

#### Q2: JWT Token 过期

**问题**: 用户频繁被要求重新登录

**解决方案**: 增加 `ACCESS_TOKEN_EXPIRE_MINUTES` 配置值，或实现 Token 刷新机制。

#### Q3: CORS 错误

**问题**: 前端无法访问后端 API

**解决方案**: 检查 `backend/app/main.py` 中的 CORS 配置，确保前端地址在 `allow_origins` 中。

### B. 性能优化建议

1. **推荐系统优化**

   - ✨ 使用每日缓存表 `daily_recommendations` 预计算推荐
   - 定期离线更新 PyTorch 模型 (每日自动训练)
   - 缓存热门电影列表

2. **数据库优化**

   为常用查询字段添加索引:

   ```sql
   -- 用户表
   CREATE INDEX idx_users_username ON users(username);

   -- 评分表
   CREATE INDEX idx_ratings_user_movie ON ratings(user_id, movie_id);
   CREATE INDEX idx_ratings_movie ON ratings(movie_id);

   -- 每日推荐表 (已建)
   CREATE INDEX idx_daily_rec_user_date ON daily_recommendations(user_id, recommendation_date);

   -- 用户行为表
   CREATE INDEX idx_user_histories_user_type ON user_histories(user_id, behavior_type);
   ```

   使用连接池 (SQLAlchemy 默认支持)

3. **前端优化**

   - 启用路由懒加载
   - 使用虚拟滚动处理长列表
   - 图片懒加载和压缩

1. **数据库优化**
   - 为常用查询字段添加索引
   - 使用连接池 (SQLAlchemy 默认支持)
   - 考虑使用 Redis 缓存热门数据

2. **前端优化**
   - 启用路由懒加载
   - 使用虚拟滚动处理长列表
   - 图片懒加载和压缩

3. **推荐系统优化**
   - 预计算推荐结果并缓存
   - 定期离线更新 SVD 模型
   - 实现增量更新而非全量重算

### C. 安全建议

1. **密码安全**
   - 使用强密码策略
   - 考虑添加密码重置功能
   - 实现 Token 刷新机制

2. **API 安全**
   - 添加 Rate Limiting
   - 实现 CSRF 保护
   - 输入验证和消毒

3. **数据安全**
   - 定期数据库备份
   - 敏感信息加密存储
   - 实现 HTTPS

---

## 更新日志

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 1.0.0 | - | 初始版本 |

---

**文档维护**: 本文档应随项目更新保持同步，如有修改请及时更新。

**联系方式**: 如有问题请提交 Issue。
