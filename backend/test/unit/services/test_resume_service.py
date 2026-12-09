from types import SimpleNamespace

import pytest

from yuxi.services import resume_service


@pytest.mark.asyncio
async def test_finished_resume_task_is_not_reused(monkeypatch, tmp_path):
    temp_file = tmp_path / "resume.docx"
    temp_file.write_bytes(b"new resume")
    captured: dict = {}

    async def fake_save_upload(_file):
        return str(temp_file)

    async def fake_enqueue(**kwargs):
        captured.update(kwargs)
        task = SimpleNamespace(id="new-task", status="queued", payload=kwargs["payload"])
        return task, True

    monkeypatch.setattr(resume_service, "_save_upload_to_temp", fake_save_upload)
    monkeypatch.setattr(resume_service.tasker, "enqueue_unique_by_payload", fake_enqueue)

    result = await resume_service.analyze_resume(
        SimpleNamespace(filename="resume.docx"),
        SimpleNamespace(id=7),
    )

    assert captured["statuses"] == {"queued", "running"}
    assert result["task_id"] == "new-task"
    assert result["resume_id"] == captured["payload"]["resume_id"]
    assert temp_file.exists()


@pytest.mark.asyncio
async def test_active_duplicate_resume_upload_reuses_task_and_removes_temp_file(monkeypatch, tmp_path):
    temp_file = tmp_path / "resume.docx"
    temp_file.write_bytes(b"duplicate resume")

    async def fake_save_upload(_file):
        return str(temp_file)

    async def fake_enqueue(**_kwargs):
        task = SimpleNamespace(
            id="active-task",
            status="running",
            payload={"resume_id": "existing-resume"},
        )
        return task, False

    monkeypatch.setattr(resume_service, "_save_upload_to_temp", fake_save_upload)
    monkeypatch.setattr(resume_service.tasker, "enqueue_unique_by_payload", fake_enqueue)

    result = await resume_service.analyze_resume(
        SimpleNamespace(filename="resume.docx"),
        SimpleNamespace(id=7),
    )

    assert result == {
        "message": "简历解析任务已提交",
        "status": "running",
        "task_id": "active-task",
        "resume_id": "existing-resume",
    }
    assert not temp_file.exists()
