from utils.torch_utils import select_device
from models.common import DetectMultiBackend
from utils.general import (check_img_size,non_max_suppression)

import cv2
import torch
import numpy as np

imgsz=[640, 640]
conf_thres=0.25
iou_thres=0.45
max_det=1000 # 每张图像的最大检测数

img_size=640




bs = 5
augment = False  # 增强推理
half = False
classes=None  # 按类别过滤：--class 0，或--class 0 2 3
agnostic_nms=False  # 类别不敏感的NMS
dnn=False

auto=True




CONFIDENCE = None
IOU = None
model = None
device = None

def process_image(frame, img_size=640):
    # 1. 尺寸调整（resize）
    img0 = cv2.resize(frame, (img_size, img_size))

    # 2. 通道顺序调整（BGR to RGB，HWC to CHW）
    img = img0[:, :, ::-1].transpose((2, 0, 1)).copy()  # BGR to RGB, HWC to CHW

    # 3. 转换为numpy数组
    img = np.ascontiguousarray(img)

    return img0, img

def setup(weights,data,confidence_threshold,iou_threshould):
    global model
    global CONFIDENCE
    global device
    global IOU
    global half
    device = ''

    CONFIDENCE = confidence_threshold
    IOU = iou_threshould

    imgsz = [640, 640]
    # 加载模型
    device = select_device(device)
    model = DetectMultiBackend(weights, device=device, data=data, dnn=dnn)
    stride, names, pt, jit, onnx, engine = model.stride, model.names, model.pt, model.jit, model.onnx, model.engine
    imgsz = check_img_size(imgsz, s=stride)  # 检查图像大小

    # 半精度推理
    half &= (pt or jit or onnx or engine) and device.type != 'cpu'  # 仅支持CUDA的有限后端的FP16
    if pt or jit:
        model.model.half() if half else model.model.float()

    # 运行推理
    model.warmup(imgsz=(1 if pt else bs, 3, *imgsz), half=half)  # 预热
    dt, seen = [0.0, 0.0, 0.0], 0


def CVframeReturnLabel(frame):
    global CONFIDENCE
    global IOU
    if frame is None:
        print("Frame is None.")
        exit()

    img0, im = process_image(frame)

    im = torch.from_numpy(im).to(device)
    im = im.half() if half else im.float()  # uint8转为fp16/32
    im /= 255  # 0 - 255转为0.0 - 1.0
    if len(im.shape) == 3:
        im = im[None]  # 扩展为batch维度

    # 推理
    pred = model(im, augment=augment)

    pred = non_max_suppression(pred, CONFIDENCE, IOU)

    # print(pred)
    max_det = None
    max_confidence = 0.0  # 用于跟踪最高置信度

    # 筛选出置信度最高的物体
    if pred[0] is not None:
        detections = pred[0]
        for det in detections:
            confidence = det[4]
            if confidence > max_confidence:
                max_confidence = confidence
                max_det = det

    label = None
    if max_det is not None:
        cls = int(max_det[-1])
        class_name = model.names[int(cls)]
        confidence = max_confidence
        # 创建标签
        label = {
            "name": class_name,
            "confidence": confidence
        }

    # print(label)


    # # 计算帧率
    # frame_count += 1
    # end_time = time.time()
    # elapsed_time = end_time - start_time
    # frame_rate = frame_count / elapsed_time
    # print(f'{frame_rate:.2f}')


    return label


        # # 处理检测结果并绘制边界框
        # if pred[0] is not None:
        #     detections = pred[0]
        #     for det in detections:
        #         x1, y1, x2, y2, conf, cls = det
        #         label = model.names[int(cls)]
        #         x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
        #         cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        #         cv2.putText(frame, f'{label}: {conf:.2f}', (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        #
        #         return label


