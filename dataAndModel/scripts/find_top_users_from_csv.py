"""
从训练数据CSV文件中查找最活跃的 Top10 用户
支持多种排序方式
"""
import os
import sys
import pandas as pd
from collections import Counter

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def analyze_users_from_csv(csv_path: str, top_n: int = 10, sort_by: str = 'count'):
    """
    从CSV文件分析用户

    Args:
        csv_path: CSV文件路径
        top_n: 显示Top N用户
        sort_by: 排序方式 ('count'=评分数量, 'avg'=平均评分)
    """
    print(f"正在读取文件: {csv_path}")
    print(f"文件大小: {os.path.getsize(csv_path) / 1024 / 1024:.2f} MB")
    print()

    # 读取CSV文件
    df = pd.read_csv(csv_path)

    print(f"数据加载完成！")
    print(f"总行数: {len(df):,}")
    print(f"列数: {len(df.columns)}")
    print(f"列名: {list(df.columns)}")
    print()

    # 查找用户ID和评分列
    user_col = None
    rating_col = None

    for col in df.columns:
        col_lower = col.lower()
        if 'user' in col_lower and 'id' in col_lower:
            user_col = col
        elif col_lower == 'rating':
            rating_col = col

    if user_col is None:
        # 尝试其他可能的列名
        for col in df.columns:
            if df[col].dtype == 'int64' or df[col].dtype == 'int32':
                unique_count = df[col].nunique()
                if unique_count > 100 and unique_count < 10000:  # 假设用户数在这个范围
                    user_col = col
                    print(f"自动检测用户列: {col}")
                    break

    if user_col is None:
        print("错误：无法找到用户ID列")
        print(f"可用列: {list(df.columns)}")
        return

    # 统计用户信息
    print(f"{'='*80}")
    print(f"用户统计信息")
    print(f"{'='*80}\n")

    total_users = df[user_col].nunique()
    total_ratings = len(df)
    avg_ratings_per_user = total_ratings / total_users if total_users > 0 else 0

    print(f"总用户数: {total_users:,}")
    print(f"总评分数: {total_ratings:,}")
    print(f"平均每用户评分数: {avg_ratings_per_user:.2f}")
    print()

    # 如果有评分列，计算评分统计
    if rating_col and rating_col in df.columns:
        global_avg_rating = df[rating_col].mean()
        print(f"全局平均评分: {global_avg_rating:.2f}")

        # 评分分布
        print(f"\n{'='*80}")
        print(f"评分分布")
        print(f"{'='*80}\n")
        rating_dist = df[rating_col].value_counts().sort_index()
        print(f"{'评分':<10} {'数量':>15} {'占比':>10}")
        print(f"{'-'*40}")
        for rating, count in rating_dist.items():
            percentage = (count / total_ratings * 100)
            print(f"{rating:<10} {count:>15} {percentage:>9.2f}%")
        print()

    # 按用户统计
    print(f"{'='*80}")
    print(f"Top {top_n} 用户统计")
    print(f"{'='*80}\n")

    if rating_col and rating_col in df.columns:
        # 有评分列，统计更多信息
        user_stats = df.groupby(user_col).agg({
            rating_col: ['count', 'mean', 'std', 'min', 'max']
        }).reset_index()
        user_stats.columns = ['user_id', 'rating_count', 'avg_rating', 'std_rating', 'min_rating', 'max_rating']

        # 排序
        if sort_by == 'count':
            user_stats = user_stats.sort_values('rating_count', ascending=False)
        elif sort_by == 'avg':
            user_stats = user_stats.sort_values('avg_rating', ascending=False)

        top_users = user_stats.head(top_n)

        for i, row in enumerate(top_users.itertuples(), 1):
            print(f"{i}. 用户ID: {int(row.user_id)}")
            print(f"   评分数量: {int(row.rating_count):,}")
            print(f"   平均评分: {row.avg_rating:.2f}")
            if pd.notna(row.std_rating):
                print(f"   评分标准差: {row.std_rating:.2f}")
            print(f"   评分范围: {row.min_rating} - {row.max_rating}")
            print()

        # 输出用户ID列表
        print(f"{'='*80}")
        print(f"Top {top_n} 用户ID列表（逗号分隔）")
        print(f"{'='*80}\n")
        user_ids = top_users['user_id'].astype(int).astype(str).tolist()
        print(",".join(user_ids))
        print()

    else:
        # 没有评分列，只统计数量
        user_counts = df[user_col].value_counts().head(top_n)

        for i, (user_id, count) in enumerate(user_counts.items(), 1):
            print(f"{i}. 用户ID: {user_id}, 评分数量: {count:,}")
            print()

        # 输出用户ID列表
        print(f"{'='*80}")
        print(f"Top {top_n} 用户ID列表（逗号分隔）")
        print(f"{'='*80}\n")
        user_ids = user_counts.index.astype(str).tolist()
        print(",".join(user_ids))
        print()

    return user_counts if rating_col is None else user_stats


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='从CSV文件查找最活跃的用户')
    parser.add_argument('--file', '-f', type=str,
                       default='data/processed/train_data.csv',
                       help='训练数据CSV文件路径')
    parser.add_argument('--top', '-n', type=int, default=10,
                       help='显示Top N用户（默认10）')
    parser.add_argument('--sort-by', '-s', type=str, default='count',
                       choices=['count', 'avg'],
                       help='排序方式: count=评分数量, avg=平均评分（默认count）')

    args = parser.parse_args()

    # 检查文件是否存在
    if not os.path.exists(args.file):
        # 尝试相对路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        alt_path = os.path.join(script_dir, '..', args.file)
        if os.path.exists(alt_path):
            args.file = alt_path
        else:
            print(f"错误：文件不存在: {args.file}")
            print(f"\n可用的训练数据文件:")
            data_dir = os.path.join(script_dir, '..', 'data', 'processed')
            if os.path.exists(data_dir):
                for f in os.listdir(data_dir):
                    if f.endswith('.csv'):
                        print(f"  - data/processed/{f}")
            return

    analyze_users_from_csv(args.file, args.top, args.sort_by)


if __name__ == "__main__":
    main()
