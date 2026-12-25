# MNIST 手写数字识别（TensorFlow/Keras + Flask）

基于 MNIST 数据集训练卷积神经网络（CNN）完成 0—9 手写数字分类，并提供浏览器上传图片识别页面。
本仓库同时是《深度学习》课程期末综合实验的代码部分，实验报告见工作台
`projects/mnist-digit-recognition/outputs/`。

## 实验结果（本机实际运行）

| 指标 | 全连接模型（旧版） | 卷积网络（本版） |
| --- | --- | --- |
| 参数量 | 101,770 | 468,778 |
| 测试集准确率 | 97.93% | **99.47%** |
| 测试集损失 | 0.1028 | 0.0175 |
| 错分样本数（共 1 万张） | 207 | 53 |

- 数据划分：训练 54000 / 验证 6000 / 测试 10000（测试集只在最后评价一次）。
- 训练配置：Adam（初始 1e-3）、稀疏类别交叉熵、batch 128、最多 12 轮，实际跑满 12 轮，单轮约 30 秒（CPU）。
- 正则化：随机旋转 ±3.4°、平移 ±8%、缩放 ±8%，Dropout 0.25 / 0.5，批归一化。
- 十类宏平均 F1 为 0.9947；错误样本平均置信度 0.714（正确样本 0.995），存在少量高置信度错分。

## 环境

- Python 3.10+，TensorFlow 2.x（本机实测 2.21.0，CPU 训练）
- Flask、Pillow、NumPy、Matplotlib

```bash
pip install -r requirements.txt
```

## 运行

```bash
python train_cnn.py --epochs 12 --batch-size 128   # 训练并保存 cnn_mnist_model.keras
python visualize_data.py                           # 生成样本网格与类别分布图
python evaluate.py                                 # 训练曲线、混淆矩阵、各类别指标、错分样本
python predict.py --index 0                        # 未见样本预测对比
python build_report.py                             # 生成 Word 实验报告（需 python-docx）
python web_app.py                                  # 启动网页识别，打开 http://127.0.0.1:5000
```

## 项目结构

```text
.
├── train_cnn.py              # 数据划分、数据增强、CNN 构建、训练与回调、保存模型
├── evaluate.py               # 曲线、混淆矩阵、每类 P/R/F1、错分样本
├── visualize_data.py         # 样本展示与类别分布
├── predict.py                # 未见样本预测（对比图 + 概率）
├── build_report.py           # 读取 outputs/logs 生成 Word 报告
├── web_app.py                # Flask 上传识别页面（优先加载 CNN 模型）
├── main.py                   # 旧版：MLP 续训脚本（保留作对照）
├── my_mnist_model.keras      # 旧版全连接模型（97.93%）
├── cnn_mnist_model.keras     # 本版 CNN 模型（99.47%）
├── outputs/figures/          # 训练曲线、混淆矩阵、预测与错分样本图
├── outputs/logs/             # 逐轮 CSV 日志、history、评价指标、层参数表
├── outputs/screenshots/      # 本人训练过程窗口截图
├── requirements.txt
└── README.md
```

## 网页端图片预处理

MNIST 为黑底白字、数字居中的 28×28 灰度图，而上传照片通常是白底黑字且尺寸不一，因此网页端依次做：
灰度化 → 按平均亮度自动反色 → 阈值去噪 → 按非零像素求包围盒 → 等比缩放到最长边 20 像素 →
居中放入 28×28 黑底画布 → 归一化 → 送入模型取最大概率类别。

## 说明与局限

- 99.47% 是 MNIST 测试集上的结果，训练与测试同分布；换成自己拍照的图片准确率会明显下降。
- 网页端的阈值分割对阴影、纸面纹理敏感，是实际使用中最常见的失败原因。
- 可继续改进：用 GlobalAveragePooling 替换 401,408 参数的 fc1、加入弹性形变与 TTA、
  用自拍数字照片微调、改用 SGD+动量或 AdamW 做对照实验。
