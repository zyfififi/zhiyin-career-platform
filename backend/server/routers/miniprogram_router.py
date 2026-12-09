"""面向微信小程序的稳定聚合 API。"""

from __future__ import annotations

import os
import secrets
import uuid
from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from server.utils.auth_middleware import get_current_user, get_db
from server.utils.mysql_db import get_db_mysql
from yuxi.services import zhiyin_service
from yuxi.services.miniprogram_service import login_with_account, login_with_wechat
from yuxi.services.miniprogram_hr_service import (
    create_hr_job,
    get_hr_dashboard,
    get_platform_job,
    list_hr_candidates,
    list_hr_jobs,
    submit_application,
    update_candidate_status,
    update_candidate_statuses,
    update_hr_job_status,
)
from yuxi.services.miniprogram_job_activity_service import (
    get_activity_summary,
    get_job_activity,
    list_job_activities,
    record_job_view,
    set_job_favorite,
)
from yuxi.services.miniprogram_privacy_service import (
    PRIVACY_POLICY_VERSION,
    delete_account_data,
    serialize_privacy_consent,
    set_privacy_consent,
)
from yuxi.services.miniprogram_profile_service import (
    get_user_profile,
    merge_resume_into_profile,
    serialize_user_profile,
    update_user_profile,
)
from yuxi.services.resume_service import (
    DEFAULT_EXTRACT_TYPES,
    analyze_resume,
    get_latest_resume_record,
    get_resume_record,
    get_resume_task,
    save_resume_record,
)
from yuxi.storage.postgres.models_business import User
from yuxi.storage.minio import upload_image_to_minio
from yuxi.utils.auth_utils import AuthUtils

miniprogram = APIRouter(prefix="/miniprogram/v1", tags=["miniprogram"])


def _ok(data: Any, message: str = "success") -> dict[str, Any]:
    return {"code": "OK", "message": message, "data": data, "trace_id": uuid.uuid4().hex}


async def get_preview_user(
    current_user: User | None = Depends(get_current_user),
    guest_preview: str | None = Header(default=None, alias="X-Miniprogram-Guest-Preview"),
) -> User | None:
    """Allow anonymous access only to explicitly read-only routes in the dev stack."""
    if current_user is not None:
        return current_user
    preview_enabled = os.getenv("MINIPROGRAM_GUEST_PREVIEW", "").strip().lower() in {"1", "true", "yes", "on"}
    if preview_enabled and guest_preview == "1":
        return None
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="请登录后再访问",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def _get_or_create_guest_user(db: AsyncSession) -> User:
    """Return the isolated development account used by the guest preview.

    This account is only reachable through the explicit development header. It
    is persisted in the same business database so resume records and match
    results exercise the real services instead of a mock data branch.
    """
    guest_uid = os.getenv("MINIPROGRAM_GUEST_USER_UID", "miniprogram_guest_preview").strip()
    result = await db.execute(select(User).where(User.uid == guest_uid, User.is_deleted == 0))
    user = result.scalar_one_or_none()
    if user is not None:
        return user

    user = User(
        username="小程序开发预览",
        uid=guest_uid,
        password_hash=AuthUtils.hash_password(secrets.token_urlsafe(32)),
        role="user",
    )
    db.add(user)
    try:
        await db.commit()
    except Exception:
        # A second API worker may create the singleton at the same time.
        await db.rollback()
        result = await db.execute(select(User).where(User.uid == guest_uid, User.is_deleted == 0))
        user = result.scalar_one_or_none()
        if user is None:
            raise
    else:
        await db.refresh(user)
    return user


async def get_miniprogram_user(
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
    guest_preview: str | None = Header(default=None, alias="X-Miniprogram-Guest-Preview"),
) -> User:
    """Authenticate personal mini-program routes, including dev preview."""
    if current_user is not None:
        return current_user
    preview_enabled = os.getenv("MINIPROGRAM_GUEST_PREVIEW", "").strip().lower() in {"1", "true", "yes", "on"}
    if preview_enabled and guest_preview == "1":
        return await _get_or_create_guest_user(db)
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="请登录后再访问",
        headers={"WWW-Authenticate": "Bearer"},
    )


class WechatLoginRequest(BaseModel):
    code: str = Field(min_length=1, max_length=512)
    nickname: str | None = Field(default=None, max_length=80)
    avatar_url: str | None = Field(default=None, max_length=500)
    privacy_policy_version: str | None = Field(default=None, alias="privacyPolicyVersion", max_length=32)


class AccountLoginRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)
    privacy_policy_version: str | None = Field(default=None, alias="privacyPolicyVersion", max_length=32)


class PrivacyConsentRequest(BaseModel):
    accepted: bool
    policy_version: str = Field(alias="policyVersion", min_length=1, max_length=32)


class MatchRequest(BaseModel):
    resume_id: str = Field(min_length=1, max_length=100)
    job_ids: list[str] = Field(min_length=1, max_length=5)


class SaveResumeRequest(BaseModel):
    task_id: str | None = Field(default=None, alias="taskId")
    basic_info: dict[str, Any] = Field(alias="basicInfo")
    full_data: dict[str, Any] = Field(alias="fullData")


class UpdateMeRequest(BaseModel):
    display_name: str | None = Field(default=None, alias="displayName", max_length=80)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=100)
    company: str | None = Field(default=None, max_length=200)
    current_city: str | None = Field(default=None, alias="currentCity", max_length=100)
    target_position: str | None = Field(default=None, alias="targetPosition", max_length=200)
    skills: list[str] | None = Field(default=None, max_length=100)
    education_summary: str | None = Field(default=None, alias="educationSummary", max_length=1000)
    work_summary: str | None = Field(default=None, alias="workSummary", max_length=2000)


class ResolveLocationRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class FavoriteJobRequest(BaseModel):
    favorite: bool


class ApplicationStatusRequest(BaseModel):
    status: Literal["not_applied", "in_progress", "succeeded"]


class CreateHrJobRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    company_name: str = Field(alias="companyName", min_length=1, max_length=200)
    city: str = Field(min_length=1, max_length=100)
    salary: str = Field(min_length=1, max_length=200)
    education: str = Field(min_length=1, max_length=50)
    experience: str = Field(min_length=1, max_length=50)
    job_type: str = Field(default="全职", alias="jobType", max_length=100)
    industry: str | None = Field(default=None, max_length=200)
    company_size: str | None = Field(default=None, alias="companySize", max_length=50)
    skills: list[str] = Field(default_factory=list, max_length=50)
    description: str = Field(min_length=10, max_length=10000)


class HrJobStatusRequest(BaseModel):
    status: Literal["published", "closed"]


class CandidateStatusRequest(BaseModel):
    status: Literal["submitted", "reviewing", "interview", "hired"]
    interview_time: datetime | None = Field(default=None, alias="interviewTime")
    interview_note: str | None = Field(default=None, alias="interviewNote", max_length=1000)


class BatchCandidateStatusRequest(CandidateStatusRequest):
    application_ids: list[int] = Field(alias="applicationIds", min_length=1, max_length=100)


async def _job_recommendations(db: AsyncSession, city: str | None, cursor: int) -> dict[str, Any]:
    requested_city = (city or "").strip()

    async def load(areas: list[str] | None) -> tuple[dict[str, Any], int, int]:
        first = await zhiyin_service.list_jobs(
            db, None, None, areas, None, None, None, 1, 3
        )
        total = int(first.get("total") or 0)
        pages = max(1, (total + 2) // 3)
        page = cursor % pages + 1
        if page == 1:
            return first, page, pages
        return await zhiyin_service.list_jobs(
            db, None, None, areas, None, None, None, page, 3
        ), page, pages

    jobs, page, pages = await load([requested_city] if requested_city else None)
    nearby = bool(requested_city and jobs.get("total"))
    if requested_city and not jobs.get("total"):
        jobs, page, pages = await load(None)

    return {
        "featured_jobs": jobs,
        "requestedCity": requested_city,
        "city": requested_city if nearby else "",
        "nearby": nearby,
        "cursor": page - 1,
        "nextCursor": page % pages,
    }


@miniprogram.post("/auth/wechat")
async def wechat_login(payload: WechatLoginRequest, db: AsyncSession = Depends(get_db)):
    if payload.privacy_policy_version != PRIVACY_POLICY_VERSION:
        raise HTTPException(status_code=428, detail="请先阅读并同意当前隐私政策")
    return _ok(
        await login_with_wechat(
            db,
            payload.code,
            payload.nickname,
            payload.avatar_url,
            payload.privacy_policy_version,
        )
    )


@miniprogram.post("/auth/account")
async def account_login(payload: AccountLoginRequest, db: AsyncSession = Depends(get_db)):
    if payload.privacy_policy_version != PRIVACY_POLICY_VERSION:
        raise HTTPException(status_code=428, detail="请先阅读并同意当前隐私政策")
    return _ok(await login_with_account(db, payload.identifier, payload.password, payload.privacy_policy_version))


@miniprogram.get("/privacy/consent")
async def privacy_consent(current_user: User = Depends(get_miniprogram_user)):
    return _ok(serialize_privacy_consent(current_user))


@miniprogram.put("/privacy/consent")
async def update_privacy_consent(
    payload: PrivacyConsentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    if payload.policy_version != PRIVACY_POLICY_VERSION:
        raise HTTPException(status_code=409, detail="隐私政策版本已更新，请重新阅读")
    return _ok(await set_privacy_consent(db, current_user, payload.accepted, payload.policy_version))


@miniprogram.delete("/privacy/account")
async def delete_privacy_account(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await delete_account_data(db, current_user), "账号及个人数据已删除")


@miniprogram.get("/me")
async def me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    latest = await get_latest_resume_record(db, current_user)
    profile = await get_user_profile(db, current_user)
    return _ok(
        {
            "user": current_user.to_dict(),
            "profile": serialize_user_profile(current_user, profile),
            "resume": latest,
            "capabilities": {
                "hr": True,
                "applications": True,
                "learning": True,
                "reason": "可随时切换求职者与 HR 身份",
            },
        }
    )


@miniprogram.put("/me")
async def update_me(
    payload: UpdateMeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    values = payload.model_dump(exclude_unset=True)
    return _ok({"profile": await update_user_profile(db, current_user, values)}, "个人资料已保存")


@miniprogram.post("/me/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    try:
        avatar_url = await upload_image_to_minio(
            file,
            object_prefix=f"avatar/{current_user.id}",
            max_size_bytes=5 * 1024 * 1024,
            too_large_message="头像不能超过 5MB",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="头像上传失败，请稍后重试") from exc
    current_user.avatar = avatar_url
    await db.commit()
    return _ok({"avatar": avatar_url}, "头像已更新")


@miniprogram.get("/me/job-activity/summary")
async def job_activity_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await get_activity_summary(db, current_user))


@miniprogram.get("/me/job-activity")
async def job_activity_list(
    kind: Literal["favorites", "history", "applications"] = "favorites",
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await list_job_activities(db, current_user, kind, limit))


@miniprogram.get("/home")
async def home(
    city: str | None = None,
    cursor: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    mysql_db: AsyncSession = Depends(get_db_mysql),
    current_user: User | None = Depends(get_preview_user),
):
    dashboard = await zhiyin_service.get_dashboard(mysql_db)
    recommendations = await _job_recommendations(db, city, cursor)
    latest = await get_latest_resume_record(db, current_user) if current_user else None
    return _ok({"dashboard": dashboard, "resume": latest, **recommendations})


@miniprogram.get("/home/recommendations")
async def home_recommendations(
    city: str | None = None,
    cursor: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _current_user: User | None = Depends(get_preview_user),
):
    return _ok(await _job_recommendations(db, city, cursor))


@miniprogram.get("/locations/cities")
async def job_cities(
    db: AsyncSession = Depends(get_db),
    _current_user: User | None = Depends(get_preview_user),
):
    return _ok({"items": await zhiyin_service.list_job_cities(db)})


@miniprogram.post("/locations/resolve")
async def resolve_location(
    payload: ResolveLocationRequest,
    db: AsyncSession = Depends(get_db),
    _current_user: User | None = Depends(get_preview_user),
):
    cities = await zhiyin_service.list_job_cities(db, limit=100)
    return _ok(zhiyin_service.resolve_nearest_job_city(payload.latitude, payload.longitude, cities))


@miniprogram.get("/jobs")
async def jobs(
    keyword: str | None = None,
    areas: list[str] | None = Query(None),
    degree: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    source_type: Literal["all", "platform", "external"] = Query(default="all"),
    preferred_area: str | None = None,
    db: AsyncSession = Depends(get_db),
    _current_user: User | None = Depends(get_preview_user),
):
    return _ok(
        await zhiyin_service.list_jobs(
            db,
            None,
            keyword,
            areas,
            None,
            None,
            degree,
            page,
            page_size,
            source_type,
            preferred_area,
        )
    )


@miniprogram.get("/jobs/{job_id}")
async def job_detail(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User | None = Depends(get_preview_user),
):
    result = await zhiyin_service.get_match_detail(db, job_id)
    platform_job = await get_platform_job(db, job_id)
    result["platformJob"] = platform_job is not None
    result["platformJobStatus"] = platform_job.status if platform_job else None
    return _ok(result)


@miniprogram.get("/jobs/{job_id}/activity")
async def job_activity(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await get_job_activity(db, current_user, job_id))


@miniprogram.post("/jobs/{job_id}/view")
async def track_job_view(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await record_job_view(db, current_user, job_id), "浏览记录已更新")


@miniprogram.put("/jobs/{job_id}/favorite")
async def favorite_job(
    job_id: str,
    payload: FavoriteJobRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    message = "岗位已收藏" if payload.favorite else "已取消收藏"
    return _ok(await set_job_favorite(db, current_user, job_id, payload.favorite), message)


@miniprogram.put("/jobs/{job_id}/application")
async def update_application_status(
    job_id: str,
    payload: ApplicationStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    if await get_platform_job(db, job_id):
        if payload.status != "in_progress":
            raise HTTPException(status_code=409, detail="平台直招岗位的结果由 HR 更新")
        return _ok(await submit_application(db, current_user, job_id), "简历已投递，等待 HR 处理")
    raise HTTPException(status_code=409, detail="外部招聘网站岗位不支持站内投递，请前往原招聘网站操作")


@miniprogram.get("/hr/dashboard")
async def hr_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await get_hr_dashboard(db, current_user))


@miniprogram.get("/hr/jobs")
async def hr_jobs(
    job_status: Literal["published", "closed"] | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok({"items": await list_hr_jobs(db, current_user, job_status)})


@miniprogram.post("/hr/jobs")
async def publish_hr_job(
    payload: CreateHrJobRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await create_hr_job(db, current_user, payload.model_dump()), "职位已发布")


@miniprogram.put("/hr/jobs/{hr_job_id}/status")
async def change_hr_job_status(
    hr_job_id: str,
    payload: HrJobStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await update_hr_job_status(db, current_user, hr_job_id, payload.status), "职位状态已更新")


@miniprogram.get("/hr/candidates")
async def hr_candidates(
    candidate_status: Literal["submitted", "reviewing", "interview", "hired"] | None = Query(
        default=None, alias="status"
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok({"items": await list_hr_candidates(db, current_user, candidate_status)})


@miniprogram.put("/hr/candidates/batch/status")
async def change_candidate_statuses(
    payload: BatchCandidateStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    items = await update_candidate_statuses(
        db,
        current_user,
        payload.application_ids,
        payload.status,
        payload.interview_time,
        payload.interview_note,
    )
    return _ok({"items": items, "updatedCount": len(items)}, "候选人状态已批量更新")


@miniprogram.put("/hr/candidates/{application_id}/status")
async def change_candidate_status(
    application_id: str,
    payload: CandidateStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(
        await update_candidate_status(
            db,
            current_user,
            application_id,
            payload.status,
            payload.interview_time,
            payload.interview_note,
        ),
        "候选人状态已更新",
    )


@miniprogram.get("/career/positions")
async def career_positions(
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db_mysql),
    _current_user: User | None = Depends(get_preview_user),
):
    return _ok(await zhiyin_service.list_positions(db, keyword, page, page_size))


@miniprogram.get("/career/positions/{position_id}")
async def career_position_detail(
    position_id: str,
    db: AsyncSession = Depends(get_db_mysql),
    _current_user: User | None = Depends(get_preview_user),
):
    position = await zhiyin_service.get_position(db, position_id)
    position["evolution"] = await zhiyin_service.get_position_evolution(db, position_id)
    return _ok(position)


@miniprogram.get("/learning")
async def learning(
    keyword: str | None = None,
    category: str | None = None,
    level: str | None = None,
    skills: list[str] | None = Query(None),
    db: AsyncSession = Depends(get_db_mysql),
    _current_user: User | None = Depends(get_preview_user),
):
    return _ok(
        await zhiyin_service.list_learning_recommendations(
            db, keyword, category, level, skills=skills
        )
    )


@miniprogram.get("/resume/latest")
async def latest_resume(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok({"resume": await get_latest_resume_record(db, current_user)})


@miniprogram.post("/resume/analyze")
async def analyze_resume_route(
    file: UploadFile = File(...),
    extract_types: str | None = Query(None),
    current_user: User = Depends(get_miniprogram_user),
):
    types_list = (
        [item.strip() for item in extract_types.split(",") if item.strip()]
        if extract_types
        else DEFAULT_EXTRACT_TYPES
    )
    result = await analyze_resume(file=file, current_user=current_user, extract_types=types_list)
    return _ok(result, "简历解析任务已提交")


@miniprogram.get("/resume/tasks/{task_id}")
async def resume_task(task_id: str, current_user: User = Depends(get_miniprogram_user)):
    task = await get_resume_task(task_id, current_user)
    return _ok({"task": task})


@miniprogram.get("/resume/records/{resume_id}")
async def resume_record(
    resume_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok({"record": await get_resume_record(db, resume_id, current_user)})


@miniprogram.post("/resume/records")
async def create_resume_record(
    payload: SaveResumeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    record = await save_resume_record(db, current_user, payload.task_id, payload.basic_info, payload.full_data)
    profile = await merge_resume_into_profile(db, current_user, payload.basic_info, payload.full_data)
    return _ok({"record": record, "profile": profile}, "简历已保存并补全个人资料")


@miniprogram.post("/matches")
async def matches(
    payload: MatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_miniprogram_user),
):
    return _ok(await zhiyin_service.create_matches(db, payload.resume_id, payload.job_ids, current_user))
