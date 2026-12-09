from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from normalize_jobs import _build_skill_matcher
from rebuild_matching_snapshot import _configured_url, compute_snapshot, extract_job_skills


def test_extract_job_skills_uses_morning_weight_rules():
    skill_data = [{"db_id": 1, "name": "Python", "aliases": ["python"]}]
    _, patterns = _build_skill_matcher(skill_data)
    assert extract_job_skills("Requirements:\n\nPython is required", patterns) == [(1, 0.7)]


def test_compute_snapshot_leaves_unweighted_jobs_unassigned():
    jobs = [
        SimpleNamespace(id=1, job_description="Requirements:\n\nPython is required"),
        SimpleNamespace(id=2, job_description="Requirements:\n\nJava is required"),
        SimpleNamespace(id=3, job_description="Requirements:\n\nDocker is required"),
        SimpleNamespace(id=4, job_description="Requirements:\n\nRedis is required"),
        SimpleNamespace(id=5, job_description="Requirements:\n\nReact is required"),
        SimpleNamespace(id=6, job_description="General communication and collaboration"),
    ]
    snapshot = compute_snapshot(jobs)
    assert set(snapshot["job_skills"]) == {1, 2, 3, 4, 5}
    assert set(snapshot["job_clusters"]) == {1, 2, 3, 4, 5}
    assert 6 not in snapshot["job_clusters"]


def test_configured_url_prefers_mysql_source_and_uses_sync_driver(monkeypatch):
    monkeypatch.delenv("MATCHING_SOURCE_URL", raising=False)
    monkeypatch.setenv(
        "MYSQL_URL",
        "mysql+aiomysql://tzb:encoded%21@rds.example:3306/test?charset=utf8mb4",
    )

    env_name, url = _configured_url("MATCHING_SOURCE_URL", "MYSQL_URL")

    assert env_name == "MYSQL_URL"
    assert url == "mysql+pymysql://tzb:encoded%21@rds.example:3306/test?charset=utf8mb4"


def test_configured_url_rejects_non_mysql_source(monkeypatch):
    monkeypatch.setenv("MATCHING_SOURCE_URL", "postgresql+asyncpg://user:pass@db:5432/source")
    monkeypatch.delenv("MYSQL_URL", raising=False)

    with pytest.raises(RuntimeError, match="MySQL URL"):
        _configured_url("MATCHING_SOURCE_URL", "MYSQL_URL")
