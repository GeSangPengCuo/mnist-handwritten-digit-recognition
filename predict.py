import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt

# 1.加载你之前训练保存好的模型
model = tf.keras.models.load_model("my_mnist_model.keras")

# 2.加载MNIST测试数据集（这里拿数据集里现成的手写图片来测试）
(_, _), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
x_test = x_test / 255.0  # 和训练时一样归一化

# ========== 选一张图片测试 ==========
# 修改这里的数字，0~9999，切换不同的测试图片
index =9999
img = x_test[index]
true_label = y_test[index]

# 模型要求增加一个维度：(28,28) → (1,28,28)
img_input = np.expand_dims(img, axis=0)

# 3.交给模型预测
predict_result = model.predict(img_input, verbose=0)
pred_num = np.argmax(predict_result)

# 4.输出结果
print(f"图片真实数字：{true_label}")
print(f"模型识别出来的数字：{pred_num}")

# 把图片弹出来看
plt.imshow(img, cmap="gray")
plt.title(f"真实:{true_label}, 预测:{pred_num}")
plt.show()
