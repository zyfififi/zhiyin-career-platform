import pytest
from fastapi import HTTPException

from yuxi.services import zhiyin_service


def test_json_seed_services_support_filters_and_pagination():
    positions = zhiyin_service.list_positions("Agent", page=1, page_size=10)
    jobs = zhiyin_service.list_jobs("", ["上海"], None, None, None, page=1, page_size=10)
    skills = zhiyin_service.list_data_source("skill", "治理", page=1, page_size=10)

    assert positions["total"] == 1
    assert positions["items"][0]["id"] == "ai-agent-engineer"
    assert jobs["items"][0]["id"] == "job-001"
    assert skills["items"][0]["name"] == "数据治理"


def test_json_seed_writes_are_explicitly_not_implemented():
    with pytest.raises(HTTPException) as exception:
        zhiyin_service.not_implemented()

    assert exception.value.status_code == 501
