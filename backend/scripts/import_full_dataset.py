"""
全量导入电影推荐系统基础数据：movies/users/ratings/comment_likes/user_histories。

1. 保留管理员账号 id=1（若存在且 is_admin=True），其它用户清空后重建
2. users.password 统一使用传入密文（默认可由参数覆盖）
3. users.create_time 分散在 2026-03 的 30 天内（可复现）
4. ratings 全量导入，like -> like_count，comment 为空时置空串
5. comment_likes 根据 ratings.like_count 伪随机生成点赞明细
6. user_histories 根据 ratings 生成 browse/watch 两类行为
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import os
import random
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, List, Sequence

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.ext.asyncio import AsyncSession

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

# 兼容：部分环境未配置 JWT_SECRET_KEY，导入 app.config 时会报错。
# 仅在未设置时提供默认值，不会覆盖 .env 中的真实配置。
os.environ.setdefault("JWT_SECRET_KEY", "temp-import-script-secret-key-2026-04-02")

from app.db.session import async_session_factory  # noqa: E402
from app.db.base import engine  # noqa: E402
from app.models.comment_like import CommentLike  # noqa: E402
from app.models.movie import Movie  # noqa: E402
from app.models.rating import Rating  # noqa: E402
from app.models.user import User  # noqa: E402
from app.models.user_history import UserHistory  # noqa: E402

DEFAULT_PASSWORD_HASH = "$2b$12$kwUScBHWXPqa15QEDU2juOQ9YSSWovKZAm/X1FARwyrGv3LUBGMHe"


@dataclass
class ImportStats:
    movies: int = 0
    users: int = 0
    ratings: int = 0
    comment_likes: int = 0
    user_histories: int = 0
    skipped_ratings_missing_movie: int = 0


class ProgressLogger:
    """轻量进度日志工具，不依赖第三方库。"""

    def __init__(self, stage: str, every: int = 50000) -> None:
        self.stage = stage
        self.every = every
        self.count = 0

    def tick(self, n: int = 1) -> None:
        self.count += n
        if self.count % self.every == 0:
            print(f"[{self.stage}] 已处理 {self.count:,} 条...")

    def flush(self, suffix: str = "完成") -> None:
        print(f"[{self.stage}] {suffix}，累计 {self.count:,} 条。")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="全量导入 movies/users/ratings/comment_likes/user_histories")
    parser.add_argument(
        "--movies-csv",
        type=Path,
        default=PROJECT_ROOT / "dataAndModel" / "data" / "raw" / "movies_zh.csv",
        help="movies_zh.csv 路径",
    )
    parser.add_argument(
        "--ratings-csv",
        type=Path,
        default=PROJECT_ROOT / "dataAndModel" / "data" / "raw" / "ratings_zh.csv",
        help="ratings_zh.csv 路径",
    )
    parser.add_argument("--batch-size", type=int, default=5000, help="批量写入大小")
    parser.add_argument("--seed", type=int, default=20260402, help="随机种子（影响点赞和时间分布）")
    parser.add_argument(
        "--password-hash",
        type=str,
        default=DEFAULT_PASSWORD_HASH,
        help="导入用户统一密码哈希",
    )
    parser.add_argument(
        "--keep-admin-id",
        type=int,
        default=1,
        help="保留管理员用户ID（默认1）",
    )
    parser.add_argument(
        "--no-browse-history",
        action="store_true",
        help="只生成 watch 行为，不生成 browse 行为",
    )
    parser.add_argument(
        "--force-reimport",
        action="store_true",
        help="强制清空并重导（默认：若检测到已有数据则跳过导入）",
    )
    return parser.parse_args()


def chunked(seq: Sequence[dict], size: int) -> Iterable[Sequence[dict]]:
    for i in range(0, len(seq), size):
        yield seq[i : i + size]


def safe_int(value: str | None, default: int = 0) -> int:
    try:
        if value is None:
            return default
        v = str(value).strip()
        if not v:
            return default
        return int(float(v))
    except Exception:
        return default


def safe_float(value: str | None, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        v = str(value).strip()
        if not v:
            return default
        return float(v)
    except Exception:
        return default


def distributed_march_time(user_id: int, seed: int) -> datetime:
    base = datetime(2026, 3, 1, 0, 0, 0)
    rng = random.Random(seed + user_id * 10007)
    offset_seconds = rng.randint(0, 30 * 24 * 3600 - 1)
    return base + timedelta(seconds=offset_seconds)


def parse_rating_timestamp(ts_raw: str | None, seed: int, key: int) -> datetime:
    ts = safe_int(ts_raw, default=0)
    if ts > 0:
        try:
            return datetime.utcfromtimestamp(ts)
        except Exception:
            pass
    base = datetime(2026, 3, 1, 0, 0, 0)
    rng = random.Random(seed + key * 97)
    return base + timedelta(seconds=rng.randint(0, 30 * 24 * 3600 - 1))


async def cleanup_tables(session: AsyncSession, keep_admin_id: int) -> None:
    await session.execute(delete(CommentLike))
    await session.execute(delete(UserHistory))
    await session.execute(delete(Rating))
    await session.execute(delete(User).where(User.id != keep_admin_id))
    await session.commit()


async def import_movies(session: AsyncSession, movies_csv: Path, batch_size: int, stats: ImportStats) -> set[int]:
    movie_ids: set[int] = set()
    rows: List[dict] = []
    progress = ProgressLogger("movies-csv读取", every=20000)

    with movies_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            progress.tick()
            movie_id = safe_int(raw.get("id"))
            if movie_id <= 0:
                continue

            movie_ids.add(movie_id)
            row = {
                "id": movie_id,
                "title_cn": (raw.get("title_cn") or "").strip() or None,
                "title_en": (raw.get("title_en") or "").strip() or None,
                "director": (raw.get("director") or "").strip() or None,
                "writer": (raw.get("writer") or "").strip() or None,
                "actors": (raw.get("actors") or "").strip() or None,
                "description": (raw.get("description") or "").strip() or None,
                "release_year": safe_int(raw.get("release_year"), default=0) or None,
                "genres": (raw.get("genres") or "").strip() or None,
                "country": (raw.get("country") or "").strip() or None,
                "language": (raw.get("language") or "").strip() or None,
                "duration": safe_int(raw.get("duration"), default=0) or None,
            }
            rows.append(row)
    progress.flush("读取完成")

    if not rows:
        return movie_ids

    table = Movie.__table__
    stmt = mysql_insert(table)
    upsert = stmt.on_duplicate_key_update(
        title_cn=stmt.inserted.title_cn,
        title_en=stmt.inserted.title_en,
        director=stmt.inserted.director,
        writer=stmt.inserted.writer,
        actors=stmt.inserted.actors,
        description=stmt.inserted.description,
        release_year=stmt.inserted.release_year,
        genres=stmt.inserted.genres,
        country=stmt.inserted.country,
        language=stmt.inserted.language,
        duration=stmt.inserted.duration,
    )

    written = 0
    for part in chunked(rows, batch_size):
        await session.execute(upsert, list(part))
        written += len(part)
        print(f"[movies-upsert] 已写入 {written:,}/{len(rows):,}")
    await session.commit()
    stats.movies = len(rows)
    print(f"[movies-upsert] 提交完成，总计 {stats.movies:,} 条。")
    return movie_ids


def collect_user_ids(ratings_csv: Path) -> set[int]:
    user_ids: set[int] = set()
    progress = ProgressLogger("ratings-csv扫描用户", every=100000)
    with ratings_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            progress.tick()
            user_id = safe_int(raw.get("userId"))
            if user_id > 0:
                user_ids.add(user_id)
    progress.flush("扫描完成")
    print(f"[users] 去重后用户数: {len(user_ids):,}")
    return user_ids


async def import_users(
    session: AsyncSession,
    user_ids: set[int],
    keep_admin_id: int,
    password_hash: str,
    seed: int,
    batch_size: int,
    stats: ImportStats,
) -> list[int]:
    existing_admin = await session.scalar(
        select(User.id).where(User.id == keep_admin_id, User.is_admin.is_(True))
    )
    if not existing_admin:
        print(f"[WARN] 未找到 id={keep_admin_id} 的管理员账号，将继续导入用户，但不会自动创建管理员。")

    rows: List[dict] = []
    all_user_ids = sorted(user_ids)
    for uid in all_user_ids:
        if uid == keep_admin_id and existing_admin:
            continue
        rows.append(
            {
                "id": uid,
                "username": f"user_{uid}",
                "password": password_hash,
                "is_admin": False,
                "is_active": True,
                "create_time": distributed_march_time(uid, seed),
            }
        )

    if rows:
        table = User.__table__
        stmt = mysql_insert(table)
        upsert = stmt.on_duplicate_key_update(
            username=stmt.inserted.username,
            password=stmt.inserted.password,
            is_admin=stmt.inserted.is_admin,
            is_active=stmt.inserted.is_active,
            create_time=stmt.inserted.create_time,
        )
        written = 0
        for part in chunked(rows, batch_size):
            await session.execute(upsert, list(part))
            written += len(part)
            print(f"[users-upsert] 已写入 {written:,}/{len(rows):,}")
        await session.commit()
        print(f"[users-upsert] 提交完成，总计写入 {len(rows):,} 条普通用户。")

    stats.users = len(rows) + (1 if existing_admin else 0)
    return all_user_ids


async def import_ratings(
    session: AsyncSession,
    ratings_csv: Path,
    movie_ids: set[int],
    batch_size: int,
    stats: ImportStats,
) -> None:
    table = Rating.__table__
    stmt = mysql_insert(table)
    upsert = stmt.on_duplicate_key_update(
        user_id=stmt.inserted.user_id,
        movie_id=stmt.inserted.movie_id,
        rating=stmt.inserted.rating,
        comment=stmt.inserted.comment,
        is_approved=stmt.inserted.is_approved,
        like_count=stmt.inserted.like_count,
        timestamp=stmt.inserted.timestamp,
    )

    buffer: List[dict] = []
    imported = 0
    progress = ProgressLogger("ratings-csv读取", every=100000)

    with ratings_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            progress.tick()
            rating_id = safe_int(raw.get("id"))
            user_id = safe_int(raw.get("userId"))
            movie_id = safe_int(raw.get("movieId"))
            if rating_id <= 0 or user_id <= 0 or movie_id <= 0:
                continue
            if movie_id not in movie_ids:
                stats.skipped_ratings_missing_movie += 1
                continue

            score = safe_float(raw.get("rating"), default=0.0)
            score = max(0.0, min(5.0, score))

            like_count = max(0, safe_int(raw.get("like"), default=0))
            comment = raw.get("comment")
            comment_text = (comment or "").strip()

            buffer.append(
                {
                    "id": rating_id,
                    "user_id": user_id,
                    "movie_id": movie_id,
                    "rating": score,
                    "comment": comment_text,
                    "is_approved": True,
                    "like_count": like_count,
                    "timestamp": safe_int(raw.get("timestamp"), default=0) or None,
                }
            )

            if len(buffer) >= batch_size:
                await session.execute(upsert, buffer)
                imported += len(buffer)
                print(f"[ratings-upsert] 已写入 {imported:,} 条...")
                buffer.clear()

    if buffer:
        await session.execute(upsert, buffer)
        imported += len(buffer)
        print(f"[ratings-upsert] 已写入 {imported:,} 条...")

    await session.commit()
    stats.ratings = imported
    progress.flush("读取完成")
    print(f"[ratings-upsert] 提交完成，总计 {stats.ratings:,} 条。")


async def import_comment_likes_and_histories(
    session: AsyncSession,
    all_user_ids: list[int],
    seed: int,
    batch_size: int,
    generate_browse: bool,
    stats: ImportStats,
) -> None:
    like_rows: List[dict] = []
    history_rows: List[dict] = []

    watch_pairs: set[tuple[int, int]] = set()
    browse_pairs: set[tuple[int, int]] = set()

    like_total = 0
    history_total = 0
    progress = ProgressLogger("生成点赞/行为", every=100000)

    result = await session.stream(
        select(Rating.id, Rating.user_id, Rating.movie_id, Rating.like_count, Rating.timestamp)
    )

    async for rating_id, author_id, movie_id, like_count, ts in result:
        progress.tick()
        watch_key = (author_id, movie_id)
        watch_time = parse_rating_timestamp(str(ts) if ts is not None else None, seed, rating_id)

        if generate_browse and watch_key not in browse_pairs:
            browse_rng = random.Random(seed + rating_id * 17)
            browse_time = watch_time - timedelta(minutes=browse_rng.randint(5, 180))
            history_rows.append(
                {
                    "user_id": author_id,
                    "movie_id": movie_id,
                    "behavior_type": "browse",
                    "create_time": browse_time,
                }
            )
            browse_pairs.add(watch_key)

        if watch_key not in watch_pairs:
            history_rows.append(
                {
                    "user_id": author_id,
                    "movie_id": movie_id,
                    "behavior_type": "watch",
                    "create_time": watch_time,
                }
            )
            watch_pairs.add(watch_key)

        if like_count and like_count > 0 and all_user_ids:
            candidates = [uid for uid in all_user_ids if uid != author_id]
            if candidates:
                k = min(like_count, len(candidates))
                rng = random.Random(seed + rating_id * 1000003)
                picked = rng.sample(candidates, k)
                for liker_id in picked:
                    like_rows.append({"user_id": liker_id, "rating_id": rating_id})

        if len(like_rows) >= batch_size:
            await session.execute(mysql_insert(CommentLike.__table__), like_rows)
            like_total += len(like_rows)
            print(f"[comment_likes] 已写入 {like_total:,} 条...")
            like_rows.clear()

        if len(history_rows) >= batch_size:
            await session.execute(mysql_insert(UserHistory.__table__), history_rows)
            history_total += len(history_rows)
            print(f"[user_histories] 已写入 {history_total:,} 条...")
            history_rows.clear()

    if like_rows:
        await session.execute(mysql_insert(CommentLike.__table__), like_rows)
        like_total += len(like_rows)
        print(f"[comment_likes] 已写入 {like_total:,} 条...")

    if history_rows:
        await session.execute(mysql_insert(UserHistory.__table__), history_rows)
        history_total += len(history_rows)
        print(f"[user_histories] 已写入 {history_total:,} 条...")

    await session.commit()
    stats.comment_likes = like_total
    stats.user_histories = history_total
    progress.flush("生成完成")
    print(f"[comment_likes] 提交完成，总计 {stats.comment_likes:,} 条。")
    print(f"[user_histories] 提交完成，总计 {stats.user_histories:,} 条。")


async def validate_user_id_mapping(session: AsyncSession) -> None:
    """校验 ratings.user_id 与 users.id 的映射完整性。"""
    total_users = await session.scalar(select(func.count()).select_from(User)) or 0
    total_distinct_rating_users = await session.scalar(
        select(func.count(func.distinct(Rating.user_id)))
    ) or 0

    missing_users = await session.scalar(
        select(func.count())
        .select_from(Rating)
        .outerjoin(User, Rating.user_id == User.id)
        .where(User.id.is_(None))
    ) or 0

    min_uid, max_uid = (
        await session.execute(select(func.min(User.id), func.max(User.id)))
    ).one()

    print("[校验] users 总数:", f"{total_users:,}")
    print("[校验] ratings 去重 user_id 数:", f"{total_distinct_rating_users:,}")
    print("[校验] ratings 中缺失映射用户数:", f"{missing_users:,}")
    print("[校验] users.id 范围:", f"{min_uid} ~ {max_uid}")


async def get_existing_counts(session: AsyncSession, keep_admin_id: int) -> dict[str, int]:
    """读取关键表当前数据量，用于决定是否跳过导入。"""
    movies_count = await session.scalar(select(func.count()).select_from(Movie)) or 0
    ratings_count = await session.scalar(select(func.count()).select_from(Rating)) or 0
    comment_likes_count = await session.scalar(select(func.count()).select_from(CommentLike)) or 0
    histories_count = await session.scalar(select(func.count()).select_from(UserHistory)) or 0
    users_non_admin_count = (
        await session.scalar(select(func.count()).select_from(User).where(User.id != keep_admin_id)) or 0
    )
    return {
        "movies": movies_count,
        "ratings": ratings_count,
        "comment_likes": comment_likes_count,
        "user_histories": histories_count,
        "users_non_admin": users_non_admin_count,
    }


async def main_async(args: argparse.Namespace) -> None:
    movies_csv = args.movies_csv.resolve()
    ratings_csv = args.ratings_csv.resolve()

    if not movies_csv.exists():
        raise FileNotFoundError(f"movies csv 不存在: {movies_csv}")
    if not ratings_csv.exists():
        raise FileNotFoundError(f"ratings csv 不存在: {ratings_csv}")

    stats = ImportStats()

    try:
        async with async_session_factory() as session:
            existing = await get_existing_counts(session, args.keep_admin_id)
            print(
                "[预检] 现有数据量:",
                f"movies={existing['movies']:,}, "
                f"users_non_admin={existing['users_non_admin']:,}, "
                f"ratings={existing['ratings']:,}, "
                f"comment_likes={existing['comment_likes']:,}, "
                f"user_histories={existing['user_histories']:,}",
            )

            if existing["ratings"] > 0 and not args.force_reimport:
                print("[跳过] 检测到 ratings 已有数据，默认不重复导入。")
                print("[提示] 若需重导，请加参数 --force-reimport")
                print("[1/1] 执行一致性校验...")
                await validate_user_id_mapping(session)
                return

            if args.force_reimport:
                print("[1/6] 强制重导：清空目标表并保留管理员账号...")
                await cleanup_tables(session, args.keep_admin_id)
            else:
                print("[1/6] 增量导入模式：不清空已有数据，仅补齐缺失数据...")

            print("[2/6] 导入 movies...")
            movie_ids = await import_movies(session, movies_csv, args.batch_size, stats)

            print("[3/6] 解析 ratings 获取全量用户ID...")
            user_ids = collect_user_ids(ratings_csv)

            print("[4/6] 导入 users...")
            all_user_ids = await import_users(
                session,
                user_ids=user_ids,
                keep_admin_id=args.keep_admin_id,
                password_hash=args.password_hash,
                seed=args.seed,
                batch_size=args.batch_size,
                stats=stats,
            )

            print("[5/6] 导入 ratings...")
            await import_ratings(session, ratings_csv, movie_ids, args.batch_size, stats)

            if existing["comment_likes"] > 0 or existing["user_histories"] > 0:
                print("[6/6] 检测到 comment_likes 或 user_histories 已有数据，跳过该阶段避免重复写入。")
                stats.comment_likes = existing["comment_likes"]
                stats.user_histories = existing["user_histories"]
            else:
                print("[6/6] 生成并导入 comment_likes + user_histories...")
                await import_comment_likes_and_histories(
                    session,
                    all_user_ids=all_user_ids,
                    seed=args.seed,
                    batch_size=args.batch_size,
                    generate_browse=not args.no_browse_history,
                    stats=stats,
                )

            print("[7/7] 校验用户ID映射...")
            await validate_user_id_mapping(session)

        print("\n导入完成：")
        print(f"- movies: {stats.movies}")
        print(f"- users(含保留管理员): {stats.users}")
        print(f"- ratings: {stats.ratings}")
        print(f"- comment_likes: {stats.comment_likes}")
        print(f"- user_histories: {stats.user_histories}")
        print(f"- skipped_ratings_missing_movie: {stats.skipped_ratings_missing_movie}")
    finally:
        await engine.dispose()


def main() -> None:
    args = parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
