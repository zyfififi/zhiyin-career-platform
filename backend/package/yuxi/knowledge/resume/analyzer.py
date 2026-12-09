# =============================================================================
# 本类源自 SmartResume 的 ResumeAnalyzer，已适配 Yuxi 架构。
# =============================================================================

from typing import List, Dict, Any, Optional

from .file_processor import FileProcessor
from .text_extractor import TextExtractor
from .layout_detector import LayoutDetector
from .data_processor import DataProcessor
from .llm_service import call_resume_llm
from .fallback_extractor import merge_with_llm


class ResumeAnalyzer:
    """简历分析编排器（源自 SmartResume）"""

    def __init__(
        self,
        page_limit: int = 10,
        enable_layout_detection: bool = False,
        layout_model_path: Optional[str] = None,
    ) -> None:
        self.text_extractor = TextExtractor()
        self.file_processor = FileProcessor(
            text_extractor=self.text_extractor,
            enable_layout_detection=enable_layout_detection,
            layout_model_path=layout_model_path,
        )
        self.data_processor = DataProcessor()

    async def pipeline(
        self,
        cv_path: str,
        extract_types: List[str] | None = None,
        model_spec: str | None = None,
        resume_id: str = "",
    ) -> Dict[str, Any]:
        """
        Complete resume analysis pipeline.

        Args:
            cv_path: Resume file path
            extract_types: List of extraction types (e.g. basic_info, work_experience, education)
            model_spec: Model spec for LLM calling
            resume_id: Resume ID

        Returns:
            Dict with extracted fields (basicInfo, workExperience, education, etc.), rawText.
        """
        if extract_types is None:
            extract_types = ["basic_info"]

        try:
            processed_data = self.file_processor.process_file(cv_path)

            is_abnormal_pdf = any(
                page.get("is_abnormal_pdf", False) for page in processed_data
            )

            if is_abnormal_pdf:
                # Dual-text strategy: full OCR text + hybrid text
                (text_lines, text_content,
                 indexed_text_content) = (
                    self.data_processor.build_text_content(
                        processed_data, resume_id
                    )
                )
                (text_lines_hybrid, text_content_hybrid,
                 indexed_text_content_hybrid) = (
                    self.data_processor.build_text_content(
                        processed_data, resume_id,
                        use_hybrid_text=True
                    )
                )

                basic_info_output = {}
                if "basic_info" in extract_types:
                    basic_info_hybrid = await call_resume_llm(
                        indexed_text_content_hybrid, ["basic_info"], model_spec
                    )
                    basic_info_ocr = await call_resume_llm(
                        indexed_text_content, ["basic_info"], model_spec
                    )
                    basic_info_output = basic_info_hybrid
                    hybrid_data = basic_info_hybrid.get("basicInfo", {})
                    ocr_data = basic_info_ocr.get("basicInfo", {})

                    if not hybrid_data and ocr_data:
                        basic_info_output["basicInfo"] = ocr_data
                    elif hybrid_data and ocr_data:
                        for key, value in ocr_data.items():
                            if (key not in hybrid_data or not hybrid_data[key]) and value:
                                hybrid_data[key] = value
                        basic_info_output["basicInfo"] = hybrid_data

                other_types = [t for t in extract_types if t != "basic_info"]
                other_output: Dict[str, Any] = {}
                if other_types:
                    other_output = await call_resume_llm(
                        indexed_text_content, other_types, model_spec
                    )

                structure_output = {**other_output}
                if "basicInfo" in basic_info_output:
                    structure_output["basicInfo"] = basic_info_output["basicInfo"]

                raw_text = text_content_hybrid
            else:
                (text_lines, text_content,
                 indexed_text_content) = (
                    self.data_processor.build_text_content(
                        processed_data, resume_id
                    )
                )
                structure_output = await call_resume_llm(
                    indexed_text_content, extract_types, model_spec
                )
                raw_text = text_content

            final_result = self.data_processor.post_process(
                text_lines, structure_output, processed_data
            )
            final_result["rawText"] = raw_text
            # LLM 调用失败时（structure_output 为空 / ascii 错误等），用规则兜底
            final_result = merge_with_llm(final_result, raw_text)
            return final_result

        except Exception as e:
            error_details = {
                "error_type": type(e).__name__,
                "error_message": str(e),
                "resume_id": resume_id,
                "file_path": cv_path,
            }
            return {"error": str(e), "error_details": error_details}


def create_analyzer(
    page_limit: int = 10,
    enable_layout_detection: bool = False,
    layout_model_path: Optional[str] = None,
) -> ResumeAnalyzer:
    return ResumeAnalyzer(
        page_limit=page_limit,
        enable_layout_detection=enable_layout_detection,
        layout_model_path=layout_model_path,
    )
