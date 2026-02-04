import os
import re
import pandas as pd
from sqlalchemy import create_engine
from surprise import Dataset, Reader, SVD, dump
from surprise.model_selection import GridSearchCV

from app.config import settings
from app.core.recommendation import recommendation_engine

async def train_model():
    """
    定时训练 SVD 推荐模型的任务函数。
    1. 从数据库读取最新的评分和电影数据
    2. 执行数据清洗（国产电影过滤、移除特定ID）
    3. 训练 SVD 模型
    4. 保存模型并通知引擎重载
    """
    print("开始执行每日模型训练任务...")

    try:
        # 1. 准备数据库连接 (同步)
        # settings.database_url 是 async 的 (mysql+aiomysql://...)
        # 我们需要将其转换为 sync 的 (mysql+pymysql://...)
        db_url = settings.database_url.replace("mysql+aiomysql", "mysql+pymysql")
        engine = create_engine(db_url)

        # 2. 读取数据
        print("正在从数据库读取数据...")
        query_movies = "SELECT * FROM movies"
        query_ratings = "SELECT * FROM ratings"

        df_movies = pd.read_sql(query_movies, engine)
        df_ratings = pd.read_sql(query_ratings, engine)
        
        print(f"原始数据量: 电影 {len(df_movies)}, 评分 {len(df_ratings)}")

        # 3. 数据清洗与预处理
        # 3.1 确保 ID 列类型一致
        # 注意：数据库中的 ID 已经是最终使用的 ID，不需要像 notebook 那样 +1
        # 但我们需要移除 notebook 中指定的那些 ID (27, 29, 30) 如果它们存在
        # 原 notebook 逻辑是: raw 26, 28, 29 -> +1 -> 27, 29, 30
        # 假设数据库中的数据已经是清洗后的状态，或者是原始状态？
        # 通常生产环境的数据库存的是"业务数据"。
        # 如果我们每次都从 DB 读，我们应该应用同样的过滤逻辑。
        
        # 过滤特定 ID (27, 29, 30) - 对应之前的 26, 28, 29 + 1
        ids_to_remove = [27, 29, 30]
        df_movies = df_movies[~df_movies['id'].isin(ids_to_remove)]
        
        # 3.2 国产电影过滤
        def is_domestic(director):
            if pd.isna(director):
                return False
            return bool(re.search(r'[\u4e00-\u9fa5]', director))

        if 'director' in df_movies.columns:
            domestic_movies = df_movies[df_movies['director'].apply(is_domestic)].copy()
            domestic_movie_ids = set(domestic_movies['id'].unique())
            print(f"国产电影过滤后数量: {len(domestic_movies)}")
        else:
            print("警告: 缺少 director 列，跳过国产电影过滤")
            domestic_movie_ids = set(df_movies['id'].unique())

        # 3.3 过滤评分
        df_ratings_filtered = df_ratings[df_ratings['movie_id'].isin(domestic_movie_ids)].copy()
        print(f"过滤后评分数量: {len(df_ratings_filtered)}")

        if len(df_ratings_filtered) == 0:
            print("警告: 过滤后没有评分数据，跳过训练")
            return

        # 4. 准备训练数据
        # Surprise 需要: userId, movieId, rating
        # 数据库列名可能为: user_id, movie_id, score 或 rating
        # 假设 Rating 模型字段为 user_id, movie_id, score
        # 让我们检查一下 Rating 模型或通过 read_sql 的结果
        # 为了稳健性，这里做列名映射
        
        # 假设 df_ratings 列名为: id, user_id, movie_id, score, ...
        # 我们需要 user_id, movie_id, score
        # 如果列名不同，需要调整。根据之前的 schema，应该是 score。
        if 'score' in df_ratings_filtered.columns:
             df_model = df_ratings_filtered[['user_id', 'movie_id', 'score']].dropna()
             df_model.columns = ['userId', 'movieId', 'rating']
        elif 'rating' in df_ratings_filtered.columns:
             df_model = df_ratings_filtered[['user_id', 'movie_id', 'rating']].dropna()
             df_model.columns = ['userId', 'movieId', 'rating']
        else:
             print("错误: 无法找到评分列 (score 或 rating)")
             return

        # 转换为字符串 ID
        df_model['userId'] = df_model['userId'].astype(str)
        df_model['movieId'] = df_model['movieId'].astype(str)

        # 5. 模型训练
        print("开始训练模型...")
        # 使用全量数据训练
        reader = Reader(rating_scale=(0.5, 5))
        data = Dataset.load_from_df(df_model[['userId', 'movieId', 'rating']], reader)
        trainset = data.build_full_trainset()

        # 使用固定参数（或之前调优的最佳参数）
        # 这里使用 notebook 中调优后的经验参数，或者默认参数
        algo = SVD(n_factors=100, n_epochs=30, lr_all=0.005, reg_all=0.1)
        algo.fit(trainset)
        print("模型训练完成")

        # 6. 保存模型
        model_dir = os.path.dirname(settings.svd_model_path)
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
            
        dump.dump(settings.svd_model_path, algo=algo)
        print(f"模型已保存至: {settings.svd_model_path}")

        # 7. 重载模型
        await recommendation_engine.reload_model()
        print("推荐引擎模型已重载")

    except Exception as e:
        print(f"模型训练任务失败: {e}")
        import traceback
        traceback.print_exc()
