"""
CSV 数据导入工具。
处理将 movies.csv 和 ratings.csv 导入 MySQL 数据库。
"""
import os
from typing import Optional
from tqdm import tqdm
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.models.rating import Rating


async def import_movies_csv(
    csv_path: str,
    session: AsyncSession,
) -> dict:
    """
    从 CSV 文件导入电影到数据库。

    参数:
        csv_path: movies.csv 文件路径
        session: 异步数据库会话

    返回:
        包含导入统计的字典
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"电影 CSV 文件未找到: {csv_path}")

    # 读取 CSV
    print(f"📖 正在从 {csv_path} 读取电影数据...")
    df = pd.read_csv(csv_path)

    print(f"📊 找到 {len(df)} 部电影待导入")

    # 导入电影
    success_count = 0
    error_count = 0

    for _, row in tqdm(df.iterrows(), total=len(df), desc="正在导入电影"):
        try:
            # 保留 CSV 中的原始 movieId（从 0 开始）
            movie = Movie(
                id=int(row["movieId"]),
                title_en=str(row["title"]) if pd.notna(row["title"]) else None,
                title_cn=str(row["title_cn"]) if pd.notna(row["title_cn"]) else None,
                avg_rating=0.0,
            )
            session.add(movie)
            success_count += 1
        except Exception as e:
            print(f"⚠️  导入电影 {row.get('movieId')} 时出错: {e}")
            error_count += 1

    # 提交
    await session.commit()

    result = {
        "total": len(df),
        "success": success_count,
        "error": error_count,
    }

    print(f"✅ 电影导入完成: 成功 {success_count} 部，失败 {error_count} 部")
    return result


async def import_ratings_csv(
    csv_path: str,
    session: AsyncSession,
    batch_size: int = 10000,
) -> dict:
    """
    从 CSV 文件导入评分到数据库。
    使用分块读取处理大文件（200万+ 记录）。

    参数:
        csv_path: ratings.csv 文件路径
        session: 异步数据库会话
        batch_size: 每批处理的记录数

    返回:
        包含导入统计的字典
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"评分 CSV 文件未找到: {csv_path}")

    print(f"📖 正在从 {csv_path} 读取评分数据...")

    # 获取总行数用于进度条
    with open(csv_path, "r", encoding="utf-8") as f:
        total_lines = sum(1 for _ in f) - 1  # 排除标题行

    print(f"📊 找到约 {total_lines:,} 条评分待导入")

    success_count = 0
    error_count = 0

    # 分块处理 CSV
    chunk_iterator = pd.read_csv(
        csv_path,
        chunksize=batch_size,
        dtype={
            "userId": "int64",
            "movieId": "int64",
            "rating": "float64",
            "timestamp": "int64",
        },
    )

    with tqdm(total=total_lines, desc="正在导入评分", unit="条记录") as pbar:
        for chunk_num, chunk in enumerate(chunk_iterator):
            batch_ratings = []

            for _, row in chunk.iterrows():
                try:
                    # 处理 NaN 值
                    comment = str(row["comment"]) if pd.notna(row["comment"]) else ""
                    like_count = (
                        int(row["like"])
                        if pd.notna(row["like"]) and row["like"] != ""
                        else 0
                    )

                    rating = Rating(
                        user_id=int(row["userId"]),
                        movie_id=int(row["movieId"]),
                        rating=float(row["rating"]),
                        comment=comment,
                        like_count=like_count,
                        timestamp=int(row["timestamp"]) if pd.notna(row["timestamp"]) else None,
                    )
                    batch_ratings.append(rating)
                    success_count += 1

                except Exception as e:
                    error_count += 1
                    if error_count <= 10:  # 只打印前 10 个错误
                        print(f"⚠️  导入评分时出错: {e}")

            # 批量插入
            if batch_ratings:
                try:
                    session.add_all(batch_ratings)
                    await session.commit()
                except Exception as e:
                    print(f"⚠️  批次 {chunk_num} 提交失败: {e}")
                    await session.rollback()
                    raise

            pbar.update(len(chunk))

    result = {
        "total": success_count + error_count,
        "success": success_count,
        "error": error_count,
    }

    print(f"✅ 评分导入完成: 成功 {success_count:,} 条，失败 {error_count:,} 条")
    return result


async def update_movie_avg_ratings(session: AsyncSession) -> dict:
    """
    根据评分数据更新所有电影的平均评分。

    参数:
        session: 异步数据库会话

    返回:
        包含更新统计的字典
    """
    from sqlalchemy import select, func, update

    print("🔄 正在更新电影平均评分...")

    # 计算每部电影的平均评分
    stmt = (
        select(Rating.movie_id, func.avg(Rating.rating).label("avg_rating"))
        .group_by(Rating.movie_id)
    )

    result = await session.execute(stmt)
    movie_ratings = result.all()

    updated_count = 0

    for movie_id, avg_rating in tqdm(movie_ratings, desc="正在更新电影"):
        # 更新电影
        update_stmt = (
            update(Movie)
            .where(Movie.id == movie_id)
            .values(avg_rating=round(float(avg_rating), 2))
        )
        await session.execute(update_stmt)
        updated_count += 1

    await session.commit()

    print(f"✅ 已更新 {updated_count} 部电影的平均评分")
    return {"updated": updated_count}
