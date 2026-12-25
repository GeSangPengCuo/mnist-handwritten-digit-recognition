# -*- coding: utf-8 -*-
"""
MNIST 手写数字识别 · 图片上传小页面
运行：
    python web_app.py
然后浏览器打开：http://127.0.0.1:5000
"""
import base64
import io
import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np
import tensorflow as tf
from PIL import Image
from flask import Flask, request, render_template_string

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 优先加载卷积网络模型；若尚未训练，则回退到早期的全连接模型
CNN_MODEL = os.path.join(BASE_DIR, "cnn_mnist_model.keras")
MLP_MODEL = os.path.join(BASE_DIR, "my_mnist_model.keras")
MODEL_PATH = CNN_MODEL if os.path.exists(CNN_MODEL) else MLP_MODEL

app = Flask(__name__)
model = tf.keras.models.load_model(MODEL_PATH)

# 简单的内存缓存，避免每次请求都重新编码图片
LAST_RESULT = {}


def preprocess(image: Image.Image) -> np.ndarray:
    """把用户上传的任意图片处理成 MNIST 风格：28x28、白底黑字转黑底白字、居中。"""
    img = image.convert("L")

    # 先缩放到一个较小尺寸，便于求包围盒
    img.thumbnail((200, 200), Image.LANCZOS)
    arr = np.array(img)

    # MNIST 是黑底白字；如果原图整体偏亮（白底黑字），先反色
    if arr.mean() > 127:
        arr = 255 - arr

    # 阈值去噪，找到数字的包围盒
    mask = arr > 60
    ys, xs = np.where(mask)
    if len(xs) > 0:
        x0, x1 = xs.min(), xs.max()
        y0, y1 = ys.min(), ys.max()
        crop = arr[y0:y1 + 1, x0:x1 + 1]
    else:
        crop = arr

    # 等比缩放到最长边 20，再居中放到 28x28 黑底画布上（和 MNIST 一致）
    h, w = crop.shape
    scale = 20.0 / max(h, w)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    resized = Image.fromarray(crop).resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new("L", (28, 28), 0)
    canvas.paste(resized, ((28 - new_w) // 2, (28 - new_h) // 2))

    x = np.array(canvas, dtype=np.float32) / 255.0
    # 卷积模型的输入形状为 (1, 28, 28, 1)
    return x.reshape(1, 28, 28, 1), canvas


def image_to_data_uri(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


PAGE = """
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MNIST 手写数字识别</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family:"Microsoft YaHei",system-ui,sans-serif;
         background:#f4f7fa; color:#1f2d3d; }
  .wrap { max-width:760px; margin:40px auto; padding:0 16px; }
  .card { background:#fff; border-radius:14px; padding:28px 30px;
          box-shadow:0 8px 30px rgba(31,111,139,.10); }
  h1 { font-size:22px; margin:0 0 6px; color:#1f6f8b; }
  .sub { color:#6b7a88; font-size:13px; margin-bottom:22px; }
  .drop { border:2px dashed #9dc3d1; border-radius:10px; padding:26px;
          text-align:center; color:#5a7180; cursor:pointer; transition:.2s; }
  .drop:hover { background:#f0f8fb; border-color:#1f6f8b; }
  input[type=file] { display:none; }
  button { margin-top:16px; width:100%; border:0; border-radius:8px;
           background:#1f6f8b; color:#fff; font-size:15px; padding:12px;
           cursor:pointer; }
  button:hover { background:#185a70; }
  .err { color:#c0392b; margin-top:12px; font-size:14px; }
  .result { margin-top:24px; display:none; gap:20px; align-items:center;
            border-top:1px solid #e6edf1; padding-top:20px; }
  .result.show { display:flex; flex-wrap:wrap; }
  .digit { font-size:64px; font-weight:700; color:#1f6f8b; line-height:1; }
  .meta { flex:1; min-width:220px; }
  .bar { height:8px; background:#e8eef2; border-radius:4px; overflow:hidden;
         margin:6px 0 12px; }
  .bar > i { display:block; height:100%; background:linear-gradient(90deg,#3aa6c4,#1f6f8b); }
  .small { font-size:12px; color:#8494a1; }
  .imgs { display:flex; gap:14px; margin-top:14px; }
  .imgs figure { margin:0; text-align:center; font-size:12px; color:#6b7a88; }
  .imgs img { width:96px; height:96px; border:1px solid #dde6eb; border-radius:8px;
              image-rendering:pixelated; background:#000; }
</style>
</head>
<body>
<div class="wrap">
  <div class="card">
    <h1>手写数字识别</h1>
    <div class="sub">上传一张 0–9 的手写数字图片（建议白底黑字、数字居中），模型会给出识别结果与置信度。</div>
    <form method="post" enctype="multipart/form-data" id="f">
      <label class="drop" for="file">
        点击选择图片，或把图片拖到这里
        <input id="file" name="image" type="file" accept="image/*" required>
      </label>
      <button type="submit">开始识别</button>
    </form>
    {% if error %}<div class="err">{{ error }}</div>{% endif %}
    {% if result %}
    <div class="result show">
      <div class="digit">{{ result.digit }}</div>
      <div class="meta">
        <div>置信度：{{ '%.1f'|format(result.confidence * 100) }}%</div>
        <div class="bar"><i style="width:{{ result.confidence * 100 }}%"></i></div>
        <div class="small">模型：CNN（4 层卷积 + 批归一化 + 全连接分类头），输入 28×28 灰度图</div>
        <div class="imgs">
          <figure><img src="{{ result.original }}"><figcaption>原图</figcaption></figure>
          <figure><img src="{{ result.processed }}"><figcaption>预处理后</figcaption></figure>
        </div>
      </div>
    </div>
    {% endif %}
  </div>
</div>
<script>
const f = document.getElementById('f');
const fileInput = document.getElementById('file');
const drop = document.querySelector('.drop');
fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) drop.textContent = fileInput.files[0].name;
});
['dragover','dragenter'].forEach(e => drop.addEventListener(e, ev => {
  ev.preventDefault(); drop.style.background = '#e6f4f9';
}));
['dragleave','drop'].forEach(e => drop.addEventListener(e, ev => {
  ev.preventDefault(); drop.style.background = '';
}));
drop.addEventListener('drop', ev => {
  if (ev.dataTransfer.files.length) {
    fileInput.files = ev.dataTransfer.files;
    drop.textContent = fileInput.files[0].name;
  }
});
</script>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    return render_template_string(PAGE, result=None, error=None)


@app.route("/predict", methods=["POST"])
def predict():
    file = request.files.get("image")
    if not file or not file.filename:
        return render_template_string(PAGE, result=None, error="请先选择一张图片。")

    try:
        image = Image.open(io.BytesIO(file.read()))
        x, processed = preprocess(image)
        probs = model.predict(x, verbose=0)[0]
        digit = int(np.argmax(probs))
        confidence = float(probs[digit])

        result = {
            "digit": digit,
            "confidence": confidence,
            "original": image_to_data_uri(image.convert("RGB")),
            "processed": image_to_data_uri(processed),
        }
        return render_template_string(PAGE, result=result, error=None)
    except Exception as exc:  # noqa: BLE001
        return render_template_string(PAGE, result=None,
                                       error=f"图片处理失败：{exc}")


if __name__ == "__main__":
    print("模型加载完成，打开 http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
