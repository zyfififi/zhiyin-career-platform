"""APIs backing the non-Panorama Zhiyin pages."""

from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from server.utils.auth_middleware import (
    get_current_user,
    get_db,
    get_required_user,
    get_superadmin_user,
)
from server.utils.matching_db import get_matching_db
from server.utils.mysql_db import get_db_mysql
from yuxi.services import matching_snapshot_service, zhiyin_service
from yuxi.storage.postgres.models_business import User

zhiyin = APIRouter(prefix="/zhiyin", tags=["zhiyin"])


class MatchRequest(BaseModel):
    resume_id: str | None = None
    job_ids: list[str] = Field(min_length=1, max_length=5)


class MatchPositionRequest(BaseModel):
    position_id: str
    resume_ids: list[str] = Field(min_length=1, max_length=50)


class LearningPathRequest(BaseModel):
    report: dict = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


@zhiyin.get("/dashboard")
async def dashboard(
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_dashboard(db)


@zhiyin.get("/panorama-graph")
async def panorama_graph(
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    """Return the shared cloud MySQL graph used by both panorama pages."""
    return await zhiyin_service.get_panorama_graph(db)


# ---------------------------------------------------------------------------
# Positions
# ---------------------------------------------------------------------------


@zhiyin.get("/positions")
async def positions(
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.list_positions(db, keyword, page, page_size)


@zhiyin.get("/positions/{position_id}")
async def position(
    position_id: str,
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_position(db, position_id)


@zhiyin.get("/positions/{position_id}/evolution")
async def position_evolution(
    position_id: str,
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_position_evolution(db, position_id)


@zhiyin.get("/positions/{position_id}/definition")
async def position_definition(
    position_id: str,
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_position_definition(db, position_id)


@zhiyin.get("/positions/{position_id}/skills/evolution")
async def skill_evolution(
    position_id: str,
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_skill_evolution(db, position_id)


# ---------------------------------------------------------------------------
# Jobs & matching
# ---------------------------------------------------------------------------


@zhiyin.get("/matching/positions")
async def matching_positions(
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    matching_db: AsyncSession = Depends(get_matching_db),
) -> dict[str, Any]:
    return await matching_snapshot_service.list_positions(matching_db, keyword, page, page_size)


@zhiyin.get("/matching/jobs")
async def matching_jobs(
    position_id: str | None = None,
    keyword: str | None = None,
    areas: list[str] | None = Query(None),
    degree: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    matching_db: AsyncSession = Depends(get_matching_db),
) -> dict[str, Any]:
    return await matching_snapshot_service.list_jobs(
        matching_db, position_id, keyword, areas, degree, page, page_size
    )


@zhiyin.get("/jobs")
async def jobs(
    position_id: str | None = None,
    keyword: str | None = None,
    areas: list[str] | None = Query(None),
    salary_min: int | None = Query(None, ge=0),
    salary_max: int | None = Query(None, ge=0),
    degree: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    return await zhiyin_service.list_jobs(
        db, position_id, keyword, areas, salary_min, salary_max, degree, page, page_size
    )


@zhiyin.post("/matches")
async def matches(
    payload: MatchRequest,
    db: AsyncSession = Depends(get_db),
    matching_db: AsyncSession = Depends(get_matching_db),
    current_user: User = Depends(get_required_user),
) -> dict[str, Any]:
    return await zhiyin_service.create_matches(
        db, matching_db, payload.resume_id, payload.job_ids, current_user
    )


@zhiyin.post("/matches/position")
async def matches_position(
    payload: MatchPositionRequest,
    db: AsyncSession = Depends(get_db),
    matching_db: AsyncSession = Depends(get_matching_db),
    current_user: User = Depends(get_required_user),
) -> dict[str, Any]:
    return await zhiyin_service.create_position_matches(
        db, matching_db, payload.position_id, payload.resume_ids, current_user
    )


@zhiyin.get("/jobs/{job_id}/match-detail")
async def match_detail(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    return await zhiyin_service.get_match_detail(db, job_id)


# ---------------------------------------------------------------------------
# Learning
# ---------------------------------------------------------------------------


@zhiyin.get("/learning/recommendations")
async def learning_recommendations(
    keyword: str | None = None,
    category: str | None = None,
    level: str | None = None,
    course_category: str | None = None,
    sort: str = "default",
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.list_learning_recommendations(
        db, keyword, category, level, course_category, sort
    )


@zhiyin.get("/learning/resources/{resource_id}")
async def learning_resource(
    resource_id: int,
    db: AsyncSession = Depends(get_db_mysql),
) -> dict[str, Any]:
    return await zhiyin_service.get_learning_resource(db, resource_id)


@zhiyin.get("/learning/direction")
async def learning_direction(
    db: AsyncSession = Depends(get_db),
    mysql_db: AsyncSession = Depends(get_db_mysql),
    current_user: User | None = Depends(get_current_user),
) -> dict[str, Any]:
    """学习方向推荐：可选登录，无登录/无简历/无匹配时降级返回引导状态。"""
    return await zhiyin_service.recommend_learning_direction(db, mysql_db, current_user)


@zhiyin.post("/learning/path")
async def learning_path(
    payload: LearningPathRequest,
    current_user: User = Depends(get_required_user),
) -> dict[str, Any]:
    """基于人岗匹配报告调用大模型生成学习路径。"""
    return await zhiyin_service.generate_learning_path(payload.report)


# ---------------------------------------------------------------------------
# Data sources (走 MySQL：完整 description / data_source / category 字段)
# ---------------------------------------------------------------------------


@zhiyin.get("/data-sources/{resource}")
async def data_sources(
    resource: str,
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    """数据源查询：仅超级管理员可访问，非 superadmin 直接返回 403。"""
    return await zhiyin_service.list_data_source(db, resource, keyword, page, page_size)


# ---------------------------------------------------------------------------
# Collection (MySQL)
# ---------------------------------------------------------------------------


@zhiyin.get("/collection-records")
async def collection_records(
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.get_collection_data(db)


# ---------------------------------------------------------------------------
# Write endpoints (MySQL)
# ---------------------------------------------------------------------------


@zhiyin.post("/data-sources/{resource}")
async def create_data_source(
    resource: str,
    payload: dict[str, Any],
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.create_data_source(db, resource, payload)


@zhiyin.patch("/data-sources/{resource}/{item_id}")
async def update_data_source(
    resource: str,
    item_id: str,
    payload: dict[str, Any],
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.update_data_source(db, resource, item_id, payload)


@zhiyin.delete("/data-sources/{resource}/{item_id}")
async def delete_data_source(
    resource: str,
    item_id: str,
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.delete_data_source(db, resource, item_id)


class CollectionTaskRequest(BaseModel):
    source_id: str
    type: str


@zhiyin.post("/collection-tasks")
async def create_collection_task(
    payload: CollectionTaskRequest,
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.create_collection_task(db, payload.source_id, payload.type)


@zhiyin.delete("/collection-sources/{source_id}")
async def delete_collection_source(
    source_id: str,
    db: AsyncSession = Depends(get_db_mysql),
    current_user: User = Depends(get_superadmin_user),
) -> dict[str, Any]:
    return await zhiyin_service.delete_collection_source(db, source_id)
