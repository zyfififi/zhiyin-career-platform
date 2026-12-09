from types import SimpleNamespace

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from yuxi.services.miniprogram_profile_service import serialize_user_profile
from yuxi.services.zhiyin_service import _compute_match, list_jobs, rank_learning_resources, resolve_nearest_job_city
from yuxi.storage.postgres.models_business import MiniprogramHrJob, User
from yuxi.storage.postgres.models_zhiyin import Job


def test_location_resolves_to_nearest_city_with_real_jobs():
    cities = [{"name": "北京", "count": 2403}, {"name": "杭州", "count": 702}]

    result = resolve_nearest_job_city(30.27, 120.16, cities)

    assert result["city"] == "杭州"
    assert result["jobCount"] == 702
    assert result["precision"] == "city"


def test_learning_resources_are_filtered_and_ranked_by_missing_skills():
    items = [
        {"id": 1, "title": "Agent 实战", "skills": ["Agent编排", "RAG"]},
        {"id": 2, "title": "产品设计", "skills": ["产品设计"]},
        {"id": 3, "title": "通用课程", "skills": []},
    ]

    result = rank_learning_resources(items, ["RAG", "Agent"])

    assert [item["id"] for item in result] == [1]
    assert result[0]["matchedSkills"] == ["Agent编排", "RAG"]


def test_short_skill_codes_do_not_match_unrelated_substrings():
    resources = [
        {"id": 1, "skills": ["AIGC"]},
        {"id": 2, "skills": ["LangChain"]},
        {"id": 3, "skills": ["C"]},
    ]

    learning_result = rank_learning_resources(resources, ["C"])
    match_result = _compute_match(
        {"skills": ["Python", "R"]},
        {},
        ["C", "Python", "PyTorch"],
        {},
    )

    assert [item["id"] for item in learning_result] == [3]
    assert match_result["matchedSkills"] == ["Python"]
    assert match_result["missingSkills"] == ["C", "PyTorch"]


def test_profile_reports_only_required_fields_that_are_still_blank():
    user = SimpleNamespace(username="开发预览", avatar=None)
    profile = SimpleNamespace(
        to_dict=lambda: {
            "displayName": "张三",
            "phone": "13800000000",
            "email": "",
            "company": "",
            "currentCity": "杭州",
            "targetPosition": "数据分析师",
            "skills": ["Python"],
            "education": [],
            "workExperience": [],
            "educationSummary": "",
            "workSummary": "",
        }
    )

    result = serialize_user_profile(user, profile)

    assert result["missingFields"] == ["email"]


@pytest.mark.asyncio
async def test_jobs_are_separated_by_platform_and_external_source():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(User.__table__.create)
        await connection.run_sync(MiniprogramHrJob.__table__.create)
        await connection.run_sync(Job.__table__.create)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with factory() as db:
            hr = User(username="招聘负责人", uid="feature-hr", password_hash="hash", role="user")
            platform_job = Job(title="平台岗位", company_name="平台企业", city="杭州", source="职引小程序直招")
            other_city_platform_job = Job(title="异地平台岗位", company_name="异地企业", city="上海", source="职引小程序直招")
            closed_job = Job(title="已关闭岗位", company_name="平台企业", source="职引小程序直招")
            external_job = Job(title="外部岗位", company_name="外部企业", source="智联招聘")
            db.add_all([hr, platform_job, other_city_platform_job, closed_job, external_job])
            await db.flush()
            db.add_all(
                [
                    MiniprogramHrJob(owner_user_id=hr.id, job_id=platform_job.id, status="published"),
                    MiniprogramHrJob(owner_user_id=hr.id, job_id=other_city_platform_job.id, status="published"),
                    MiniprogramHrJob(owner_user_id=hr.id, job_id=closed_job.id, status="closed"),
                ]
            )
            await db.commit()

            platform = await list_jobs(db, None, None, None, None, None, 1, 20, "platform", "杭州")
            external = await list_jobs(db, None, None, None, None, None, 1, 20, "external")

            assert [item["title"] for item in platform["items"]] == ["平台岗位", "异地平台岗位"]
            assert [item["title"] for item in external["items"]] == ["外部岗位"]
            assert platform["source_counts"] == {"platform": 2, "external": 1}
            assert external["source_counts"] == {"platform": 2, "external": 1}
    finally:
        await engine.dispose()
