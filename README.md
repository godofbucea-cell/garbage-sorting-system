<div align="center">

# ♻️ 基于 YOLO26 的生活垃圾智能分类分拣系统
### Intelligent Waste Sorting System · YOLO26n 边缘视觉识别 + 上位机决策 + 下位机执行

![Python](https://img.shields.io/badge/Host-Python%20%2B%20PyQt5-3776ab)
![YOLO26n](https://img.shields.io/badge/Detector-YOLO26n-00a3e0)
![PyTorch](https://img.shields.io/badge/Framework-PyTorch-ee4c2c)
![Arduino](https://img.shields.io/badge/Controller-Arduino-00979d)
![Serial](https://img.shields.io/badge/Comm-Serial%20115200-orange)
![CAD](https://img.shields.io/badge/Mechanical-SolidWorks%20%2F%203D%20Printing-d62027)

**看见垃圾，识别类别，自动分拣 —— 一套软硬件协同的智能分拣装置。**

</div>

---

## ✨ 项目简介

本项目是面向“生活垃圾智能分类”赛题打造的 **自动分拣系统**。边缘上位机通过摄像头采集画面，使用轻量化 **YOLO26n** 目标检测模型将垃圾识别为 **有害垃圾、可回收垃圾、厨余垃圾、其他垃圾** 四大类，再经由串口将分类结果发送给 **Arduino** 下位机；下位机驱动传送带、舵机与压缩机构，完成垃圾的输送、分拣与投放。PyQt5 上位机界面实时呈现检测画面、各类垃圾计数与满载状态。

项目覆盖数据质检、视觉模型训练、上位机软件、串口通信协议、下位机控制逻辑与机械结构设计。YOLO26n 在 NVIDIA RTX 4060 Laptop 上的单帧推理延迟为 **6.98 ms**，验证集 **mAP@0.5 为 0.8207**。同一清洗数据集训练的 YOLO26m 用于[垃圾分类智能识别平台](https://github.com/godofbucea-cell/garbage-classification-web)的服务端推理，构成边缘端与网页服务端协同的双模型方案。

> **English:** An automatic household-waste sorting system built for a university engineering-practice competition. A Python/PyQt5 host program runs a lightweight **YOLO26n** detector on camera frames and sends sorting commands over serial to an Arduino controller that drives conveyor belts, servos and a compaction mechanism. The detector is trained on a dataset refined through automated annotation audits and human review. Includes host programs, Arduino sketches and SolidWorks/STL mechanical files.

## 🖼️ 项目展示与效果截图

### YOLO26n 验证集检测效果

![YOLO26n 验证集检测效果](docs/assets/yolo26n_val_pred.jpg)

### 数据标注人工复核示例

![全图大框标注人工复核：剔除样本与保留样本](docs/assets/full_box_review_examples.png)

## 🚀 核心亮点

- 👁️ **YOLO26n 边缘实时检测**：轻量化模型直接输出四大类垃圾的位置、类别与置信度，支持摄像头与视频画面输入。
- 🧹 **人机协同数据质检**：规则审计结合感知哈希排查异常标注与跨集泄露，Web 人工复核台逐张确认全图大框样本。
- ⚖️ **面向不均衡数据的训练**：对有害垃圾与其他垃圾两类少数样本进行 4× 过采样，结合混合精度与余弦退火学习率训练。
- 🖥️ **PyQt5 可视化上位机**：实时画面、分类计数、满载提示一目了然。
- 🔗 **上下位机串口协同**：多帧确认分类结果后，通过 115200 波特率串口将识别结果转化为分拣动作指令。
- ⚙️ **Arduino 下位机控制**：传送带电机、舵机分拣、压缩机构与满载检测。
- 🛠️ **自主机械结构**：传送带、推杆、垃圾桶等结构的 SolidWorks 模型与 STL / 3MF 打印文件。

## 🏗️ 系统架构

```mermaid
flowchart LR
    A[摄像头采集] --> B[YOLO26n 边缘推理]
    B --> C[四分类决策与多帧确认]
    C --> D[PyQt5 界面显示与计数]
    C --> E[串口 115200]
    E --> F[Arduino 下位机]
    F --> G[传送带、舵机分拣与压缩机构]
    F -->|满载状态| D
```

| 层级 | 职责 |
|---|---|
| 视觉感知层 | YOLO26n 以 640 输入尺寸处理画面，输出边界框、类别和置信度 |
| 决策交互层 | Python 上位机选取置信度最高的目标并确认分类，PyQt5 展示检测结果、分拣计数与满载状态 |
| 通信执行层 | pyserial 发送分拣指令，Arduino 控制传送带、舵机和压缩机构 |
| 机械执行层 | SolidWorks 设计并 3D 打印的传送带、推杆与垃圾桶完成实体分拣 |

| ID | 模型标签 | 显示名称 |
|---:|---|---|
| 0 | `youhai` | 有害垃圾 |
| 1 | `khs` | 可回收垃圾 |
| 2 | `chuyu` | 厨余垃圾 |
| 3 | `qita` | 其他垃圾 |

## 🛠️ 技术栈

| 部分 | 技术 |
|---|---|
| 视觉模型 | Python、OpenCV、PyTorch、**Ultralytics YOLO26n**（ultralytics 8.4.264） |
| 数据质检 | Python、Pillow、感知哈希（dHash）、本地 Web 人工复核台（SVG 标注叠加） |
| 上位机界面 | PyQt5 |
| 通信 | pyserial，115200 baud |
| 下位机 | Arduino（C/C++，`.ino`） |
| 机械 | SolidWorks、3D 打印（STL / 3MF） |

## 🧹 数据集与人机协同质检

YOLO26n 使用经过规则审计、自动清洗和全量人工复核的四分类数据集进行训练。清洗过程生成独立的数据副本，保留原始数据。

```mermaid
flowchart LR
    A[原始数据集] --> B[静态规则与感知哈希审计]
    B --> C[自动清洗]
    C --> D[Web 人工复核全图大框]
    D --> E[清洗后数据集]
    E --> F[少数类过采样]
    F --> G[YOLO26n 训练与评估]
```

### 规则审计与自动清洗

- 静态审计共发现 **1,820** 处异常，包括面积超过 95% 的全图大框、面积小于 0.05% 的极小噪点框、同类重复框、极端长宽比框和跨类别冲突框。自动清洗移除极小噪点框、重复框、极端长宽比框及冲突框。
- 使用感知哈希（dHash）发现 **37** 张与训练集近重复的验证集图像，并检查图像近重复但类别集合不一致的样本，清理跨集泄露与跨类别冲突数据。

### Web 人工复核

本地轻量 Web 审核台在 127.0.0.1 上运行，通过 SVG 叠加显示全部标注框、中文类别和面积占比，支持分页浏览、单张或整页批量标记（保留、只删大框、删除整图）、审核记录持久化以及一键应用。

- 对 **1,142** 张全图大框样本进行全量人工复核：剔除 **926** 张脏图（脏图率 **81.1%**），保留 **216** 张真实近景特写。
- 清洗后数据集如下：

| 数据划分 | 图像数 | 标注框数 |
|---|---:|---:|
| 训练集 | 9,837 | 56,961 |
| 验证集 | 2,406 | 13,750 |
| 合计 | **12,243** | **70,711** |

## 📊 模型表现

测试设备为 NVIDIA RTX 4060 Laptop（8 GB）。

| 实验 | 模型 | 数据与训练 | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall |
|---|---|---|---:|---:|---:|---:|
| `fulltrain15` | YOLO26n | 未清洗全量，15 轮 | 0.7447 | 0.5080 | 0.7412 | 0.6821 |
| **`clean50_26n`** | **YOLO26n** | **清洗 + 人工复核，50 轮，少数类 4× 过采样** | **0.8207** | **0.5884** | **0.8296** | **0.7591** |

`clean50_26n` 相对 `fulltrain15`：mAP@0.5 提升 **7.6** 个百分点，mAP@0.5:0.95 提升 **8.0** 个百分点。

### 端云模型对比

| 部署位置 | 实验 | 模型 | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | 单帧推理 |
|---|---|---|---:|---:|---:|---:|---:|
| 边缘硬件端 | `clean50_26n` | **YOLO26n** | **0.8207** | 0.5884 | 0.8296 | **0.7591** | **6.98 ms** |
| 网页服务端 | `web_clean50_26m` | **YOLO26m** | 0.8175 | **0.5918** | **0.8403** | 0.7307 | 12.69 ms |

| 模型 | 有害垃圾 `youhai` AP@0.5 | 可回收垃圾 `khs` AP@0.5 | 厨余垃圾 `chuyu` AP@0.5 | 其他垃圾 `qita` AP@0.5 |
|---|---:|---:|---:|---:|
| YOLO26n | 0.9617 | 0.7857 | 0.6641 | 0.8714 |
| YOLO26m | 0.9556 | 0.7912 | 0.6793 | 0.8437 |

## 🧪 YOLO26n 训练

| 配置 | 参数 |
|---|---|
| 初始权重 | `yolo26n.pt` |
| 训练轮数 / 批次 | 50 epochs / batch 16 |
| 输入尺寸 | 640 |
| 训练策略 | AMP 混合精度、余弦退火学习率，patience 15 |
| 数据采样与增强 | 含有害垃圾或其他垃圾的训练图像重复 4 次；Copy-Paste 0.1、MixUp 0.1，最后 10 轮关闭 Mosaic |
| 运行环境 | Python 3.11、PyTorch 2.6.0、Ultralytics 8.4.264 |

数据集目录结构：

```text
clean_data_v1/
├── train/
│   ├── images/
│   └── labels/
└── val/
    ├── images/
    └── labels/
```

安装训练环境：

```bash
pip install ultralytics==8.4.264 opencv-python pyyaml
```

将以下代码保存为 `train_yolo26n.py`，运行 `python train_yolo26n.py`：
```python
from pathlib import Path
import yaml
from ultralytics import YOLO

root = Path("clean_data_v1").resolve()
entries = []
for image in sorted((root / "train" / "images").iterdir()):
    if image.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        continue
    label = root / "train" / "labels" / f"{image.stem}.txt"
    classes = set()
    if label.exists():
        for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.split()
            if len(parts) == 5:
                classes.add(int(parts[0]))
    entries.extend([str(image)] * (4 if classes & {0, 3} else 1))

train_list = Path("train_oversampled.txt").resolve()
train_list.write_text("\n".join(entries) + "\n", encoding="utf-8")
config = Path("data_yolo26.yaml").resolve()
config.write_text(yaml.safe_dump({
    "path": root.as_posix(),
    "train": train_list.as_posix(),
    "val": "val/images",
    "names": ["youhai", "khs", "chuyu", "qita"],
}), encoding="utf-8")

training = YOLO("yolo26n.pt")
training.train(
    data=str(config), device="0", imgsz=640, epochs=50, batch=16,
    workers=4, amp=True, cos_lr=True, close_mosaic=10, patience=15,
    copy_paste=0.1, mixup=0.1, seed=405,
    project=str(Path("runs").resolve()), name="clean50_26n", plots=True,
)

best = YOLO(Path(training.trainer.save_dir) / "weights" / "best.pt")
best.val(data=str(config), device="0", imgsz=640, batch=1, workers=0, plots=True)
```

## ⚡ 边缘部署与推理

1. 安装推理与硬件通信依赖：

   ```bash
   pip install ultralytics==8.4.264 opencv-python pyyaml PyQt5 pyserial
   ```

2. 使用训练得到的 YOLO26n 最佳权重进行图片、视频或摄像头推理：

   ```bash
   # 图片推理并保存结果
   yolo detect predict model=runs/clean50_26n/weights/best.pt source=media/LJ-12.jpeg imgsz=640 conf=0.2 iou=0.6 save=True

   # USB 摄像头实时检测
   yolo detect predict model=runs/clean50_26n/weights/best.pt source=0 imgsz=640 conf=0.2 iou=0.6 show=True

   # 验证集评估
   yolo detect val model=runs/clean50_26n/weights/best.pt data=data_yolo26.yaml imgsz=640
   ```

3. 上位机接入示例：读取摄像头画面，取置信度最高的检测目标，按类别通过串口发送分拣指令。运行前，将串口改为实际设备名称（Linux 如 `/dev/ttyUSB0`，Windows 如 `COM3`）。

   ```python
   import cv2
   import serial
   from ultralytics import YOLO

   model = YOLO("runs/clean50_26n/weights/best.pt")
   commands = {
       "youhai": b"1",
       "khs": b"2",
       "qita": b"3",
       "chuyu": b"4",
   }

   board = serial.Serial("/dev/ttyUSB0", 115200, timeout=1)
   camera = cv2.VideoCapture(0)
   previous, count = None, 0
   try:
       while True:
           ok, frame = camera.read()
           if not ok:
               break
           result = model.predict(frame, imgsz=640, conf=0.2, iou=0.6, verbose=False)[0]
           category = None
           if len(result.boxes):
               i = int(result.boxes.conf.argmax())
               category = result.names[int(result.boxes.cls[i])]
           count = count + 1 if category is not None and category == previous else int(category is not None)
           previous = category
           if category in commands and count == 5:
               board.write(commands[category])
           cv2.imshow("YOLO26n Waste Sorting", result.plot())
           if cv2.waitKey(1) & 0xFF == 27:
               break
   finally:
       camera.release()
       board.close()
       cv2.destroyAllWindows()
   ```

4. 连接硬件前，将 `arduino/all_arduino.ino` 烧录到 Arduino，并确认串口与执行机构连接正常。

## 📁 目录结构

```text
.
├── audit_dataset.py          # 标注静态规则审计与感知哈希近重复检查
├── clean_dataset.py          # 生成清洗后的数据集副本
├── review_server.py          # 本地 Web 人工复核台（全图大框逐张确认）
├── train_full.py             # 未清洗全量数据的基线训练
├── train_v2.py               # YOLO26 清洗数据训练（少数类过采样、AMP、余弦学习率）
├── laptop.py                 # 便携训练与评估实验
├── studio.cmd                # Windows 启动识别与分拣实验台
├── preview.cmd               # Windows 启动图片或摄像头预览
├── docs/
│   ├── assets/               # YOLO26n 检测效果与数据人工复核截图
│   └── data_cleaning_and_training_log.md   # 数据清洗与训练优化记录
├── python/
│   ├── final.py              # 上位机主程序（USB 摄像头或视频）；设置 SORTER_YOLO26 后加载 YOLO26n
│   ├── finalcsi.py           # Jetson CSI 摄像头版本
│   ├── ui.py                 # PyQt5 界面
│   ├── detect26.py           # YOLO26 检测适配
│   ├── demo26.py             # 图片或摄像头预览（不打开串口）
│   ├── studio.py             # 识别与分拣实验台（本机模拟）
│   └── replay.py             # 多帧确认与分拣指令映射
├── legacy/                   # 旧版上位机程序、旧权重与旧训练结果（对照组）
│   ├── python/
│   └── training_results/
├── arduino/
│   ├── all_arduino.ino       # 下位机整合程序
│   ├── modules/              # 满载检测、压缩机构等模块
│   └── experiments/          # 调试程序
├── cad/
│   ├── solidworks/           # 零件模型
│   └── print/                # STL / 3MF 打印文件
└── media/                    # 装置图片
```

> 训练数据集、YOLO26n 清洗数据训练权重及对应训练结果未包含在仓库中，可按“YOLO26n 训练”一节训练并生成。

## 📄 许可证

本项目暂未指定开源许可证。YOLO26 所依赖的 Ultralytics 采用 AGPL-3.0 许可证；仓库中的第三方文件 `legacy/python/export.py` 来自 Ultralytics，遵循 GPL-3.0。
