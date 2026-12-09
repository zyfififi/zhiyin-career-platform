from types import SimpleNamespace
from unittest.mock import AsyncMock
from datetime import datetime

import pytest

from yuxi.services.zhiyin_service import get_panorama_graph


class _FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows


class _FakeScalarResult(_FakeResult):
    def scalars(self):
        return self


@pytest.mark.asyncio
async def test_panorama_uses_linked_job_title_for_position_and_levels():
    position = SimpleNamespace(
        id=8,
        business_id="spring-java-mysql",
        name="Spring + Java + MySQL",
        industry="互联网",
        applicable_industries=[],
        heat=90,
        updated_at=None,
    )
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        _FakeScalarResult([position]),
        _FakeResult([]),
        _FakeResult([(8, "Java开发工程师")]),
    ]))

    graph = await get_panorama_graph(db)
    names = {node["id"]: node["name"] for node in graph["nodes"]}

    assert names["position-spring-java-mysql"] == "Java开发工程师"
    assert names["level-position-spring-java-mysql-junior"] == "Java开发工程师·初级"
    assert names["level-position-spring-java-mysql-middle"] == "Java开发工程师·中级"
    assert names["level-position-spring-java-mysql-senior"] == "Java开发工程师·高级"


@pytest.mark.asyncio
async def test_panorama_keeps_existing_position_title_when_it_is_not_a_skill_cluster():
    position = SimpleNamespace(
        id=1,
        business_id="ai-agent-engineer",
        name="AI Agent工程师",
        industry="人工智能",
        applicable_industries=[],
        heat=100,
        updated_at=None,
    )
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        _FakeScalarResult([position]),
        _FakeResult([]),
        _FakeResult([(1, "算法工程师")]),
    ]))

    graph = await get_panorama_graph(db)
    names = {node["id"]: node["name"] for node in graph["nodes"]}

    assert names["position-ai-agent-engineer"] == "AI Agent工程师"
    assert names["level-position-ai-agent-engineer-senior"] == "AI Agent工程师·高级"


@pytest.mark.asyncio
async def test_panorama_translates_english_fallback_position_title():
    position = SimpleNamespace(
        id=9,
        business_id="http-https",
        name="HTTP/HTTPS + 安全技术 + 机器学习",
        industry="信息技术",
        applicable_industries=[],
        heat=80,
        updated_at=None,
    )
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        _FakeScalarResult([position]),
        _FakeResult([]),
        _FakeResult([(9, "Software Engineer")]),
    ]))

    graph = await get_panorama_graph(db)
    names = {node["id"]: node["name"] for node in graph["nodes"]}

    assert names["position-http-https"] == "软件工程师"
    assert names["level-position-http-https-middle"] == "软件工程师·中级"


@pytest.mark.asyncio
async def test_panorama_prefers_cloud_mysql_skill_category_and_source():
    position = SimpleNamespace(
        id=1,
        business_id="ai-engineer",
        name="人工智能工程师",
        industry="人工智能",
        applicable_industries=[],
        heat=90,
        updated_at=None,
    )
    skill = SimpleNamespace(
        id=3,
        name="向量检索",
        category="旧分类",
        skill_category="人工智能",
        heat=88,
        update_time=datetime(2026, 8, 13, 1, 0),
        updated_at=None,
    )
    link = SimpleNamespace(position_id=1, skill_id=3, skill_role="core", sort_order=2)
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        _FakeScalarResult([position]),
        _FakeResult([(link, skill)]),
        _FakeResult([]),
    ]))

    graph = await get_panorama_graph(db)
    nodes = {node["id"]: node for node in graph["nodes"]}

    assert graph["source"] == "mysql"
    assert graph["meta"]["database"] == "test"
    assert nodes["skill-3"]["category"] == "人工智能"
    assert nodes["skill-3"]["source"] == "云端 MySQL 职引技能数据"
    assert nodes["stack-人工智能"]["name"] == "人工智能技术栈"
