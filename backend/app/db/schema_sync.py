from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


async def ensure_rating_approval_schema(engine: AsyncEngine) -> None:
    """
    Ensure `ratings.is_approved` exists and migrate legacy prefix-based moderation data.
    Migration only runs once when the column is first added.
    """
    async with engine.begin() as conn:
        exists_result = await conn.execute(
            text(
                """
                SELECT COUNT(*)
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'ratings'
                  AND COLUMN_NAME = 'is_approved'
                """
            )
        )
        column_exists = (exists_result.scalar() or 0) > 0

        if not column_exists:
            await conn.execute(
                text(
                    """
                    ALTER TABLE ratings
                    ADD COLUMN is_approved TINYINT(1) NOT NULL DEFAULT 1
                    """
                )
            )

            # Legacy migration: only runs when column is freshly added
            await conn.execute(
                text(
                    """
                    UPDATE ratings
                    SET is_approved = 0
                    WHERE comment LIKE '[已隐藏]%'
                    """
                )
            )
            await conn.execute(
                text(
                    """
                    UPDATE ratings
                    SET is_approved = 1
                    WHERE comment LIKE '[已通过]%'
                    """
                )
            )
            await conn.execute(
                text(
                    """
                    UPDATE ratings
                    SET comment = TRIM(SUBSTRING(comment, CHAR_LENGTH('[已隐藏]') + 1))
                    WHERE comment LIKE '[已隐藏]%'
                    """
                )
            )
            await conn.execute(
                text(
                    """
                    UPDATE ratings
                    SET comment = TRIM(SUBSTRING(comment, CHAR_LENGTH('[已通过]') + 1))
                    WHERE comment LIKE '[已通过]%'
                    """
                )
            )
