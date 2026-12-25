# -*- coding: utf-8 -*-
"""
《深度学习》期末综合实验 —— MNIST 手写数字识别
训练脚本：数据划分 → 数据增强 → CNN 构建 → 训练与回调 → 保存模型与训练记录

运行：
    python train_cnn.py --epochs 12 --batch-size 128
"""
import argparse
import json
import os
import platform
import sys
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers
from tensorflow.keras.callbacks import (CSVLogger, EarlyStopping, ModelCheckpoint,
                                        ReduceLROnPlateau)

SEED = 42
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
LOG_DIR = os.path.join(OUT_DIR, "logs")
MODEL_PATH = os.path.join(BASE_DIR, "cnn_mnist_model.keras")

tf.keras.utils.set_random_seed(SEED)          # Python / NumPy / TensorFlow 统一随机种子


# ----------------------------------------------------------------------------
# 1. 数据读取与划分
# ----------------------------------------------------------------------------
def load_and_split(val_size=6000):
    """返回 训练集 / 验证集 / 测试集。

    MNIST 自带 60000 张训练图和 10000 张测试图。这里从训练集中按固定随机种子
    抽出 6000 张作为验证集，用于逐轮监测与选择模型；测试集只在最后评价时使用。
    """
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()

    # 灰度图增加通道维 (28,28) -> (28,28,1)，并归一化到 [0,1]
    x_train = x_train.astype("float32")[..., None] / 255.0
    x_test = x_test.astype("float32")[..., None] / 255.0

    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(x_train))
    x_train, y_train = x_train[order], y_train[order]

    x_val, y_val = x_train[:val_size], y_train[:val_size]
    x_train, y_train = x_train[val_size:], y_train[val_size:]
    return (x_train, y_train), (x_val, y_val), (x_test, y_test)


# ----------------------------------------------------------------------------
# 2. 模型构建
# ----------------------------------------------------------------------------
def build_model():
    """卷积神经网络：4 个卷积层 + 2 次最大池化 + 全连接分类头。

    前三层是数据增强层，只在 model.fit 时生效，预测时自动跳过，
    因此训练脚本与网页/预测脚本无需再单独做增强。
    """
    model = tf.keras.Sequential([
        tf.keras.Input(shape=(28, 28, 1), name="input"),

        # ---- 数据增强（仅在训练阶段生效）----
        layers.RandomRotation(0.06, fill_mode="constant", fill_value=0.0, name="aug_rotate"),
        layers.RandomTranslation(0.08, 0.08, fill_mode="constant", fill_value=0.0,
                                 name="aug_shift"),
        layers.RandomZoom(0.08, fill_mode="constant", fill_value=0.0, name="aug_zoom"),

        # ---- 卷积块 1 ----
        layers.Conv2D(32, 3, padding="same", use_bias=False, name="conv1"),
        layers.BatchNormalization(name="bn1"),
        layers.Activation("relu", name="relu1"),
        layers.Conv2D(32, 3, padding="same", use_bias=False, name="conv2"),
        layers.BatchNormalization(name="bn2"),
        layers.Activation("relu", name="relu2"),
        layers.MaxPooling2D(2, name="pool1"),

        # ---- 卷积块 2 ----
        layers.Conv2D(64, 3, padding="same", use_bias=False, name="conv3"),
        layers.BatchNormalization(name="bn3"),
        layers.Activation("relu", name="relu3"),
        layers.Conv2D(64, 3, padding="same", use_bias=False, name="conv4"),
        layers.BatchNormalization(name="bn4"),
        layers.Activation("relu", name="relu4"),
        layers.MaxPooling2D(2, name="pool2"),
        layers.Dropout(0.25, name="drop1"),

        # ---- 分类头 ----
        layers.Flatten(name="flatten"),
        layers.Dense(128, use_bias=False, name="fc1"),
        layers.BatchNormalization(name="bn5"),
        layers.Activation("relu", name="relu5"),
        layers.Dropout(0.5, name="drop2"),
        layers.Dense(10, activation="softmax", name="output"),
    ], name="mnist_cnn")
    return model


def dump_layer_table(model, path):
    """把每层的输出形状与参数量写成 JSON，便于报告制表。"""
    rows = []
    for layer in model.layers:
        shape, params = "-", layer.count_params()
        try:
            shape = " × ".join(str(d) for d in layer.output.shape[1:]) or "-"
        except Exception:
            pass
        rows.append({"name": layer.name, "type": layer.__class__.__name__,
                     "output_shape": shape, "params": int(params)})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)


# ----------------------------------------------------------------------------
# 3. 训练
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=1e-3)
    args = parser.parse_args()

    os.makedirs(LOG_DIR, exist_ok=True)
    print("=" * 62)
    print("MNIST 手写数字识别 —— CNN 训练")
    print(f"Python {platform.python_version()} | TensorFlow {tf.__version__} | "
          f"设备 CPU x{tf.config.list_physical_devices('CPU').__len__()}")
    print(f"epochs={args.epochs} batch_size={args.batch_size} lr={args.lr} seed={SEED}")
    print("=" * 62, flush=True)

    (x_train, y_train), (x_val, y_val), (x_test, y_test) = load_and_split()
    print(f"训练集 {x_train.shape} | 验证集 {x_val.shape} | 测试集 {x_test.shape}", flush=True)

    model = build_model()
    model.summary()
    dump_layer_table(model, os.path.join(LOG_DIR, "layer_table.json"))
    with open(os.path.join(LOG_DIR, "model_summary.txt"), "w", encoding="utf-8") as f:
        model.summary(print_fn=lambda line, **kw: f.write(line + "\n"))

    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=args.lr),
                  loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])

    callbacks = [
        # 按验证损失保存表现最好的权重
        ModelCheckpoint(MODEL_PATH, monitor="val_loss", save_best_only=True, verbose=1),
        # 验证损失 4 轮不下降则停止，并回滚到最佳权重
        EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True, verbose=1),
        # 验证损失 2 轮不下降则学习率减半
        ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2, min_lr=1e-5, verbose=1),
        # 每轮指标写入 CSV，供绘制曲线
        CSVLogger(os.path.join(LOG_DIR, "train_log.csv"), separator=",", append=False),
    ]

    t0 = time.time()
    history = model.fit(x_train, y_train,
                        validation_data=(x_val, y_val),
                        epochs=args.epochs,
                        batch_size=args.batch_size,
                        callbacks=callbacks,
                        verbose=2)
    elapsed = time.time() - t0
    print(f"\n训练结束，总耗时 {elapsed/60:.2f} 分钟（{elapsed:.1f} 秒）", flush=True)

    with open(os.path.join(LOG_DIR, "history.json"), "w", encoding="utf-8") as f:
        json.dump({k: [float(v) for v in vals] for k, vals in history.history.items()},
                  f, ensure_ascii=False, indent=2)

    # 保存最终模型（EarlyStopping 已回滚到最佳权重）
    model.save(MODEL_PATH)
    print(f"模型已保存：{MODEL_PATH}", flush=True)

    test_loss, test_acc = model.evaluate(x_test, y_test, verbose=0)
    print(f"测试集 loss={test_loss:.4f} accuracy={test_acc:.4f}", flush=True)

    meta = {
        "epochs_planned": args.epochs,
        "epochs_run": len(history.history["loss"]),
        "batch_size": args.batch_size,
        "initial_lr": args.lr,
        "seed": SEED,
        "train_seconds": round(elapsed, 1),
        "test_loss": float(test_loss),
        "test_accuracy": float(test_acc),
        "n_train": int(len(x_train)), "n_val": int(len(x_val)), "n_test": int(len(x_test)),
        "tf_version": tf.__version__, "python": platform.python_version(),
    }
    with open(os.path.join(LOG_DIR, "run_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
