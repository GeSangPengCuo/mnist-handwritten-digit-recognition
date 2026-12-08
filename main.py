import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import tensorflow as tf
from tensorflow.keras import layers
from tensorflow.keras.callbacks import EarlyStopping

# 加载之前保存好的模型
model = tf.keras.models.load_model("my_mnist_model.keras")

# 加载数据集
(x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
x_train, x_test = x_train / 255.0, x_test / 255.0

# 继续再训练3轮！接着上次的学习进度继续学
model.fit(x_train, y_train, epochs=3)
# 在model.fit里面加上回调
early_stop = EarlyStopping(monitor='val_loss', patience=2)
model.fit(x_train, y_train, epochs=3, validation_split=0.1, callbacks=[early_stop])

# 评估
test_loss, test_acc = model.evaluate(x_test,  y_test, verbose=2)
print('测试集准确率:', test_acc)

# 再次覆盖保存，更新模型
model.save("my_mnist_model.keras")

#添加 TensorBoard，可视化训练曲线（损失、准确率）
from tensorflow.keras.callbacks import TensorBoard
tb = TensorBoard(log_dir="logs")
model.fit(x_train, y_train, epochs=3, validation_split=0.1, callbacks=[early_stop, tb])

