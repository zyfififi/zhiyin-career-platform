"""Recompute and publish the versioned job-matching snapshot.

Production is MySQL-only: by default the raw ``zhiyin_jobs`` rows and the
versioned ``zhiyin_matching_*`` snapshot are read/written in the same MySQL
database configured by ``MYSQL_URL``.  ``MATCHING_SOURCE_URL`` can be set when
an operator intentionally rebuilds from a separate source database; the
    target is the same ``MYSQL_URL`` consumed by the API; the legacy
    ``MATCHING_MYSQL_URL`` is only a fallback when ``MYSQL_URL`` is absent.
"""

from __future__ import annotations

import os
import sys
import uuid
from collections import defaultdict
from datetime import UTC, datetime

import numpy as np
from sklearn.cluster import MiniBatchKMeans
from sklearn.preprocessing import normalize
from sqlalchemy import create_engine, insert, select, update
from sqlalchemy.orm import Session

sys.path.insert(0, "/app/package")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from normalize_jobs import (  # noqa: E402
    _PARAGRAPH_WEIGHTS,
    _build_skill_matcher,
    _classify_paragraph,
    _cluster_position_key,
    _cluster_position_name,
    _context_window,
    _frequency_factor,
    _split_paragraphs,
    _tone_score,
)
from skill_dict import SKILL_DICT  # noqa: E402
from yuxi.storage.matching_models import (  # noqa: E402
    MatchingBase,
    MatchingJob,
    MatchingJobSkill,
    MatchingPosition,
    MatchingPositionSkill,
    MatchingRun,
    MatchingSkill,
)
from yuxi.storage.postgres.models_zhiyin import Job  # noqa: E402

ALGORITHM_VERSION = "raw-job-skill-clustering-2026-08-12"


def _url(env_name: str, driver: str) -> str:
    value = os.getenv(env_name, "").strip()
    if not value:
        raise RuntimeError(f"{env_name} is not configured")
    scheme, separator, rest = value.partition("://")
    if "+" in scheme:
        scheme = scheme.split("+", 1)[0]
    return f"{scheme}+{driver}{separator}{rest}"


def _configured_url(*env_names: str) -> tuple[str, str]:
    """Return the first configured MySQL env name and sync SQLAlchemy URL."""
    for env_name in env_names:
        value = os.getenv(env_name, "").strip()
        if not value:
            continue
        scheme = value.partition("://")[0].split("+", 1)[0].lower()
        if scheme not in {"mysql", "mariadb"}:
            raise RuntimeError(
                f"{env_name} must be a MySQL URL in the MySQL-only production image"
            )
        return env_name, _url(env_name, "pymysql")
    raise RuntimeError(f"One of {', '.join(env_names)} must be configured")


def extract_job_skills(
    description: str | None,
    patterns: list[tuple[object, int, str]],
) -> list[tuple[int, float]]:
    """Apply the morning paragraph, tone and frequency weighting rules to one raw job."""
    skill_hits: dict[int, list[tuple[str, int, str]]] = defaultdict(list)
    for paragraph in _split_paragraphs(description or ""):
        paragraph_type = _classify_paragraph(paragraph) or "requirements"
        for pattern, skill_id, _ in patterns:
            matches = list(pattern.finditer(paragraph))
            if not matches:
                continue
            skill_hits[skill_id].append(
                (
                    paragraph_type,
                    len(matches),
                    _context_window(paragraph, matches[0].start(), matches[0].end()),
                )
            )

    weighted_skills: list[tuple[int, float]] = []
    for skill_id, hits in skill_hits.items():
        paragraph_weight = max(_PARAGRAPH_WEIGHTS.get(hit[0], 0.5) for hit in hits)
        tone = max(_tone_score(hit[2], hit[0]) for hit in hits)
        frequency = _frequency_factor(sum(hit[1] for hit in hits))
        weight = round(min(1.0, paragraph_weight * tone * frequency), 2)
        if weight >= 0.05:
            weighted_skills.append((skill_id, weight))
    return sorted(weighted_skills)


def compute_snapshot(raw_jobs: list[Job]) -> dict:
    skill_rows = [
        {
            "source_skill_id": index,
            "name": entry["name"],
            "category": entry.get("category"),
            "aliases": entry.get("aliases", []),
        }
        for index, entry in enumerate(SKILL_DICT, start=1)
    ]
    matcher_input = [
        {
            "db_id": skill["source_skill_id"],
            "name": skill["name"],
            "aliases": skill["aliases"],
        }
        for skill in skill_rows
    ]
    _, patterns = _build_skill_matcher(matcher_input)
    job_skills: dict[int, list[tuple[int, float]]] = {}
    for index, job in enumerate(raw_jobs, start=1):
        skills = extract_job_skills(job.job_description, patterns)
        if skills:
            job_skills[job.id] = skills
        if index % 500 == 0:
            print(f"Extracted skills from {index}/{len(raw_jobs)} raw jobs", flush=True)

    if len(job_skills) < 5:
        raise RuntimeError("At least five weighted raw jobs are required for clustering")

    skill_ids = [skill["source_skill_id"] for skill in skill_rows]
    skill_indexes = {skill_id: index for index, skill_id in enumerate(skill_ids)}
    job_ids = sorted(job_skills)
    vectors = np.zeros((len(job_ids), len(skill_ids)), dtype=np.float32)
    for job_index, job_id in enumerate(job_ids):
        for skill_id, weight in job_skills[job_id]:
            vectors[job_index, skill_indexes[skill_id]] = weight

    normalized_vectors = np.nan_to_num(normalize(vectors, norm="l2"), nan=0.0)
    cluster_count = min(50, max(5, int(len(job_ids) ** 0.5)))
    kmeans = MiniBatchKMeans(
        n_clusters=cluster_count,
        random_state=42,
        batch_size=1024,
        n_init=3,
        max_iter=100,
    )
    labels = kmeans.fit_predict(normalized_vectors)
    skill_names = {skill["source_skill_id"]: skill["name"] for skill in skill_rows}
    cluster_sizes = np.bincount(labels, minlength=cluster_count)
    positions = [
        {
            "cluster_id": cluster_id,
            "source_position_id": cluster_id + 1,
            "business_id": _cluster_position_key(cluster_id),
            "name": _cluster_position_name(kmeans.cluster_centers_[cluster_id], skill_ids, skill_names),
            "job_count": int(cluster_sizes[cluster_id]),
        }
        for cluster_id in range(cluster_count)
    ]
    job_clusters = {job_id: int(labels[index]) for index, job_id in enumerate(job_ids)}

    aggregate: dict[int, dict[int, tuple[int, float]]] = defaultdict(dict)
    for job_id, skills in job_skills.items():
        cluster_id = job_clusters[job_id]
        for skill_id, weight in skills:
            mentions, maximum = aggregate[cluster_id].get(skill_id, (0, 0.0))
            aggregate[cluster_id][skill_id] = (mentions + 1, max(maximum, weight))
    position_skills: dict[int, list[tuple[int, float, str, int]]] = {}
    for cluster_id in range(cluster_count):
        ranked = sorted(
            aggregate[cluster_id].items(),
            key=lambda item: (-(item[1][0] * item[1][1]), item[0]),
        )
        rows = [
            (skill_id, 0.80, "core", sort_order)
            for sort_order, (skill_id, _) in enumerate(ranked[:5])
        ]
        rows.extend(
            (skill_id, 0.40, "plus", sort_order)
            for sort_order, (skill_id, _) in enumerate(ranked[5:10])
        )
        position_skills[cluster_id] = rows

    return {
        "skills": skill_rows,
        "job_skills": job_skills,
        "job_clusters": job_clusters,
        "positions": positions,
        "position_skills": position_skills,
    }


def validate_computation(raw_jobs: list[Job], snapshot: dict) -> None:
    raw_job_ids = {job.id for job in raw_jobs}
    weighted_job_ids = set(snapshot["job_skills"])
    assigned_job_ids = set(snapshot["job_clusters"])
    expected_raw_jobs = os.getenv("MATCHING_EXPECTED_RAW_JOBS", "").strip()
    if expected_raw_jobs:
        try:
            expected_count = int(expected_raw_jobs)
        except ValueError as exc:
            raise RuntimeError("MATCHING_EXPECTED_RAW_JOBS must be an integer") from exc
        if expected_count < 5:
            raise RuntimeError("MATCHING_EXPECTED_RAW_JOBS must be at least 5")
        if len(raw_jobs) != expected_count:
            raise RuntimeError(
                f"Expected {expected_count} raw jobs, found {len(raw_jobs)}"
            )
    elif len(raw_jobs) < 5:
        raise RuntimeError(f"At least five raw jobs are required, found {len(raw_jobs)}")
    if len(raw_job_ids) != len(raw_jobs):
        raise RuntimeError("Raw job ids must be unique")
    if weighted_job_ids != assigned_job_ids:
        raise RuntimeError("Every weighted job must have exactly one cluster assignment")
    if not weighted_job_ids.issubset(raw_job_ids):
        raise RuntimeError("Computed skills contain an unknown raw job")
    if any(not 0 < weight <= 1 for rows in snapshot["job_skills"].values() for _, weight in rows):
        raise RuntimeError("Computed skill weight is outside 0-1")
    if any(len(rows) != len({skill_id for skill_id, _ in rows}) for rows in snapshot["job_skills"].values()):
        raise RuntimeError("A job contains duplicate computed skills")
    cluster_ids = {position["cluster_id"] for position in snapshot["positions"]}
    if set(snapshot["job_clusters"].values()) - cluster_ids:
        raise RuntimeError("A job references an unknown cluster")
    if sum(position["job_count"] for position in snapshot["positions"]) != len(weighted_job_ids):
        raise RuntimeError("Cluster job counts do not match weighted jobs")


def publish_snapshot(target: Session, raw_jobs: list[Job], snapshot: dict) -> MatchingRun:
    run = MatchingRun(
        run_key=f"{datetime.now(UTC).replace(tzinfo=None):%Y%m%d%H%M%S}-{uuid.uuid4().hex[:8]}",
        status="publishing",
        algorithm_version=ALGORITHM_VERSION,
    )
    target.add(run)
    target.flush()

    skill_models = [MatchingSkill(run_id=run.id, **row) for row in snapshot["skills"]]
    target.add_all(skill_models)
    target.flush()
    skills_by_source = {skill.source_skill_id: skill for skill in skill_models}

    position_models = [
        MatchingPosition(
            run_id=run.id,
            source_position_id=row["source_position_id"],
            business_id=row["business_id"],
            name=row["name"],
            industry="Technology",
            source="skill-clustering",
            heat=row["job_count"],
            raw_job_count=row["job_count"],
            matchable_job_count=row["job_count"],
            skill_count=len(snapshot["position_skills"][row["cluster_id"]]),
            matchable=row["job_count"] > 0,
        )
        for row in snapshot["positions"]
    ]
    target.add_all(position_models)
    target.flush()
    positions_by_cluster = {
        row["cluster_id"]: position_models[index] for index, row in enumerate(snapshot["positions"])
    }

    job_models = []
    for job in raw_jobs:
        cluster_id = snapshot["job_clusters"].get(job.id)
        skill_count = len(snapshot["job_skills"].get(job.id, []))
        job_models.append(
            MatchingJob(
                run_id=run.id,
                source_job_id=job.id,
                position_id=positions_by_cluster[cluster_id].id if cluster_id is not None else None,
                source_external_id=job.source_job_id,
                title=job.title,
                company_name=job.company_name,
                city=job.city,
                salary=job.salary,
                education=job.education,
                experience=job.experience,
                job_type=job.job_type,
                industry=job.industry,
                company_size=job.company_size,
                job_description=job.job_description,
                publish_time=job.publish_time,
                source=job.source,
                job_url=job.job_url,
                skill_count=skill_count,
                matchable=cluster_id is not None and skill_count > 0,
            )
        )
    target.add_all(job_models)
    target.flush()
    jobs_by_source = {job.source_job_id: job for job in job_models}

    job_skill_rows = [
        {
            "run_id": run.id,
            "job_id": jobs_by_source[job_id].id,
            "skill_id": skills_by_source[skill_id].id,
            "weight": weight,
        }
        for job_id, skills in snapshot["job_skills"].items()
        for skill_id, weight in skills
    ]
    position_skill_rows = [
        {
            "run_id": run.id,
            "position_id": positions_by_cluster[cluster_id].id,
            "skill_id": skills_by_source[skill_id].id,
            "weight": weight,
            "skill_role": role,
            "sort_order": sort_order,
        }
        for cluster_id, skills in snapshot["position_skills"].items()
        for skill_id, weight, role, sort_order in skills
    ]
    target.execute(insert(MatchingJobSkill), job_skill_rows)
    target.execute(insert(MatchingPositionSkill), position_skill_rows)

    run.job_count = len(job_models)
    run.matchable_job_count = len(snapshot["job_clusters"])
    run.position_count = len(position_models)
    run.skill_count = len(skill_models)
    run.job_skill_count = len(job_skill_rows)
    target.execute(update(MatchingRun).where(MatchingRun.is_active.is_(True)).values(is_active=False))
    run.status = "active"
    run.is_active = True
    run.activated_at = datetime.now(UTC).replace(tzinfo=None)
    target.flush()
    return run


def main() -> None:
    source_env, source_url = _configured_url("MATCHING_SOURCE_URL", "MYSQL_URL")
    # The API reader in matching_db.py uses MYSQL_URL.  Prefer the same
    # variable here so a stale legacy MATCHING_MYSQL_URL cannot publish into a
    # different database while the website continues to see an empty snapshot.
    target_env, target_url = _configured_url("MYSQL_URL", "MATCHING_MYSQL_URL")
    print(f"Source database: {source_env}; target database: {target_env}", flush=True)
    source_engine = create_engine(source_url, pool_pre_ping=True)
    target_engine = create_engine(
        target_url,
        pool_pre_ping=True,
        pool_recycle=1800,
    )
    MatchingBase.metadata.create_all(target_engine)
    try:
        with Session(source_engine) as source:
            raw_jobs = source.scalars(select(Job).order_by(Job.id)).all()
        print(f"Loaded {len(raw_jobs)} raw jobs", flush=True)
        snapshot = compute_snapshot(raw_jobs)
        validate_computation(raw_jobs, snapshot)
        with Session(target_engine) as target, target.begin():
            run = publish_snapshot(target, raw_jobs, snapshot)
        print(
            f"Activated {run.run_key}: jobs={run.job_count}, matchable={run.matchable_job_count}, "
            f"positions={run.position_count}, skills={run.skill_count}, job_skills={run.job_skill_count}",
            flush=True,
        )
    finally:
        source_engine.dispose()
        target_engine.dispose()


if __name__ == "__main__":
    main()
