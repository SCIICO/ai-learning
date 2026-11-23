"""
Author: SCIICO 1114259706@qq.com
Date: 2026-11-17 15:56:11
LastEditors: SCIICO 1114259706@qq.com
LastEditTime: 2026-11-17 16:14:54
FilePath: \ai-learning\\projects\\w05-ml\\evaluation_leakage.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
"""

"""Day 029 : 评估指标与泄露对照"""

from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
x_train, x_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 干净流程

pipe = Pipeline(
    [
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000)),
    ]
)

cv_auc = cross_val_score(pipe, x_train, y_train, cv=5, scoring="roc_auc")
pipe.fit(x_train, y_train)

y_pred = pipe.predict(x_test)
y_proba = pipe.predict_proba(x_test)[:, 1]

auc_clean = roc_auc_score(y_test, y_proba)
print(
    f"干净流程：CV AUC均值={cv_auc.mean():.4f}±{cv_auc.std():.4f}，测试AUC={auc_clean:.4f}"
)
print(classification_report(y_test, y_pred))

# 泄露流程
scaler_bad = StandardScaler().fit(X)  # 错误：在全量数据上fit
X_leaked = scaler_bad.transform(X)
Xb_train, Xb_test, yb_train, yb_test = train_test_split(
    X_leaked, y, test_size=0.2, random_state=42, stratify=y
)

bad = LogisticRegression(max_iter=1000).fit(Xb_train, yb_train)
auc_leak = roc_auc_score(yb_test, bad.predict_proba(Xb_test)[:, 1])
print(f"泄露流程：测试AUC={auc_leak:.4f}")
