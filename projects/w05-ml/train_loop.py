"""
Author: SCIICO 1114259706@qq.com
Date: 2026-11-30 16:26:02
LastEditors: SCIICO 1114259706@qq.com
LastEditTime: 2026-11-30 17:03:10
FilePath: \ai-learning\\projects\\w05-ml\train_loop.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
"""

""" Day 033 标准训练循环——五步手写 + loss 曲线"""
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]  # 设置字体为微软雅黑
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题
torch.manual_seed(42)  # 设置随机种子，保证结果可复现

# 1、合成数据 y = sin(2πx) +  噪声
rng = np.random.default_rng(42)
X = np.linspace(0, 1, 200).reshape(-1, 1).astype(np.float32)
y = (np.sin(2 * np.pi * X) + rng.normal(0, 0.15, X.shape)).astype(np.float32)

# 2、拆分（80/20，顺手即可-训练循环）
n_train = 160
X_tr, X_va, y_tr, y_va = X[:n_train], X[n_train:], y[:n_train], y[n_train:]

# 3、TensorDataset + DataLoader
# X_t,y_t = torch.TensorDataset(torch.from_numpy(X_tr),torch.from_numpy(y_tr))
dataset = torch.utils.data.TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr))
loader = torch.utils.data.DataLoader(dataset, batch_size=32, shuffle=True)

# 4、模型：两层小MLP
model = nn.Sequential(
    nn.Linear(1, 32),
    nn.ReLU(),
    nn.Linear(32, 1),
)

criterion = nn.MSELoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.05)

# 5、训练循环：epoch 外层 x batch 内层
train_losses, val_losses = [], []
for epoch in range(200):
    for xb, yb in loader:
        pred = model(xb)
        loss = criterion(pred, yb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    train_losses.append(loss.item())

    with torch.no_grad():
        val_pred = model(torch.from_numpy(X_va))
        val_losses.append(criterion(val_pred, torch.from_numpy(y_va)).item())
    if epoch % 20 == 0:
        print(f"epoch {epoch:>3} train {train_losses[-1]:.4f} val {val_losses[-1]:.4f}")

# 6、 loss 曲线落盘
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(train_losses, label="训练 loss")
ax.plot(val_losses, label="验证 loss")
ax.set_xlabel("epoch")
ax.set_ylabel("MSE")
ax.legend()
ax.grid(alpha=0.3)
ax.set_title("训练循环 loss 曲线")
fig.tight_layout()
fig.savefig("loss_curve.png", dpi=120)
print("已保存 loss_curve.png")
