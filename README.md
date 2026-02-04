<div align="center">

  # 🎬 电影推荐系统

  ### 基于 SVD 协同过滤算法的智能电影推荐平台

  [![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
  [![Vue](https://img.shields.io/badge/Vue-3.4+-brightgreen.svg)](https://vuejs.org/)
  [![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
  [![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

  [功能特性](#-功能特性) • [快速开始](#-快速开始) • [技术栈](#-技术栈) • [API 文档](#-api-文档) • [贡献指南](#-贡献指南)

</div>

---

## ✨ 项目简介

电影推荐系统是一个全栈 Web 应用，利用 **SVD (奇异值分解)** 协同过滤算法分析用户历史评分，实现精准的个性化电影推荐。系统采用现代化的前后端分离架构，提供完整的用户交互和管理功能。

### 🎯 核心亮点

- 🧠 **智能推荐**: 基于 SVD 算法的协同过滤，预测用户对未观看电影的评分
- 🎯 **冷启动处理**: 新用户自动降级为热门电影推荐，确保服务可用性
- 📊 **用户行为追踪**: 记录点击、浏览、收藏等行为，为算法优化提供数据支持
- 🎨 **现代化 UI**: 基于 Element Plus 的响应式设计，支持深色模式
- 🔐 **JWT 认证**: 无状态 Token 认证，支持 7 天有效期
- ⚡ **高性能**: 异步架构，支持高并发访问

---

## 🌟 功能特性

### 👤 用户功能

| 功能 | 描述 |
|:----:|------|
| 🔍 **电影浏览** | 支持搜索、分类筛选、评分筛选、分页浏览 |
| ⭐ **评分评论** | 对电影进行 1-5 星评分，发表文字评论 |
| 🎬 **个性化推荐** | 基于观看历史的智能推荐（冷启动用户看热门） |
| 👤 **个人中心** | 查看个人资料、评分历史、行为统计 |
| 💬 **评论互动** | 查看电影评论，点赞互动 |

### 🔐 管理员功能

| 功能 | 描述 |
|:----:|------|
| 📊 **数据概览** | 用户数、电影数、评论数、活跃趋势统计 |
| 👥 **用户管理** | 查看用户列表、编辑信息、禁用账号 |
| 🎥 **电影管理** | 添加/编辑/删除电影，上传海报和 Banner |
| 💬 **评论审核** | 查看和删除不当评论 |
| 📈 **热门榜单** | 查看最受欢迎的电影排行 |

---

## 🛠 技术栈

### 后端技术

<div>
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.109+-green?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0+-red?logo=sqlalchemy" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/MySQL-8.0+-blue?logo=mysql" alt="MySQL">
  <img src="https://img.shields.io/badge/Pydantic-2.5+-pink?logo=pydantic" alt="Pydantic">
  <img src="https://img.shields.io/badge/Surprise-1.1+-orange" alt="Surprise">
</div>

- **Web 框架**: FastAPI - 高性能异步框架
- **ORM**: SQLAlchemy 2.0 (Async) - 异步数据库操作
- **数据库**: MySQL 8.0+ / SQLite (开发环境)
- **认证**: python-jose (JWT) + BCrypt 密码加密
- **推荐算法**: scikit-surprise (SVD 协同过滤)

### 前端技术

<div>
  <img src="https://img.shields.io/badge/Vue-3.4+-brightgreen?logo=vue.js" alt="Vue">
  <img src="https://img.shields.io/badge/Vite-5.0+-purple?logo=vite" alt="Vite">
  <img src="https://img.shields.io/badge/Pinia-2.1+-yellow?logo=pinia" alt="Pinia">
  <img src="https://img.shields.io/badge/Element%20Plus-2.5+-blue?logo=element" alt="Element Plus">
  <img src="https://img.shields.io/badge/Axios-1.6+-orange?logo=axios" alt="Axios">
</div>

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite
- **状态管理**: Pinia
- **UI 组件**: Element Plus
- **路由**: Vue Router 4
- **HTTP 客户端**: Axios

---

## 🎬 系统截图

> 🚧 截图正在更新中...

---

## 📐 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                       用户浏览器                         │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP/WebSocket
                        ↓
┌─────────────────────────────────────────────────────────┐
│                   Vue 3 前端应用                         │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │
│  │  路由   │  │ 状态管理 │  │  API层  │  │ 组件层  │    │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │
└───────────────────────┬─────────────────────────────────┘
                        │ REST API
                        ↓
┌─────────────────────────────────────────────────────────┐
│                  FastAPI 后端服务                        │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │
│  │ 路由层  │  │ 认证层  │  │ 业务逻辑 │  │ 数据验证 │    │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │
│  ┌─────────────────────────────────────────────────┐   │
│  │              SVD 推荐引擎                         │   │
│  └─────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────┘
                        │ Async I/O
                        ↓
┌─────────────────────────────────────────────────────────┐
│              MySQL / SQLite 数据库                       │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │
│  │  users  │  │ movies  │  │ ratings │  │comments │    │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 前置要求

- Python 3.10+
- Node.js 16+
- MySQL 8.0+ (生产环境) 或 SQLite (开发环境)

### 后端启动

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置环境变量
copy .env.example .env
# 编辑 .env 文件，设置数据库连接和 JWT 密钥

# 6. 启动服务
python -m app.main
```

服务将在 `http://localhost:8000` 启动

**访问 API 文档**: `http://localhost:8000/docs` (Swagger UI)

### 前端启动

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

应用将在 `http://localhost:5173` 启动

---

## 📚 API 文档

完整的 API 文档可以通过以下方式访问：

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### 主要 API 端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/auth/register` | POST | 用户注册 |
| `/api/auth/login` | POST | 用户登录 |
| `/api/movies/` | GET | 获取电影列表 |
| `/api/movies/{id}` | GET | 获取电影详情 |
| `/api/recommendations/` | GET | 获取个性化推荐 |
| `/api/ratings/` | POST | 发表评分和评论 |

详细文档请查看: **[project_readme.md](./project_readme.md)**

---

## 🗄️ 数据库设计

系统包含 7 张核心数据表：

- **users**: 用户信息和管理员权限
- **movies**: 电影元数据和评分统计
- **ratings**: 用户评分和评论
- **comments**: 独立的评论系统
- **categories**: 电影分类关联
- **recommendations**: 推荐结果缓存
- **user_histories**: 用户行为追踪

详细的数据库设计请参考: **[project_readme.md - 数据库设计](./project_readme.md#4-数据库设计)**

---

## 🧪 推荐算法

### SVD 协同过滤

系统使用奇异值分解（SVD）算法实现协同过滤推荐：

1. **数据准备**: 收集用户-电影评分矩阵
2. **模型训练**: 使用 SVD 分解评分矩阵，学习潜在特征
3. **预测评分**: 为用户预测未观看电影的评分
4. **生成推荐**: 按预测评分排序，返回 Top-N 推荐

### 冷启动处理

- 新用户（评分 < 5）：返回基于平均评分的热门电影
- SVD 模型不可用：自动降级为热门推荐

---

## 📂 项目结构

```
MovieRecommendationSystem/
├── backend/                 # 后端工程 (FastAPI)
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心业务逻辑
│   │   ├── models/         # ORM 数据模型
│   │   ├── schemas/        # Pydantic 数据验证
│   │   └── main.py         # 应用入口
│   ├── data/               # 初始数据集
│   ├── model/              # SVD 模型文件
│   └── requirements.txt    # Python 依赖
│
├── frontend/               # 前端工程 (Vue 3)
│   ├── src/
│   │   ├── api/            # API 请求封装
│   │   ├── components/     # 公共组件
│   │   ├── router/         # 路由配置
│   │   ├── store/          # Pinia 状态管理
│   │   └── views/          # 页面视图
│   └── package.json        # NPM 配置
│
├── README.md               # 项目说明
└── project_readme.md       # 详细技术文档
```

---

## 🔧 配置说明

### 后端配置 (.env)

```bash
# 数据库配置
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/movie_recommendation

# JWT 配置
JWT_SECRET_KEY=your-secret-key-change-this
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7天

# 推荐配置
SVD_MODEL_PATH=model/movie_svd_model.pkl
MIN_RATINGS_FOR_RECOMMENDATION=5
```

### 前端配置 (.env)

```bash
VITE_API_BASE_URL=/api
```

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 开发规范

- **后端**: 遵循 PEP 8 代码风格，使用类型提示
- **前端**: 使用 Vue 3 Composition API 和 `<script setup>` 语法
- **提交**: 使用清晰的提交信息

---

## 📝 更新日志

### v1.0.0 (当前版本)

- ✨ 初始版本发布
- 🎬 实现 SVD 协同过滤推荐算法
- 👤 用户注册、登录、JWT 认证
- 🎥 电影浏览、搜索、筛选功能
- ⭐ 评分和评论系统
- 👥 后台管理功能
- 📊 用户行为追踪

---

## ❓ 常见问题

<details>
<summary><b>Q: scikit-surprise 无法安装？</b></summary>

Python 3.12+ 可能无法直接安装 scikit-surprise，建议使用 Python 3.11 或更早版本，或从源码安装：

```bash
pip install git+https://github.com/NicolasHug/Surprise.git
```
</details>

<details>
<summary><b>Q: 如何初始化数据库？</b></summary>

后端首次运行时会自动创建数据库表。如需导入初始数据，请参考 project_readme.md 中的数据初始化章节。
</details>

<details>
<summary><b>Q: 推荐功能不工作？</b></summary>

请确保：
1. `backend/model/movie_svd_model.pkl` 模型文件存在
2. 用户有足够的评分记录（至少 5 条）
3. scikit-surprise 库已正确安装
</details>

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 📮 联系方式

如有问题或建议，欢迎：

- 提交 [Issue](../../issues)
- 发起 [Pull Request](../../pulls)
- 查看 [详细文档](./project_readme.md)

---

<div align="center">

**如果这个项目对你有帮助，请给个 ⭐ Star 支持一下！**

Made with ❤️ by [Your Name]

</div>
