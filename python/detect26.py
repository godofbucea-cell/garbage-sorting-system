"""Ultralytics adapter matching the existing detect module."""
from pathlib import Path
import yaml
from ultralytics import YOLO

_model = None
_options = {}

def setup(weights, data, confidence_threshold, iou_threshould):
    global _model, _options
    _model = None
    candidate = YOLO(str(weights), task='detect')
    if data:
        expected = yaml.safe_load(Path(data).read_text(encoding='utf8'))['names']
        if isinstance(expected, list):
            expected = dict(enumerate(expected))
        if candidate.names != expected:
            raise ValueError('Model class names/order differ from the sorting profile')
    _options = dict(conf=confidence_threshold, iou=iou_threshould, imgsz=640, verbose=False)
    _model = candidate

def top_label(result):
    if not len(result.boxes):
        return None
    i = int(result.boxes.conf.argmax())
    return dict(name=result.names[int(result.boxes.cls[i])], confidence=float(result.boxes.conf[i]))

def predict(frame):
    if _model is None:
        raise RuntimeError('Call setup first')
    return _model.predict(frame, **_options)[0]

def CVframeReturnLabel(frame):
    return top_label(predict(frame))

