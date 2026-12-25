# -*- coding: utf-8 -*-
"""
数据可视化脚本：输出样本网格、类别分布、平均数字三类图，供实验报告使用。
运行：
    python visualize_data.py
"""
import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def main():
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()

    rng = np.random.default_rng(42)

    # 图 1：训练集样本与标签（5 行 × 10 列，每列一个类别）
    fig, axes = plt.subplots(5, 10, figsize=(10, 5.2))
    for digit in range(10):
        idx = np.where(y_train == digit)[0]
        pick = rng.choice(idx, 5, replace=False)
        for row in range(5):
            ax = axes[row, digit]
            ax.imshow(x_train[pick[row]], cmap="gray")
            ax.set_xticks([]); ax.set_yticks([])
            if row == 0:
                ax.set_title(str(digit), fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "data_samples.png"), dpi=200)
    plt.close(fig)

    # 图 2：训练集各类别样本数量
    counts = np.bincount(y_train, minlength=10)
    fig, ax = plt.subplots(figsize=(7, 3.4))
    bars = ax.bar(range(10), counts, color="#4c72b0")
    for b, c in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, c + 80, str(c), ha="center", fontsize=8)
    ax.set_xticks(range(10))
    ax.set_xlabel("类别（数字）")
    ax.set_ylabel("样本数")
    ax.set_ylim(0, counts.max() * 1.12)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "class_distribution.png"), dpi=200)
    plt.close(fig)

    print("已完成：data_samples.png / class_distribution.png")
    print("训练集类别数:", len(counts), "| 最少:", counts.min(), "| 最多:", counts.max())


if __name__ == "__main__":
    main()
