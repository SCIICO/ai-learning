"""
Author: SCIICO 1114259706@qq.com
Date: 2026-11-18 15:58:38
LastEditors: SCIICO 1114259706@qq.com
LastEditTime: 2026-11-18 16:39:07
FilePath: \ai-learning\\projects\\w05-ml\\features_titanic.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
"""

import pandas as pd

df = pd.read_csv("data/titanic.csv")
print("原始形状:", df.shape)

# sex特征编码
df["Sex"] = df["Sex"].map({"male": 0, "female": 1})

# 2 Embarked 先众数填补缺失 在 one-hot
mode_embarked = df["Embarked"].mode()[0]
df["Embarked"] = df["Embarked"].fillna(mode_embarked)
embarked_dummies = pd.get_dummies(df["Embarked"], prefix="Embarked")

# 衍生特征 FamilySize = SibSp + Parch + 1
df["FamilySize"] = df["SibSp"] + df["Parch"] + 1

# AGE 缺失值填充 按照Pcalss分组的中位数填充
age_by_class = df.groupby("Pclass")["Age"].transform("median")
df["Age"] = df["Age"].fillna(age_by_class)

# 丢列 Cabin 缺失救不回 name/ticket/passengerid 无编码价值
df = df.drop(columns=["Cabin", "Name", "Ticket", "PassengerId", "Embarked"])

# 拼接 one-hot 输出特征表
df = pd.concat([df, embarked_dummies], axis=1)
df.to_csv("data/titanic_features.csv", index=False)

print("特征表形状:", df.shape)
print(df.head())
print("\nAge 缺失剩余:", df["Age"].isnull().sum())
