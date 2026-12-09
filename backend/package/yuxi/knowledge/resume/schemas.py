# =============================================================================
# 本模块源自 SmartResume 项目，已适配 Yuxi 架构。
# =============================================================================

from pydantic import BaseModel
from typing import Optional


class ResumeAnalysisRequest(BaseModel):
    """单文件简历分析请求"""
    model_spec: Optional[str] = None


class ResumeAnalysisResponse(BaseModel):
    """分析触发响应"""
    message: str
    status: str = "queued"
    task_id: str


class ResumeTaskResponse(BaseModel):
    """任务查询响应"""
    task_id: str
    status: str
    progress: float
    message: str
    result: Optional[dict] = None
    error: Optional[str] = None


class ResumeTaskListResponse(BaseModel):
    """任务列表响应"""
    tasks: list[dict]
    total: int
