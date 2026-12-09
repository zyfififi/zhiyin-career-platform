import pytest


@pytest.mark.asyncio
async def test_batch_api_allows_superadmin_and_isolates_batch_tasks(test_client, admin_headers, standard_user):
    files = [("files", ("candidate-a.pdf", b"resume", "application/pdf"))]
    submit = await test_client.post("/api/resume/analyze/batch", files=files, headers=admin_headers)

    assert submit.status_code == 200, submit.text
    payload = submit.json()
    assert payload["batch_id"]
    assert len(payload["items"]) == 1
    assert payload["items"][0]["filename"] == "candidate-a.pdf"

    own_tasks = await test_client.get(
        "/api/resume/tasks",
        params={"batch_id": payload["batch_id"]},
        headers=admin_headers,
    )
    assert own_tasks.status_code == 200, own_tasks.text
    assert [item["batch_id"] for item in own_tasks.json()["tasks"]] == [payload["batch_id"]]
    assert "payload" not in own_tasks.json()["tasks"][0]

    other_tasks = await test_client.get(
        "/api/resume/tasks",
        params={"batch_id": payload["batch_id"]},
        headers=standard_user["headers"],
    )
    assert other_tasks.status_code == 200, other_tasks.text
    assert other_tasks.json()["tasks"] == []


@pytest.mark.asyncio
async def test_batch_api_rejects_non_hr_users(test_client, standard_user):
    files = [("files", ("candidate-b.pdf", b"resume", "application/pdf"))]
    response = await test_client.post(
        "/api/resume/analyze/batch",
        files=files,
        headers=standard_user["headers"],
    )

    assert response.status_code == 403
    assert "HR" in response.json()["detail"]
