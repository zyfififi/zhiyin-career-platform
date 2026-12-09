from datetime import datetime

import pytest
import pytest_asyncio
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from yuxi.services.miniprogram_hr_service import (
    create_hr_job,
    list_hr_candidates,
    list_hr_jobs,
    submit_application,
    update_candidate_status,
    update_candidate_statuses,
    update_hr_job_status,
)
from yuxi.services.zhiyin_service import list_jobs
from yuxi.storage.postgres.models_business import (
    MiniprogramHrJob,
    MiniprogramJobActivity,
    MiniprogramJobApplication,
    User,
)
from yuxi.storage.postgres.models_zhiyin import Job, JobSkill, ResumeRecord, Skill, UserProfile

pytestmark = [pytest.mark.asyncio, pytest.mark.unit]


@pytest_asyncio.fixture()
async def hr_context():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(User.__table__.create)
        await connection.run_sync(MiniprogramJobActivity.__table__.create)
        await connection.run_sync(MiniprogramHrJob.__table__.create)
        await connection.run_sync(MiniprogramJobApplication.__table__.create)
        await connection.run_sync(Job.__table__.create)
        await connection.run_sync(Skill.__table__.create)
        await connection.run_sync(JobSkill.__table__.create)
        await connection.run_sync(ResumeRecord.__table__.create)
        await connection.run_sync(UserProfile.__table__.create)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as db:
        hr = User(username="招聘负责人", uid="hr-user", password_hash="hash", role="user")
        applicant = User(username="求职者", uid="candidate-user", password_hash="hash", role="user")
        other_hr = User(username="其他招聘负责人", uid="other-hr", password_hash="hash", role="user")
        db.add_all([hr, applicant, other_hr])
        await db.commit()
        await db.refresh(hr)
        await db.refresh(applicant)
        await db.refresh(other_hr)
        yield db, hr, applicant, other_hr
    await engine.dispose()


def job_payload() -> dict:
    return {
        "title": "后端开发工程师",
        "company_name": "职引科技",
        "city": "杭州",
        "salary": "15-25K",
        "education": "本科",
        "experience": "3-5年",
        "job_type": "全职",
        "industry": "互联网",
        "company_size": "100-499人",
        "skills": ["Python", "FastAPI", "PostgreSQL"],
        "description": "负责招聘平台后端接口与数据服务开发。",
    }


async def test_hr_job_is_visible_only_to_its_owner_and_cannot_be_self_applied(hr_context):
    db, hr, _applicant, other_hr = hr_context

    created = await create_hr_job(db, hr, job_payload())

    assert created["job"]["source"] == "职引小程序直招"
    assert created["job"]["skills"] == ["Python", "FastAPI", "PostgreSQL"]
    assert len(await list_hr_jobs(db, hr)) == 1
    assert await list_hr_jobs(db, other_hr) == []

    with pytest.raises(HTTPException, match="不能投递自己发布的岗位") as exc_info:
        await submit_application(db, hr, created["jobId"])
    assert exc_info.value.status_code == 409


async def test_published_hr_job_enters_the_shared_jobseeker_pool(hr_context):
    db, hr, _applicant, _other_hr = hr_context

    created = await create_hr_job(db, hr, job_payload())
    shared_jobs = await list_jobs(db, None, None, None, None, None, 1, 20, "platform")

    assert shared_jobs["total"] == 1
    assert [item["id"] for item in shared_jobs["items"]] == [created["jobId"]]
    assert shared_jobs["items"][0]["source"] == "职引小程序直招"


async def test_application_flows_from_submission_to_hired_and_syncs_jobseeker_status(hr_context):
    db, hr, applicant, other_hr = hr_context
    created = await create_hr_job(db, hr, job_payload())
    resume = ResumeRecord(
        user_id=applicant.id,
        task_id="resume-task",
        resume_id="resume-001",
        name="张同学",
        basic_info={"name": "张同学", "phone": "13800000000", "email": "candidate@example.com"},
        full_data={"skills": ["Python", "PostgreSQL"]},
    )
    profile = UserProfile(
        user_uid=applicant.uid,
        display_name="张同学",
        current_city="杭州",
        target_position="后端开发工程师",
        skills=["Python", "PostgreSQL"],
        profile_data={"educationSummary": "本科", "workSummary": "2 年后端开发经验"},
    )
    db.add_all([resume, profile])
    await db.commit()

    first = await submit_application(db, applicant, created["jobId"])
    repeated = await submit_application(db, applicant, created["jobId"])
    candidates = await list_hr_candidates(db, hr)

    assert first["applicationStatus"] == "in_progress"
    assert repeated["applicationStatus"] == "in_progress"
    assert len(candidates) == 1
    assert candidates[0]["candidate"]["name"] == "张同学"
    assert candidates[0]["resume"]["resumeId"] == "resume-001"
    assert candidates[0]["matchScore"] == 57.0
    assert candidates[0]["matchLabel"] == "一般匹配"
    assert candidates[0]["matchDetail"]["matchedSkills"] == ["Python", "PostgreSQL"]
    assert await list_hr_candidates(db, other_hr) == []

    application_id = candidates[0]["id"]
    reviewing = await update_candidate_status(db, hr, application_id, "reviewing")
    interview = await update_candidate_status(
        db,
        hr,
        application_id,
        "interview",
        datetime(2026, 8, 20, 10, 30),
        "线上会议",
    )
    hired = await update_candidate_status(db, hr, application_id, "hired")

    assert reviewing["status"] == "reviewing"
    assert interview["status"] == "interview"
    assert interview["interviewNote"] == "线上会议"
    assert hired["status"] == "hired"
    activity = (
        await db.execute(
            select(MiniprogramJobActivity).where(
                MiniprogramJobActivity.user_id == applicant.id,
                MiniprogramJobActivity.job_id == created["jobId"],
            )
        )
    ).scalar_one()
    assert activity.application_status == "succeeded"


async def test_batch_candidate_update_is_atomic_and_checks_hr_ownership(hr_context):
    db, hr, applicant, other_hr = hr_context
    created = await create_hr_job(db, hr, job_payload())
    other_applicant = User(username="第二位求职者", uid="candidate-user-2", password_hash="hash", role="user")
    db.add_all(
        [
            ResumeRecord(
                user_id=applicant.id,
                task_id="resume-task-a",
                resume_id="resume-batch-a",
                name="求职者 A",
                basic_info={"name": "求职者 A"},
                full_data={"skills": ["Python"]},
            ),
            other_applicant,
        ]
    )
    await db.commit()
    await db.refresh(other_applicant)
    db.add(
        ResumeRecord(
            user_id=other_applicant.id,
            task_id="resume-task-b",
            resume_id="resume-batch-b",
            name="求职者 B",
            basic_info={"name": "求职者 B"},
            full_data={"skills": ["FastAPI"]},
        )
    )
    await db.commit()
    await submit_application(db, applicant, created["jobId"])
    await submit_application(db, other_applicant, created["jobId"])
    candidate_ids = [item["id"] for item in await list_hr_candidates(db, hr)]

    reviewing = await update_candidate_statuses(db, hr, candidate_ids, "reviewing")
    assert {item["status"] for item in reviewing} == {"reviewing"}

    with pytest.raises(HTTPException, match="不属于当前 HR"):
        await update_candidate_statuses(db, other_hr, candidate_ids, "interview", datetime(2026, 8, 21, 9, 0))

    unchanged = await list_hr_candidates(db, hr)
    assert {item["status"] for item in unchanged} == {"reviewing"}


async def test_candidate_stage_order_and_closed_job_are_enforced(hr_context):
    db, hr, applicant, _other_hr = hr_context
    created = await create_hr_job(db, hr, job_payload())
    db.add(
        ResumeRecord(
            user_id=applicant.id,
            task_id="resume-task",
            resume_id="resume-002",
            name="李同学",
            basic_info={"name": "李同学"},
            full_data={},
        )
    )
    await db.commit()
    await submit_application(db, applicant, created["jobId"])
    application_id = (await list_hr_candidates(db, hr))[0]["id"]

    with pytest.raises(HTTPException, match="请按审核、面试、录用的顺序"):
        await update_candidate_status(db, hr, application_id, "hired")

    await update_hr_job_status(db, hr, created["id"], "closed")
    with pytest.raises(HTTPException, match="已停止招聘") as exc_info:
        await submit_application(db, applicant, created["jobId"])
    assert exc_info.value.status_code == 409
