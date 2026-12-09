import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from yuxi.services.miniprogram_privacy_service import (
    PRIVACY_POLICY_VERSION,
    delete_account_data,
    serialize_privacy_consent,
    set_privacy_consent,
)
from yuxi.storage.postgres.models_business import (
    MiniprogramHrJob,
    MiniprogramJobActivity,
    MiniprogramJobApplication,
    User,
    UserConfig,
    WechatIdentity,
)
from yuxi.storage.postgres.models_zhiyin import Job, MatchResult, ResumeRecord, UserProfile

pytestmark = pytest.mark.asyncio


@pytest.mark.unit
async def test_privacy_consent_is_versioned_and_reversible():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(User.__table__.create)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with factory() as db:
            user = User(username="隐私测试", uid="privacy-test", password_hash="hash", role="user")
            db.add(user)
            await db.commit()
            await db.refresh(user)

            granted = await set_privacy_consent(db, user, True, PRIVACY_POLICY_VERSION)
            assert granted["granted"] is True
            assert granted["policyVersion"] == PRIVACY_POLICY_VERSION
            assert granted["agreedAt"]

            revoked = await set_privacy_consent(db, user, False, PRIVACY_POLICY_VERSION)
            assert revoked["granted"] is False
            assert revoked["agreedAt"] is None
            assert serialize_privacy_consent(user)["granted"] is False
    finally:
        await engine.dispose()


@pytest.mark.unit
async def test_delete_account_data_removes_personal_records_and_closes_hr_jobs():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        for table in (
            User.__table__,
            UserConfig.__table__,
            WechatIdentity.__table__,
            Job.__table__,
            MiniprogramHrJob.__table__,
            MiniprogramJobActivity.__table__,
            MiniprogramJobApplication.__table__,
            UserProfile.__table__,
            ResumeRecord.__table__,
            MatchResult.__table__,
        ):
            await connection.run_sync(table.create)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with factory() as db:
            user = User(username="待注销", uid="privacy-delete", password_hash="hash", role="user")
            db.add(user)
            await db.commit()
            await db.refresh(user)
            job = Job(title="测试职位", company_name="测试公司", source="职引小程序直招")
            db.add(job)
            await db.flush()
            db.add_all(
                [
                    UserConfig(uid=user.uid),
                    WechatIdentity(app_id="wx-test", openid="openid-test", user_id=user.id),
                    MiniprogramHrJob(owner_user_id=user.id, job_id=job.id, status="published"),
                    MiniprogramJobActivity(user_id=user.id, job_id=job.id),
                    UserProfile(user_uid=user.uid, display_name="待注销"),
                    ResumeRecord(user_id=user.id, resume_id="resume-delete", task_id="task-delete"),
                    MatchResult(resume_id="resume-delete", job_id=job.id),
                ]
            )
            await db.commit()

            result = await delete_account_data(db, user)
            assert result["deleted"] is True
            assert user.is_deleted == 1
            assert user.avatar is None
            assert (await db.get(MiniprogramHrJob, 1)).status == "closed"
            assert await db.get(ResumeRecord, 1) is None
            assert await db.get(UserProfile, 1) is None
    finally:
        await engine.dispose()
