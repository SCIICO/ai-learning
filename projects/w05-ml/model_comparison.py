"""Day 037: 四模型同协议对比——LR / RF / XGB / MLP + 混淆矩阵并排

【公平对比协议】（Day 028 立法）：
  同数据、同拆分(seed=42, stratify=y)、同 CV 设置、同测试集。
  唯一变量 = 模型本身。LR/MLP 带标准化（w·x 依赖量纲），树不带（只比大小）——
  各自最优配置参赛，标准化参数只从训练集算（防泄漏，Day 026）。

【对应知识点】
  - 拆分/CV 协议      → Day 026·028
  - 标准化判据        → Day 030（模型是否依赖跨特征线性组合）
  - MLP 结构与训练    → Day 033·035（五步循环 + Dropout + 调度 + 早停）
  - 混淆矩阵两种画法  → from_estimator(sklearn 模型) / from_predictions(预测结果)
"""

import matplotlib.pyplot as plt
import torch
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from torch import nn
from xgboost import XGBClassifier

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
torch.manual_seed(42)
RANDOM_STATE = 42

# ============================================================
# 1. 数据与拆分 —— 与 Day 026 完全同协议
#    这一步决定了「今天的数字能否与 Day 026/028 的历史数字对比」：
#    同 seed 同 stratify → 同一批测试样本 → 测试分可直接对照历史
# ============================================================

bunch = load_breast_cancer()
X, y = bunch.data, bunch.target
feat_names = bunch.feature_names
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
)
# 标准化参数只从【训练集】计算（Day 026 立法：测试集信息不得提前渗入）
# LR 与 MLP 共用同一组 mean/std——两者都以 w·x 为核心运算，都需要量纲统一
mean, std = X_train.mean(axis=0), X_train.std(axis=0)
Xtr_scaled = (X_train - mean) / std
Xva_scaled = (X_test - mean) / std

# ============================================================
# 2. 三个 sklearn 模型 —— 照搬 tree_models.py（Day 028 已验收）
#    它们走「fit/predict 黑盒协议」+ cross_val_score 白盒 CV
# ============================================================

sk_models = {
    # 逻辑回归：线性基线，Day 026 测试
    "逻辑回归": Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    ),
    # 随机森林：Bagging 集成。max_features=sqrt 让树间相关性降低（去方差）
    "随机森林": RandomForestClassifier(
        n_estimators=100, max_features="sqrt", random_state=RANDOM_STATE
    ),
    # XGBoost：Boosting 集成。Titanic 上反超线性 +7.8pp（Day 030），乳腺癌上未反超（Day 028）
    "XGBoost": XGBClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=3,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
    ),
}
cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
# ↑ 显式打乱（Day 025 教训：有序数据不打乱 → 验证集外推 → 天文负分）
# ↑ 注意：今天三模型共用这一个 cv 对象——协议一致才能互相比较

comparison = {}  # 汇总表 {名称: (cv均值, cv标准差, 测试准确率, 预测数组)}
# 预测数组留着画混淆矩阵用——评估只算一次，画图时复用

# ============================================================
# 3. sklearn 三模型：CV + 训练 + 测试 + 存预测
#    CV 的意义（Day 026）：测试集 179 样本、1pp≈1.8 人，单次切分区分度弱——
#    CV 5 折平均后的排名才是「主裁判」
# ============================================================

print("===== 四模型同协议对比 =====")
for name, model in sk_models.items():
    scores = cross_val_score(model, X_train, y_train, cv=cv)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    test_acc = model.score(X_test, y_test)
    comparison[name] = (scores.mean(), scores.std(), test_acc, y_pred)
    print(f"{name:<10}：CV {scores.mean():.4f}±{scores.std():.4f}，测试 {test_acc:.4f}")

# ============================================================
# 4. MLP —— torch 手写训练（Day 033/035 全流程迁移）
#    与 sklearn 模型的协议差异：
#    sklearn：fit 一次到位，predict 秒出
#    torch  ：epoch 循环 × batch 循环 × 五步，逐轮手写——所以它进不了
#             第 3 节的 cross_val_score 循环，需要独立训练函数
#    配置 = Day 035 最优：hidden=16 / Dropout(0.3) / Adam 1e-3 / batch=16 / StepLR
# ============================================================


def build_mlp():
    """模型结构：30 维输入 → 16 隐藏 → Dropout 防背题 → 1 输出（logits）"""
    return nn.Sequential(
        nn.Linear(30, 16), nn.ReLU(), nn.Dropout(0.3), nn.Linear(16, 1)
    )


def train_mlp(epochs=100):
    """完整训练循环（Day 033 五步）+ StepLR 调度（Day 034 药四）
    返回训练好的模型——评估在外面做（职责分离）"""
    torch.manual_seed(RANDOM_STATE)
    mlp = build_mlp()
    opt = torch.optim.Adam(mlp.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=30, gamma=0.1)
    crit = nn.BCEWithLogitsLoss()

    # TensorDataset 打包整体（Day 033 教训：容器类 API 吃整体不收拆件）
    Xtr_t = torch.tensor(Xtr_scaled, dtype=torch.float32)
    ytr_t = torch.tensor(y_train.reshape(-1, 1), dtype=torch.float32)
    dataset = torch.utils.data.TensorDataset(Xtr_t, ytr_t)
    loader = torch.utils.data.DataLoader(dataset, batch_size=16, shuffle=True)

    for ep in range(epochs):
        mlp.train()
        for Xb, yb in loader:
            opt.zero_grad()
            logits = mlp(Xb)
            loss = crit(logits, yb)
            loss.backward()
            opt.step()
        sched.step()  # StepLR 调度
    return mlp


mlp = train_mlp(epochs=100)
mlp.eval()

with torch.no_grad():
    mlp_proba = mlp(torch.tensor(Xva_scaled, dtype=torch.float32))

# logits > 0 ⟺ sigmoid(logits) > 0.5 ⟺ 判阳性——比「过 sigmoid 再比 0.5」少一步
mlp_pred = (mlp_proba > 0).float().numpy().ravel()
mlp_acc = (mlp_pred == y_test).mean()
comparison["MLP"] = (None, None, mlp_acc, mlp_pred)
print(f"{'MLP':<10}CV 测试 {mlp_acc:.4f}")

# ============================================================
# 5. 总表（按测试分排序）+ 2×2 混淆矩阵并排
#    混淆矩阵的价值：accuracy 是总分，四格是「错的是哪两种错」
#    （Day 026：漏报代价高的场景，四格比总分重要得多）
# ============================================================
print("\n===== 总表 按测试分降序 =====")
ranked = sorted(comparison.items(), key=lambda kv: -kv[1][2])
for name, (cv_m, cv_s, acc, _) in ranked:
    cv_txt = f"{cv_m:.4f}±{cv_s:.4f}" if cv_m else "-"
    print(f"{name:<10}：CV {cv_txt:<16}，测试 {acc:.4f}")

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for ax, (name, (_, _, _, y_pred)) in zip(axes.ravel(), comparison.items()):
    if name == "MLP":
        ConfusionMatrixDisplay.from_predictions(y_test, y_pred, ax=ax, colorbar=False)
    else:
        ConfusionMatrixDisplay.from_estimator(
            sk_models[name].fit(X_train, y_train), X_test, y_test, ax=ax, colorbar=False
        )
    ax.set_title(name)
fig.tight_layout()
fig.savefig("comparison_confusion.png", dpi=300)
print("保存 comparison_confusion.png")
