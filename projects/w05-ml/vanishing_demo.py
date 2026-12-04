"""
Author: SCIICO 1114259706@qq.com
Date: 2026-12-03 09:26:29
LastEditors: SCIICO 1114259706@qq.com
LastEditTime: 2026-12-03 09:45:22
FilePath: \ai-learning\\projects\\w05-ml\vanishing_demo.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
"""

"""Day 036 病例一：梯度消失——复现 - 单变量修复（初始化）"""
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn

torch.manual_seed(42)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

rng = np.random.RandomState(42)
X = np.linspace(0, 1, 200).reshape(-1, 1).astype(np.float32)
y = (np.sin(2 * np.pi * X) + rng.normal(0, 0.15, X.shape)).astype(np.float32)
Xtr_t = torch.from_numpy(X[:160])
ytr_t = torch.from_numpy(y[:160])
Xva_t = torch.from_numpy(X[160:])
yva_t = torch.from_numpy(y[160:])


def build_model(sick: bool) -> nn.Sequential:
    """ "sick = True: 病理初始化(std = 0.01) + Sigmoid;sick=False:He+ReLU"""
    dims = [1, 8, 8, 8, 8, 1]
    layers = []
    for i in range(len(dims) - 1):
        lin = nn.Linear(dims[i], dims[i + 1])
        if sick:
            nn.init.normal_(lin.weight, mean=0, std=0.01)
        else:
            nn.init.kaiming_normal_(lin.weight, nonlinearity="relu")
        nn.init.constant_(lin.bias, 0)
        layers.append(lin)
        if i < len(dims) - 2:
            layers.append(nn.Sigmoid() if sick else nn.ReLU())
    return nn.Sequential(*layers)


def train(model, epochs=300, lr=0.05):
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    crit = nn.MSELoss()
    hist, grad_norms = [], []
    for ep in range(epochs):
        opt.zero_grad()
        loss = crit(model(Xtr_t), ytr_t)
        loss.backward()
        grad_norms.append(model[0].weight.grad.abs().mean().item())
        opt.step()
        hist.append(loss.item())
    return hist, grad_norms


sick_hist, sick_grads = train(build_model(sick=True))
he_hist, he_grads = train(build_model(sick=False))
print(
    f"病态版：loss{sick_hist[0]:.4f} ->{sick_hist[-1]:.4f} 首层梯度范数{sick_grads[-1]:.2e}"
)
print(f"He版：loss{he_hist[0]:.4f} ->{he_hist[-1]:.4f} 首层梯度范数{he_grads[-1]:.2e}")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(sick_hist, label="病态版(std = 0.01 + Sigmoid)")
ax.plot(he_hist, label="修复版(He + ReLU)")
ax.set_xlabel("epoch")
ax.set_ylabel("MSE")
ax.legend()
ax.grid(alpha=0.3)
ax.set_title("梯度消失问题复现")
fig.tight_layout()
fig.savefig("case1_vanishing.png", dpi=300)
print("图像已保存为 case1_vanishing.png")
