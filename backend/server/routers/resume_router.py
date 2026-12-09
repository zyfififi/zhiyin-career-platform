# =============================================================================
# 简历解析路由（Resume Router）
# 源自 SmartResume 功能，适配 Yuxi router 模式。
# =============================================================================

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from server.utils.auth_middleware import get_db, get_required_user
from yuxi.services.resume_service import (
    DEFAULT_EXTRACT_TYPES,
    MAX_RESUME_BATCH_FILES,
    RESUME_SUPPORTED_EXTENSIONS,
    analyze_resume,
    analyze_resume_batch,
    get_resume_task,
    get_resume_record,
    get_latest_resume_record,
    list_resume_records,
    list_resume_tasks,
    save_resume_record,
)
from yuxi.storage.postgres.models_business import User

resume = APIRouter(prefix="/resume", tags=["resume"])


@resume.post("/analyze", response_model=dict)
async def analyze_resume_route(
    file: UploadFile = File(..., description="简历文件（pdf/docx/doc/txt/jpg/png）"),
    model_spec: str | None = Query(None, description="模型 spec，如 siliconflow-cn:Pro/xxx"),
    extract_types: str | None = Query(None, description="提取类型，逗号分隔：basic_info,work_experience,education"),
    current_user: User = Depends(get_required_user),
):
    """上传并解析简历（异步任务）"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="未选择文件")

    _validate_resume_file(file)

    types_list = DEFAULT_EXTRACT_TYPES
    if extract_types:
        types_list = [t.strip() for t in extract_types.split(",") if t.strip()]

    try:
        return await analyze_resume(
            file=file,
            current_user=current_user,
            model_spec=model_spec,
            extract_types=types_list,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _validate_resume_file(file: UploadFile) -> None:
    filename = (file.filename or "").strip()
    if not filename:
        raise HTTPException(status_code=400, detail="未选择文件")
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in RESUME_SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式: .{extension}，支持: {', '.join(sorted(RESUME_SUPPORTED_EXTENSIONS))}",
        )


@resume.post("/analyze/batch", response_model=dict)
async def analyze_resume_batch_route(
    files: list[UploadFile] = File(..., description="批量简历文件"),
    model_spec: str | None = Query(None, description="模型 spec，如 siliconflow-cn:Pro/xxx"),
    extract_types: str | None = Query(None, description="提取类型，逗号分隔"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_required_user),
):
    """企业 HR 批量提交多份简历解析任务。"""
    if current_user.role not in {"hr", "superadmin"}:
        raise HTTPException(status_code=403, detail="仅企业 HR 可批量上传简历")
    if not files:
        raise HTTPException(status_code=400, detail="请至少选择一份简历")
    if len(files) > MAX_RESUME_BATCH_FILES:
        raise HTTPException(status_code=400, detail=f"一次最多提交 {MAX_RESUME_BATCH_FILES} 份简历")

    for file in files:
        _validate_resume_file(file)

    types_list = DEFAULT_EXTRACT_TYPES
    if extract_types:
        types_list = [item.strip() for item in extract_types.split(",") if item.strip()]

    try:
        return await analyze_resume_batch(
            db=db,
            files=files,
            current_user=current_user,
            model_spec=model_spec,
            extract_types=types_list,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@resume.get("/tasks/{task_id}", response_model=dict)
async def get_resume_task_route(
    task_id: str,
    current_user: User = Depends(get_required_user),
):
    """查询简历解析任务状态"""
    task = await get_resume_task(task_id, current_user)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在或无权限访问")
    return {"task": task}


@resume.get("/tasks", response_model=dict)
async def list_resume_tasks_route(
    status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=100),
    batch_id: str | None = Query(None, min_length=1),
    current_user: User = Depends(get_required_user),
):
    """列出当前用户的简历解析任务，可按批次过滤。"""
    return await list_resume_tasks(current_user, status=status, limit=limit, batch_id=batch_id)


@resume.get("/supported-types", response_model=dict)
async def get_supported_types():
    """获取支持的文件类型"""
    return {
        "message": "success",
        "file_types": sorted({"pdf", "docx", "doc", "txt", "jpg", "jpeg", "png", "bmp", "tiff"}),
    }


class SaveResumeRequest(BaseModel):
    """保存简历记录请求"""
    task_id: str | None = None
    basicInfo: dict
    fullData: dict


@resume.post("/records", response_model=dict)
async def create_resume_record(
    payload: SaveResumeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_required_user),
):
    """保存编辑后的简历到数据库（按 user+task upsert）"""
    record = await save_resume_record(
        db,
        current_user,
        task_id=payload.task_id,
        basic_info=payload.basicInfo,
        full_data=payload.fullData,
    )
    return {"record": record}



@resume.get("/records", response_model=dict)
async def resume_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_required_user),
):
    """HR 和管理员查看全部简历，普通用户只查看自己的简历。"""
    return await list_resume_records(db, current_user, page, page_size)

@resume.get("/records/latest", response_model=dict)
async def latest_resume_record(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_required_user),
):
    """当前用户最新保存的简历记录"""
    record = await get_latest_resume_record(db, current_user)
    if not record:
        raise HTTPException(status_code=404, detail="暂无保存的简历")
    return {"record": record}


@resume.get("/records/{resume_id}", response_model=dict)
async def get_resume_record_route(
    resume_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_required_user),
):
    """按 resume_id 查询当前用户的简历记录"""
    record = await get_resume_record(db, resume_id, current_user)
    if not record:
        raise HTTPException(status_code=404, detail="简历记录不存在")
    return {"record": record}
