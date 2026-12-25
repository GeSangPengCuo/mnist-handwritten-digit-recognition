# -*- coding: utf-8 -*-
"""
模型评价脚本：绘制训练/验证曲线，计算测试集混淆矩阵与各类别指标，
并导出错分样本，供实验报告“模型评价”“结果分析”部分使用。
运行：
    python evaluate.py
"""
import json
import os
import platform

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
LOG_DIR = os.path.join(BASE_DIR, "outputs", "logs")
MODEL_PATH = os.path.join(BASE_DIR, "cnn_mnist_model.keras")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def plot_curves():
    """训练/验证的准确率与损失曲线。"""
    with open(os.path.join(LOG_DIR, "history.json"), encoding="utf-8") as f:
        h = json.load(f)
    acc, val_acc = h["accuracy"], h["val_accuracy"]
    loss, val_loss = h["loss"], h["val_loss"]
    ep = np.arange(1, len(acc) + 1)

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8))
    axes[0].plot(ep, acc, "o-", label="训练集准确率", markersize=3)
    axes[0].plot(ep, val_acc, "s-", label="验证集准确率", markersize=3)
    axes[0].set_xlabel("训练轮次 epoch"); axes[0].set_ylabel("准确率")
    axes[0].set_title("准确率随训练轮次的变化"); axes[0].legend(); axes[0].grid(alpha=.3)

    axes[1].plot(ep, loss, "o-", label="训练集损失", markersize=3)
    axes[1].plot(ep, val_loss, "s-", label="验证集损失", markersize=3)
    axes[1].set_xlabel("训练轮次 epoch"); axes[1].set_ylabel("交叉熵损失")
    axes[1].set_title("损失值随训练轮次的变化"); axes[1].legend(); axes[1].grid(alpha=.3)

    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "training_curves.png"), dpi=220)
    plt.close(fig)
    return h


def main():
    model = tf.keras.models.load_model(MODEL_PATH)
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
    x_test = x_test.astype("float32")[..., None] / 255.0

    h = plot_curves()

    # ---- 测试集整体指标 ----
    test_loss, test_acc = model.evaluate(x_test, y_test, verbose=0)
    prob = model.predict(x_test, batch_size=256, verbose=0)
    pred = prob.argmax(axis=1)
    conf = prob.max(axis=1)

    # ---- 混淆矩阵（手工统计，避免额外依赖）----
    cm = np.zeros((10, 10), dtype=int)
    for t, p in zip(y_test, pred):
        cm[t, p] += 1

    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(10)); ax.set_yticks(range(10))
    ax.set_xlabel("预测类别"); ax.set_ylabel("真实类别")
    for i in range(10):
        for j in range(10):
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7,
                        color="white" if cm[i, j] > cm.max() * 0.6 else "black")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    ax.set_title("测试集混淆矩阵（10000 张）")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "confusion_matrix.png"), dpi=220)
    plt.close(fig)

    # ---- 各类别 P / R / F1 ----
    per_class = []
    for c in range(10):
        tp = int(cm[c, c])
        fp = int(cm[:, c].sum() - tp)
        fn = int(cm[c, :].sum() - tp)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per_class.append({"digit": c, "support": int(cm[c, :].sum()),
                          "precision": round(prec, 4), "recall": round(rec, 4),
                          "f1": round(f1, 4)})

    # ---- 基线对比 ----
    counts = np.bincount(y_train, minlength=10)
    major = int(counts.argmax())
    major_acc = float((y_test == major).mean())

    # ---- 错分样本 ----
    wrong = np.where(pred != y_test)[0]
    order = np.argsort(-conf[wrong])
    wrong_sorted = wrong[order]
    fig, axes = plt.subplots(2, 6, figsize=(10, 3.8))
    for ax, i in zip(axes.ravel(), wrong_sorted[:12]):
        ax.imshow(x_test[i].squeeze(), cmap="gray")
        ax.set_title(f"真{int(y_test[i])}→预{int(pred[i])}\n置信度{conf[i]:.2f}", fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "error_samples.png"), dpi=220)
    plt.close(fig)

    # 最容易混淆的类别对
    pairs = [(int(i), int(j), int(cm[i, j])) for i in range(10) for j in range(10)
             if i != j and cm[i, j] > 0]
    pairs.sort(key=lambda x: -x[2])

    metrics = {
        "test_loss": round(float(test_loss), 4),
        "test_accuracy": round(float(test_acc), 4),
        "n_test": int(len(y_test)),
        "n_wrong": int(len(wrong)),
        "mean_confidence": round(float(conf.mean()), 4),
        "mean_confidence_correct": round(float(conf[pred == y_test].mean()), 4),
        "mean_confidence_wrong": round(float(conf[pred != y_test].mean()), 4) if len(wrong) else None,
        "baseline_random": 0.1,
        "baseline_majority_digit": major,
        "baseline_majority_acc": round(major_acc, 4),
        "per_class": per_class,
        "top_confusions": [{"true": a, "pred": b, "count": c} for a, b, c in pairs[:8]],
        "macro_f1": round(float(np.mean([p["f1"] for p in per_class])), 4),
        "epochs_run": len(h["loss"]),
        "final_train_acc": round(h["accuracy"][-1], 4),
        "final_val_acc": round(h["val_accuracy"][-1], 4),
        "best_val_acc": round(max(h["val_accuracy"]), 4),
        "best_val_loss": round(min(h["val_loss"]), 4),
        "python": platform.python_version(),
    }
    with open(os.path.join(LOG_DIR, "eval_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
