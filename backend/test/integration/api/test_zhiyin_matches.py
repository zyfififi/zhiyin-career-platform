"""职引人岗匹配真实 API 集成测试。"""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import delete, select

from server.utils.matching_db import matching_session
from yuxi.services import matching_snapshot_service
from yuxi.storage.matching_models import MatchingJob, MatchingRun
from yuxi.storage.postgres.manager import pg_manager
from yuxi.storage.postgres.models_business import Department, OperationLog, User
from yuxi.storage.postgres.models_zhiyin import MatchResult, ResumeRecord
from yuxi.utils.auth_utils import AuthUtils

pytestmark = [pytest.mark.asyncio, pytest.mark.integration]


async def _two_cross_cluster_jobs() -> list[tuple[dict, list[dict]]]:
    assert matching_session is not None
    async with matching_session() as db:
        run_id = await db.scalar(
            select(MatchingRun.id).where(
                MatchingRun.is_active.is_(True),
                MatchingRun.status == "active",
            )
        )
        jobs = (
            await db.execute(
                select(MatchingJob)
                .where(
                    MatchingJob.run_id == run_id,
                    MatchingJob.matchable.is_(True),
                    MatchingJob.position_id.is_not(None),
                )
                .order_by(MatchingJob.position_id, MatchingJob.source_job_id)
            )
        ).scalars().all()

        first = jobs[0]
        second = next(job for job in jobs if job.position_id != first.position_id)
        return await matching_snapshot_service.load_jobs_for_match(
            db,
            [first.source_job_id, second.source_job_id],
        )


async def test_matching_search_uses_active_owner_snapshot(test_client):
    positions_response = await test_client.get(
        "/api/zhiyin/matching/positions",
        params={"keyword": "Python", "page": 1},
    )
    assert positions_response.status_code == 200, positions_response.text
    positions = positions_response.json()
    assert positions["page_size"] == 10
    assert positions["total"] > 0
    assert all(
        "python" in " ".join(
            [item["name"], item.get("industry") or "", *item["coreSkills"], *item["plusSkills"]]
        ).lower()
        for item in positions["items"]
    )

    position = positions["items"][0]
    jobs_response = await test_client.get(
        "/api/zhiyin/matching/jobs",
        params={"position_id": position["id"], "page": 1},
    )
    assert jobs_response.status_code == 200, jobs_response.text
    jobs = jobs_response.json()
    assert jobs["page_size"] == 10
    assert jobs["items"]
    assert all(item["positionId"] == position["id"] for item in jobs["items"])
    assert all(item["positionName"] == position["name"] for item in jobs["items"])


async def test_advanced_matching_search_combines_job_filters(test_client):
    response = await test_client.get(
        "/api/zhiyin/matching/jobs",
        params=[
            ("keyword", "开发"),
            ("areas", "北京"),
            ("areas", "上海"),
            ("degree", "本科"),
            ("page", "1"),
        ],
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["page_size"] == 10
    assert payload["items"]
    assert all(item["area"] in {"北京", "上海"} for item in payload["items"])
    assert all(item["education"] == "本科" for item in payload["items"])
    assert all(
        "开发" in f"{item['title']} {item['company']}"
        for item in payload["items"]
    )


async def test_weighted_match_accepts_jobs_from_different_clusters(test_client):
    suffix = uuid.uuid4().hex[:10]
    resume_id = f"pytest_resume_{suffix}"
    login_uid = f"pymatch_{suffix}"
    password = "PytestMatch123!"
    user_id = None
    department_id = None
    snapshot_jobs = await _two_cross_cluster_jobs()
    source_job_ids = [job["id"] for job, _ in snapshot_jobs]
    resume_skills = sorted(
        {skill["name"] for _, job_skills in snapshot_jobs for skill in job_skills}
    )

    if not pg_manager._initialized:
        pg_manager.initialize()

    try:
        async with pg_manager.get_async_session_context() as db:
            department = Department(
                name=f"Pytest Match {suffix}",
                description="Temporary weighted match integration test department",
            )
            user = User(
                username=f"Pytest Match {suffix}",
                uid=login_uid,
                password_hash=AuthUtils.hash_password(password),
                role="user",
                department=department,
            )
            db.add_all([department, user])
            await db.flush()
            db.add(
                ResumeRecord(
                    user_id=user.id,
                    task_id=f"task_{suffix}",
                    resume_id=resume_id,
                    name="Pytest Candidate",
                    basic_info={"name": "Pytest Candidate"},
                    full_data={
                        "skills": resume_skills,
                        "education": [{"degree": "本科"}],
                        "workExperience": [{"period": "2020.01 - 至今", "points": []}],
                        "projects": [],
                    },
                )
            )
            user_id = user.id
            department_id = department.id

        login_response = await test_client.post(
            "/api/auth/token",
            data={"username": login_uid, "password": password},
        )
        assert login_response.status_code == 200, login_response.text
        headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

        match_response = await test_client.post(
            "/api/zhiyin/matches",
            json={
                "resume_id": resume_id,
                "job_ids": [str(job_id) for job_id in source_job_ids],
            },
            headers=headers,
        )
        assert match_response.status_code == 200, match_response.text
        reports = match_response.json()["items"]
        assert [report["jobId"] for report in reports] == [
            str(job_id) for job_id in source_job_ids
        ]
        assert all(report["skillDetails"] for report in reports)
        assert all(len(report["subScores"]) == 3 for report in reports)

        async with pg_manager.get_async_session_context() as db:
            persisted = (
                await db.execute(
                    select(MatchResult).where(
                        MatchResult.resume_id == resume_id,
                        MatchResult.job_id.in_(source_job_ids),
                    )
                )
            ).scalars().all()
            assert len(persisted) == 2
            assert all(item.detail_json["skillDetails"] for item in persisted)
    finally:
        if user_id is not None:
            async with pg_manager.get_async_session_context() as db:
                await db.execute(delete(MatchResult).where(MatchResult.resume_id == resume_id))
                await db.execute(delete(ResumeRecord).where(ResumeRecord.resume_id == resume_id))
                await db.execute(delete(OperationLog).where(OperationLog.user_id == user_id))
                await db.execute(delete(User).where(User.id == user_id))
                if department_id is not None:
                    await db.execute(delete(Department).where(Department.id == department_id))


async def _reset_pg_manager():
    """Reset singleton pg_manager so the current test's event loop owns the engine."""
    if pg_manager.async_engine is not None:
        await pg_manager.async_engine.dispose()
    pg_manager._initialized = False
    pg_manager.async_engine = None
    pg_manager.AsyncSession = None
    pg_manager.langgraph_pool = None
    pg_manager.initialize()


async def test_position_matches_accept_hr_resumes(test_client):
    suffix = uuid.uuid4().hex[:10]
    resume_id = f"pytest_resume_position_{suffix}"
    login_uid = f"pymatch_pos_{suffix}"
    password = "PytestMatch123!"
    user_id = None
    department_id = None

    positions_response = await test_client.get(
        "/api/zhiyin/matching/positions",
        params={"page": 1, "page_size": 1},
    )
    assert positions_response.status_code == 200, positions_response.text
    positions = positions_response.json()
    assert positions["items"], "snapshot has no positions"
    position = positions["items"][0]

    await _reset_pg_manager()

    try:
        async with pg_manager.get_async_session_context() as db:
            department = Department(
                name=f"Pytest Position Match {suffix}",
                description="Temporary position match integration test department",
            )
            user = User(
                username=f"Pytest Position Match {suffix}",
                uid=login_uid,
                password_hash=AuthUtils.hash_password(password),
                role="hr",
                department=department,
            )
            db.add_all([department, user])
            await db.flush()
            db.add(
                ResumeRecord(
                    user_id=user.id,
                    task_id=f"task_pos_{suffix}",
                    resume_id=resume_id,
                    name="Pytest HR Candidate",
                    basic_info={"name": "Pytest HR Candidate"},
                    full_data={
                        "skills": position.get("coreSkills", [])[:5] or ["Python"],
                        "education": [{"degree": "本科"}],
                        "workExperience": [{"period": "2020.01 - 至今", "points": []}],
                        "projects": [],
                    },
                )
            )
            user_id = user.id
            department_id = department.id

        login_response = await test_client.post(
            "/api/auth/token",
            data={"username": login_uid, "password": password},
        )
        assert login_response.status_code == 200, login_response.text
        headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

        match_response = await test_client.post(
            "/api/zhiyin/matches/position",
            json={"position_id": position["id"], "resume_ids": [resume_id]},
            headers=headers,
        )
        assert match_response.status_code == 200, match_response.text
        payload = match_response.json()
        assert payload["positionId"] == position["id"]
        reports = payload["items"]
        assert reports
        assert reports[0]["resumeId"] == resume_id
        assert reports[0]["skillDetails"]
        assert len(reports[0]["subScores"]) == 3

        async with pg_manager.get_async_session_context() as db:
            persisted = (
                await db.execute(
                    select(MatchResult).where(
                        MatchResult.resume_id == resume_id,
                        MatchResult.position_id == position["id"],
                    )
                )
            ).scalars().all()
            assert len(persisted) == 1
            assert persisted[0].detail_json["skillDetails"]
            assert persisted[0].job_id is None
    finally:
        if user_id is not None:
            async with pg_manager.get_async_session_context() as db:
                await db.execute(
                    delete(MatchResult).where(MatchResult.resume_id == resume_id)
                )
                await db.execute(
                    delete(ResumeRecord).where(ResumeRecord.resume_id == resume_id)
                )
                await db.execute(delete(OperationLog).where(OperationLog.user_id == user_id))
                await db.execute(delete(User).where(User.id == user_id))
                if department_id is not None:
                    await db.execute(delete(Department).where(Department.id == department_id))
