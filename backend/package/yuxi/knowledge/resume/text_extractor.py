# =============================================================================
# 本模块源自 SmartResume: smartresume/data/text_extractor.py
# 已适配 Yuxi 架构：OCR 调用改为 ocr_adapter，config 改为函数参数。
# =============================================================================

import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Union, Tuple

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

from .ocr_adapter import ocr_adapter
from .pdf_checker import pdf_checker


class TextExtractor:
    """Text extractor class"""

    def __init__(self, init_ocr: bool = True):
        self.ocr = None
        if init_ocr:
            try:
                self.ocr = ocr_adapter
            except Exception:
                pass

    def extract_text(self, file_path: str) -> List[Dict[str, Any]]:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        file_ext = file_path.suffix.lower()
        try:
            if file_ext == '.pdf':
                return self._extract_from_pdf(str(file_path))
            elif file_ext == '.docx':
                return self._extract_from_docx(str(file_path))
            elif file_ext == '.doc':
                # 旧版 .doc 二进制格式：优先尝试 antiword / catdoc，失败则尝试 python-docx（部分兼容）
                return self._extract_from_doc(str(file_path))
            elif file_ext == '.txt':
                return self._extract_from_txt(str(file_path))
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                return self._extract_from_image(str(file_path))
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
        except Exception:
            raise

    def extract_with_positions(self, pdf_path: str, extract_text: bool = True,
                               extract_render_img: bool = True) -> List[List[Dict[str, Any]]]:
        if pdfplumber is None:
            raise ImportError("PDFplumber is not installed; cannot process PDF files")
        pages_data = []
        images = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                max_pages = min(total_pages, 10)
                if extract_text:
                    for page_num in range(max_pages):
                        page = pdf.pages[page_num]
                        page_texts = []
                        page_images = []
                        words = page.extract_words()
                        for word in words:
                            if word['text'].strip():
                                page_texts.append({
                                    "text": word['text'].strip(),
                                    "bbox": [word['x0'], word['top'], word['x1'], word['bottom']],
                                    "confidence": 1.0,
                                    "source": "pdf_text"
                                })
                        if hasattr(page, 'images'):
                            for img in page.images:
                                page_images.append([
                                    img['x0'], img['top'],
                                    img['x1'], img['bottom']
                                ])
                        pages_data.append(page_texts)
                if extract_render_img:
                    for page_num in range(max_pages):
                        page = pdf.pages[page_num]
                        img = page.to_image()
                        if img:
                            images.append(np.array(img.original))
        except Exception:
            raise
        return pages_data, images

    def extract_from_pdf_string(self, pdf_path: str) -> Union[str, Tuple[str, bool]]:
        if pdfplumber is None:
            raise ImportError("PDFplumber is not installed; cannot process PDF files")
        is_abnormal = False
        try:
            is_abnormal, _ = pdf_checker.check_pdf_abnormal(pdf_path)
        except Exception:
            pass
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text_parts = []
                total_pages = len(pdf.pages)
                max_pages = min(total_pages, 10)
                for page_num in range(max_pages):
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    if text and text.strip():
                        text_parts.append(text.strip())
                text_result = '\n\n'.join(text_parts)
                return (text_result, is_abnormal)
        except Exception:
            return ("", is_abnormal)

    def ocr_extract(self, image: np.ndarray) -> List[Any]:
        if not self.ocr:
            return []
        try:
            result = self.ocr.ocr_extract(image)
            return result if result else []
        except Exception:
            return []

    def resort_page_text_with_location(self, page_texts: List[Dict[str, Any]],
                                       page_num: int) -> List[Dict[str, Any]]:
        if not page_texts:
            return []
        try:
            sorted_texts = sorted(page_texts, key=lambda x: (
                x.get('bbox', [0, 0, 0, 0])[1],
                x.get('bbox', [0, 0, 0, 0])[0]
            ))
            _texts = list(sorted_texts)
            for i in range(len(_texts) - 1):
                bbox_i = _texts[i].get('bbox', [0, 0, 0, 0])
                bbox_next = _texts[i + 1].get('bbox', [0, 0, 0, 0])
                y_i, y_next = bbox_i[1], bbox_next[1]
                x_i, x_next = bbox_i[0], bbox_next[0]
                if abs(y_next - y_i) < 10 and x_next < x_i:
                    _texts[i], _texts[i + 1] = _texts[i + 1], _texts[i]
            return _texts
        except Exception:
            return page_texts

    def resort_page_text_with_center_location(self, page_texts: List[Dict[str, Any]],
                                              page_num: int) -> List[Dict[str, Any]]:
        if not page_texts:
            return []
        try:
            for text in page_texts:
                bbox = text.get('bbox', [0, 0, 0, 0])
                text['_center_y'] = (bbox[1] + bbox[3]) / 2
                text['_center_x'] = (bbox[0] + bbox[2]) / 2
                text['_height'] = bbox[3] - bbox[1]
            texts_by_y = sorted(page_texts, key=lambda x: x['_center_y'])
            lines = []
            current_line = []
            for text in texts_by_y:
                if not current_line:
                    current_line.append(text)
                else:
                    avg_height = sum(t['_height'] for t in current_line) / len(current_line)
                    tolerance = max(avg_height * 0.5, 10)
                    line_y = current_line[0]['_center_y']
                    if abs(text['_center_y'] - line_y) <= tolerance:
                        current_line.append(text)
                    else:
                        lines.append(current_line)
                        current_line = [text]
            if current_line:
                lines.append(current_line)
            sorted_texts = []
            for line in lines:
                line_sorted = sorted(line, key=lambda x: x['_center_x'])
                sorted_texts.extend(line_sorted)
            for text in sorted_texts:
                text.pop('_center_y', None)
                text.pop('_center_x', None)
                text.pop('_height', None)
            return sorted_texts
        except Exception:
            return page_texts

    def resort_page_text_with_layout(self, page_texts: List[Dict[str, Any]],
                                     page_num: int,
                                     layout_location: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not layout_location:
            return self.resort_page_text_with_center_location(page_texts, page_num)
        if not page_texts:
            return []
        try:
            for text in page_texts:
                tx1, ty1, tx2, ty2 = text.get('bbox', [0, 0, 0, 0])
                tx_center = (tx1 + tx2) / 2
                ty_center = (ty1 + ty2) / 2
                assigned = False
                for idx, layout in enumerate(layout_location):
                    lx1, ly1, lx2, ly2 = layout['x1'], layout['y1'], layout['x2'], layout['y2']
                    if lx1 <= tx_center <= lx2 and ly1 <= ty_center <= ly2:
                        text["x_center"] = tx_center
                        text["y_center"] = ty_center
                        text["lx_center"] = (lx1 + lx2) / 2
                        text["ly_center"] = (ly1 + ly2) / 2
                        text["layout_idx"] = idx
                        assigned = True
                        break
                if not assigned:
                    text["x_center"] = tx_center
                    text["y_center"] = ty_center
                    text["lx_center"] = tx_center
                    text["ly_center"] = ty_center
                    text["layout_idx"] = -1

            for idx, layout in enumerate(layout_location):
                layout_texts = [text for text in page_texts if text.get("layout_idx") == idx]
                if not layout_texts:
                    continue
                lx1, ly1, lx2, ly2 = layout['x1'], layout['y1'], layout['x2'], layout['y2']
                layout_area = (lx2 - lx1) * (ly2 - ly1)
                text_total_area = sum(
                    (text['bbox'][2] - text['bbox'][0]) * (text['bbox'][3] - text['bbox'][1])
                    for text in layout_texts
                )
                ratio = text_total_area / layout_area
                if ratio < 0.075:
                    for text in layout_texts:
                        text["lx_center"] = text["x_center"]
                        text["ly_center"] = text["y_center"]
                        text["layout_idx"] = -1

            active_layouts = []
            for idx, layout in enumerate(layout_location):
                if any(text.get("layout_idx") == idx for text in page_texts):
                    active_layouts.append((idx, layout))

            unassigned_texts = [text for text in page_texts if text.get("layout_idx") == -1]
            for text in unassigned_texts:
                tx_center = text["x_center"]
                ty_center = text["y_center"]
                min_distance = float('inf')
                closest_idx = -1
                closest_center = (tx_center, ty_center)
                for layout_idx, layout in active_layouts:
                    lx1, ly1, lx2, ly2 = layout['x1'], layout['y1'], layout['x2'], layout['y2']
                    if ty_center < ly2:
                        dy = ly2 - ty_center
                    elif ty_center > ly1:
                        dy = ty_center - ly1
                    else:
                        dy = min(abs(ty_center - ly1), abs(ty_center - ly2))
                    if tx_center < lx1:
                        dx = lx1 - tx_center
                    elif tx_center > lx2:
                        dx = tx_center - lx2
                    else:
                        dx = min(abs(tx_center - lx1), abs(tx_center - lx2))
                    dist = min(dx, dy)
                    if dist < min_distance:
                        min_distance = dist
                        closest_idx = layout_idx
                        closest_center = ((lx1 + lx2) / 2, (ly1 + ly2) / 2)
                if closest_idx != -1:
                    text["layout_idx"] = closest_idx
                    text["lx_center"] = closest_center[0]
                    text["ly_center"] = closest_center[1]

            sorted_texts = sorted(
                page_texts,
                key=lambda x: (
                    x.get("ly_center", 0),
                    x.get("lx_center", 0),
                    x.get("y_center", 0),
                    x.get("x_center", 0),
                )
            )
            swapped = True
            max_iterations = len(sorted_texts)
            iteration = 0
            while swapped and iteration < max_iterations:
                swapped = False
                iteration += 1
                for i in range(len(sorted_texts) - 1):
                    text_i = sorted_texts[i]
                    text_next = sorted_texts[i + 1]
                    y_center_i = text_i.get("y_center", 0)
                    y_center_next = text_next.get("y_center", 0)
                    x_center_i = text_i.get("x_center", 0)
                    x_center_next = text_next.get("x_center", 0)
                    if abs(y_center_next - y_center_i) < 10 and x_center_next < x_center_i:
                        sorted_texts[i], sorted_texts[i + 1] = sorted_texts[i + 1], sorted_texts[i]
                        swapped = True
            return sorted_texts
        except Exception:
            return page_texts

    def _extract_from_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        if pdfplumber is None:
            raise ImportError("PDFplumber is not installed; cannot process PDF files")
        pages_data = []
        try:
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                max_pages = min(total_pages, 10)
                for page_num in range(max_pages):
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    page_data = {
                        'page_number': page_num + 1,
                        'text': (
                            [{'text': text, 'confidence': 1.0}]
                            if text and text.strip() else []
                        ),
                        'source': 'pdf_text'
                    }
                    if len(text.strip()) < 50 and self.ocr:
                        try:
                            img = page.to_image()
                            if img:
                                img_array = np.array(img.original)
                                ocr_result = self.ocr.ocr_extract(img_array)
                                if ocr_result:
                                    page_data = self.add_ocr_to_page_text(page_data, ocr_result)
                        except Exception:
                            pass
                    pages_data.append(page_data)
        except Exception:
            raise
        return pages_data

    def _extract_from_image(self, file_path: str) -> List[Dict[str, Any]]:
        if not self.ocr:
            raise RuntimeError("OCR is not initialized; cannot process image files")
        try:
            with open(file_path, 'rb') as f:
                img_data = f.read()
            ocr_result = self.ocr.ocr(img_data)
            page_data = {
                'page_number': 1,
                'text': [],
                'source': 'image_ocr'
            }
            if ocr_result:
                page_data = self.add_ocr_to_page_text(page_data, ocr_result)
            return [page_data]
        except Exception:
            raise

    def add_ocr_to_page_text(
        self, page_data: Dict[str, Any],
        ocr_result: List[Any]
    ) -> Dict[str, Any]:
        try:
            ocr_texts = []
            for item in ocr_result:
                try:
                    if (len(item) >= 2 and isinstance(item[1], list) and len(item[1]) >= 2):
                        xs = [p[0] for p in item[0][0]]
                        ys = [p[1] for p in item[0][0]]
                        x_min = min(xs)
                        x_max = max(xs)
                        y_min = min(ys)
                        y_max = max(ys)
                        bbox = [x_min, y_min, x_max, y_max]
                        text = item[1][0]
                        confidence = float(item[1][1])
                        if text and text.strip():
                            ocr_texts.append({
                                'bbox': bbox,
                                'text': text.strip(),
                                'confidence': confidence
                            })
                except (IndexError, ValueError, TypeError):
                    continue
            if ocr_texts:
                if page_data['text']:
                    page_data['text'].extend(ocr_texts)
                else:
                    page_data['text'] = ocr_texts
                page_data['source'] = f"{page_data['source']}_with_ocr"
            return page_data
        except Exception:
            return page_data

    def get_text_content(self, pages_data: List[Dict[str, Any]]) -> str:
        text_parts = []
        for page_data in pages_data:
            page_texts = []
            if 'text' in page_data and isinstance(page_data['text'], list):
                for text_item in page_data['text']:
                    if isinstance(text_item, dict) and 'text' in text_item:
                        text = text_item['text']
                        if text and text.strip():
                            page_texts.append(text.strip())
                    elif isinstance(text_item, str) and text_item.strip():
                        page_texts.append(text_item.strip())
            if page_texts:
                text_parts.append('\n'.join(page_texts))
        return '\n\n'.join(text_parts)

    def _extract_from_docx(self, file_path: str) -> List[Dict[str, Any]]:
        """解析 .docx (Word 2007+) 文档：python-docx 抽取段落 + 表格。"""
        try:
            import docx
        except ImportError:
            raise ImportError("python-docx is not installed; cannot process DOCX files")
        try:
            doc = docx.Document(file_path)
            lines: list[str] = []
            # 段落
            for p in doc.paragraphs:
                t = (p.text or '').strip()
                if t:
                    lines.append(t)
            # 表格（按行追加）
            for table in doc.tables:
                for row in table.rows:
                    cells = [c.text.strip() for c in row.cells]
                    if any(cells):
                        lines.append(' | '.join(cells))
            text = '\n'.join(lines)
            return [{
                'page_number': 1,
                'text': [{'text': text, 'confidence': 1.0}] if text else [],
                'source': 'docx_text',
            }]
        except Exception:
            raise

    def _extract_from_doc(self, file_path: str) -> List[Dict[str, Any]]:
        """解析旧版 .doc 二进制格式：依次尝试 antiword / catdoc / 文本提取。

        .doc 是老 OLE 复合文档，多数现代 Linux 环境装 antiword 即可。
        若都没装，返回空文本，让上游走 OCR fallback。
        """
        import shutil
        import subprocess
        text = ''
        # antiword 优先
        for bin_name in ('antiword', 'catdoc', 'wvText'):
            binary = shutil.which(bin_name)
            if not binary:
                continue
            try:
                out = subprocess.run(
                    [binary, file_path],
                    capture_output=True, timeout=30, text=True
                )
                if out.returncode == 0 and out.stdout.strip():
                    text = out.stdout.strip()
                    break
            except Exception:
                continue
        if not text:
            # 兜底：尝试用 python-docx 读（旧版 .doc 部分可读，失败抛异常）
            try:
                import docx
                doc = docx.Document(file_path)
                lines = []
                for p in doc.paragraphs:
                    t = (p.text or '').strip()
                    if t:
                        lines.append(t)
                text = '\n'.join(lines)
            except Exception:
                text = ''
        return [{
            'page_number': 1,
            'text': [{'text': text, 'confidence': 1.0}] if text else [],
            'source': 'doc_text',
        }]

    def _extract_from_txt(self, file_path: str) -> List[Dict[str, Any]]:
        """解析纯文本：尝试多种编码读取。"""
        text = ''
        for enc in ('utf-8', 'utf-8-sig', 'gbk', 'gb18030', 'latin-1'):
            try:
                with open(file_path, 'r', encoding=enc) as f:
                    text = f.read()
                if text:
                    break
            except (UnicodeDecodeError, LookupError):
                continue
        return [{
            'page_number': 1,
            'text': [{'text': text, 'confidence': 1.0}] if text else [],
            'source': 'txt_text',
        }]
