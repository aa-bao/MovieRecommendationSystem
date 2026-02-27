"""
FastAPI 应用程序入口点。
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.services.training_service import train_model

# 创建调度器实例
scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用程序生命周期管理器。"""
    # 启动时预加载推荐模型
    models_loaded = []
    try:
        from app.core.recommendation import recommendation_engine
        await recommendation_engine.initialize()
        models_loaded.append("SVD")
    except FileNotFoundError as e:
        print(f"警告: SVD模型文件未找到: {e}")
    except Exception as e:
        print(f"警告: SVD模型加载失败: {e}")

    try:
        from app.core.recommendation import stacking_recommendation_engine
        await stacking_recommendation_engine.initialize()
        models_loaded.append("Stacking集成")
    except FileNotFoundError as e:
        print(f"警告: Stacking模型文件未找到: {e}")
    except Exception as e:
        print(f"警告: Stacking模型加载失败: {e}")

    # 输出总的加载结果
    if models_loaded:
        print(f"所有模型加载完成")

    # 启动定时任务调度器
    try:
        scheduler.add_job(train_model, CronTrigger(hour=0, minute=0), id="train_model_daily")
        scheduler.start()
        print("定时任务已启动: 每日 00:00 训练模型")
    except Exception as e:
        print(f"定时任务调度器启动失败: {e}")

    yield

    # 关闭
    print("正在关闭...")
    scheduler.shutdown()



# 创建 FastAPI 应用
app = FastAPI(
    title="电影推荐 API",
    description="基于协同过滤算法的电影推荐系统",
    version="2.0.0", 
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# 全局异常处理
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    """全局异常处理"""
    import traceback
    error_stack = traceback.format_exc()
    print("全局异常捕获:")
    print(error_stack)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误", "error": str(exc)}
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
        "version": "2.0.0",
        "status": "运行中",
        "docs": "/docs"
    }


# 健康检查
@app.get("/health", tags=["健康"])
async def health_check():
    """用于监控的健康检查端点。"""
    return {"status": "健康"}


# 包含路由器
from app.api import uploads
from app.api.v1 import (
    auth as v1_auth,
    movies as v1_movies,
    ratings as v1_ratings,
    recommendations as v1_recommendations,
    users as v1_users,
    user_behavior as v1_user_behavior,
    admin as v1_admin,
    comment_likes as v1_comment_likes,
    banners as v1_banners,
    recommendation_admin as v1_recommendation_admin
)

# API v1 路由（ 薄层 + 服务层 + CRUD 层）
app.include_router(v1_auth.router, prefix="/api/v1/auth", tags=["认证 v1"])
app.include_router(v1_movies.router, prefix="/api/v1/movies", tags=["电影 v1"])
app.include_router(v1_ratings.router, prefix="/api/v1/ratings", tags=["评分 v1"])
app.include_router(v1_recommendations.router, prefix="/api/v1/recommendations", tags=["推荐 v1"])
app.include_router(v1_users.router, prefix="/api/v1/users", tags=["用户管理 v1"])
app.include_router(v1_user_behavior.router, prefix="/api/v1/behavior", tags=["用户行为 v1"])
app.include_router(v1_admin.router, prefix="/api/v1/admin", tags=["管理员 v1"])
app.include_router(v1_comment_likes.router, prefix="/api/v1/comment-likes", tags=["评论点赞 v1"])
app.include_router(v1_banners.router, prefix="/api/v1/banners", tags=["轮播图 v1"])
app.include_router(v1_recommendation_admin.router, prefix="/api/v1/admin/recommendations", tags=["推荐管理 v1"])

# 其他路由
app.include_router(uploads.router, prefix="/api/uploads", tags=["文件上传"])

# 静态文件服务
from fastapi.staticfiles import StaticFiles
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
uploads_dir = os.path.join(BASE_DIR, "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload
    )
