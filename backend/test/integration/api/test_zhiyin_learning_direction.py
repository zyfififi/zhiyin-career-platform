"""职引学习方向推荐真实 API 集成测试。

注意：setup/清理 使用独立 NullPool 引擎直连 PG，避免与 pg_manager 的共享连接池
在 pytest-asyncio 函数级事件循环之间交叉绑定（"Future attached to a different loop"）。
"""

from __future__ import annotations

import os
import uuid

import pytest
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from yuxi.storage.postgres.models_business import Department, OperationLog, User
from yuxi.storage.postgres.models_zhiyin import MatchResult, ResumeRecord
from yuxi.utils.auth_utils import AuthUtils

pytestmark = [pytest.mark.asyncio, pytest.mark.integration]


async def test_learning_direction_ok_with_resume_and_matches(test_client):
    """登录用户 + 简历 + 匹配结果齐全时，方向推荐返回 ok 且主方向为缺失技能。"""
    suffix = uuid.uuid4().hex[:10]
    resume_id = f"pytest_dir_{suffix}"
    login_uid = f"pydir_{suffix}"
    password = "PytestDir123!"
    user_id = None
    department_id = None

    engine = create_async_engine(os.environ["POSTGRES_URL"], poolclass=NullPool)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with session_factory() as db:
            department = Department(name=f"Pytest Dir {suffix}", description="temporary direction test")
            user = User(
                username=f"Pytest Dir {suffix}",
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
                    name="Pytest Dir Candidate",
                    basic_info={"name": "Pytest Dir Candidate"},
                    full_data={"skills": [], "education": [], "workExperience": [], "projects": []},
                )
            )
            # 直接插入一条含 skillDetails 的匹配结果，覆盖方向推荐聚合逻辑
            db.add(
                MatchResult(
                    resume_id=resume_id,
                    total_score=60,
                    detail_json={
                        "skillDetails": [
                            {"name": "Python", "category": "编程语言", "candidateWeight": 0.0, "requiredWeight": 1.0},
                            {"name": "SQL", "category": "数据", "candidateWeight": 0.0, "requiredWeight": 0.8},
                            {"name": "Pandas", "category": "数据", "candidateWeight": 0.3, "requiredWeight": 0.6},
                        ]
                    },
                )
            )
            user_id = user.id
            department_id = department.id
            await db.commit()

        login_response = await test_client.post(
            "/api/auth/token",
            data={"username": login_uid, "password": password},
        )
        assert login_response.status_code == 200, login_response.text
        headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

        response = await test_client.get("/api/zhiyin/learning/direction", headers=headers)
        assert response.status_code == 200, response.text
        payload = response.json()
        assert payload["status"] == "ok"
        assert payload["mainDirection"]["name"] == "Python"
        assert [g["name"] for g in payload["skillGaps"]] == ["Python", "SQL", "Pandas"]
        assert payload["recommendedCourses"]
    finally:
        if user_id is not None:
            async with session_factory() as db:
                await db.execute(delete(MatchResult).where(MatchResult.resume_id == resume_id))
                await db.execute(delete(ResumeRecord).where(ResumeRecord.resume_id == resume_id))
                await db.execute(delete(OperationLog).where(OperationLog.user_id == user_id))
                await db.execute(delete(User).where(User.id == user_id))
                if department_id is not None:
                    await db.execute(delete(Department).where(Department.id == department_id))
                await db.commit()
        await engine.dispose()
