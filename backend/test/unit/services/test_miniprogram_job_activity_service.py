import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from yuxi.services.miniprogram_job_activity_service import (
    get_job_activity,
    list_job_activities,
    record_job_view,
    set_application_status,
    set_job_favorite,
)
from yuxi.storage.postgres.models_business import MiniprogramJobActivity, User
from yuxi.storage.postgres.models_zhiyin import Job

pytestmark = [pytest.mark.asyncio, pytest.mark.unit]


@pytest_asyncio.fixture()
async def activity_context():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(User.__table__.create)
        await connection.run_sync(MiniprogramJobActivity.__table__.create)
        await connection.run_sync(Job.__table__.create)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as db:
        first_user = User(username="微信用户-A", uid="wx-a", password_hash="hash", role="user")
        second_user = User(username="微信用户-B", uid="wx-b", password_hash="hash", role="user")
        job = Job(title="数据分析师", company_name="示例企业", city="杭州", salary="15-20K")
        db.add_all([first_user, second_user, job])
        await db.commit()
        await db.refresh(first_user)
        await db.refresh(second_user)
        await db.refresh(job)
        yield db, first_user, second_user, job
    await engine.dispose()


async def test_favorite_view_and_application_progress_persist(activity_context):
    db, user, _other_user, job = activity_context

    first_view = await record_job_view(db, user, job.id)
    second_view = await record_job_view(db, user, job.id)
    favorite = await set_job_favorite(db, user, job.id, True)
    in_progress = await set_application_status(db, user, job.id, "in_progress")
    succeeded = await set_application_status(db, user, job.id, "succeeded")
    favorites = await list_job_activities(db, user, "favorites")

    assert first_view["viewCount"] == 1
    assert second_view["viewCount"] == 2
    assert favorite["favorite"] is True
    assert in_progress["applicationStatus"] == "in_progress"
    assert succeeded["applicationStatus"] == "succeeded"
    assert favorites["items"][0]["job"]["title"] == "数据分析师"
    assert favorites["summary"]["favoriteCount"] == 1
    assert favorites["summary"]["applicationCounts"]["succeeded"] == 1


async def test_job_activity_is_isolated_between_wechat_users(activity_context):
    db, first_user, second_user, job = activity_context

    await record_job_view(db, first_user, job.id)
    await set_job_favorite(db, first_user, job.id, True)
    await set_application_status(db, first_user, job.id, "in_progress")

    second_state = await get_job_activity(db, second_user, job.id)
    second_favorites = await list_job_activities(db, second_user, "favorites")

    assert second_state == {
        "favorite": False,
        "applicationStatus": "not_applied",
        "viewCount": 0,
        "lastViewedAt": None,
        "favoritedAt": None,
        "applicationUpdatedAt": None,
    }
    assert second_favorites["items"] == []
    assert second_favorites["summary"]["favoriteCount"] == 0
