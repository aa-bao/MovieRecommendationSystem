"""
鎺ㄨ崘鏈嶅姟灞傘€?

鍗忚皟鎺ㄨ崘閫昏緫銆?
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.recommendation import (
    recommendation_engine,
    stacking_recommendation_engine,
    xgboost_recommendation_engine,
    lightgbm_recommendation_engine,
    catboost_recommendation_engine  # 寮曞叆鎵€鏈夋敮鎸佺殑鎺ㄨ崘寮曟搸
)
from app.crud import movie_crud
from app.models.user import User
from app.schemas.recommendation import RecommendationResponse


class RecommendationService:
    """
    鎺ㄨ崘涓氬姟閫昏緫鏈嶅姟銆?

    鑱岃矗锛?
    1. 鍗忚皟涓嶅悓鎺ㄨ崘绛栫暐鐨勪紭鍏堢骇
    2. 澶勭悊瀹炴椂鎺ㄨ崘鍜屽洖閫€鏈哄埗
    3. 涓哄尶鍚嶇敤鎴锋彁渚涚儹闂ㄧ數褰辨帹鑽?
    """

    async def get_recommendations(
        self,
        db: AsyncSession,
        *,
        user: Optional[User],
        n: int = 10
    ) -> List[RecommendationResponse]:
        """
        鑾峰彇涓€у寲鎺ㄨ崘銆?

        鎺ㄨ崘绛栫暐浼樺厛绾э細
        1. 宸茶璇佺敤鎴凤細
           a. 灏濊瘯浣跨敤鏁堟灉鏈€濂界殑Stacking闆嗘垚妯″瀷杩涜鎺ㄨ崘
           b. Stacking妯″瀷澶辫触锛屽洖閫€鍒扮儹闂ㄦ帹鑽?
        2. 鍖垮悕鐢ㄦ埛锛氱洿鎺ヨ繑鍥炵儹闂ㄧ數褰?

        Args:
            db: 鏁版嵁搴撲細璇?
            user: 褰撳墠鐢ㄦ埛锛堝彲鑳戒负 None锛?
            n: 鎺ㄨ崘鏁伴噺

        Returns:
            鎺ㄨ崘鍝嶅簲鍒楄〃
        """
        # 鍖垮悕鐢ㄦ埛锛氳繑鍥炵儹闂ㄧ數褰?
        if user is None:
            return await self._get_popular_movies(db, n=n)

        # 宸茶璇佺敤鎴凤細灏濊瘯Stacking妯″瀷 鈫?鐑棬
        return await self._get_authenticated_user_recommendations(
            db, user_id=user.id, n=n
        )

    async def get_popular_movies(
        self,
        db: AsyncSession,
        *,
        n: int = 10
    ) -> List[RecommendationResponse]:
        """
        鑾峰彇鐑棬鐢靛奖鎺ㄨ崘锛堝喎鍚姩鍥為€€锛夈€?

        Args:
            db: 鏁版嵁搴撲細璇?
            n: 杩斿洖鏁伴噺

        Returns:
            鎺ㄨ崘鍝嶅簲鍒楄〃
        """
        return await stacking_recommendation_engine.get_popular_movies(db, limit=n)

    async def _get_authenticated_user_recommendations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        n: int
    ) -> List[RecommendationResponse]:
        """
        鑾峰彇宸茶璇佺敤鎴风殑鎺ㄨ崘锛堝唴閮ㄦ柟娉曪級銆?

        瀹炵幇鍥為€€绛栫暐锛?
        1. 浣跨敤鏁堟灉鏈€濂界殑Stacking闆嗘垚妯″瀷杩涜瀹炴椂棰勬祴
        2. Stacking妯″瀷澶辫触锛屽洖閫€鍒扮儹闂ㄧ數褰?

        Args:
            db: 鏁版嵁搴撲細璇?
            user_id: 鐢ㄦ埛 ID
            n: 鎺ㄨ崘鏁伴噺

        Returns:
            鎺ㄨ崘鍝嶅簲鍒楄〃
        """
        # 灏濊瘯浣跨敤Stacking闆嗘垚妯″瀷杩涜瀹炴椂棰勬祴锛堟晥鏋滄渶濂界殑妯″瀷锛?
        try:
            real_time = await stacking_recommendation_engine.get_recommendations(
                db, user_id=user_id, n=n
            )
            if real_time:
                return real_time
        except Exception as e:
            print(f"Stacking妯″瀷鎺ㄨ崘澶辫触: {e}")
            # Stacking妯″瀷澶辫触锛屽洖閫€鍒扮儹闂?
            pass

        # 鏈€缁堝洖閫€锛氱儹闂ㄦ帹鑽?
        return await self._get_popular_movies(db, n=n)

    async def _get_popular_movies(
        self,
        db: AsyncSession,
        *,
        n: int
    ) -> List[RecommendationResponse]:
        """
        鍐呴儴鏂规硶锛氳幏鍙栫儹闂ㄧ數褰便€?

        Args:
            db: 鏁版嵁搴撲細璇?
            n: 杩斿洖鏁伴噺

        Returns:
            鎺ㄨ崘鍝嶅簲鍒楄〃
        """
        movies = await movie_crud.get_popular(db, limit=n)

        recommendations = []
        for movie in movies:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=None,
                reason="Popular movie based on global rating",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
                actors=movie.actors,
            )
            recommendations.append(rec)

        return recommendations


# 鍗曚緥瀹炰緥
recommendation_service = RecommendationService()
