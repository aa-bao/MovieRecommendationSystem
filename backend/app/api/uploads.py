"""
文件上传 API 路由。
处理电影图片上传（海报和轮播图）。
"""
import os
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from PIL import Image

from app.dependencies import get_db, get_current_user
from app.models.movie import Movie
from app.models.user import User


router = APIRouter()

# 配置 - 使用绝对路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
BANNER_SIZE = (1920, 800)  # 轮播图尺寸
POSTER_SIZE = (600, 900)   # 海报图尺寸


def ensure_upload_dir():
    """确保上传目录存在"""
    print(f"[UPLOAD] UPLOAD_DIR: {UPLOAD_DIR}")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(os.path.join(UPLOAD_DIR, "posters"), exist_ok=True)
    os.makedirs(os.path.join(UPLOAD_DIR, "banners"), exist_ok=True)


def validate_image(file: UploadFile) -> None:
    """验证图片文件"""
    # 检查文件扩展名
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。允许的类型: {', '.join(ALLOWED_EXTENSIONS)}"
        )


def get_image_type(image_type: str) -> str:
    """获取图片类型"""
    if image_type == "banner":
        return "banners"
    elif image_type == "poster":
        return "posters"
    else:
        raise HTTPException(status_code=400, detail="无效的图片类型")


@router.post("/upload/{movie_id}")
async def upload_movie_image(
    movie_id: int,
    image_type: str = Query(..., description="图片类型: poster 或 banner"),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    上传电影图片（海报或轮播图）。

    - **movie_id**: 电影ID
    - **image_type**: 图片类型 ("poster" 或 "banner")
    - **file**: 图片文件

    返回上传后的图片URL。
    """
    print(f"[UPLOAD] Starting upload: movie_id={movie_id}, image_type={image_type}, filename={file.filename}")

    # 验证图片类型
    if image_type not in ["poster", "banner"]:
        print(f"[UPLOAD] Invalid image_type: {image_type}")
        raise HTTPException(
            status_code=400,
            detail="image_type 必须是 'poster' 或 'banner'"
        )

    # 验证文件
    validate_image(file)

    # 检查电影是否存在
    stmt = select(Movie).where(Movie.id == movie_id)
    result = await db.execute(stmt)
    movie = result.scalar_one_or_none()

    if not movie:
        print(f"[UPLOAD] Movie not found: {movie_id}")
        raise HTTPException(status_code=404, detail="电影不存在")

    print(f"[UPLOAD] Movie found: {movie.title_cn}")

    # 确保上传目录存在
    ensure_upload_dir()

    # 生成唯一文件名
    ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{movie_id}_{uuid.uuid4().hex[:8]}{ext}"

    # 根据类型选择子目录
    subdir = get_image_type(image_type)
    file_path = os.path.join(UPLOAD_DIR, subdir, unique_filename)

    print(f"[UPLOAD] Saving to: {file_path}")

    # 保存文件
    try:
        contents = await file.read()

        # 验证文件大小
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="文件太大，最大支持10MB")

        print(f"[UPLOAD] File size: {len(contents)} bytes")

        # 保存原始文件
        with open(file_path, "wb") as f:
            f.write(contents)

        print(f"[UPLOAD] File saved successfully")

        # 可选：创建缩略图/优化图片
        try:
            img = Image.open(file_path)

            # 根据类型调整尺寸
            if image_type == "banner":
                target_size = BANNER_SIZE
            else:
                target_size = POSTER_SIZE

            # 调整图片大小（保持宽高比）
            img.thumbnail(target_size, Image.Resampling.LANCZOS)

            # 保存优化后的图片
            img.save(file_path, optimize=True, quality=85)

        except Exception as e:
            print(f"图片优化失败: {e}")
            # 如果优化失败，保留原始文件

    except Exception as e:
        # 如果保存失败，删除可能创建的文件
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

    # 更新数据库
    image_url = f"/uploads/{subdir}/{unique_filename}"

    if image_type == "poster":
        movie.poster_image = image_url
    else:
        movie.banner_image = image_url

    await db.commit()
    await db.refresh(movie)

    return {
        "message": "图片上传成功",
        "movie_id": movie_id,
        "image_type": image_type,
        "url": image_url,
        "full_url": f"http://localhost:8000{image_url}"
    }


@router.get("/uploads/{subdir}/{filename}")
async def get_uploaded_image(subdir: str, filename: str):
    """
    获取上传的图片文件。
    """
    # 验证子目录
    if subdir not in ["posters", "banners"]:
        raise HTTPException(status_code=400, detail="无效的目录")

    file_path = os.path.join(UPLOAD_DIR, subdir, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    return FileResponse(file_path)


@router.post("/batch-upload/{movie_id}")
async def batch_upload_images(
    movie_id: int,
    poster: Optional[UploadFile] = File(None),
    banner: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量上传电影的海报和轮播图。

    - **movie_id**: 电影ID
    - **poster**: 海报图片文件（可选）
    - **banner**: 轮播图片文件（可选）

    至少需要提供一个图片文件。
    """
    if not poster and not banner:
        raise HTTPException(status_code=400, detail="至少需要提供一个图片文件")

    # 检查电影是否存在
    stmt = select(Movie).where(Movie.id == movie_id)
    result = await db.execute(stmt)
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    result_data = {}

    # 上传海报
    if poster:
        try:
            poster_result = await upload_movie_image(
                movie_id=movie_id,
                image_type="poster",
                file=poster,
                db=db,
                current_user=current_user
            )
            result_data["poster"] = poster_result
        except Exception as e:
            result_data["poster"] = {"error": str(e)}

    # 上传轮播图
    if banner:
        try:
            banner_result = await upload_movie_image(
                movie_id=movie_id,
                image_type="banner",
                file=banner,
                db=db,
                current_user=current_user
            )
            result_data["banner"] = banner_result
        except Exception as e:
            result_data["banner"] = {"error": str(e)}

    return result_data
