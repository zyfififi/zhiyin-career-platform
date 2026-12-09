# =============================================================================
# 本模块源自 SmartResume: smartresume/data/layout_detector.py
# 已适配 Yuxi 架构：去除内部路径导入，model_path 由外部传入。
# =============================================================================
import os
import cv2
import numpy as np
import json
import warnings
from typing import Optional, List, Dict, Any, Tuple

warnings.filterwarnings("ignore")

try:
    import onnxruntime as ort
    ONNX_AVAILABLE = True
except ImportError:
    ONNX_AVAILABLE = False


class SimpleONNXYOLODetector:
    """Simple ONNX-based YOLO detector"""

    def __init__(self, model_path: str, providers: Optional[List[str]] = None):
        if not ONNX_AVAILABLE:
            raise ImportError("ONNX Runtime not available")
        self.model_path = model_path
        self.session = None
        self.input_name = None
        self.output_names = None
        self.input_shape = None
        self.conf_threshold = 0.5
        self.iou_threshold = 0.45

        if providers is None:
            providers = (
                ['CUDAExecutionProvider', 'CPUExecutionProvider']
                if ort.get_device() == 'GPU'
                else ['CPUExecutionProvider']
            )
        self.providers = providers
        self.load_model(model_path)

    def load_model(self, model_path: str):
        try:
            self.session = ort.InferenceSession(model_path, providers=self.providers)
            self.input_name = self.session.get_inputs()[0].name
            self.output_names = [output.name for output in self.session.get_outputs()]
            self.input_shape = self.session.get_inputs()[0].shape
        except Exception as e:
            raise RuntimeError(f"Failed to load ONNX model: {e}")

    def preprocess_image(self, image: np.ndarray, target_size: int = 640) -> Tuple[np.ndarray, float]:
        if len(image.shape) != 3:
            raise ValueError("Input must be a 3D array (H, W, C)")
        if image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w = image.shape[:2]
        scale = target_size / max(h, w)
        new_h, new_w = int(h * scale), int(w * scale)
        resized = cv2.resize(image, (new_w, new_h))
        padded = np.zeros((target_size, target_size, 3), dtype=np.uint8)
        padded[:new_h, :new_w] = resized
        normalized = padded.astype(np.float32) / 255.0
        tensor = np.transpose(normalized, (2, 0, 1))
        tensor = np.expand_dims(tensor, axis=0)
        return tensor, scale

    def postprocess_output(self, outputs: List[np.ndarray], scale: float,
                           conf_threshold: float = 0.5) -> List[Dict[str, Any]]:
        if not outputs:
            return []
        output = outputs[0][0]
        results = []
        for detection in output:
            x_center, y_center, width, height, confidence = detection
            if confidence > conf_threshold:
                x1 = int((x_center - width / 2) / scale)
                y1 = int((y_center - height / 2) / scale)
                x2 = int((x_center + width / 2) / scale)
                y2 = int((y_center + height / 2) / scale)
                results.append({
                    "score": float(confidence),
                    "x1": x1,
                    "y1": y1,
                    "x2": x2,
                    "y2": y2
                })
        return results

    def detect(self, image: np.ndarray, conf_threshold: float = 0.5) -> List[Dict[str, Any]]:
        if self.session is None:
            raise RuntimeError("ONNX model not loaded")
        input_tensor, scale = self.preprocess_image(image)
        try:
            outputs = self.session.run(self.output_names, {self.input_name: input_tensor})
        except Exception as e:
            raise RuntimeError(f"ONNX inference failed: {e}")
        return self.postprocess_output(outputs, scale, conf_threshold)


class LayoutDetector:
    """Layout detector using ONNX"""

    def __init__(self, model_path: Optional[str] = None, use_onnx: bool = True) -> None:
        self.use_onnx = use_onnx
        if model_path is None:
            raise FileNotFoundError(
                "Layout detection model path not provided. "
                "Pass model_path explicitly or set RESUME_LAYOUT_MODEL_PATH."
            )
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Layout detection model file not found: {model_path}")
        try:
            if model_path.endswith('.onnx'):
                self.detector = SimpleONNXYOLODetector(model_path)
            else:
                onnx_path = model_path.replace('.pt', '.onnx')
                if os.path.exists(onnx_path):
                    self.detector = SimpleONNXYOLODetector(onnx_path)
                else:
                    raise RuntimeError(
                        f"ONNX model not found. Please convert {model_path} to ONNX format first."
                    )
            self.original_image = None
        except Exception as e:
            raise RuntimeError(f"Failed to load ONNX layout detection model: {e}")

    def detect(self, image: np.ndarray, conf_thres: float = 0.5) -> List[Dict[str, Any]]:
        if not isinstance(image, np.ndarray) or len(image.shape) != 3:
            raise ValueError("Input must be an RGB NumPy array")
        self.original_image = image.copy()
        results = self.detector.detect(image, conf_thres)
        return results
