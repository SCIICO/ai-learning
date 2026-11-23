"""Day 030 任务 Titanic EDA 分布 / 缺失 / 相关性"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]  # 用来正常显示中文标签
plt.rcParams["axes.unicode_minus"] = False  # 用来正常显示负号

df = pd.read_csv("data/titanic.csv")
print(df.shape)
print(df["Survived"].value_counts())

# 图1 目标分布
df["Survived"].value_counts().plot(
    kind="bar", title="生还分布（0=遇难 1=生还）", color=["red", "green"]
)
plt.tight_layout()
plt.savefig("eda_survived.png", dpi=300)
plt.close()

# 图2 缺失情况
missing = df.isnull().sum()
missing[missing > 0].plot(kind="barh", title="各列缺失数")
plt.tight_layout()
plt.savefig("eda_missing.png", dpi=300)
plt.close()

# 数值特征相关热力图
num_cols = ["Survived", "Pclass", "Age", "SibSp", "Parch", "Fare"]
corr = df[num_cols].corr()
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(corr)
ax.set_xticks(np.arange(len(num_cols)), corr.columns, rotation=45)
ax.set_yticks(np.arange(len(num_cols)), corr.columns)
fig.colorbar(im)
fig.tight_layout()
fig.savefig("eda_corre.png", dpi=300)
plt.close()

print("已落盘")
