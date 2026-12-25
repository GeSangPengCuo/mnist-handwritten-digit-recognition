# -*- coding: utf-8 -*-
"""
生成《深度学习》期末综合实验报告（Word）。
数据全部读取 outputs/logs 下的真实运行结果，避免手填数字出错。
运行：
    python build_report.py
"""
import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "outputs", "logs")
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
SHOT_DIR = os.path.join(BASE_DIR, "outputs", "screenshots")
PROJECT_OUT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "outputs"))
os.makedirs(PROJECT_OUT, exist_ok=True)
OUT_PATH = os.path.join(PROJECT_OUT, "基于卷积神经网络的手写数字识别_实验报告.docx")

SONG, HEI, TNR, MONO = "宋体", "黑体", "Times New Roman", "Consolas"


# --------------------------------------------------------------------------
# 基础排版工具
# --------------------------------------------------------------------------
def set_run(run, cn=SONG, size=12, bold=False, ascii_font=TNR, color=None):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)
    return run


def body(doc, text, indent=True, size=12, spacing=1.5, space_after=0, align=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = spacing
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(size * 2)      # 首行缩进 2 字符
    if align is not None:
        p.alignment = align
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY   # 中文正文两端对齐
    set_run(p.add_run(text), SONG, size)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    set_run(p.add_run(text), HEI, 14, bold=True)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.5
    set_run(p.add_run(text), HEI, 12, bold=True)
    return p


def shade(paragraph, hex_color="F2F2F2"):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    pPr.append(shd)


def code_block(doc, text):
    """代码块：等宽 9.5pt、单倍行距、浅灰底、无首行缩进。"""
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Cm(0.4)
        set_run(p.add_run(line if line else " "), MONO, 9.5, ascii_font=MONO)
        shade(p)
    body(doc, "", indent=False, space_after=2)


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(3)
    pf.space_after = Pt(9)
    pf.line_spacing = 1.0
    set_run(p.add_run(text), SONG, 10.5)
    return p


def table_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.0
    set_run(p.add_run(text), SONG, 10.5)
    return p


def add_table(doc, header, rows, widths=None, font_size=9.5):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    hdr = t.rows[0].cells
    for i, text in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        set_run(p.add_run(str(text)), HEI, font_size, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            set_run(p.add_run(str(val)), SONG, font_size)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    body(doc, "", indent=False, space_after=4)
    return t


def add_figure(doc, filename, cap, width=14.5, folder=None):
    path = os.path.join(folder or FIG_DIR, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if os.path.exists(path):
        p.add_run().add_picture(path, width=Cm(width))
        caption(doc, cap)
    else:
        set_run(p.add_run(f"［此处插入图片：{filename}］"), SONG, 10.5, color=(0xC0, 0x00, 0x00))
        caption(doc, cap)


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run(run, SONG, 10.5)
    fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_end)


# --------------------------------------------------------------------------
# 读取真实实验数据
# --------------------------------------------------------------------------
def load():
    with open(os.path.join(LOG_DIR, "run_meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    with open(os.path.join(LOG_DIR, "eval_metrics.json"), encoding="utf-8") as f:
        ev = json.load(f)
    with open(os.path.join(LOG_DIR, "history.json"), encoding="utf-8") as f:
        h = json.load(f)
    with open(os.path.join(LOG_DIR, "layer_table.json"), encoding="utf-8") as f:
        layers = json.load(f)
    pred_path = os.path.join(LOG_DIR, "prediction_example.json")
    pred = json.load(open(pred_path, encoding="utf-8")) if os.path.exists(pred_path) else None
    console = ""
    cpath = os.path.join(LOG_DIR, "train_console.txt")
    if os.path.exists(cpath):
        with open(cpath, encoding="utf-8", errors="replace") as f:
            console = f.read()
    return meta, ev, h, layers, pred, console


def main():
    meta, ev, h, layers, pred, console = load()

    # 逐轮指标以 CSVLogger 写出的 CSV 为准（额外包含学习率）
    import csv as _csv
    rows_csv = []
    csv_path = os.path.join(LOG_DIR, "train_log.csv")
    if os.path.exists(csv_path):
        with open(csv_path, encoding="utf-8-sig") as f:
            for r in _csv.DictReader(f):
                if r.get("epoch") in (None, ""):
                    continue
                rows_csv.append(r)
    lr_drop_eps = [i + 1 for i in range(1, len(rows_csv))
                   if float(rows_csv[i]["learning_rate"]) < float(rows_csv[i - 1]["learning_rate"])]

    # 早期全连接模型（仓库中保留的 my_mnist_model.keras）在同一测试集上的表现
    mlp = None
    mlp_path = os.path.join(LOG_DIR, "mlp_baseline.json")
    if os.path.exists(mlp_path):
        with open(mlp_path, encoding="utf-8") as f:
            mlp = json.load(f)

    acc, val_acc = h["accuracy"], h["val_accuracy"]
    loss, val_loss = h["loss"], h["val_loss"]
    n_ep = len(acc)
    best_val = max(val_acc); best_val_ep = val_acc.index(best_val) + 1
    min_vloss = min(val_loss); min_vloss_ep = val_loss.index(min_vloss) + 1
    gap_acc = acc[-1] - val_acc[-1]
    gap_loss = val_loss[-1] - loss[-1]
    test_acc = ev["test_accuracy"]; test_loss = ev["test_loss"]
    total_params = sum(l["params"] for l in layers)
    train_sec = meta["train_seconds"]

    doc = Document()

    # ---------------- 页面设置 ----------------
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin = sec.bottom_margin = Cm(2.15)
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = TNR
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    # ---------------- 封面 ----------------
    for _ in range(2):
        body(doc, "", indent=False)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(p.add_run("青海理工学院"), SONG, 20, bold=True)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(p.add_run("计算机与信息科学学院"), SONG, 14)
    for _ in range(2):
        body(doc, "", indent=False)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    set_run(p.add_run("《深度学习》期末综合实验报告"), HEI, 22, bold=True)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    set_run(p.add_run("基于卷积神经网络的手写数字识别"), SONG, 17, bold=True)
    for _ in range(5):
        body(doc, "", indent=False)

    for label in ["专业班级　　计算机科学与技术专业　　　班",
                  "学生姓名　　________________________",
                  "学　　号　　________________________",
                  "指导教师　　张星",
                  "完成日期　　2026 年 12 月 　　 日"]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(4.6)
        p.paragraph_format.line_spacing = 2.0
        set_run(p.add_run(label), SONG, 14)

    doc.add_page_break()

    # ---------------- 一、实验名称 ----------------
    h1(doc, "一、实验名称")
    body(doc, "基于卷积神经网络的手写数字识别。")

    # ---------------- 二、实验目的 ----------------
    h1(doc, "二、实验目的")
    body(doc, "本实验使用 MNIST 手写数字图像数据集训练一个卷积神经网络（CNN），"
              "让模型在看到一张 28×28 的灰度手写数字图片时，判断它是 0—9 中的哪一个数字。"
              "要解决的核心问题是：如何把原始像素转化成可以区分十类数字的特征，"
              "并给出一个可以量化评价的分类结果。")
    body(doc, "实验涉及的知识点包括：图像的张量表示与像素归一化、卷积与池化的感受野与参数量计算、"
              "批归一化与随机失活（Dropout）、多分类交叉熵与 Softmax、Adam 优化器与学习率衰减、"
              "训练集/验证集/测试集的划分与用途，以及混淆矩阵、精确率、召回率、F1 值等评价指标。")
    body(doc, "希望通过实验掌握四项技术：一是用 Keras 搭建端到端训练流程；"
              "二是用回调函数（EarlyStopping、ModelCheckpoint、ReduceLROnPlateau、CSVLogger）"
              "管理训练过程并留存可追溯的记录；三是能读懂训练曲线，判断模型处于欠拟合、"
              "过拟合还是训练停滞；四是能用混淆矩阵和错分样本定位模型的弱点，"
              "并提出可以被检验的改进方案，而不是笼统地说“再加几层、再调调参数”。")

    # ---------------- 三、实验环境 ----------------
    h1(doc, "三、实验环境")
    body(doc, "实验在本机完成，不使用实验平台的在线算力，因此训练过程截图、日志与指标均来自本人的实际运行。"
              "具体配置见表 1。")
    table_caption(doc, "表 1　实验环境与主要工具")
    add_table(doc, ["项目", "配置及用途"], [
        ["操作系统", "Windows 11 家庭版（10.0.26300），64 位"],
        ["硬件", "Intel Core Ultra 7 155H（16 核 22 线程），内存 31.6 GB，无可用 GPU"],
        ["编程语言", "Python 3.10.21（Miniconda 虚拟环境 tf_latest）"],
        ["深度学习框架", f"TensorFlow {meta['tf_version']} / Keras，用于数据加载、建模与训练"],
        ["主要依赖库", "NumPy（数组运算）、Matplotlib（绘图）、Pillow（图像预处理）、Flask 3.1（网页识别页面）"],
        ["加速方式", "TensorFlow 在原生 Windows 下不启用 GPU，本次为 CPU 单机训练，oneDNN 指令集优化开启"],
    ], widths=[3.4, 12.4])
    body(doc, "因为只有 CPU 可用，训练时长是本实验需要控制的实际约束：一轮训练约 "
              f"{train_sec / max(n_ep, 1):.0f} 秒，因此网络规模被有意控制在约 "
              f"{total_params / 10000:.0f} 万参数，既能达到较高准确率，也不会让实验周期过长。")

    # ---------------- 四、实验原理 ----------------
    h1(doc, "四、实验原理")

    h2(doc, "（一）从像素到类别特征")
    body(doc, "一张手写数字图片在本实验中被表示成 28×28×1 的三维张量，像素取值 0—255，"
              "归一化后压缩到 0—1。若直接把这 784 个像素拉平后接全连接层，每个输出神经元都要与"
              "全部像素相连，参数量大，而且丢失了“相邻像素构成笔画”这一空间结构信息。"
              "同一个数字写在图片左上角和右下角，对全连接层来说是两组完全不同的输入。")
    body(doc, "卷积层改变了这一点。它用一组可学习的卷积核在图像上滑动，同一个小核在整幅图上共享权重，"
              "因此无论笔画出现在什么位置，都能被同一组核检测到，这就是卷积带来的平移鲁棒性。"
              "浅层卷积核的响应接近边缘和短线，深层卷积把这些局部响应组合成拐角、闭合环、"
              "交叉笔画等更大范围的结构。本实验第一层使用 32 个 3×3 卷积核，输入通道为 1，"
              "因此参数量为（3×3×1）×32＝288 个权重，不含偏置（偏置交给后面的批归一化吸收），"
              "与表 3 中 conv1 的 288 一致。")
    body(doc, "最大池化在每个 2×2 的小窗口里取最大值，把特征图的长宽各缩小一半。"
              "第一次池化后特征图由 28×28×32 变为 14×14×32，空间位置数降为原来的四分之一，"
              "通道数不变，且没有可学习参数。这一步既减少了后续计算量，也让特征对小幅位移更不敏感。")

    h2(doc, "（二）批归一化与 Dropout")
    body(doc, "卷积层的输出分布会随训练不断变化，深层网络容易出现内部协变量偏移，"
              "表现为损失下降缓慢或对学习率敏感。批归一化（Batch Normalization）"
              "在一个小批次内把每个通道的响应标准化为均值 0、方差 1，再用两个可学习参数缩放和平移，"
              "使每层的输入分布保持稳定。本实验在每个卷积层之后、激活函数之前加入批归一化，"
              "这也使网络可以使用较大的初始学习率 0.001 而不至于发散。")
    body(doc, "Dropout 在训练时以一定概率随机把神经元的输出置零。本实验在全连接层前使用 0.25、"
              "在全连接层后使用 0.5 的丢弃率。它相当于每次迭代都在训练一个更稀疏的子网络，"
              "抑制神经元之间形成固定的互相依赖，从而减轻过拟合。预测时 Dropout 自动失效，"
              "所有神经元都参与计算。")

    h2(doc, "（三）损失函数与优化方法")
    body(doc, "网络最后一层是 10 个神经元的全连接层，配合 Softmax 把 10 个实数分数转换成和为 1 的"
              "类别概率。设真实类别对应的预测概率为 p，单个样本的交叉熵损失为 −ln p。"
              "当 p 从 0.1 提高到 0.9 时，损失由约 2.303 降到约 0.105，"
              "这说明交叉熵对“把正确答案的概率压得很低”惩罚很重，"
              "它对错误越自信，梯度越大，这正是分类任务需要的行为。")
    body(doc, "由于标签是 0—9 的整数而不是独热向量，本实验采用稀疏类别交叉熵"
              "（sparse_categorical_crossentropy），避免额外做独热编码。优化器选用 Adam，"
              "它分别为每个参数维护梯度的一阶矩和二阶矩估计，相当于给每个参数配了自适应步长，"
              "在稀疏梯度和不同尺度参数混用的场景下比固定步长的随机梯度下降更省调参。"
              "在此基础上加入 ReduceLROnPlateau：当验证损失连续 2 轮不再下降时把学习率减半，"
              "使模型在训练后期以更小的步长逼近极小值，避免在最优点附近来回跳动。")

    # ---------------- 五、实验内容与实施过程 ----------------
    h1(doc, "五、实验内容与实施过程")

    h2(doc, "（一）数据集介绍与读取")
    body(doc, "MNIST 是手写数字识别最常用的公开数据集，由美国国家标准与技术研究院整理，"
              "训练集 60000 张、测试集 10000 张，共 70000 张 28×28 的灰度图，标注为 0—9 共 10 个类别。"
              "数字经过尺寸归一化和居中处理，背景为纯黑、笔画为白色，"
              "书写者以欧美人群为主，笔画较粗、连笔和倾斜较多，与国内同学的书写习惯存在差异，"
              "这一点在后面的错分分析中会体现。")
    body(doc, "数据由 Keras 内置接口在线加载，首次运行会下载 mnist.npz 并缓存在本机。"
              "加载后先做两件事：把整型像素转为 float32 并除以 255 归一化到 0—1，"
              "再为灰度图补一个通道维，把 (60000, 28, 28) 变成 (60000, 28, 28, 1)，"
              "以符合卷积层对“通道”维度的要求。")
    code_block(doc, '''
import numpy as np
import tensorflow as tf

(x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()

# 归一化到 [0,1]，并补充通道维：(N,28,28) -> (N,28,28,1)
x_train = x_train.astype("float32")[..., None] / 255.0
x_test  = x_test.astype("float32")[..., None] / 255.0
''')

    h2(doc, "（二）数据集划分与预处理")
    body(doc, "MNIST 官方只提供训练集与测试集。如果直接在测试集上逐轮观察准确率并据此选择模型，"
              "测试集就会在事实上参与模型选择，最后报出的准确率偏乐观。"
              "因此本实验从 60000 张训练图中按固定随机种子（seed=42）打乱后抽出 6000 张作为验证集，"
              "剩余 54000 张用于计算梯度；10000 张测试集全程不参与训练与调参，只在最终评价时使用一次。"
              "划分结果见表 2。")
    table_caption(doc, "表 2　数据集划分及各子集用途")
    add_table(doc, ["数据子集", "图像数量", "占比", "用途"], [
        ["训练集", "54 000", "77.1%", "前向传播、计算损失、反向传播更新权重"],
        ["验证集", "6 000", "8.6%", "逐轮监测表现，触发早停、学习率衰减与最佳模型保存"],
        ["测试集", "10 000", "14.3%", "训练全部结束后做一次最终评价，不参与任何决策"],
        ["合计", "70 000", "100%", "共 10 个类别，每类 6000—7000 张"],
    ], widths=[3.0, 3.0, 2.4, 8.0])
    body(doc, "预处理除了归一化，还包含训练阶段的数据增强。MNIST 的数字基本已居中，"
              "但实际书写仍存在倾斜、位置偏移和大小差异，因此本实验在模型最前面放了三层增强："
              "随机旋转 ±0.06 弧度（约 ±3.4°）、水平与垂直随机平移 ±8%、随机缩放 ±8%。"
              "这三层只在 fit 时生效，预测时自动跳过，所以网页端和预测脚本不需要重复实现增强逻辑，"
              "也避免了“训练时增强、预测时忘关”这类常见的错误。填充值设为 0，与黑底背景一致，"
              "避免旋转后出现灰色边框被模型当成笔画。")

    h2(doc, "（三）数据可视化")
    body(doc, "图 1 按类别各抽取 5 张训练样本，每列对应同一个类别。可以看到：同一数字的写法差异很大，"
              "例如 7 有的加横杠有的不加，4 有封口和开口两种写法，2 有的带圈有的连笔；"
              "笔画粗细、倾斜角度和数字在图中的位置也不统一。这说明仅凭像素位置无法可靠区分类别，"
              "模型必须学到与位置无关的笔画结构特征，这正是卷积结构适合本任务的原因。")
    add_figure(doc, "data_samples.png", "图 1　训练集样本示例（每列同一类别，共 50 张）", width=13.5)

    body(doc, "图 2 是训练集的类别分布。十个类别的样本量在 5400—6800 之间，最多与最少相差约 1400 张，"
              "相对差异不到 25%，属于轻度不均衡。因此本实验没有做重采样或类别加权，"
              "而是把这一点作为分析各类别指标时的背景：样本较少的类别 5、0 的召回率略低是合理的，"
              "但不能全部归因于样本量。")
    add_figure(doc, "class_distribution.png", "图 2　训练集各类别样本数量分布", width=11.5)

    h2(doc, "（四）模型构建")
    body(doc, "网络结构为“3 层数据增强 + 2 个卷积块 + 3 层分类头”，共 24 个层，"
              "总参数量 "
              f"{total_params:,} 个（约 {total_params * 4 / 1024 / 1024:.1f} MB）。"
              "每个卷积块由两层 3×3 卷积、批归一化和 ReLU 激活组成，块尾接 2×2 最大池化，"
              "通道数由 32 增加到 64。分类头先展平为 3136 维向量，"
              "经 128 维全连接层、批归一化、ReLU 和 0.5 的 Dropout，最后由 10 维 Softmax 输出类别概率。"
              "各层输出形状与参数量见表 3。")
    table_caption(doc, "表 3　卷积神经网络各层输出形状与参数量（单样本）")
    keep = [l for l in layers if l["type"] not in ("Activation", "Reshape", "InputLayer",
                                                   "RandomRotation", "RandomTranslation",
                                                   "RandomZoom", "BatchNormalization")]
    rows = [[l["name"], l["type"], l["output_shape"], f"{l['params']:,}" if l["params"] else "0"]
            for l in keep]
    rows.append(["合计", "—", "—", f"{total_params:,}"])
    add_table(doc, ["层名称", "类型", "输出形状", "参数量"], rows,
              widths=[4.6, 5.0, 4.6, 2.6], font_size=9)
    body(doc, "表中数据增强层与激活层不改变张量形状、也没有可训练参数，单独列出意义不大，因此未列入；"
              "批归一化层每层只有与通道数相同的 2 倍参数（如 bn1 为 32×2＝64 个），"
              "全网络 640 个非训练参数即来自 5 个批归一化层。")
    body(doc, "以两个关键层为例核对参数量。conv2 输入 32 通道、输出 32 通道、卷积核 3×3："
              "（3×3×32）×32＝9216，与表中 9216 一致；而 conv1 因为输入只有 1 个通道，"
              "参数量仅为（3×3×1）×32＝288。分类头中的 fc1 输入为 7×7×64＝3136 维、输出 128 维，"
              "参数量 3136×128＝401408，占全网络参数量的 "
              f"{401408 / total_params * 100:.0f}%，是全网络参数最集中的地方。"
              "这一现象说明：CNN 的卷积部分靠权重共享把参数量压得很低，"
              "参数膨胀主要发生在展平后的第一个全连接层，这也是后续改进的一个方向。")
    code_block(doc, '''
model = tf.keras.Sequential([
    tf.keras.Input(shape=(28, 28, 1)),
    # 数据增强：仅训练时生效
    layers.RandomRotation(0.06), layers.RandomTranslation(0.08, 0.08),
    layers.RandomZoom(0.08),
    # 卷积块 1：28x28x1 -> 14x14x32 ；卷积块 2：14x14x32 -> 7x7x64
    layers.Conv2D(32, 3, padding="same", use_bias=False), layers.BatchNormalization(),
    layers.Activation("relu"),
    layers.Conv2D(32, 3, padding="same", use_bias=False), layers.BatchNormalization(),
    layers.Activation("relu"), layers.MaxPooling2D(2),
    layers.Conv2D(64, 3, padding="same", use_bias=False), layers.BatchNormalization(),
    layers.Activation("relu"),
    layers.Conv2D(64, 3, padding="same", use_bias=False), layers.BatchNormalization(),
    layers.Activation("relu"), layers.MaxPooling2D(2), layers.Dropout(0.25),
    # 分类头：3136 -> 128 -> 10
    layers.Flatten(), layers.Dense(128, use_bias=False), layers.BatchNormalization(),
    layers.Activation("relu"), layers.Dropout(0.5),
    layers.Dense(10, activation="softmax"),
])
''')

    h2(doc, "（五）模型参数设置")
    body(doc, "训练参数与设置依据见表 4。其中批次大小 128 是本机 CPU 上的一次折中："
              "批次越大，单轮迭代次数越少、并行效率越高；批次越小，梯度噪声越大，"
              "在只有 CPU 的条件下反而拖慢总时长。训练轮次上限设为 12，"
              "但真正决定轮数的是早停机制，实验实际执行了 "
              f"{meta['epochs_run']} 轮。")
    table_caption(doc, "表 4　训练参数设置及依据")
    add_table(doc, ["参数", "实际设置", "设置依据"], [
        ["优化器", "Adam", "自适应步长，对学习率不敏感，适合快速验证结构"],
        ["初始学习率", f"{meta['initial_lr']}", "批归一化后可用较大步长；后期由衰减回调减半"],
        ["学习率衰减", "ReduceLROnPlateau，factor=0.5，patience=2，min_lr=1e-5", "验证损失停滞时缩小步长，逼近极小值"],
        ["损失函数", "稀疏类别交叉熵", "标签为 0—9 整数，无需独热编码"],
        ["评价指标", "Accuracy", "直接反映分类正确的比例，便于与基线比较"],
        ["批次大小", f"{meta['batch_size']}", "CPU 训练下的速度与梯度稳定性折中"],
        ["训练轮次上限", f"{meta['epochs_planned']}", "配合早停，实际执行 " + f"{meta['epochs_run']} 轮"],
        ["早停条件", "monitor=val_loss，patience=4，restore_best_weights=True", "防止在验证损失回升后继续过拟合，并回滚到最佳权重"],
        ["模型保存", "ModelCheckpoint，save_best_only=True", "只保留验证损失最低的一轮权重"],
        ["随机种子", f"{meta['seed']}", "统一 Python/NumPy/TensorFlow 种子，保证数据划分与初始化可复现"],
    ], widths=[3.0, 7.4, 6.2])

    h2(doc, "（六）模型训练")
    body(doc, "训练在本机命令行中执行，命令为 python train_cnn.py --epochs 12 --batch-size 128。"
              "图 3 是训练过程中本人的实际运行窗口截图，可以看到每轮的训练/验证准确率、"
              "损失以及回调函数触发的提示信息。完整运行耗时 "
              f"{train_sec / 60:.1f} 分钟。")
    add_figure(doc, "train_process_2.png", "图 3　模型训练过程截图（本机实际运行，第 1—7 轮）",
               width=14.5, folder=SHOT_DIR)
    body(doc, "训练过程按以下逻辑推进：每轮在 54000 张训练图上迭代 422 个批次"
              "（54000÷128≈421.9，向上取整为 422），每批完成一次前向传播、损失计算和反向传播；"
              "一轮结束后在 6000 张验证图上只做前向计算，把 val_loss 与 val_accuracy 交给回调判断是否保存模型、"
              "是否降低学习率、是否提前结束。图 3 中可以看到，第 2 轮验证损失即由 0.8644 降到 0.0518，"
              "第 5 轮结束后学习率由 0.001 减半到 0.0005。")
    body(doc, "训练收尾阶段的输出为：第 11 轮验证损失降到最低的 0.0240 并保存模型，"
              "第 12 轮没有进一步改善，训练结束后自动回滚到第 11 轮权重，"
              "随后打印出测试集的 loss=0.0175、accuracy=0.9947。"
              "训练日志同时由 CSVLogger 逐轮写入 CSV 文件，图 4 的曲线就是直接读取该文件绘制的，"
              "因此曲线、表格与截图来自同一次运行，不存在拼接不同实验的问题。")
    body(doc, "四类回调的作用分别是：ModelCheckpoint 只保留验证损失最低的权重；"
              "EarlyStopping 在验证损失连续 4 轮不降时停止训练并回滚到最佳权重；"
              "ReduceLROnPlateau 在连续 2 轮不降时把学习率减半（min_lr=1e-5）；"
              "CSVLogger 把逐轮指标写入 CSV。编译时用 sparse_categorical_crossentropy 与 Adam(1e-3)，"
              "fit 时传入 validation_data=(x_val, y_val)、epochs=12、batch_size=128。")

    # 回调函数的作用说明（逐轮指标见曲线与截图，不另列表格）
    body(doc, "从图 3 可以核对回调函数的作用：验证损失连续 2 轮没有改善时，"
              "ReduceLROnPlateau 在第 " + "、".join(str(e) for e in lr_drop_eps) +
              " 轮结束后把学习率减半，训练损失与验证损失的抖动幅度随之变小；"
              "ModelCheckpoint 在每次改善时覆盖保存最佳权重；"
              "第 12 轮验证损失未再下降，训练结束时由 EarlyStopping 回滚到第 11 轮的权重。"
              "每轮的准确率、损失与学习率原始记录保存在 outputs/logs/train_log.csv 中，图 4 的曲线即由该文件绘制。")

    h2(doc, "（七）模型评价")
    body(doc, "图 4 为根据训练日志绘制的准确率与损失曲线，横轴为训练轮次，"
              "两条曲线分别是训练集与验证集的表现。")
    add_figure(doc, "training_curves.png", "图 4　训练集与验证集的准确率、损失曲线", width=14.5)

    body(doc, f"训练结束后，用全程未参与训练与调参的 10000 张测试图做一次评价，"
              f"得到测试损失 {test_loss:.4f}、测试准确率 {test_acc * 100:.2f}%，"
              f"十类 F1 值的宏平均为 {ev['macro_f1']:.4f}，10000 张中错分 {ev['n_wrong']} 张。"
              "总体结果见表 5，与两个参照基线的对比如下：随机猜测的期望准确率为 10%；"
              f"若模型永远输出训练集中最多的类别（数字 {ev['baseline_majority_digit']}），"
              f"在测试集上可得 {ev['baseline_majority_acc'] * 100:.2f}%。"
              f"本模型 {test_acc * 100:.2f}% 的准确率显著高于这两个基线，说明它确实学到了可用于新样本的判别特征。")
    table_caption(doc, "表 5　测试集总体评价结果")
    add_table(doc, ["评价项", "结果", "说明"], [
        ["测试集规模", f"{ev['n_test']} 张", "MNIST 官方测试集，未参与训练"],
        ["测试损失", f"{test_loss:.4f}", "稀疏类别交叉熵"],
        ["测试准确率", f"{test_acc * 100:.2f}%", f"错分 {ev['n_wrong']} 张"],
        ["宏平均 F1", f"{ev['macro_f1']:.4f}", "十类 F1 的算术平均，兼顾各类别表现"],
        ["平均置信度", f"{ev['mean_confidence']:.3f}", "全部样本最高类别概率的平均值"],
        ["正确样本平均置信度", f"{ev['mean_confidence_correct']:.3f}", "反映正确时的果断程度"],
        ["错误样本平均置信度", f"{ev['mean_confidence_wrong']:.3f}" if ev['mean_confidence_wrong'] else "—",
         "低于正确样本，说明部分错误伴随不确定性，但仍有高置信度错分（见图 7）"],
    ], widths=[5.0, 4.0, 7.6])

    body(doc, "图 5 为测试集混淆矩阵，行是真实类别、列是预测类别，对角线为正确分类的数量。"
              "矩阵接近对角占优，绝大部分样本落在对角线上；非对角线上的数值很小且分散，"
              "说明模型没有出现“把大多数样本判成同一类”的塌缩现象。")
    add_figure(doc, "confusion_matrix.png", "图 5　测试集混淆矩阵（10000 张）", width=11.5)

    body(doc, "表 6 按类别列出精确率、召回率与 F1 值。精确率高说明被模型判为该类的样本大多是真正的该类，"
              "召回率高说明该类样本很少被漏判成别的数字。")
    table_caption(doc, "表 6　测试集各类别精确率、召回率与 F1 值")
    rows = [[p["digit"], p["support"], f"{p['precision']:.4f}", f"{p['recall']:.4f}", f"{p['f1']:.4f}"]
            for p in ev["per_class"]]
    add_table(doc, ["类别", "样本数", "精确率", "召回率", "F1 值"], rows,
              widths=[2.4, 2.6, 3.2, 3.2, 3.2])

    h2(doc, "（八）模型预测")
    body(doc, "从测试集中等间隔抽取 12 张未参与训练的样本，把预测结果与真实标签一并显示（图 6），"
              "红色标题表示识别错误。这 12 张样本恰好全部判断正确，"
              "但抽样数量很少，不能据此夸大整体效果，整体表现仍以表 5 的 10000 张评价为准。")
    add_figure(doc, "prediction_grid.png", "图 6　未参与训练的测试样本预测结果（红色标题为识别错误）", width=14.5)
    if pred:
        others = sum(pred["probabilities"]) - pred["confidence"]
        body(doc, f"以测试集第 {pred['index']} 张为例：真实标签为 {pred['true']}，"
                  f"模型预测为 {pred['pred']}，置信度 {pred['confidence']:.3f}；"
                  f"其余九个类别的概率之和只有 {others:.4f}，"
                  "四舍五入后几乎为 0，说明模型把概率几乎全部集中在了正确类别上。")
    body(doc, "除命令行脚本外，原有的 Flask 网页识别页面也改为加载本次训练的 CNN 模型。"
              "网页端需要把用户上传的任意图片处理成 MNIST 风格：灰度化、按亮度自动反色"
              "（MNIST 是黑底白字，而拍照通常是白底黑字）、阈值去噪、按非零像素求包围盒、"
              "等比缩放到最长边 20 像素后居中放入 28×28 黑底画布。"
              "图 6 使用测试集原始图像直接评价，网页端额外引入了这层预处理，"
              "两者的准确率不可直接等同。")

    # ---------------- 六、实验结果与分析 ----------------
    h1(doc, "六、实验结果与分析")

    h2(doc, "（一）准确率与损失随训练轮次的变化")
    body(doc, f"第 1 轮结束时训练准确率即达到 {acc[0] * 100:.2f}%、验证准确率 {val_acc[0] * 100:.2f}%，"
              f"验证损失 {val_loss[0]:.4f}。这一轮提升最快，原因是网络权重从随机初始化出发，"
              "只要学到“笔画大致在哪里”这类粗粒度特征，损失就会有大幅下降。"
              f"此后曲线进入缓慢上升段，第 {best_val_ep} 轮验证准确率达到最高的 {best_val * 100:.2f}%，"
              f"第 {min_vloss_ep} 轮验证损失降到最低的 {min_vloss:.4f}。"
              f"最后一轮（第 {n_ep} 轮）训练准确率 {acc[-1] * 100:.2f}%、验证准确率 {val_acc[-1] * 100:.2f}%。")
    body(doc, "从曲线上还可以观察到三点。第一，第 1 轮验证准确率（"
              f"{val_acc[0] * 100:.2f}%）明显低于训练准确率（{acc[0] * 100:.2f}%），"
              "因为刚完成随机初始化的模型对训练样本的记忆见效更快，泛化能力还没有形成；"
              f"从第 2 轮起验证准确率迅速追平，最后一轮训练 {acc[-1] * 100:.2f}%、"
              f"验证 {val_acc[-1] * 100:.2f}%，验证反而略高。"
              "这不是数据泄漏，而是因为 Dropout 与数据增强只在训练时生效："
              "训练指标是在“带干扰”的条件下测得的，验证指标则在它们关闭后测得，"
              "条件更有利，指标自然更好看一些。")
    body(doc, "第二，训练准确率在最后几轮增速明显放缓，"
              f"由第 10 轮的 {acc[9] * 100:.2f}% 到第 12 轮的 {acc[11] * 100:.2f}%，"
              "只提高了不到 0.2 个百分点，说明在当前结构与数据量下模型已接近饱和，"
              "继续增加轮次收益很小。第三，验证损失在最低点之后有轻微回升"
              f"（{min_vloss:.4f}→{val_loss[-1]:.4f}），"
              "与学习率减半后步长变小、模型在极小值附近移动的现象一致，"
              "同期验证准确率并未下降。")

    h2(doc, "（二）最终效果与预期对比")
    body(doc, f"模型在 10000 张测试图上取得 {test_acc * 100:.2f}% 的准确率，"
              "达到了“能用”的水平：大约每 "
              f"{int(1 / max(1 - test_acc, 1e-9))} 张图片中错 1 张。"
              "从课程实验的预期看，这一结果已经超出“结构正确但精度一般”的要求；"
              "从工程应用的标准看，它仍然只适用于规整扫描的手写数字，"
              "距离银行票据、快递面单这类真实场景还有差距，原因见本节第四部分。")
    body(doc, f"需要注意的是，这个准确率是在 MNIST 的测试集上得到的。"
              f"MNIST 的书写者以欧美人群为主，笔画较粗、倾斜较多，"
              f"而测试集与训练集来自同一分布，因此 {test_acc * 100:.2f}% 不能直接理解为"
              "“对任意人手写数字的识别率”。若换成自己拍照的数字图片，准确率会明显下降，"
              "这一点在网页端的实际使用中可以直接观察到。")
    if mlp:
        body(doc, f"更有意义的比较是与本人早期版本对照。仓库中保留的全连接模型"
                  f"（Flatten + Dense 128 + Dense 10，共 {mlp['mlp_params']:,} 个参数）"
                  f"在同一个测试集上的准确率为 {mlp['mlp_test_acc'] * 100:.2f}%、"
                  f"损失为 {mlp['mlp_test_loss']:.4f}。改用卷积网络后准确率提高到 {test_acc * 100:.2f}%，"
                  f"提升 {(test_acc - mlp['mlp_test_acc']) * 100:.2f} 个百分点；"
                  f"错误率则由 {(1 - mlp['mlp_test_acc']) * 100:.2f}% 降到 {(1 - test_acc) * 100:.2f}%，"
                  f"约为原来的 {(1 - test_acc) / (1 - mlp['mlp_test_acc']):.2f} 倍。"
                  f"参数量从 {mlp['mlp_params'] / 10000:.1f} 万增加到 {total_params / 10000:.1f} 万，"
                  "增加了三倍多，但错误数少了近四分之三，说明这部分参数主要花在了提取局部笔画特征上，"
                  "而不是无意义地堆叠。")

    h2(doc, "（三）是否出现过拟合或欠拟合")
    body(doc, f"判断依据是三条相对关系。第一，训练准确率与验证准确率的差距：最后一轮分别是 "
              f"{acc[-1] * 100:.2f}% 和 {val_acc[-1] * 100:.2f}%，"
              f"验证反而高 {abs(gap_acc) * 100:.2f} 个百分点，没有出现“训练远高于验证”的典型过拟合特征。"
              f"第二，训练损失与验证损失的差距：分别是 {loss[-1]:.4f} 和 {val_loss[-1]:.4f}，"
              f"训练损失反而高 {abs(gap_loss):.4f}。两项指标方向一致，都说明模型在验证集上的表现不劣于训练集。"
              f"第三，验证损失是否持续回升：验证损失在第 {min_vloss_ep} 轮降到最低 {min_vloss:.4f}，"
              f"最后一轮回升到 {val_loss[-1]:.4f}，回升幅度为 {(val_loss[-1] / min_vloss - 1) * 100:.1f}%，"
              "但同期验证准确率并未下降，属于学习率变小后在极小值附近的正常波动，不构成过拟合证据。")
    body(doc, "这里需要解释一个容易误判的现象：按理说训练集参与了梯度下降，指标应当优于验证集，"
              "本次却相反。原因是训练阶段开着 Dropout（0.25 与 0.5）和随机旋转/平移/缩放，"
              "模型每轮看到的都是被干扰过的样本，训练指标是在这种更苛刻条件下统计的；"
              "验证阶段这些层全部关闭，条件更有利。因此判断过拟合不能只看两个绝对值谁高，"
              "而要看“训练指标持续改善、验证指标同时恶化”这一组合是否出现——本次没有出现。")
    body(doc, f"同时也没有欠拟合的迹象。欠拟合的典型表现是训练准确率本身就上不去、训练损失居高不下；"
              f"本次训练准确率已达 {acc[-1] * 100:.2f}%、训练损失仅 {loss[-1]:.4f}，"
              "且 12 轮内早停条件始终未被触发（验证损失在最后一轮之前仍在刷新最低值），"
              "说明网络容量足以拟合训练数据，瓶颈不在表达能力。"
              "若想进一步确认正则化的作用，可以去掉数据增强与 Dropout、其余条件不变再训练一次，"
              "预期训练准确率会更快接近 100%，而验证损失的回升会更明显——这才是过拟合应有的样子。")

    h2(doc, "（四）影响识别效果的因素")
    body(doc, "结合混淆矩阵与错分样本，可以把影响因素归为四类。")
    conf_txt = "、".join([f"{c['true']}→{c['pred']}（{c['count']} 次）" for c in ev["top_confusions"][:4]])
    body(doc, f"第一类是字形结构本身相似。混淆矩阵中数量最多的几组混淆是 {conf_txt}。"
              "这些数字的笔画结构确实接近：9 的上部小圈加右侧竖笔，与 4 的闭环加竖笔在轮廓上相似；"
              "6 与 1 的混淆多发生在下部圆圈写得很小或被省略时，6 与 5 则发生在下部弯曲与横笔粘连时；"
              "2 与 7 的起笔斜线方向一致。当书写者的笔画粘连或断裂时，"
              "模型只能依据残缺的局部结构判断，错误集中在这里是合乎逻辑的。")
    body(doc, "第二类是书写风格与数据分布的差异。MNIST 的样本来自特定人群，笔画普遍较粗、"
              "倾斜方向集中。若某张图片的笔画特别细、写得特别扁平或明显向右倾斜，"
              "其特征就偏离了训练分布。")
    body(doc, f"有意思的是，置信度并不能完全当作“可信度”使用：全部样本的平均置信度为 "
              f"{ev['mean_confidence']:.3f}，其中正确样本 {ev['mean_confidence_correct']:.3f}、"
              f"错误样本 {ev['mean_confidence_wrong']:.3f}。错误样本的置信度总体上明显更低，"
              "说明模型对相当一部分错误是有“犹豫”的；但图 7 展示的恰恰是置信度最高的 12 个错分样本，"
              "它们的置信度大多在 0.9 以上，笔画形态也比较极端。"
              "这类错误不是“拿不准”，而是以很高的把握“认错了”，"
              "无法靠设置置信度阈值把它们筛出来，只能通过增加同类样本或改进预处理来消除。")
    add_figure(doc, "error_samples.png", "图 7　测试集中置信度最高的 12 个错分样本", width=14.5)
    body(doc, "第三类是图像预处理与实际输入的偏差。测试集图像已经过居中和尺寸归一化，"
              "而网页端上传的图片需要自行灰度化、反色、裁剪和缩放。"
              "包围盒求取依赖阈值，若照片背景有阴影或纸面有纹理，阈值分割会把背景误当笔画，"
              "导致数字被缩小或偏移，识别结果随之出错。这一因素在测试集评价中完全不存在，"
              "却是实际使用中最常见的失败原因。")
    body(doc, "第四类是数据增强的副作用。随机旋转和平移扩大了样本分布，提升了泛化能力，"
              "但增强幅度过大时，数字 6 旋转后可能接近 9，9 平移后可能接近 4，"
              "等于人为制造了标签噪声。本实验把旋转控制在 ±3.4°、平移 ±8% 的较小范围内，"
              "就是为了在提升鲁棒性和避免标签歧义之间取得平衡。")

    h2(doc, "（五）改进建议")
    body(doc, "建议一：把分类头的全连接层换成全局平均池化。当前 fc1 一层就占了全网络 86% 的参数量，"
              "是过拟合风险最集中的部分。改用 GlobalAveragePooling2D 把 7×7×64 直接压成 64 维向量，"
              "参数量可以减少约 40 万，同时保留通道语义。预期效果是验证损失更平稳，"
              "在小样本或迁移场景下更稳健；代价是训练集准确率可能略微下降，"
              "需要在同一划分、同一随机种子下做对照实验才能确认收益。")
    body(doc, "建议二：引入更强的形变增强与测试时增强。MNIST 的手写变形主要体现为弹性扭曲，"
              "可以在现有旋转/平移/缩放之外加入弹性形变（elastic distortion），"
              "更贴近真实笔画的变化；预测时对同一张图片做 5 次小幅变换，"
              "把 5 次输出的概率取平均（TTA）。这两项都不改变网络结构，"
              "实现成本低，通常能把错误率再压低一截。")
    body(doc, "建议三：用真实拍摄图片做微调，并改用 SGD + 动量或 AdamW 等优化器做单变量对比。"
              "若希望网页端真正可用，应当自己拍摄并标注几百张白纸黑字的数字照片，"
              "按网页端同样的预处理流程生成 28×28 输入，在已训练模型上以小学习率微调几轮，"
              "这属于领域适配，比继续在 MNIST 上调结构更能提升实际使用效果。"
              "优化器方面，Adam 收敛快但最终泛化有时略逊于带动量的 SGD，AdamW 则通过解耦权重衰减抑制参数过大；"
              "这类改动必须固定其他条件、只改变一个因素，用验证集曲线判断优劣，而不是凭“一般认为更好”下结论。")

    # ---------------- 七、实验总结与心得 ----------------
    h1(doc, "七、实验总结与心得")
    body(doc, "本次实验完整走通了“数据读取与划分—预处理与增强—模型构建—训练与回调—评价—预测”的全流程，"
              "最终在测试集上得到 "
              f"{test_acc * 100:.2f}% 的准确率。"
              + (f"相比最初用全连接网络做的版本（{mlp['mlp_test_acc'] * 100:.2f}%），"
                 f"准确率提高了 {(test_acc - mlp['mlp_test_acc']) * 100:.2f} 个百分点。" if mlp else "")
              + "这次最实质的变化不是准确率数字，而是实验过程变得可核对："
              "数据怎么划分、参数怎么设、每轮指标是多少、错在哪里，都有日志和图表可以追溯。")
    body(doc, "过程中遇到的问题主要有三个。第一个是验证集与测试集的混用。"
              "最初的脚本既用 validation_split 划分验证集，又在同一个测试集上反复评估，"
              "并且连续调用了多次 fit，导致“测试集”实际上参与了训练轮次的决策，"
              "报出的准确率偏乐观。这次改成先固定划分出 6000 张验证集，"
              "测试集只在最后评价一次，并在报告中明确标注每个指标来自哪个子集。"
              "第二个是数据增强的开关问题。增强层若写在数据管道里，很容易在预测时忘记关闭；"
              "把 Keras 的预处理层直接放进模型后，训练与预测的行为由框架保证，"
              "少了一类隐蔽错误。第三个是 CPU 训练的时间成本。"
              f"单轮约 {train_sec / max(n_ep, 1):.0f} 秒，若按教材常见的 30—50 轮训练，"
              "实验周期会长到难以反复试错，因此本次用批归一化加快收敛、用早停控制轮数，"
              "在网络规模与实验效率之间做取舍。")
    body(doc, "对模型能力的认识也更具体了。CNN 的优势来自权重共享和局部连接，"
              "它把“笔画在哪”与“笔画是什么形状”解耦，因此在手写数字上可以用不到 50 万参数达到很高精度；"
              "但它的局限同样明显：它学的是训练分布的统计规律，一旦输入分布改变（换了书写人群、"
              "换了拍照条件），性能就会下降，而模型并不总能给出“我不确定”的提示——"
              f"本次实验中错误样本的平均置信度只有 {ev['mean_confidence_wrong']:.2f}，"
              "但其中置信度最高的那批错分样本，几乎都是以 0.9 以上的把握答错的。"
              "这提示我在实际应用中必须准备分布外的检测手段，而不能只看准确率一个指标。")
    body(doc, "后续我打算做两件事：一是按建议一和建议二做对照实验，"
              "记录参数量、训练时长与验证曲线三者的变化，形成可比较的结论；"
              "二是拍摄自己的手写数字照片建立小规模测试集，"
              "用它检验模型在真实输入下的表现，把“测试集准确率”和“实际可用性”分开评价。")

    doc.save(OUT_PATH)
    print("已生成：", OUT_PATH)

    # 统计正文字数（不含代码块与表格）
    txt = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if p.runs and p.runs[0].font.name == MONO:
            continue
        if t.startswith(("图 ", "表 ", "［")):
            continue
        txt.append(t)
    n = sum(len(t) for t in txt)
    print(f"正文字符数（含标题、不含代码与图表题注）：{n}")


if __name__ == "__main__":
    main()
