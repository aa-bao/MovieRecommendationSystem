#!/usr/bin/env python3
"""
检查项目全景文档的完整性
"""

import sys
import io

# 确保输出使用 UTF-8 编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_document_completeness(doc_path):
    try:
        with open(doc_path, 'r', encoding='utf-8') as f:
            content = f.read()

        print("=== 项目全景文档完整性检查 ===")
        print("=" * 60)

        # 检查主要章节
        sections = [
            ("项目核心使命", "# 电影推荐系统项目全景文档", False),
            ("技术架构详述", "## 技术架构详述", False),
            ("核心组件", "### 2. 核心组件", False),
            ("核心算法/逻辑", "## 核心算法/逻辑", False),
            ("矩阵分解算法", "### 1. 推荐引擎核心算法", False),
            ("数据流向", "## 数据流向", False),
            ("用户行为数据流向", "### 1. 用户行为数据流向", False),
            ("推荐数据流向", "### 2. 推荐数据流向", False),
            ("电影信息数据流向", "### 3. 电影信息数据流向", False),
            ("模型训练流程", "## 模型训练完整流程", False),
            ("数据准备阶段", "### 1. 数据准备阶段", False),
            ("模型选择与训练", "### 2. 模型选择与训练", False),
            ("模型评估与选择", "### 3. 模型评估与选择", False),
            ("遇到的问题与解决方案", "### 4. 遇到的问题与解决方案", False),
            ("模型部署与维护", "### 5. 模型部署与维护", False),
            ("系统特点与创新点", "## 系统特点与创新点", False),
            ("代码质量指标", "## 代码质量指标", False),
        ]

        # 检查每个章节是否存在
        for section_title, section_heading, found in sections:
            if section_heading in content:
                print(f"✓ 找到章节: {section_title}")
            else:
                print(f"✗ 未找到章节: {section_title}")

        print("\n" + "=" * 60)

        # 检查技术栈是否齐全
        tech_stack_keywords = [
            "Vue 3", "FastAPI", "PyTorch", "MySQL",
            "Element Plus", "Pinia", "Vue Router 4",
            "SQLAlchemy", "APScheduler", "JWT", "bcrypt"
        ]

        print("=== 技术栈检查 ===")
        for tech in tech_stack_keywords:
            if tech in content:
                print(f"✓ 包含技术: {tech}")
            else:
                print(f"✗ 缺失技术: {tech}")

        print("\n" + "=" * 60)

        # 检查文件引用是否正确
        print("=== 关键文件引用检查 ===")
        important_files = [
            ("backend/app/core/recommendation.py", "✓ 文件引用正确"),
            ("backend/app/services/recommendation_service.py", "✓ 文件引用正确"),
            ("backend/scripts/02_train/trainModelTorchCF.ipynb", "✓ 文件引用正确"),
            ("frontend/src/views/RecommendationsView.vue", "✓ 文件引用正确"),
            ("frontend/src/store/user.js", "✓ 文件引用正确"),
            ("backend/app/main.py", "✓ 文件引用正确")
        ]

        for file_path, expected in important_files:
            if file_path in content or file_path.split("/")[-1] in content:
                print(f"{expected}: {file_path}")
            else:
                print(f"✗ 文件引用缺失: {file_path}")

        print("\n" + "=" * 60)
        print("文档检查完成！")

        return True

    except Exception as e:
        print(f"检查文档时出错: {e}")
        return False

if __name__ == "__main__":
    doc_path = r"f:\Coding\PythonProject\Project\MovieRecommendationSystem\项目全景文档.md"
    check_document_completeness(doc_path)