from types import SimpleNamespace

import pytest

from yuxi.services import resume_service
from yuxi.services.task_service import Task, Tasker


def upload(filename: str) -> SimpleNamespace:
    return SimpleNamespace(filename=filename)


@pytest.mark.asyncio
async def test_batch_rejects_more_than_twenty_files():
    user = SimpleNamespace(id="hr-1")

    with pytest.raises(ValueError, match="最多提交 20"):
        await resume_service.analyze_resume_batch(
            None,
            [upload(f"candidate-{index}.pdf") for index in range(21)],
            user,
        )


@pytest.mark.asyncio
async def test_batch_rejects_unsupported_file_type():
    with pytest.raises(ValueError, match="不支持的文件格式"):
        await resume_service.analyze_resume_batch(None, [upload("candidate.exe")], SimpleNamespace(id="hr-1"))


@pytest.mark.asyncio
async def test_batch_enqueues_duplicate_filenames_as_independent_tasks(monkeypatch):
    user = SimpleNamespace(id="hr-1")
    created_payloads = []
    saved_count = 0

    async def save_to_temp(file):
        nonlocal saved_count
        saved_count += 1
        return f"/tmp/{saved_count}-{file.filename}", f"hash-{saved_count}"

    async def find_saved_resume(_, __, ___):
        return None

    async def enqueue(**kwargs):
        created_payloads.append(kwargs["payload"])
        return SimpleNamespace(id=f"task-{len(created_payloads)}", status="queued")

    monkeypatch.setattr(resume_service, "_save_upload_to_temp", save_to_temp)
    monkeypatch.setattr(resume_service, "_find_saved_resume", find_saved_resume)
    monkeypatch.setattr(resume_service.tasker, "enqueue", enqueue)

    result = await resume_service.analyze_resume_batch(
        None,
        [upload("candidate.pdf"), upload("candidate.pdf")],
        user,
    )

    assert [item["task_id"] for item in result["items"]] == ["task-1", "task-2"]
    assert len({item["resume_id"] for item in result["items"]}) == 2
    assert all(payload["filename"] == "candidate.pdf" for payload in created_payloads)
    assert len({payload["temp_path"] for payload in created_payloads}) == 2
    assert len({payload["batch_id"] for payload in created_payloads}) == 1
    assert all("source_hash" in payload for payload in created_payloads)


@pytest.mark.asyncio
async def test_batch_returns_cached_item_when_source_hash_exists(monkeypatch):
    user = SimpleNamespace(id="hr-1")
    existing = SimpleNamespace(resume_id="resume-cached")
    counter = 0

    async def save_to_temp(file):
        nonlocal counter
        counter += 1
        return f"/tmp/{file.filename}-{counter}", f"hash-{counter}"

    async def find_saved_resume(_, __, source_hash):
        if source_hash == "hash-1":
            return existing
        return None

    async def enqueue(**kwargs):
        return SimpleNamespace(id="task-new", status="queued")

    monkeypatch.setattr(resume_service, "_save_upload_to_temp", save_to_temp)
    monkeypatch.setattr(resume_service, "_find_saved_resume", find_saved_resume)
    monkeypatch.setattr(resume_service.tasker, "enqueue", enqueue)

    result = await resume_service.analyze_resume_batch(
        None,
        [upload("candidate.pdf"), upload("other.pdf")],
        user,
    )

    assert len(result["items"]) == 2
    cached_items = [item for item in result["items"] if item.get("cached")]
    assert len(cached_items) == 1
    assert cached_items[0]["resume_id"] == "resume-cached"
    assert cached_items[0]["status"] == "success"
    assert result["cached_count"] == 1


@pytest.mark.asyncio
async def test_batch_task_detail_requires_owner_and_redacts_payload(monkeypatch):
    task = {
        "id": "task-1",
        "type": "resume_analysis",
        "payload": {"user_id": "hr-1", "batch_id": "batch-1", "temp_path": "/private/resume.pdf"},
        "result": {"name": "Candidate"},
    }

    async def get_task(_):
        return task.copy()

    monkeypatch.setattr(resume_service.tasker, "get_task", get_task)

    assert await resume_service.get_resume_task("task-1", SimpleNamespace(id="admin-1", role="superadmin")) is None
    owned = await resume_service.get_resume_task("task-1", SimpleNamespace(id="hr-1", role="hr"))
    assert owned["result"] == {"name": "Candidate"}
    assert "payload" not in owned


@pytest.mark.asyncio
async def test_task_list_filters_payload_before_building_resume_summaries():
    tasker = Tasker()
    tasker._tasks = {
        "owned": Task(
            id="owned",
            name="owned",
            type="resume_analysis",
            status="queued",
            payload={
                "user_id": "hr-1",
                "batch_id": "batch-1",
                "filename": "owned.pdf",
                "resume_id": "resume-1",
                "temp_path": "/private/owned.pdf",
            },
        ),
        "other": Task(
            id="other",
            name="other",
            type="resume_analysis",
            status="queued",
            payload={
                "user_id": "hr-2",
                "batch_id": "batch-1",
                "filename": "other.pdf",
                "resume_id": "resume-2",
                "temp_path": "/private/other.pdf",
            },
        ),
    }

    result = await tasker.list_tasks(payload_match={"user_id": "hr-1", "batch_id": "batch-1"})

    assert result["summary"]["total"] == 1
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["id"] == "owned"
    assert result["tasks"][0]["batch_id"] == "batch-1"
    assert result["tasks"][0]["filename"] == "owned.pdf"
    assert result["tasks"][0]["resume_id"] == "resume-1"
    assert "payload" not in result["tasks"][0]
    assert "temp_path" not in result["tasks"][0]
