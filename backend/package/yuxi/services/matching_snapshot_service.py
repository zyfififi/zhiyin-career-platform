"""Read the active job-matching snapshot from MySQL owner."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.storage.matching_models import (
    MatchingJob,
    MatchingJobSkill,
    MatchingPosition,
    MatchingPositionSkill,
    MatchingRun,
    MatchingSkill,
)


async def _active_run_id(db: AsyncSession) -> int:
    try:
        run_id = await db.scalar(
            select(MatchingRun.id).where(
                MatchingRun.is_active.is_(True),
                MatchingRun.status == "active",
            )
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Job matching snapshot is not available") from exc
    if run_id is None:
        raise HTTPException(status_code=503, detail="Job matching snapshot is not available")
    return run_id


async def list_positions(
    db: AsyncSession, keyword: str | None, page: int, page_size: int
) -> dict[str, Any]:
    run_id = await _active_run_id(db)
    query = select(MatchingPosition).where(MatchingPosition.run_id == run_id)
    if keyword:
        pattern = f"%{keyword.lower()}%"
        skill_position_ids = select(MatchingPositionSkill.position_id).join(
            MatchingSkill, MatchingSkill.id == MatchingPositionSkill.skill_id
        ).where(
            MatchingPositionSkill.run_id == run_id,
            or_(
                func.lower(MatchingSkill.name).like(pattern),
                func.lower(MatchingSkill.category).like(pattern),
            ),
        )
        query = query.where(
            or_(
                func.lower(MatchingPosition.name).like(pattern),
                func.lower(MatchingPosition.industry).like(pattern),
                MatchingPosition.id.in_(skill_position_ids),
            )
        )
    total = await db.scalar(select(func.count()).select_from(query.subquery())) or 0
    positions = (
        await db.execute(
            query.order_by(MatchingPosition.matchable.desc(), MatchingPosition.name)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()

    position_ids = [position.id for position in positions]
    skill_rows = []
    if position_ids:
        skill_rows = (
            await db.execute(
                select(
                    MatchingPositionSkill.position_id,
                    MatchingPositionSkill.skill_role,
                    MatchingSkill.name,
                )
                .join(MatchingSkill, MatchingSkill.id == MatchingPositionSkill.skill_id)
                .where(
                    MatchingPositionSkill.run_id == run_id,
                    MatchingPositionSkill.position_id.in_(position_ids),
                )
                .order_by(
                    MatchingPositionSkill.position_id,
                    MatchingPositionSkill.sort_order,
                )
            )
        ).all()
    skills: dict[int, dict[str, list[str]]] = {}
    for position_id, role, name in skill_rows:
        skills.setdefault(position_id, {"core": [], "plus": []})[
            "plus" if role == "plus" else "core"
        ].append(name)

    items = []
    for position in positions:
        position_skills = skills.get(position.id, {"core": [], "plus": []})
        items.append(
            {
                "id": position.business_id,
                "name": position.name,
                "industry": position.industry,
                "source": position.source,
                "heat": position.heat,
                "rawJobCount": position.raw_job_count,
                "matchableJobCount": position.matchable_job_count,
                "skillCount": position.skill_count,
                "matchable": position.matchable,
                "coreSkills": position_skills["core"],
                "plusSkills": position_skills["plus"],
            }
        )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


async def list_jobs(
    db: AsyncSession,
    position_id: str | None,
    keyword: str | None,
    areas: list[str] | None,
    degree: str | None,
    page: int,
    page_size: int,
) -> dict[str, Any]:
    run_id = await _active_run_id(db)
    query = select(MatchingJob).where(MatchingJob.run_id == run_id)
    if position_id:
        normalized_position_id = await db.scalar(
            select(MatchingPosition.id).where(
                MatchingPosition.run_id == run_id,
                MatchingPosition.business_id == position_id,
            )
        )
        if normalized_position_id is None:
            raise HTTPException(status_code=404, detail="Normalized position not found")
        query = query.where(MatchingJob.position_id == normalized_position_id)
    if keyword:
        pattern = f"%{keyword.lower()}%"
        if position_id:
            query = query.where(
                or_(
                    func.lower(MatchingJob.title).like(pattern),
                    func.lower(MatchingJob.company_name).like(pattern),
                )
            )
        else:
            query = query.where(
                func.lower(MatchingJob.title).like(pattern),
            )
    if areas:
        query = query.where(MatchingJob.city.in_(areas))
    if degree:
        query = query.where(MatchingJob.education == degree)

    total = await db.scalar(select(func.count()).select_from(query.subquery())) or 0
    jobs = (
        await db.execute(
            query.order_by(MatchingJob.source_job_id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()
    position_rows = []
    position_ids = {job.position_id for job in jobs if job.position_id is not None}
    if position_ids:
        position_rows = (
            await db.execute(
                select(
                    MatchingPosition.id,
                    MatchingPosition.business_id,
                    MatchingPosition.name,
                ).where(
                    MatchingPosition.run_id == run_id,
                    MatchingPosition.id.in_(position_ids),
                )
            )
        ).all()
    positions_by_id = {
        position_id: (business_id, name)
        for position_id, business_id, name in position_rows
    }
    return {
        "items": [_job_to_dict(job, positions_by_id.get(job.position_id)) for job in jobs],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


async def load_jobs_for_match(
    db: AsyncSession, source_job_ids: list[int]
) -> list[tuple[dict[str, Any], list[dict[str, Any]]]]:
    run_id = await _active_run_id(db)
    jobs = (
        await db.execute(
            select(MatchingJob).where(
                MatchingJob.run_id == run_id,
                MatchingJob.source_job_id.in_(source_job_ids),
            )
        )
    ).scalars().all()
    jobs_by_source_id = {job.source_job_id: job for job in jobs}

    missing = [job_id for job_id in source_job_ids if job_id not in jobs_by_source_id]
    if missing:
        raise HTTPException(status_code=404, detail=f"Job not found: {missing[0]}")

    internal_job_ids = [job.id for job in jobs]
    skill_rows = (
        await db.execute(
            select(
                MatchingJobSkill.job_id,
                MatchingSkill.name,
                MatchingSkill.category,
                MatchingSkill.aliases,
                MatchingJobSkill.weight,
            )
            .join(MatchingSkill, MatchingSkill.id == MatchingJobSkill.skill_id)
            .where(
                MatchingJobSkill.run_id == run_id,
                MatchingJobSkill.job_id.in_(internal_job_ids),
                MatchingJobSkill.weight > 0,
            )
            .order_by(MatchingJobSkill.weight.desc(), MatchingSkill.name)
        )
    ).all()
    skills_by_job: dict[int, list[dict[str, Any]]] = {}
    for job_id, name, category, aliases, weight in skill_rows:
        skills_by_job.setdefault(job_id, []).append(
            {
                "name": name,
                "category": category or "",
                "aliases": aliases or [],
                "weight": float(weight),
            }
        )
    return [
        (_job_to_dict(jobs_by_source_id[source_id]), skills_by_job.get(jobs_by_source_id[source_id].id, []))
        for source_id in source_job_ids
    ]


async def load_position_for_match(
    db: AsyncSession, business_id: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """加载归一化岗位及其聚合技能权重，用于 HR 多简历匹配。"""
    run_id = await _active_run_id(db)
    position = await db.scalar(
        select(MatchingPosition).where(
            MatchingPosition.run_id == run_id,
            MatchingPosition.business_id == business_id,
        )
    )
    if position is None:
        raise HTTPException(status_code=404, detail="Normalized position not found")
    if not position.matchable:
        raise HTTPException(status_code=422, detail="Position is not matchable")

    skill_rows = (
        await db.execute(
            select(
                MatchingSkill.name,
                MatchingSkill.category,
                MatchingSkill.aliases,
                MatchingPositionSkill.weight,
            )
            .join(
                MatchingPositionSkill,
                MatchingPositionSkill.skill_id == MatchingSkill.id,
            )
            .where(
                MatchingPositionSkill.run_id == run_id,
                MatchingPositionSkill.position_id == position.id,
                MatchingPositionSkill.weight > 0,
            )
            .order_by(MatchingPositionSkill.weight.desc(), MatchingSkill.name)
        )
    ).all()

    skills = [
        {
            "name": name,
            "category": category or "",
            "aliases": aliases or [],
            "weight": float(weight),
        }
        for name, category, aliases, weight in skill_rows
        if name
    ]
    if not skills:
        raise HTTPException(status_code=422, detail="Position has no skill weights")

    position_dict = {
        "id": position.business_id,
        "title": position.name,
        "name": position.name,
        "company": "",
        "area": position.industry or "",
        "city": "",
        "salary": "",
        "degree": "",
        "education": "",
        "experience": "",
        "job_type": "",
        "industry": position.industry or "",
        "company_size": "",
        "description": "",
        "job_description": "",
        "publish_time": None,
        "source": position.source or "",
        "job_url": "",
        "skillCount": len(skills),
        "matchable": position.matchable,
        "positionId": position.business_id,
        "positionName": position.name,
        "_matchingPositionId": position.id,
    }
    return position_dict, skills


def _job_to_dict(
    job: MatchingJob,
    position: tuple[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "id": job.source_job_id,
        "title": job.title,
        "name": job.title,
        "company": job.company_name,
        "area": job.city,
        "city": job.city,
        "salary": job.salary,
        "salaryMin": None,
        "salaryMax": None,
        "degree": job.education,
        "education": job.education,
        "experience": job.experience,
        "job_type": job.job_type,
        "industry": job.industry,
        "company_size": job.company_size,
        "description": job.job_description,
        "job_description": job.job_description,
        "publish_time": job.publish_time.isoformat() if job.publish_time else None,
        "source": job.source,
        "job_url": job.job_url,
        "skillCount": job.skill_count,
        "matchable": job.matchable,
        "positionId": position[0] if position else None,
        "positionName": position[1] if position else None,
        "_matchingPositionId": job.position_id,
    }
