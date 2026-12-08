# MNIST 手写数字识别（TensorFlow/Keras + Flask）

基于 MNIST 数据集训练的手写数字分类模型，并提供浏览器上传图片识别的小页面。

## 功能

- `main.py`：加载已有模型继续训练，使用验证集、EarlyStopping 与 TensorBoard 记录训练过程。
- `predict.py`：加载模型对测试集图片进行单张预测并可视化。
- `web_app.py`：Flask 网页，上传手写数字图片即可返回识别结果、置信度、原图与预处理后的 28×28 图片。

## 环境

- Python 3.10+
- TensorFlow 2.x、Flask、Pillow、NumPy

```bash
pip install -r requirements.txt
```

## 运行

训练 / 续训：

```bash
python main.py
```

单张预测：

```bash
python predict.py
```

启动网页：

```bash
python web_app.py
```

浏览器打开 <http://127.0.0.1:5000>。

## 图片预处理

MNIST 为黑底白字、数字居中的 28×28 灰度图。上传的真实图片通常是白底黑字且尺寸不一，因此网页端做了以下处理：

1. 灰度化并缩放；
2. 根据平均亮度自动反色；
3. 阈值去噪并按非零像素求包围盒；
4. 等比缩放到最长边 20 像素，居中放入 28×28 黑底画布；
5. 归一化后送入模型，取概率最大的类别作为结果。

## 项目结构

```text
test_tf_01/
├── main.py                  # 训练 / 续训 / 评估 / TensorBoard
├── predict.py               # 单张测试图片预测
├── web_app.py               # Flask 上传识别页面
├── my_mnist_model.keras     # 已训练模型（MLP）
├── requirements.txt
└── README.md
```

## 说明与可改进方向

当前模型为 `Flatten + Dense + Dense` 的全连接网络，对真实拍照图片的泛化能力有限。后续可升级：

- 改用 CNN（Conv2D + MaxPooling）提升特征提取能力；
- 加入旋转、平移、缩放等数据增强；
- 输出混淆矩阵、准确率曲线等评估结果；
- 使用 Gunicorn/Nginx 部署到云服务器，或增加拖拽上传、批量识别。
