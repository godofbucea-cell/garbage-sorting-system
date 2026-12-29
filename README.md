<div align="center">

# ♻️ 生活垃圾智能分类分拣系统
### Intelligent Waste Sorting System · 视觉识别 + 上位机决策 + 下位机执行

![Python](https://img.shields.io/badge/Host-Python%20%2B%20PyQt5-3776ab)
![YOLOv5](https://img.shields.io/badge/Detector-YOLOv5-00a3e0)
![Arduino](https://img.shields.io/badge/Controller-Arduino-00979d)
![Serial](https://img.shields.io/badge/Comm-Serial%20115200-orange)
![CAD](https://img.shields.io/badge/Mechanical-SolidWorks%20%2F%203D%20Printing-d62027)

**看见垃圾，识别类别，自动分拣 —— 一套软硬件协同的智能分拣装置。**

</div>

---

## ✨ 项目简介

本项目是面向“生活垃圾智能分类”赛题打造的 **自动分拣系统**。上位机通过摄像头采集画面，使用 **YOLOv5** 目标检测模型识别垃圾种类，再经由串口将分类结果发送给 **Arduino** 下位机；下位机驱动传送带、舵机与压缩机构，完成垃圾的输送、分拣与投放。PyQt5 上位机界面实时呈现检测画面、各类垃圾计数与满载状态。

从视觉模型训练、上位机软件、串口通信协议，到下位机控制逻辑与机械结构设计，项目覆盖了智能分拣装置的完整链路。

> **English:** An automatic household-waste sorting system built for a university engineering-practice competition. A Python/PyQt5 host program runs a **YOLOv5** detector on camera frames and sends sorting commands over serial to an Arduino controller that drives conveyor belts, servos and a compaction mechanism. Includes host programs, trained YOLOv5 weights, Arduino sketches, SolidWorks/STL mechanical files, and training curves.

> 🔎 **检测模型：YOLOv5。** 上位机通过 `models.common.DetectMultiBackend` 与 `utils.general` 加载 YOLOv5 权重。

![检测效果](training_results/val_batch0_pred.jpg)

## 🖼️ 项目展示与效果截图

### YOLO26n 验证集检测效果

![YOLO26n 验证集检测效果](docs/assets/yolo26n_val_pred.jpg)

### 数据标注人工复核示例

![全图大框标注人工复核：剔除样本与保留样本](docs/assets/full_box_review_examples.png)

## 🚀 核心亮点

- 👁️ **YOLOv5 实时目标检测**：支持 USB 摄像头、视频文件和 Jetson CSI 摄像头（GStreamer `nvarguscamerasrc`）三种输入。
- 🗂️ **细粒度识别，四类归档**：模型识别多种具体垃圾，并映射到可回收、厨余、有害、其他四大类。
- 🖥️ **PyQt5 可视化上位机**：实时画面、分类计数、满载提示一目了然。
- 🔗 **上下位机串口协同**：115200 波特率串口通信，将识别结果转化为分拣动作指令。
- ⚙️ **Arduino 下位机控制**：传送带电机、舵机分拣、压缩机构与满载检测。
- 🛠️ **自主机械结构**：传送带、推杆、垃圾桶等结构的 SolidWorks 模型与 STL / 3MF 打印文件。

## 🛠️ 技术栈

| 部分 | 技术 |
|---|---|
| 视觉 | Python、OpenCV、PyTorch、**YOLOv5** |
| 上位机界面 | PyQt5 |
| 通信 | pyserial，115200 baud |
| 下位机 | Arduino（C/C++，`.ino`） |
| 机械 | SolidWorks、3D 打印（STL / 3MF） |

## 📊 模型表现

`training_results/` 记录了一次 YOLOv5s 训练（初始权重 `yolov5s.pt`，100 epochs，batch 4，imgsz 640，14 类配置）：

| 指标 | 数值 |
|---|---:|
| **最佳 mAP@0.5** | **0.995**（第 34 轮） |
| 最佳 mAP@0.5:0.95 | 0.855（第 96 轮） |

![训练曲线](training_results/results.png)

| 精确率-召回率曲线 | 混淆矩阵 |
|:---:|:---:|
| ![PR 曲线](training_results/PR_curve.png) | ![混淆矩阵](training_results/confusion_matrix.png) |


## 🧹 数据清洗与 YOLO26n 升级

在原有 YOLOv5 分拣链路之上，检测模型升级为 **YOLO26n**，并建立两层脏数据审计与本地轻量 Web 人工复核台，形成可复现的数据质检闭环。

### 两层审计与人工复核

| 环节 | 脚本 | 作用 |
|---|---|---|
| 第一层：静态规则审计 | `audit_dataset.py` | 检查标注框越界、空标注、重复框、跨类冲突与验证集泄露等静态异常 |
| 人工复核 | `review_server.py` | 本地轻量 Web 审核台，逐张展示全图大框样本、类别与面积占比，支持保留、只删大框、删整图 |
| 清洗落盘 | `clean_dataset.py` | 按审核结论生成清洗后的训练集与验证集 |

- 静态审计发现 **1,820** 处静态异常，以及 **37** 张验证集泄露样本。
- 对 **1,142** 张全图大框样本做全量人工复核：剔除 **926** 张脏图（脏图率 **81.1%**），保留 **216** 张真实近景特写。
- 清洗后数据集为 **9,837** 张训练图像、**2,406** 张验证图像；训练时对少数类做 **4×** 过采样。

### 清洗前后对比

同一验证口径下，未清洗全量数据训练的 YOLO26n 与清洗并经人工复核后训练的 YOLO26n 对比如下。测试设备为 NVIDIA RTX 4060 Laptop。

| 实验 | 模型 | 数据与训练 | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall |
|---|---|---|---:|---:|---:|---:|
| `fulltrain15` | YOLO26n | 未清洗全量，15 轮 | 0.7447 | 0.5080 | 0.7412 | 0.6821 |
| **`clean50_26n`** | **YOLO26n** | **清洗 + 人工复核，50 轮，少数类 4× 过采样** | **0.8207** | **0.5884** | **0.8296** | **0.7591** |

`clean50_26n` 相对 `fulltrain15`：mAP@0.5 **+7.6%**，mAP@0.5:0.95 **+8.0%**。

`clean50_26n` 各类别 AP@0.5：

| 有害垃圾 `youhai` | 可回收垃圾 `khs` | 厨余垃圾 `chuyu` | 其他垃圾 `qita` |
|---:|---:|---:|---:|
| 0.9617 | 0.7857 | 0.6641 | 0.8714 |

`clean50_26n` 在 RTX 4060 上的单帧推理延迟为 **6.98 ms**，作为边缘硬件端模型。网页服务端的 YOLO26m 对比见 [垃圾分类智能识别平台](https://github.com/godofbucea-cell/garbage-classification-web)。

## 📁 目录结构

```text
.
├── docs/assets/              # 项目展示与效果截图
├── python/
│   ├── final.py              # 上位机主程序（USB 摄像头或视频）
│   ├── final1.py             # 其他版本
│   ├── finalcsi.py           # Jetson CSI 摄像头版本
│   ├── ui.py                 # PyQt5 界面
│   ├── yolov5api/            # 基于 YOLOv5 的检测封装
│   ├── export.py             # YOLOv5 官方模型导出脚本（GPL-3.0）
│   ├── data1.yaml            # 14 类数据集配置
│   ├── data_detect.yaml      # 35 类数据集配置（原 data/detect(1).yaml）
│   └── weights/              # best.pt、chusai100.pt、fusai(n).pt、fusai(s).pt
├── arduino/
│   ├── all_arduino.ino       # 下位机整合程序
│   ├── modules/              # 满载检测、压缩机构等模块
│   ├── other_versions/       # 历史版本
│   └── experiments/          # 调试程序
├── cad/
│   ├── solidworks/           # 零件模型
│   └── print/                # STL / 3MF 打印文件
├── training_results/         # 训练曲线、混淆矩阵、results.csv、训练配置
└── media/                    # LJ-12.jpeg
```

## ⚡ 快速开始

1. 准备 YOLOv5 源码（上位机依赖其中的 `models` 和 `utils`）：

   ```bash
   git clone https://github.com/ultralytics/yolov5
   cd yolov5
   pip install -r requirements.txt
   pip install PyQt5 pyserial opencv-python
   ```

2. 将本仓库 `python/` 下的 `final.py`、`ui.py`、`yolov5api/` 和 `weights/` 中的权重复制到 YOLOv5 目录；建立 `data/` 目录，把 `data_detect.yaml` 复制为 `data/detect(1).yaml`（程序按此路径读取类别配置）。
3. 连接 Arduino，按实际串口修改代码中的 `/dev/ttyUSB0`（Windows 下为 `COMx`），并将 `arduino/all_arduino.ino` 烧录到 Arduino。
4. 在 YOLOv5 目录下运行：

   ```bash
   python final.py        # USB 摄像头
   python finalcsi.py     # Jetson CSI 摄像头（需要支持 GStreamer 的 OpenCV）
   ```

主程序默认加载 `chusai100.pt`。

## 📄 许可证

本项目暂未指定开源许可证。`python/export.py` 来自 Ultralytics YOLOv5，遵循 GPL-3.0；运行所需的 YOLOv5 同样遵循 GPL-3.0。
