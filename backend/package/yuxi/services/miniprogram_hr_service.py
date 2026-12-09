"""Recruiting workflow shared by the mini-program jobseeker and HR views."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.services.miniprogram_job_activity_service import serialize_activity
from yuxi.services.zhiyin_service import calculate_resume_job_match
from yuxi.storage.postgres.models_business import (
    MiniprogramHrJob,
    MiniprogramJobActivity,
    MiniprogramJobApplication,
    User,
)
from yuxi.storage.postgres.models_zhiyin import Job, ResumeRecord, UserProfile
from yuxi.utils.datetime_utils import format_utc_datetime, utc_now_naive

HrJobStatus = Literal["published", "closed"]
CandidateStatus = Literal["submitted", "reviewing", "interview", "hired"]

HR_JOB_STATUSES = ("published", "closed")
CANDIDATE_STATUSES = ("submitted", "reviewing", "interview", "hired")
NEXT_CANDIDATE_STATUS = {
    "submitted": "reviewing",
    "reviewing": "interview",
    "interview": "hired",
}


def _parse_positive_id(value: str | int, label: str) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=404, detail=f"{label}不存在") from exc
    if parsed <= 0:
        raise HTTPException(status_code=404, detail=f"{label}不存在")
    return parsed


async def get_platform_job(db: AsyncSession, job_id: str | int) -> MiniprogramHrJob | None:
    parsed_id = _parse_positive_id(job_id, "岗位")
    return (
        await db.execute(select(MiniprogramHrJob).where(MiniprogramHrJob.job_id == parsed_id))
    ).scalar_one_or_none()


def _serialize_hr_job(hr_job: MiniprogramHrJob, job: Job) -> dict[str, Any]:
    return {
        "id": hr_job.id,
        "jobId": job.id,
        "status": hr_job.status,
        "createdAt": format_utc_datetime(hr_job.created_at),
        "updatedAt": format_utc_datetime(hr_job.updated_at),
        "job": job.to_dict(),
    }


async def create_hr_job(db: AsyncSession, user: User, values: dict[str, Any]) -> dict[str, Any]:
    now = utc_now_naive()
    required_fields = ("title", "company_name", "city", "salary", "education", "experience", "description")
    if any(not str(values.get(field, "")).strip() for field in required_fields):
        raise HTTPException(status_code=422, detail="请填写完整的职位信息")
    skills = list(dict.fromkeys(skill.strip() for skill in values.get("skills", []) if skill.strip()))
    job = Job(
        source_job_id=f"mp-{uuid.uuid4().hex}",
        title=values["title"].strip(),
        company_name=values["company_name"].strip(),
        city=values["city"].strip(),
        salary=values["salary"].strip(),
        education=values["education"].strip(),
        experience=values["experience"].strip(),
        job_type=values.get("job_type", "全职").strip() or "全职",
        industry=(values.get("industry") or "").strip() or None,
        company_size=(values.get("company_size") or "").strip() or None,
        job_description=values["description"].strip(),
        publish_time=now,
        crawl_time=now,
        source="职引小程序直招",
        job_url=None,
        raw_data={"skills": skills, "publishedByUserId": user.id},
    )
    db.add(job)
    await db.flush()
    hr_job = MiniprogramHrJob(owner_user_id=user.id, job_id=job.id, status="published")
    db.add(hr_job)
    await db.commit()
    await db.refresh(job)
    await db.refresh(hr_job)
    return _serialize_hr_job(hr_job, job)


async def list_hr_jobs(db: AsyncSession, user: User, status: HrJobStatus | None = None) -> list[dict[str, Any]]:
    query = (
        select(MiniprogramHrJob, Job)
        .join(Job, Job.id == MiniprogramHrJob.job_id)
        .where(MiniprogramHrJob.owner_user_id == user.id)
    )
    if status:
        query = query.where(MiniprogramHrJob.status == status)
    rows = (await db.execute(query.order_by(MiniprogramHrJob.id.desc()))).all()
    return [_serialize_hr_job(hr_job, job) for hr_job, job in rows]


async def update_hr_job_status(
    db: AsyncSession,
    user: User,
    hr_job_id: str | int,
    job_status: HrJobStatus,
) -> dict[str, Any]:
    if job_status not in HR_JOB_STATUSES:
        raise HTTPException(status_code=422, detail="职位状态不正确")
    parsed_id = _parse_positive_id(hr_job_id, "职位记录")
    row = (
        await db.execute(
            select(MiniprogramHrJob, Job)
            .join(Job, Job.id == MiniprogramHrJob.job_id)
            .where(MiniprogramHrJob.id == parsed_id, MiniprogramHrJob.owner_user_id == user.id)
        )
    ).one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="职位记录不存在")
    hr_job, job = row
    hr_job.status = job_status
    await db.commit()
    await db.refresh(hr_job)
    return _serialize_hr_job(hr_job, job)


async def submit_application(db: AsyncSession, applicant: User, job_id: str | int) -> dict[str, Any]:
    parsed_job_id = _parse_positive_id(job_id, "岗位")
    row = (
        await db.execute(
            select(MiniprogramHrJob, Job)
            .join(Job, Job.id == MiniprogramHrJob.job_id)
            .where(MiniprogramHrJob.job_id == parsed_job_id)
        )
    ).one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="平台直招岗位不存在")
    hr_job, job = row
    if hr_job.status != "published":
        raise HTTPException(status_code=409, detail="该岗位已停止招聘")
    if hr_job.owner_user_id == applicant.id:
        raise HTTPException(status_code=409, detail="不能投递自己发布的岗位")

    resume = (
        await db.execute(
            select(ResumeRecord)
            .where(ResumeRecord.user_id == applicant.id)
            .order_by(ResumeRecord.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if resume is None:
        raise HTTPException(status_code=400, detail="请先上传并保存简历，再投递该岗位")

    application = (
        await db.execute(
            select(MiniprogramJobApplication).where(
                MiniprogramJobApplication.job_id == parsed_job_id,
                MiniprogramJobApplication.applicant_user_id == applicant.id,
            )
        )
    ).scalar_one_or_none()
    if application is None:
        match_detail = await calculate_resume_job_match(db, resume, job)
        application = MiniprogramJobApplication(
            job_id=parsed_job_id,
            hr_user_id=hr_job.owner_user_id,
            applicant_user_id=applicant.id,
            resume_id=resume.resume_id,
            status="submitted",
            match_score=float(match_detail.get("score") or 0),
            match_detail=match_detail,
        )
        db.add(application)
    elif application.match_score is None:
        locked_resume = resume
        if application.resume_id != resume.resume_id:
            locked_resume = (
                await db.execute(
                    select(ResumeRecord).where(
                        ResumeRecord.resume_id == application.resume_id,
                        ResumeRecord.user_id == applicant.id,
                    )
                )
            ).scalar_one_or_none()
        if locked_resume is None:
            raise HTTPException(status_code=409, detail="投递时使用的简历已不存在")
        match_detail = await calculate_resume_job_match(db, locked_resume, job)
        application.match_score = float(match_detail.get("score") or 0)
        application.match_detail = match_detail

    activity = (
        await db.execute(
            select(MiniprogramJobActivity).where(
                MiniprogramJobActivity.user_id == applicant.id,
                MiniprogramJobActivity.job_id == parsed_job_id,
            )
        )
    ).scalar_one_or_none()
    if activity is None:
        activity = MiniprogramJobActivity(user_id=applicant.id, job_id=parsed_job_id)
        db.add(activity)
    activity.application_status = "succeeded" if application.status == "hired" else "in_progress"
    activity.application_updated_at = utc_now_naive()
    await db.commit()
    await db.refresh(activity)
    return serialize_activity(activity)


def _candidate_name(user: User, profile: UserProfile | None, resume: ResumeRecord | None) -> str:
    basic_info = resume.basic_info if resume and isinstance(resume.basic_info, dict) else {}
    return str(basic_info.get("name") or (profile.display_name if profile else "") or user.username or "候选人")


def _serialize_candidate(
    application: MiniprogramJobApplication,
    job: Job,
    applicant: User,
    profile: UserProfile | None,
    resume: ResumeRecord | None,
) -> dict[str, Any]:
    profile_data = profile.to_dict() if profile else {}
    resume_data = resume.to_dict() if resume else None
    return {
        "id": application.id,
        "status": application.status,
        "matchScore": round(float(application.match_score), 1) if application.match_score is not None else None,
        "matchLabel": (application.match_detail or {}).get("scoreLabel", "待评估"),
        "matchDetail": application.match_detail or {},
        "submittedAt": format_utc_datetime(application.created_at),
        "updatedAt": format_utc_datetime(application.updated_at),
        "interviewTime": format_utc_datetime(application.interview_time),
        "interviewNote": application.interview_note or "",
        "job": job.to_dict(),
        "candidate": {
            "id": applicant.id,
            "name": _candidate_name(applicant, profile, resume),
            "avatar": applicant.avatar,
            "currentCity": profile_data.get("currentCity", ""),
            "targetPosition": profile_data.get("targetPosition", ""),
            "skills": profile_data.get("skills", []),
            "educationSummary": profile_data.get("educationSummary", ""),
            "workSummary": profile_data.get("workSummary", ""),
        },
        "resume": resume_data,
    }


async def list_hr_candidates(
    db: AsyncSession,
    user: User,
    status: CandidateStatus | None = None,
) -> list[dict[str, Any]]:
    query = (
        select(MiniprogramJobApplication, Job, User, UserProfile, ResumeRecord)
        .join(Job, Job.id == MiniprogramJobApplication.job_id)
        .join(User, User.id == MiniprogramJobApplication.applicant_user_id)
        .outerjoin(UserProfile, UserProfile.user_uid == User.uid)
        .outerjoin(ResumeRecord, ResumeRecord.resume_id == MiniprogramJobApplication.resume_id)
        .where(MiniprogramJobApplication.hr_user_id == user.id)
    )
    if status:
        query = query.where(MiniprogramJobApplication.status == status)
    rows = (await db.execute(query.order_by(MiniprogramJobApplication.updated_at.desc()))).all()
    return [
        _serialize_candidate(application, job, applicant, profile, resume)
        for application, job, applicant, profile, resume in rows
    ]


async def update_candidate_status(
    db: AsyncSession,
    user: User,
    application_id: str | int,
    candidate_status: CandidateStatus,
    interview_time: datetime | None = None,
    interview_note: str | None = None,
) -> dict[str, Any]:
    items = await update_candidate_statuses(
        db,
        user,
        [application_id],
        candidate_status,
        interview_time,
        interview_note,
    )
    return items[0]


async def update_candidate_statuses(
    db: AsyncSession,
    user: User,
    application_ids: list[str | int],
    candidate_status: CandidateStatus,
    interview_time: datetime | None = None,
    interview_note: str | None = None,
) -> list[dict[str, Any]]:
    if candidate_status not in CANDIDATE_STATUSES:
        raise HTTPException(status_code=422, detail="候选人状态不正确")
    parsed_ids = list(dict.fromkeys(_parse_positive_id(value, "候选人记录") for value in application_ids))
    if not parsed_ids:
        raise HTTPException(status_code=422, detail="请选择候选人")
    applications = (
        await db.execute(
            select(MiniprogramJobApplication).where(
                MiniprogramJobApplication.id.in_(parsed_ids),
                MiniprogramJobApplication.hr_user_id == user.id,
            )
        )
    ).scalars().all()
    by_id = {application.id: application for application in applications}
    if len(by_id) != len(parsed_ids):
        raise HTTPException(status_code=404, detail="部分候选人记录不存在或不属于当前 HR")
    for application in applications:
        if (
            candidate_status != application.status
            and candidate_status != NEXT_CANDIDATE_STATUS.get(application.status)
        ):
            raise HTTPException(status_code=409, detail="请按审核、面试、录用的顺序处理候选人")
    if candidate_status == "interview" and interview_time is None:
        raise HTTPException(status_code=422, detail="请选择面试时间")

    applicant_ids = {application.applicant_user_id for application in applications}
    job_ids = {application.job_id for application in applications}
    activities = (
        await db.execute(
            select(MiniprogramJobActivity).where(
                MiniprogramJobActivity.user_id.in_(applicant_ids),
                MiniprogramJobActivity.job_id.in_(job_ids),
            )
        )
    ).scalars().all()
    activity_by_pair = {(activity.user_id, activity.job_id): activity for activity in activities}
    now = utc_now_naive()
    for application in applications:
        application.status = candidate_status
        if candidate_status == "interview":
            application.interview_time = interview_time
            application.interview_note = (interview_note or "").strip() or None
        pair = (application.applicant_user_id, application.job_id)
        activity = activity_by_pair.get(pair)
        if activity is None:
            activity = MiniprogramJobActivity(user_id=pair[0], job_id=pair[1])
            db.add(activity)
            activity_by_pair[pair] = activity
        activity.application_status = "succeeded" if candidate_status == "hired" else "in_progress"
        activity.application_updated_at = now
    await db.commit()

    candidates = await list_hr_candidates(db, user)
    candidates_by_id = {item["id"]: item for item in candidates}
    return [candidates_by_id[application_id] for application_id in parsed_ids]


async def get_hr_dashboard(db: AsyncSession, user: User) -> dict[str, Any]:
    jobs = await list_hr_jobs(db, user)
    candidates = await list_hr_candidates(db, user)
    return {
        "metrics": {
            "publishedJobs": sum(item["status"] == "published" for item in jobs),
            "newCandidates": sum(item["status"] == "submitted" for item in candidates),
            "interviews": sum(item["status"] == "interview" for item in candidates),
            "hired": sum(item["status"] == "hired" for item in candidates),
        },
        "jobs": jobs[:5],
        "candidates": candidates[:5],
    }
