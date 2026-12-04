"""
Author: SCIICO 1114259706@qq.com
Date: 2026-12-03 10:01:46
LastEditors: SCIICO 1114259706@qq.com
LastEditTime: 2026-12-03 10:17:00
FilePath: \ai-learning\\projects\\w05-ml\fault_cases.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
"""

"""Day 036 病例二/三: 过拟合单变量归因 + lr 震荡快检

归因纪律：四组共用同一训练函数；每组开始前 torch.manual_seed(42) 重置——
保证初始化与数据顺序完全一致，唯一变量 = 模型设计参数。
"""

import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ===== 数据：与 Day 033 对照组完全一致（sin，160 训练 / 40 验证） =====
rng = np.random.RandomState(42)
X = np.linspace(0, 1, 200).reshape(-1, 1).astype(np.float32)
y = (np.sin(2 * np.pi * X) + rng.normal(0, 0.15, X.shape)).astype(np.float32)
Xtr_t = torch.from_numpy(X[:160])
ytr_t = torch.from_numpy(y[:160])
Xva_t = torch.from_numpy(X[160:])
yva_t = torch.from_numpy(y[160:])


def build_model(hidden=32, dropout=0.0):
    layers = [nn.Linear(1, hidden), nn.ReLU()]
    if dropout > 0:
        layers.append(nn.Dropout(dropout))
    layers.append(nn.Linear(hidden, 1))
    return nn.Sequential(*layers)


def train_one(
    hidden=32, dropout=0.0, use_scheduler=False, lr=0.05, epochs=300, label=""
):
    torch.manual_seed(42)
    model = build_model(hidden, dropout)
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    sched = (
        torch.optim.lr_scheduler.StepLR(opt, step_size=50, gamma=0.5)
        if use_scheduler
        else None
    )
    crit = nn.MSELoss()
    dataset = torch.utils.data.TensorDataset(Xtr_t, ytr_t)
    loader = torch.utils.data.DataLoader(dataset, batch_size=32, shuffle=True)

    val_hist = []
    for ep in range(epochs):
        model.train()
        for xb, yb in loader:
            opt.zero_grad()
            loss = crit(model(xb), yb)
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            val_loss = crit(model(Xva_t), yva_t)
            val_hist.append(val_loss.item())
        if sched:
            sched.step()
    print(
        f"{label:<24} 末值 {val_hist[-1]:.4f} |最低 {min(val_hist):.4f}"
        f" @ epoch {val_hist.index(min(val_hist))}"
    )
    return val_hist


# ===== 病例二：对照组 + 三组单变量上药 =====
print("\n病例二：过拟合单变量归因")
control = train_one(label="对照组(32+0.0)")
case_2a = train_one(dropout=0.3, label="2a + Dropout(0.3)")
case_2b = train_one(use_scheduler=True, label="2b + StepLR调度")
case_2c = train_one(hidden=8, label="2c + 隐层缩小(8)")

print("\n===== 归因表（相对对照组的 val 末值变化）=====")
base = control[-1]
for label, hist in [
    ("2a Dropout", case_2a),
    ("2b 调度", case_2b),
    ("2c 隐层缩小", case_2c),
]:
    delta = hist[-1] - base
    print(f"{label:<12} 末值 {hist[-1]:.4f} | 最低 {min(hist):.4f}")

# ===== 病例三：lr 震荡快检 =====
print("\n===== 病例三：lr=1.0（预期震荡/爆炸）=====")
boom = train_one(lr=1.0, epochs=100, label="病例三 lr=1.0")
print(f"末 5 轮 loss: {[round(v, 3) for v in boom[-5:]]}")
