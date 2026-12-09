"""Persistent mini-program favorites, browsing history, and application progress."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.storage.postgres.models_business import MiniprogramJobActivity, User
from yuxi.storage.postgres.models_zhiyin import Job
from yuxi.utils.datetime_utils import format_utc_datetime, utc_now_naive

ApplicationStatus = Literal["not_applied", "in_progress", "succeeded"]
APPLICATION_STATUSES = ("not_applied", "in_progress", "succeeded")


def _parse_job_id(job_id: str | int) -> int:
    try:
        value = int(job_id)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=404, detail="岗位不存在") from exc
    if value <= 0:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return value


async def _require_job(db: AsyncSession, job_id: str | int) -> Job:
    parsed_id = _parse_job_id(job_id)
    job = (await db.execute(select(Job).where(Job.id == parsed_id))).scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return job


async def _get_activity(db: AsyncSession, user_id: int, job_id: int) -> MiniprogramJobActivity | None:
    result = await db.execute(
        select(MiniprogramJobActivity).where(
            MiniprogramJobActivity.user_id == user_id,
            MiniprogramJobActivity.job_id == job_id,
        )
    )
    return result.scalar_one_or_none()


async def _get_or_create_activity(
    db: AsyncSession,
    user: User,
    job_id: str | int,
) -> tuple[MiniprogramJobActivity, Job]:
    job = await _require_job(db, job_id)
    activity = await _get_activity(db, user.id, job.id)
    if activity is None:
        activity = MiniprogramJobActivity(user_id=user.id, job_id=job.id)
        db.add(activity)
    return activity, job


def serialize_activity(activity: MiniprogramJobActivity | None) -> dict[str, Any]:
    return {
        "favorite": bool(activity and activity.is_favorite),
        "applicationStatus": activity.application_status if activity else "not_applied",
        "viewCount": int(activity.view_count or 0) if activity else 0,
        "lastViewedAt": format_utc_datetime(activity.last_viewed_at) if activity else None,
        "favoritedAt": format_utc_datetime(activity.favorited_at) if activity else None,
        "applicationUpdatedAt": format_utc_datetime(activity.application_updated_at) if activity else None,
    }


async def get_job_activity(db: AsyncSession, user: User, job_id: str | int) -> dict[str, Any]:
    job = await _require_job(db, job_id)
    return serialize_activity(await _get_activity(db, user.id, job.id))


async def record_job_view(db: AsyncSession, user: User, job_id: str | int) -> dict[str, Any]:
    activity, _job = await _get_or_create_activity(db, user, job_id)
    now = utc_now_naive()
    activity.view_count = int(activity.view_count or 0) + 1
    activity.first_viewed_at = activity.first_viewed_at or now
    activity.last_viewed_at = now
    await db.commit()
    await db.refresh(activity)
    return serialize_activity(activity)


async def set_job_favorite(
    db: AsyncSession,
    user: User,
    job_id: str | int,
    favorite: bool,
) -> dict[str, Any]:
    activity, _job = await _get_or_create_activity(db, user, job_id)
    activity.is_favorite = favorite
    activity.favorited_at = utc_now_naive() if favorite else None
    await db.commit()
    await db.refresh(activity)
    return serialize_activity(activity)


async def set_application_status(
    db: AsyncSession,
    user: User,
    job_id: str | int,
    application_status: ApplicationStatus,
) -> dict[str, Any]:
    if application_status not in APPLICATION_STATUSES:
        raise HTTPException(status_code=422, detail="投递状态不正确")
    activity, _job = await _get_or_create_activity(db, user, job_id)
    activity.application_status = application_status
    activity.application_updated_at = utc_now_naive()
    await db.commit()
    await db.refresh(activity)
    return serialize_activity(activity)


async def get_activity_summary(db: AsyncSession, user: User) -> dict[str, Any]:
    favorite_count = (
        await db.execute(
            select(func.count()).select_from(MiniprogramJobActivity).where(
                MiniprogramJobActivity.user_id == user.id,
                MiniprogramJobActivity.is_favorite.is_(True),
            )
        )
    ).scalar_one()
    viewed_count = (
        await db.execute(
            select(func.count()).select_from(MiniprogramJobActivity).where(
                MiniprogramJobActivity.user_id == user.id,
                MiniprogramJobActivity.view_count > 0,
            )
        )
    ).scalar_one()
    status_rows = (
        await db.execute(
            select(MiniprogramJobActivity.application_status, func.count())
            .where(MiniprogramJobActivity.user_id == user.id)
            .group_by(MiniprogramJobActivity.application_status)
        )
    ).all()
    application_counts = {status: 0 for status in APPLICATION_STATUSES}
    application_counts.update({str(status): int(count) for status, count in status_rows})
    return {
        "favoriteCount": int(favorite_count),
        "viewedCount": int(viewed_count),
        "applicationCounts": application_counts,
    }


async def list_job_activities(
    db: AsyncSession,
    user: User,
    kind: Literal["favorites", "history", "applications"],
    limit: int = 100,
) -> dict[str, Any]:
    query = select(MiniprogramJobActivity).where(MiniprogramJobActivity.user_id == user.id)
    if kind == "favorites":
        query = query.where(MiniprogramJobActivity.is_favorite.is_(True)).order_by(
            MiniprogramJobActivity.favorited_at.desc()
        )
    elif kind == "history":
        query = query.where(MiniprogramJobActivity.view_count > 0).order_by(
            MiniprogramJobActivity.last_viewed_at.desc()
        )
    else:
        query = query.order_by(MiniprogramJobActivity.application_updated_at.desc().nullslast())

    activities = (await db.execute(query.limit(limit))).scalars().all()
    job_ids = [activity.job_id for activity in activities]
    if not job_ids:
        return {"items": [], "summary": await get_activity_summary(db, user)}

    jobs = (await db.execute(select(Job).where(Job.id.in_(job_ids)))).scalars().all()
    jobs_by_id = {job.id: job for job in jobs}
    items = [
        {"job": jobs_by_id[activity.job_id].to_dict(), **serialize_activity(activity)}
        for activity in activities
        if activity.job_id in jobs_by_id
    ]
    return {"items": items, "summary": await get_activity_summary(db, user)}
