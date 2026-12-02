"""Day 035 : MLP 完整训练——Dropout/调度/早停落地 + 超参对比（协议锁死）"""

import matplotlib.pyplot as plt
import torch
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from torch import nn

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]  # 用来正常显示中文标签
plt.rcParams["axes.unicode_minus"] = False  # 用来正常显示负号
torch.manual_seed(42)

# ===== 数据：Day 026 完全同协议 ====
X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 标准化（逻辑）回归同款理由：树模型不标准化，容易过拟合
mean, std = X_train.mean(axis=0), X_train.std(axis=0)
X_train = (X_train - mean) / std
X_test = (X_test - mean) / std
Xtr = torch.tensor(X_train, dtype=torch.float32)
ytr = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1)
Xte = torch.tensor(X_test, dtype=torch.float32)
yte = torch.tensor(y_test, dtype=torch.float32).unsqueeze(1)


# ===== 训练函数：超参数全部从参数传入，方便对比 =====
def train_model(
    hidden=16, lr=1e-3, batch_size=32, dropout=0.3, epochs=100, early_stop=True
):
    torch.manual_seed(42)
    model = nn.Sequential(
        nn.Linear(30, hidden),
        nn.ReLU(),
        nn.Dropout(dropout),
        nn.Linear(hidden, 1),
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=30, gamma=0.1)
    criterion = nn.BCEWithLogitsLoss()

    dataset = torch.utils.data.TensorDataset(Xtr, ytr)
    loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=True)

    best_val, patience = float("inf"), 0
    train_hist, val_hist = [], []
    for epoch in range(epochs):
        model.train()
        for Xb, yb in loader:
            optimizer.zero_grad()
            loss = criterion(model(Xb), yb)
            loss.backward()
            optimizer.step()
        train_hist.append(loss.item())
        # 验证集
        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(Xte), yte).item()
        train_hist.append(loss.item())
        val_hist.append(val_loss)
        scheduler.step()

        # 早停
        if val_loss < best_val:
            best_val, patience = val_loss, 0
        elif early_stop:
            patience += 1
            if patience > 10:
                print(f"Early stopping at epoch {epoch}")
                break
    with torch.no_grad():
        acc = ((model(Xte) > 0).float() == yte).float().mean().item()
    return train_hist, val_hist, best_val, acc


# ===== 超参数对比实验 =====
print("== lr 三档（batch=32）==")
results = {}
for lr in [1e-1, 1e-3, 1e-5]:
    tr, va, best, acc = train_model(lr=lr)
    results[f"lr={lr}"] = (best, acc)
    print(f"lr={lr:<6} best_val={best:.4f} 测试acc={acc:.4f} 停在epoch={len(va)}")

print("\n== batch 两档（lr=1e-3）==")
for bs in [16, 128]:
    tr, va, best, acc = train_model(lr=1e-3, batch_size=bs)
    results[f"batch={bs}"] = (best, acc)
    print(f"batch={bs:<4} best_val={best:.4f} 测试acc={acc:.4f} 停在epoch={len(va)}")

# ===== 附：早停效果演示（昨天曲线的病，当场治） =====
print("\n== 无早停对照（跑满 200 epoch, 同配置）==")
_, va_full, _, _ = train_model(epochs=200, early_stop=False)
print(
    f"无早停 best_val={min(va_full):.4f}  末轮 val={va_full[-1]:.4f}  ← 若末轮远高于 best_val = 过拟合证据"
)
