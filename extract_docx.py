#!/usr/bin/env python3
"""
提取 Word 文档中关于推荐系统流程的信息
"""

import os
import docx
import sys
from pathlib import Path

def extract_recommendation_process(doc_path):
    """
    从 Word 文档中提取推荐系统流程相关信息
    """
    try:
        doc = docx.Document(doc_path)
        full_text = []

        # 提取所有段落
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text.strip())

        print("=== 文档内容提取成功 ===")
        print("=" * 60)

        # 打印所有段落，用于分析
        for i, para in enumerate(full_text, 1):
            print(f"{i:2d}. {para}")

        print("\n" + "=" * 60)
        print("=== 请从以上内容中查找训练模型流程相关信息 ===")

        return full_text

    except Exception as e:
        print(f"读取文档失败: {e}")
        return []


def analyze_content(content):
    """
    分析提取的内容，定位训练模型流程信息
    """
    print("\n=== 内容分析结果 ===")
    print("=" * 60)

    training_keywords = [
        "数据准备", "数据处理", "数据清洗",
        "模型选择", "算法选择", "模型设计",
        "训练过程", "模型训练", "训练参数",
        "评估指标", "模型评估", "性能指标",
        "遇到的问题", "问题与解决方案", "调优",
        "模型保存", "部署"
    ]

    training_sections = []

    for i, para in enumerate(content, 1):
        for keyword in training_keywords:
            if keyword in para:
                training_sections.append((i, para))

    if training_sections:
        print("找到训练模型流程相关内容:")
        for idx, para in training_sections:
            print(f"\n第 {idx} 段:")
            print(para)
    else:
        print("未找到明确标注的训练模型流程内容")
        print("请检查是否包含以下关键词的内容:")
        print(", ".join(training_keywords))

    return training_sections


if __name__ == "__main__":
    # 使用正确的中文文件名
    doc_path = Path(r"f:\Coding\PythonProject\Project\MovieRecommendationSystem\推荐系统流程.docx")

    if doc_path.exists():
        print(f"正在读取文档: {doc_path}")
        content = extract_recommendation_process(doc_path)

        if content:
            analyze_content(content)
    else:
        print(f"文档不存在: {doc_path}")