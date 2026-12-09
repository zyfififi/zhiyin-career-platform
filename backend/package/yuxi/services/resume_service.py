# =============================================================================
# 简历解析服务（源自 SmartResume 功能，适配 Yuxi service 模式）
# =============================================================================

import hashlib
import os
import tempfile
import uuid
from typing import Any

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.knowledge.resume import create_analyzer
from yuxi.repositories.task_repository import TaskRepository
from yuxi.services.task_service import Task, tasker
from yuxi.utils import logger
from yuxi.storage.postgres.models_business import User
from yuxi.storage.postgres.models_zhiyin import ResumeRecord


MAX_RESUME_UPLOAD_SIZE_BYTES = 20 * 1024 * 1024
_resume_repository = TaskRepository()
MAX_RESUME_BATCH_FILES = 20
RESUME_TASK_TYPE = "resume_analysis"
RESUME_SUPPORTED_EXTENSIONS = frozenset({"pdf", "docx", "doc", "txt", "jpg", "jpeg", "png", "bmp", "tiff"})
DEFAULT_EXTRACT_TYPES = [
    "basic_info",
    "work_experience",
    "education",
    "projects",
    "self_evaluation",
    "skills",
    "certifications",
    "languages",
]


async def _save_upload_to_temp(upload: UploadFile) -> tuple[str, str]:
    """将上传文件保存到临时目录，返回 (路径, sha256)"""
    suffix = os.path.splitext(upload.filename or "")[1] or ".tmp"
    fd, temp_path = tempfile.mkstemp(suffix=suffix)
    try:
        from yuxi.utils.upload_utils import read_upload_with_limit
        content = await read_upload_with_limit(
            upload,
            max_size_bytes=MAX_RESUME_UPLOAD_SIZE_BYTES,
            too_large_message="简历文件过大，仅支持 20MB 以内",
        )
        sha256 = hashlib.sha256(content).hexdigest()
        with os.fdopen(fd, "wb") as f:
            f.write(content)
        return temp_path, sha256
    except Exception:
        os.close(fd)
        raise


async def _run_resume_analysis(context: Any) -> dict[str, Any]:
    """tasker coroutine：执行简历分析"""
    payload = context.payload
    temp_path = payload.get("temp_path")
    model_spec = payload.get("model_spec")
    extract_types = payload.get("extract_types", DEFAULT_EXTRACT_TYPES)
    resume_id = payload.get("resume_id", "")

    try:
        await context.set_progress(10.0, "初始化分析引擎")
        analyzer = create_analyzer(
            page_limit=int(os.getenv("RESUME_PAGE_LIMIT", "10")),
            enable_layout_detection=os.getenv("RESUME_LAYOUT_ENABLED", "false").lower() in ("true", "1"),
            layout_model_path=os.getenv("RESUME_LAYOUT_MODEL_PATH"),
        )
        await context.set_progress(30.0, "正在提取文本")
        result = await analyzer.pipeline(
            cv_path=temp_path,
            extract_types=extract_types,
            model_spec=model_spec,
            resume_id=resume_id,
        )
        if not isinstance(result, dict):
            raise RuntimeError("简历解析器返回了无效结果")
        if result.get("error"):
            details = result.get("error_details") or {}
            detail_message = details.get("error_message") if isinstance(details, dict) else None
            raise RuntimeError(str(detail_message or result["error"]))

        await context.set_progress(90.0, "生成报告")
        await context.set_result(result)
        return result
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except OSError:
                logger.warning("无法清理简历临时文件: {}", temp_path)

async def analyze_resume(
    file: UploadFile,
    current_user: User,
    model_spec: str | None = None,
    extract_types: list[str] | None = None,
) -> dict[str, Any]:
    """
    上传并分析单份简历。

    Returns:
        {"status": "queued", "task_id": "...", "message": "..."}
    """
    if extract_types is None:
        extract_types = DEFAULT_EXTRACT_TYPES

    temp_path, source_hash = await _save_upload_to_temp(file)
    resume_id = uuid.uuid4().hex[:12]

    task, created = await tasker.enqueue_unique_by_payload(
        name=f"简历解析 ({file.filename or 'unknown'})",
        task_type=RESUME_TASK_TYPE,
        payload={
            "temp_path": temp_path,
            "model_spec": model_spec,
            "extract_types": extract_types,
            "resume_id": resume_id,
            "user_id": current_user.id,
            "filename": file.filename,
            "source_hash": source_hash,
        },
        coroutine=_run_resume_analysis,
        payload_match={"user_id": current_user.id, "source_hash": source_hash},
        statuses={"queued", "running", "success"},
    )

    if not created:
        logger.info(f"简历分析任务已存在: {task.id}")
        try:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
        except Exception:
            logger.warning("清理重复上传的简历临时文件失败: {}", temp_path)

    task_resume_id = str(task.payload.get("resume_id") or resume_id)

    return {
        "message": "简历解析任务已提交",
        "status": task.status,
        "task_id": task.id,
        "resume_id": task_resume_id,
    }


async def _find_saved_resume(
    db: AsyncSession, user_id: int, source_hash: str
) -> ResumeRecord | None:
    """按用户 + 内容哈希查找已保存的简历记录。"""
    if not source_hash:
        return None
    result = await db.execute(
        select(ResumeRecord).where(
            ResumeRecord.user_id == user_id,
            ResumeRecord.source_hash == source_hash,
        )
    )
    return result.scalar_one_or_none()


async def analyze_resume_batch(
    db: AsyncSession,
    files: list[UploadFile],
    current_user: User,
    model_spec: str | None = None,
    extract_types: list[str] | None = None,
) -> dict[str, Any]:
    """一次提交多份简历。已保存的相同文件直接命中 pgsql 缓存，不再解析。"""
    if not 1 <= len(files) <= MAX_RESUME_BATCH_FILES:
        raise ValueError(f"一次最多提交 {MAX_RESUME_BATCH_FILES} 份简历")

    if extract_types is None:
        extract_types = DEFAULT_EXTRACT_TYPES

    for file in files:
        filename = (file.filename or "").strip()
        extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if not filename:
            raise ValueError("存在未命名的简历文件")
        if extension not in RESUME_SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: .{extension}")

    batch_id = uuid.uuid4().hex
    staged: list[tuple[UploadFile, str, str, str]] = []
    enqueued_temp_paths: set[str] = set()
    try:
        for file in files:
            temp_path, source_hash = await _save_upload_to_temp(file)
            staged.append((file, temp_path, file.filename or "unknown", source_hash))

        items: list[dict[str, Any]] = []
        for file, temp_path, filename, source_hash in staged:
            cached = await _find_saved_resume(db, current_user.id, source_hash)
            if cached:
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass
                items.append({
                    "task_id": "",
                    "resume_id": cached.resume_id,
                    "filename": filename,
                    "status": "success",
                    "cached": True,
                })
                continue

            resume_id = uuid.uuid4().hex[:12]
            task = await tasker.enqueue(
                name=f"简历解析 ({filename})",
                task_type=RESUME_TASK_TYPE,
                payload={
                    "temp_path": temp_path,
                    "model_spec": model_spec,
                    "extract_types": extract_types,
                    "resume_id": resume_id,
                    "user_id": current_user.id,
                    "filename": filename,
                    "batch_id": batch_id,
                    "source_hash": source_hash,
                },
                coroutine=_run_resume_analysis,
            )
            enqueued_temp_paths.add(temp_path)
            items.append({
                "task_id": task.id,
                "resume_id": resume_id,
                "filename": filename,
                "status": task.status,
                "cached": False,
            })
    except Exception:
        for _, temp_path, _, _ in staged:
            if temp_path in enqueued_temp_paths:
                continue
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except OSError:
                pass
        raise

    cached_count = sum(1 for item in items if item.get("cached"))
    return {
        "message": "批量简历解析任务已提交",
        "status": "queued",
        "batch_id": batch_id,
        "cached_count": cached_count,
        "items": items,
    }
async def get_resume_task(task_id: str, current_user: User) -> dict[str, Any] | None:
    """获取简历分析任务状态（普通用户可查自己任务）"""
    task = await tasker.get_task(task_id)
    if not task:
        record = await _resume_repository.get_by_id(task_id)
        task = record.to_dict() if record else None
    if not task:
        return None
    payload = task.get("payload", {})
    if payload.get("batch_id") and payload.get("user_id") != current_user.id:
        return None
    if current_user.role not in ("admin", "superadmin") and payload.get("user_id") != current_user.id:
        return None
    if task.get("type") == RESUME_TASK_TYPE:
        task.pop("payload", None)
    return task


async def list_resume_tasks(
    current_user: User,
    status: str | None = None,
    limit: int = 50,
    batch_id: str | None = None,
) -> dict[str, Any]:
    """列出当前用户可见的简历解析任务，可按批次过滤。"""
    payload_match: dict[str, Any] = {}
    if current_user.role not in ("admin", "superadmin") or batch_id:
        payload_match["user_id"] = current_user.id
    if batch_id:
        payload_match["batch_id"] = batch_id

    records = await _resume_repository.list_by_payload(
        task_type=RESUME_TASK_TYPE,
        status=status,
        payload_match=payload_match or None,
    )
    tasks = [Task.from_dict(record.to_dict()) for record in records]
    tasks.sort(key=lambda item: item.created_at or "", reverse=True)
    limited_tasks = tasks[:max(limit * 3, 0)]
    result = {
        "tasks": [task.to_summary_dict() for task in limited_tasks],
        "summary": {"filtered_total": len(tasks)},
    }
    if current_user.role in ("admin", "superadmin") and not batch_id:
        return result
    return {
        "tasks": result["tasks"],
        "total": result["summary"]["filtered_total"],
        "batch_id": batch_id,
    }


async def _get_task_source_hash(task_id: str | None) -> str | None:
    """从简历解析任务 payload 中读取 source_hash。"""
    if not task_id:
        return None
    record = await _resume_repository.get_by_id(task_id)
    if record is None:
        return None
    payload = record.to_dict().get("payload") or {}
    return payload.get("source_hash") or None


async def save_resume_record(
    db: AsyncSession,
    current_user: User,
    task_id: str | None,
    basic_info: dict[str, Any],
    full_data: dict[str, Any],
) -> dict[str, Any]:
    """按 (user_id, task_id) upsert 保存简历记录；若存在同 hash 记录则复用 resume_id。"""
    name = (basic_info or {}).get("name") or ""
    source_hash = await _get_task_source_hash(task_id)

    record: ResumeRecord | None = None
    if task_id:
        result = await db.execute(
            select(ResumeRecord).where(
                ResumeRecord.user_id == current_user.id,
                ResumeRecord.task_id == task_id,
            )
        )
        record = result.scalar_one_or_none()

    if record is None and source_hash:
        result = await db.execute(
            select(ResumeRecord).where(
                ResumeRecord.user_id == current_user.id,
                ResumeRecord.source_hash == source_hash,
            )
        )
        record = result.scalar_one_or_none()

    if record is None:
        record = ResumeRecord(
            user_id=current_user.id,
            task_id=task_id or "",
            resume_id=uuid.uuid4().hex[:12],
            source_hash=source_hash,
            name=name,
            basic_info=basic_info,
            full_data=full_data,
        )
        db.add(record)
    else:
        record.name = name
        record.task_id = task_id or record.task_id or ""
        record.source_hash = source_hash or record.source_hash
        record.basic_info = basic_info
        record.full_data = full_data
    await db.commit()
    await db.refresh(record)
    return record.to_dict()



async def list_resume_records(
    db: AsyncSession,
    current_user: User,
    page: int,
    page_size: int,
) -> dict[str, Any]:
    query = select(ResumeRecord)
    if current_user.role not in {"admin", "superadmin"}:
        query = query.where(ResumeRecord.user_id == current_user.id)
    count = await db.scalar(select(func.count()).select_from(query.subquery())) or 0
    result = await db.execute(
        query.order_by(ResumeRecord.id.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    items = []
    for record in result.scalars().all():
        item = record.to_dict()
        item["userId"] = record.user_id
        items.append(item)
    return {"items": items, "total": count, "page": page, "page_size": page_size}

async def get_latest_resume_record(db: AsyncSession, current_user: User) -> dict[str, Any] | None:
    """当前用户最新一条简历记录，无则 None"""
    result = await db.execute(
        select(ResumeRecord)
        .where(ResumeRecord.user_id == current_user.id)
        .order_by(ResumeRecord.id.desc())
        .limit(1)
    )
    record = result.scalar_one_or_none()
    return record.to_dict() if record else None


async def get_resume_record(
    db: AsyncSession, resume_id: str, current_user: User | None = None
) -> dict[str, Any] | None:
    """按 resume_id 查简历记录；传入用户时强制校验记录归属。"""
    query = select(ResumeRecord).where(ResumeRecord.resume_id == resume_id)
    if current_user is not None:
        query = query.where(ResumeRecord.user_id == current_user.id)
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    return record.to_dict() if record else None
