"""
FastAPI 应用程序入口点。
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.services.training import train_model

# 创建调度器实例
scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用程序生命周期管理器。"""
    # 启动
    print("正在启动电影推荐 API...")
    print(f"模型路径: {settings.svd_model_path}")
    print(f"数据库: {settings.database_url.split('@')[-1]}")

    # 启动时预加载推荐模型
    try:
        from app.core.recommendation import recommendation_engine
        await recommendation_engine.initialize()
        print("SVD 模型加载成功")
    except Exception as e:
        print(f"警告: SVD 模型加载失败: {e}")

    # 启动定时任务调度器
    try:
        # 添加每日 00:00 执行模型训练的任务
        scheduler.add_job(train_model, CronTrigger(hour=0, minute=0), id="train_model_daily")
        scheduler.start()
        print("定时任务调度器已启动: 每日 00:00 自动训练模型")
    except Exception as e:
        print(f"定时任务调度器启动失败: {e}")

    yield

    # 关闭
    print("正在关闭...")
    scheduler.shutdown()



# 创建 FastAPI 应用
app = FastAPI(
    title="电影推荐 API",
    description="基于 SVD 协同过滤的个性化电影推荐系统",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue 开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 根端点
@app.get("/", tags=["根"])
async def root():
    """API 健康检查端点。"""
    return {
        "message": "电影推荐 API",
        "version": "1.0.0",
        "status": "运行中",
        "docs": "/docs"
    }


# 健康检查
@app.get("/health", tags=["健康"])
async def health_check():
    """用于监控的健康检查端点。"""
    return {"status": "健康"}


# 包含路由器
from app.api import auth, movies, ratings, recommendations, user_behavior, uploads, admin, users, comments

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(movies.router, prefix="/api/movies", tags=["电影"])
app.include_router(ratings.router, prefix="/api/ratings", tags=["评分"])
app.include_router(comments.router, prefix="/api/comments", tags=["评论"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["推荐"])
app.include_router(user_behavior.router, prefix="/api/behavior", tags=["用户行为"])
app.include_router(uploads.router, prefix="/api/uploads", tags=["文件上传"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理员"])

# 静态文件服务
from fastapi.staticfiles import StaticFiles
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
uploads_dir = os.path.join(BASE_DIR, "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
print(f"静态文件服务已启用: {uploads_dir}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload
    )
