"""Day 032 张量与自动求导-广播 / backward 手走一步梯度 / detach"""

import torch

print("torch", torch.__version__)

# ===== 张量创建与形状 ======
a = torch.tensor([1.0, 2.0, 3.0])
print("a:", a, "| shape:", a.shape)

m = a.reshape(3, 1)
print("m:", m)

# ===== 广播(规则与numpy完全相同) =====
b = torch.tensor([10.0, 20.0, 30.0])
print("m + b:", m + b)

# =====backward 手走一步梯度 =====
x = torch.tensor(1.0, requires_grad=True)
y = x**2
print("y:", y)

y.backward()  # 自动求导
print("x.grad:", x.grad)  # x.grad = dy/dx = 2*x

# ===== detach 与 no_grad 切断记账的两种姿势 =====
y2 = x**2
y2_detach = y2.detach()  # detach 切断记账
print("y2_detach:", y2_detach.requires_grad)  # False

with torch.no_grad():  # no_grad 切断记账
    y3 = x**2
print("y3:", y3.requires_grad)  # False
