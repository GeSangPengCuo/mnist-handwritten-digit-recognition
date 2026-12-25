# -*- coding: utf-8 -*-
"""
模型预测脚本：从测试集中选取未参与训练的样本，输出
  1) 12 张样本的“真实标签 / 预测结果 / 置信度”对比图
  2) 单张样本的 10 类概率分布条形图
运行：
    python predict.py            # 默认取测试集第 0 张
    python predict.py --index 7  # 指定测试集下标
"""
import argparse
import json
import os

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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", type=int, default=0, help="测试集下标 0~9999")
    args = parser.parse_args()

    model = tf.keras.models.load_model(MODEL_PATH)
    (_, _), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
    x_test_n = x_test.astype("float32")[..., None] / 255.0

    prob = model.predict(x_test_n, batch_size=256, verbose=0)
    pred = prob.argmax(axis=1)

    # ---- 图：12 张未见样本的预测对比（等间隔抽样）----
    idx = np.linspace(0, len(x_test) - 1, 12).astype(int)
    fig, axes = plt.subplots(2, 6, figsize=(10.5, 3.9))
    for ax, i in zip(axes.ravel(), idx):
        ax.imshow(x_test[i], cmap="gray")
        ok = pred[i] == y_test[i]
        ax.set_title(f"真:{y_test[i]}  预:{pred[i]}\n置信度 {prob[i].max():.3f}",
                     fontsize=8, color="black" if ok else "red")
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "prediction_grid.png"), dpi=220)
    plt.close(fig)

    # ---- 图：单张样本的概率分布 ----
    i = args.index
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2),
                             gridspec_kw={"width_ratios": [1, 2.6]})
    axes[0].imshow(x_test[i], cmap="gray")
    axes[0].set_title(f"真实标签：{y_test[i]}", fontsize=9)
    axes[0].set_xticks([]); axes[0].set_yticks([])

    bars = axes[1].bar(range(10), prob[i], color="#4c72b0")
    bars[pred[i]].set_color("#c44e52")
    axes[1].set_xticks(range(10))
    axes[1].set_xlabel("类别（数字）"); axes[1].set_ylabel("预测概率")
    axes[1].set_title(f"测试集第 {i} 张：预测为 {pred[i]}，置信度 {prob[i].max():.3f}", fontsize=9)
    axes[1].set_ylim(0, 1.05)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "prediction_prob.png"), dpi=220)
    plt.close(fig)

    print(f"图片真实数字：{y_test[i]}")
    print(f"模型识别结果：{pred[i]}（置信度 {prob[i].max():.4f}）")
    result = {"index": int(i), "true": int(y_test[i]), "pred": int(pred[i]),
              "confidence": round(float(prob[i].max()), 4),
              "probabilities": [round(float(p), 5) for p in prob[i]]}
    with open(os.path.join(LOG_DIR, "prediction_example.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
