# Titanic 实验记录表

| # | 特征集 | 模型 | 关键参数 | CV 准确率 ±std | 测试准确率 | 结论 |
|---|---|---|---|---|---|---|
| 1 | 全特征(11列) | LogisticRegression | C=1, max_iter=1000 | 0.8035 ± 0.0476| 0.8156| |
| 2 | 全特征(11列) | RandomForest | 300树, max_features=sqrt |0.8090 ± 0.0204 | 0.8156| |
| 3 | 全特征(11列) | XGBoost | 300树, lr=0.05, depth=3 | 0.8217 ± 0.0233| 0.7989| |
| 4 | 全特征去 FamilySize (9列) | XGBoost | 300树, lr=0.05, depth=3 | 0.8301 ± 0.0216 | 0.7933 | FamilySize 高贡献：CV 掉 4.8pp（≈7σ）；RF 仅掉 0.6pp——列采样带来抗消融鲁棒性 |
| 5 | 全特征去 Embarked (7列) | XGBoost | 同上 | 0.8673 ± 0.0168 | 0.8101 | Embarked 低贡献：CV 仅掉 1.1pp（≈1.7σ，符合 EDA 弱相关预期）；删特征使折间 std 放大 2.5 倍 |
