# GBDT/XGBoost 推荐模型训练 Notebook

## 文件位置
`backend/scripts/trainModelGBDT_XGBoost.ipynb`

## 快速开始

### 1. 安装依赖
```bash
pip install xgboost scikit-learn pandas numpy
```

### 2. 运行 Notebook
使用 Jupyter Notebook 或 JupyterLab 打开并运行所有单元格：
```bash
jupyter notebook backend/scripts/trainModelGBDT_XGBoost.ipynb
```

## Notebook 结构

### Cell 1: 导入库和安装依赖
- 安装 xgboost 和 scikit-learn
- 导入所有必要的库（pandas, numpy, sklearn, xgboost）
- 显示版本信息

### Cell 2: 数据加载与合并
- 加载 `model_training_data.csv`（20 个特征）
- 加载 `train_data_no_fea_work.csv`（原始 rating）
- 通过 userId + movieId 合并数据

### Cell 3: 数据预处理与去重
- 按时间戳排序，保留用户对电影的最后一次评分
- 移除 timestamp 列
- 检查缺失值和评分范围

### Cell 4: 特征说明与目标变量
- 定义 20 个特征列
- 目标变量：rating（1-5 分，回归任务）
- 显示特征数据类型和评分分布

### Cell 5: 数据划分
- 80% 训练集，20% 验证集（随机划分）
- 显示训练集和验证集的评分分布

### Cell 6: GBDT 模型训练
- 使用 `HistGradientBoostingRegressor`
- 参数：max_iter=300, learning_rate=0.05, max_depth=7
- 启用早停（early_stopping=True）
- 计算训练时间、RMSE、MAE

### Cell 7: XGBoost 模型训练
- 使用 `XGBRegressor`
- 参数：n_estimators=300, learning_rate=0.05, max_depth=7
- 启用早停（early_stopping_rounds=30）
- 计算训练时间、RMSE、MAE

### Cell 8: 验证函数定义
- 定义 `evaluate_model_on_top_users` 函数
- 复用 trainModelCF.ipynb 的验证逻辑
- 对每个用户计算 RMSE 和 MAE
- 展示详细预测对比

### Cell 9: 选择前10个活跃用户
- 统计评价次数最多的前10个用户
- 显示用户ID和评价次数

### Cell 10: GBDT 模型验证
- 对前10个活跃用户进行验证
- 展示每个用户的 RMSE 和 MAE
- 展示最后一个用户的详细预测对比

### Cell 11: XGBoost 模型验证
- 对前10个活跃用户进行验证
- 展示每个用户的 RMSE 和 MAE
- 展示最后一个用户的详细预测对比

### Cell 12: 模型对比分析
- 对比 PyTorch 矩阵分解、GBDT、XGBoost 三个模型
- 找出最佳模型（RMSE 和 MAE）
- 检查是否达到目标（RMSE/MAE < 0.7）
- 与 PyTorch 模型详细对比

### Cell 13: 模型保存（可选）
- 保存 GBDT 模型到 `../model/gbdt_model.pkl`
- 保存 XGBoost 模型到 `../model/xgboost_model.pkl`
- 保存特征列列表到 `../model/feature_columns.pkl`
- 保存模型对比结果到 `../model/model_comparison.csv`

## 特征说明

### 20 个特征
1. **userId**: 用户ID（1-688,395）
2. **movieId**: 电影ID（2-26）
3. **main_director_idx**: 导演索引（0-67，全局 LabelEncoder 编码）
4. **actor_1_idx**: 第一位演员索引（0-67）
5. **actor_2_idx**: 第二位演员索引（0-67）
6. **actor_3_idx**: 第三位演员索引（0-67）
7. **freshness**: 新鲜度（评论年份 - 上映年份）
8. **comment_month**: 评论月份（1-12）
9. **is_weekend**: 是否周末（0/1）
10-20. **电影类型**: Multi-Hot 编码（冒险, 剧情, 动作, 动画, 古装, 喜剧, 奇幻, 惊悚, 爱情, 犯罪, 科幻）

## 目标变量
- **rating**: 原始评分（1-5 分，回归任务）
- 注意：不是二值化的 label（0/1），而是原始 rating，以便与 PyTorch 模型公平对比 RMSE/MAE

## 模型参数

### GBDT (HistGradientBoostingRegressor)
```python
max_iter=300              # 迭代次数
learning_rate=0.05        # 学习率
max_depth=7               # 树深度
l2_regularization=0.1     # L2 正则化
early_stopping=True       # 启用早停
validation_fraction=0.1   # 验证集比例
random_state=42
```

### XGBoost (XGBRegressor)
```python
n_estimators=300          # 树的数量
learning_rate=0.05        # 学习率
max_depth=7               # 树深度
subsample=0.8             # 样本采样比例
colsample_bytree=0.8      # 特征采样比例
reg_alpha=0.1             # L1 正则化
reg_lambda=1.0            # L2 正则化
tree_method='hist'        # 直方图算法
early_stopping_rounds=30  # 早停轮数
random_state=42
```

## 预期结果

### PyTorch 矩阵分解模型（基线）
- RMSE: 0.5102
- MAE: 0.2330

### GBDT/XGBoost 预期
- **乐观情况**: RMSE < 0.7, MAE < 0.7（达到目标）
- **现实情况**: RMSE 在 0.8-1.2 之间（树模型在协同过滤任务上通常不如矩阵分解）
- **可能的优势**: 训练速度快，可解释性强，特征利用充分

## 输出文件

### 模型文件（可选）
1. `backend/model/gbdt_model.pkl` - GBDT 模型
2. `backend/model/xgboost_model.pkl` - XGBoost 模型
3. `backend/model/feature_columns.pkl` - 特征列列表

### 对比结果
4. `backend/model/model_comparison.csv` - 模型性能对比表

## 使用保存的模型进行预测

```python
import joblib
import pandas as pd
import numpy as np

# 加载模型和特征列
model = joblib.load('../model/xgboost_model.pkl')
feature_cols = joblib.load('../model/feature_columns.pkl')

# 准备预测数据
new_data = pd.DataFrame({
    'userId': [123],
    'movieId': [5],
    'main_director_idx': [10],
    'actor_1_idx': [20],
    'actor_2_idx': [25],
    'actor_3_idx': [30],
    'freshness': [2],
    'comment_month': [7],
    'is_weekend': [0],
    '冒险': [0], '剧情': [1], '动作': [0], '动画': [0], '古装': [0],
    '喜剧': [0], '奇幻': [0], '惊悚': [0], '爱情': [1], '犯罪': [0], '科幻': [0]
})

# 预测
prediction = model.predict(new_data[feature_cols])
prediction = np.clip(prediction, 1.0, 5.0)  # 限制评分范围

print(f"预测评分: {prediction[0]:.2f}")
```

## 改进方向

### 1. 特征工程
- 添加用户-电影交互特征
- 添加用户统计特征（平均评分、评分标准差等）
- 添加电影统计特征（平均评分、评分数量等）

### 2. 模型调优
- 使用网格搜索（GridSearchCV）寻找最佳参数
- 使用贝叶斯优化（Optuna）进行超参数优化
- 尝试不同的树深度和学习率组合

### 3. 模型融合
- Stacking: 将 GBDT、XGBoost、PyTorch 模型融合
- Blending: 加权平均多个模型的预测结果
- Voting: 投票机制

### 4. 集成学习
- Random Forest
- Extra Trees
- CatBoost
- LightGBM

## 常见问题

### Q1: 为什么使用回归任务而不是分类任务？
A: 为了与 PyTorch 矩阵分解模型公平对比 RMSE/MAE 指标。分类任务只能用准确率、F1 等指标。

### Q2: 为什么 RMSE 可能比 PyTorch 模型高？
A: 树模型在协同过滤任务上通常不如矩阵分解，因为矩阵分解能更好地捕捉用户-电影交互的潜在特征。但树模型的优势在于能利用丰富的特征（导演、演员、时间等）。

### Q3: 如何提高模型性能？
A:
1. 添加更多特征（用户统计、电影统计）
2. 调整超参数（网格搜索、贝叶斯优化）
3. 使用模型融合（Stacking/Blending）
4. 增加训练数据（如果有更多评分数据）

### Q4: 早停的作用是什么？
A: 早停可以在模型性能不再提升时自动停止训练，防止过拟合，节省训练时间。

## 参考资料
- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [scikit-learn HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html)
- [推荐系统实战：矩阵分解与树模型对比](https://www.kaggle.com/code/ibtesama/getting-started-with-a-movie-recommendation-system)
