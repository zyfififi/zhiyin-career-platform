from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from server.routers import resume_router


@pytest.mark.asyncio
async def test_batch_route_rejects_non_hr_role():
    with pytest.raises(HTTPException) as error:
        await resume_router.analyze_resume_batch_route(
            files=[SimpleNamespace(filename="candidate.pdf")],
            current_user=SimpleNamespace(role="user", id="user-1"),
        )

    assert error.value.status_code == 403


@pytest.mark.asyncio
async def test_batch_route_allows_hr_role(monkeypatch):
    async def fake_analyze(*, db, files, current_user, model_spec, extract_types):
        assert current_user.role == "hr"
        assert files[0].filename == "candidate.pdf"
        assert db is not None
        return {"batch_id": "batch-1", "cached_count": 0, "items": []}

    monkeypatch.setattr(resume_router, "analyze_resume_batch", fake_analyze)
    result = await resume_router.analyze_resume_batch_route(
        files=[SimpleNamespace(filename="candidate.pdf")],
        current_user=SimpleNamespace(role="hr", id="hr-1"),
        model_spec=None,
        extract_types=None,
        db=SimpleNamespace(),
    )

    assert result["batch_id"] == "batch-1"
