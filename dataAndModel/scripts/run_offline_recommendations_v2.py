"""
离线推荐生成命令行脚本

调用 app.services.recommendation 中的服务层
"""
import os
import sys
import asyncio
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.recommendation.offline_recommendation import OfflineRecommendationService


async def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='离线推荐生成作业')
    parser.add_argument('--top', '-n', type=int, default=10,
                       help='为每个用户生成的推荐数量（默认10）')
    parser.add_argument('--model-version', '-v', type=str, default='stacking_ensemble_v3',
                       help='模型版本标识')

    args = parser.parse_args()

    # 创建服务实例
    service = OfflineRecommendationService()

    # 运行作业
    try:
        result = await service.run(top_n=args.top, model_version=args.model_version)
        print(f"\n✓ 作业成功完成！")
        print(f"  - 总推荐数: {result['total_recommendations']}")
        print(f"  - 用户数: {result['users_count']}")
        print(f"  - 电影数: {result['movies_count']}")
    except Exception as e:
        print(f"\n✗ 作业失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
