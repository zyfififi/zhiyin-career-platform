# =============================================================================
# 本模块源自 SmartResume 的 OCRProviderManager，已适配 Yuxi rapidocr 包。
# 将 Yuxi RapidOCR 引擎封装为 SmartResume 所需的 structured OCR 接口。
# =============================================================================

import numpy as np
from typing import Any, Optional

from rapidocr import RapidOCR


class YuxiOCRAdapter:
    """将 Yuxi RapidOCR 引擎封装为 SmartResume 所需的 structured OCR 接口。"""

    def __init__(self, det_box_thresh: float = 0.3):
        self._engine: Optional[RapidOCR] = None
        self._det_box_thresh = det_box_thresh

    def _get_model_params(self) -> dict[str, object]:
        from rapidocr import EngineType, LangDet, LangRec, ModelType, OCRVersion
        return {
            "Det.engine_type": EngineType.ONNXRUNTIME,
            "Det.lang_type": LangDet.CH,
            "Det.model_type": ModelType.MOBILE,
            "Det.ocr_version": OCRVersion.PPOCRV5,
            "Det.box_thresh": self._det_box_thresh,
            "Cls.engine_type": EngineType.ONNXRUNTIME,
            "Rec.engine_type": EngineType.ONNXRUNTIME,
            "Rec.lang_type": LangRec.CH,
            "Rec.model_type": ModelType.MOBILE,
            "Rec.ocr_version": OCRVersion.PPOCRV5,
        }

    def _load_model(self):
        if self._engine is not None:
            return
        from yuxi.utils import logger
        logger.info("加载 RapidOCR 模型（resume 模块）...")
        self._engine = RapidOCR(params=self._get_model_params())
        logger.info("RapidOCR 模型加载成功")

    def ocr_extract(self, image: np.ndarray) -> list[Any]:
        """
        对图像执行 OCR，返回 SmartResume 期望的格式：
        [[[bbox], [text, confidence]], ...]
        """
        self._load_model()
        try:
            result = self._engine(image)
            formatted: list[Any] = []

            texts = getattr(result, "txts", []) or []
            boxes = getattr(result, "boxes", None)
            scores = getattr(result, "scores", None)

            if boxes is not None and scores is not None:
                for box, text, score in zip(boxes, texts, scores):
                    formatted.append([
                        [box.tolist() if hasattr(box, "tolist") else box],
                        [text, float(score)],
                    ])
            elif texts:
                # 降级：只有文本，无 bbox；生成假 bbox
                for text in texts:
                    formatted.append([
                        [[0, 0, 0, 0]],
                        [text, 0.0],
                    ])
            return formatted
        except Exception:
            return []

    def ocr(self, image_data: bytes) -> list[Any]:
        """对 bytes 图像执行 OCR"""
        import cv2
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if image is None:
            return []
        return self.ocr_extract(image)


# 单例
ocr_adapter = YuxiOCRAdapter()
