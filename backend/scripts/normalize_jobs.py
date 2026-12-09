"""Job normalization pipeline — extract skills from job descriptions and assign weights.

Layer 1: Paragraph classification + skill alias matching (regex)
Layer 2: Weight rule engine (paragraph weight × tone modifier × frequency)
Layer 3: Skill clustering (MiniBatchKMeans on normalized skill weight vectors)
Layer 4: Normalized-position assignment and skill aggregation

Usage:
  python normalize_jobs.py                  # Dry-run: skill extraction only, no DB writes
  python normalize_jobs.py --write          # Idempotently write job_skills
  python normalize_jobs.py --cluster        # Assign positions and rebuild position skills
  python normalize_jobs.py --all            # Full pipeline: seed, extract, cluster, aggregate
"""

import asyncio
import os
import re
import sys
from collections import defaultdict
from datetime import date

import numpy as np
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Job, JobSkill, Position, PositionSkill, Skill

# ---------------------------------------------------------------------------
# Skill dictionary
# ---------------------------------------------------------------------------

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_dict import SKILL_DICT

# ---------------------------------------------------------------------------
# Paragraph classification
# ---------------------------------------------------------------------------

_PARAGRAPH_PATTERNS = {
    "requirements": re.compile(
        r"\b(requirements?|qualifications?|looking for|you have|we require|"
        r"任职要求|岗位要求|职位要求|资格要求|能力要求|你要具备|需要)",
        re.I,
    ),
    "tech_stack": re.compile(
        r"\b(tech stack|technologies? we use|built (in|with)|our stack|we use|"
        r"技术栈|使用技术|技术架构)",
        re.I,
    ),
    "nice_to_have": re.compile(
        r"\b(nice to have|bonus|a plus|bonus points|preferred|good to have|"
        r"加分项|优先考虑|有以下经验者优先|具有以下能力者优先|额外加分)",
        re.I,
    ),
    "about_us": re.compile(
        r"\b(about us|we are (a|an|the)|company|founded in|we are looking|who we are|"
        r"公司介绍|关于我们|公司简介|企业简介|我们是谁)",
        re.I,
    ),
    "benefits": re.compile(
        r"\b(benefits|perks|we offer|what we offer|compensation|"
        r"福利待遇|薪酬福利|薪资福利|公司福利)",
        re.I,
    ),
}

_PARAGRAPH_WEIGHTS = {
    "requirements": 1.0,
    "tech_stack": 0.8,
    "nice_to_have": 0.4,
    "about_us": 0.1,
    "benefits": 0.1,
}

# Tone modifiers
_TONE_PATTERNS = [
    (re.compile(r"\b(must have|required|essential|strong|expert|精通|必须|熟练)\b", re.I), 1.0),
    (re.compile(r"\b(experience with|proficient in|solid|skilled in|掌握|熟悉|具备.*经验)\b", re.I), 0.7),
    (re.compile(r"\b(knowledge of|understanding of|working knowledge|了解|了解.*知识|具备.*知识)\b", re.I), 0.5),
    (re.compile(r"\b(familiarity with|exposure to|some|basic|基本了解|接触)\b", re.I), 0.3),
    (re.compile(r"\b(nice to have|a plus|bonus|preferred|优先|加分)\b", re.I), 0.2),
]


def _classify_paragraph(text: str) -> str | None:
    for ptype, pat in _PARAGRAPH_PATTERNS.items():
        if pat.search(text):
            return ptype
    return None


def _tone_score(context: str, para_type: str) -> float:
    scores = []
    for pat, score in _TONE_PATTERNS:
        if pat.search(context):
            scores.append(score)
    if scores:
        return max(scores)
    # Default tone based on paragraph type
    defaults = {"requirements": 0.6, "tech_stack": 0.3, "nice_to_have": 0.15, "about_us": 0.08, "benefits": 0.08}
    return defaults.get(para_type, 0.3)


def _frequency_factor(count: int) -> float:
    if count >= 4:
        return 1.0
    elif count >= 2:
        return 0.85
    return 0.7


# ---------------------------------------------------------------------------
# Skill alias matching (regex alternation)
# ---------------------------------------------------------------------------

def _build_skill_matcher(skills: list[dict]) -> tuple[dict[str, int], list[tuple[re.Pattern, int, str]]]:
    """Build regex patterns for all skill aliases, with stricter matching for short/common terms."""
    alias_to_id: dict[str, int] = {}
    patterns: list[tuple[re.Pattern, int, str]] = []

    # Stricter context-aware patterns for short/common names (only the canonical name)
    _strict_names = {
        "C": re.compile(r"\bC\b(?!\s*[\+#]|\+\+|sharp|语言|lang)", re.I),
        "R": re.compile(r"\bR\b(?=\s*(语言|语言|programming|stats?|studio|shiny|package|script|plot|[，,。\.;；:：]))", re.I),
        "Go": re.compile(r"\bGo\b(?=\s*(语言|语言|programming|lang|routine|goroutine|channel|开发|后端|微服务))", re.I),
        "Shell": re.compile(r"\bShell\b(?=\s*(脚本|script|编程|programming|命令))", re.I),
        "C++": re.compile(r"\bC\+\+|C\s*plus\s*plus\b", re.I),
        "C#": re.compile(r"\bC\s*#|CSharp\b", re.I),
        "HTTP/HTTPS": re.compile(r"\bHTTP[S]?\b", re.I),
    }

    for skill in skills:
        skill_id = skill["db_id"]
        name = skill["name"]
        all_names = [name] + skill.get("aliases", [])

        for alias in sorted(set(all_names), key=len, reverse=True):
            key = alias.lower()
            if key in alias_to_id:
                continue
            alias_to_id[key] = skill_id
            escaped = re.escape(alias)

            # Use strict pattern for canonical name, normal for aliases
            if alias == name and name in _strict_names:
                pat = _strict_names[name]
            elif len(escaped) <= 2 and " " not in alias:
                # Very short alias: match only as whole word with context
                pat = re.compile(rf"\b{escaped}\b(?!\s*[\+#])", re.I)
            elif " " in alias or len(alias) >= 3:
                pat = re.compile(rf"\b{escaped}\b", re.I)
            else:
                pat = re.compile(rf"\b{escaped}\b", re.I) if len(alias) >= 3 else re.compile(rf"({escaped})", re.I)

            patterns.append((pat, skill_id, name))

    return alias_to_id, patterns


# ---------------------------------------------------------------------------
# Main extraction logic
# ---------------------------------------------------------------------------

def _split_paragraphs(text: str) -> list[str]:
    """Split text into paragraphs."""
    if not text:
        return []
    return [p.strip() for p in re.split(r"\n\s*\n|\r\n\s*\r\n|\\n\\n", text) if p.strip() and len(p.strip()) > 10]


def _context_window(text: str, match_start: int, match_end: int, window: int = 60) -> str:
    start = max(0, match_start - window)
    end = min(len(text), match_end + window)
    return text[start:end]


async def extract_skills_from_jobs(
    session: AsyncSession,
    skill_data: list[dict],
    limit: int | None = None,
    write: bool = False,
) -> dict[str, int]:
    """Extract skills from job descriptions and optionally write to job_skills."""
    alias_to_id, patterns = _build_skill_matcher(skill_data)
    stats = {"jobs_processed": 0, "skills_extracted": 0, "no_skills": 0}

    query = select(Job).order_by(Job.id)
    if limit:
        query = query.limit(limit)

    result = await session.execute(query)
    jobs = result.scalars().all()
    if write and jobs:
        await session.execute(delete(JobSkill).where(JobSkill.job_id.in_([job.id for job in jobs])))
        await session.flush()
    total = len(jobs)
    print(f"Processing {total} jobs...")

    for idx, job in enumerate(jobs):
        desc = job.job_description or ""
        paragraphs = _split_paragraphs(desc)

        # Per-job skill hit tracking: skill_id → [(paragraph_type, count, context)]
        skill_hits: dict[int, list[tuple[str, int, str]]] = defaultdict(list)

        for para in paragraphs:
            ptype = _classify_paragraph(para) or "requirements"  # default

            # Match all patterns in this paragraph
            for pat, skill_id, skill_name in patterns:
                matches = list(pat.finditer(para))
                if not matches:
                    continue
                count = len(matches)
                context = _context_window(para, matches[0].start(), matches[0].end())
                skill_hits[skill_id].append((ptype, count, context))

        # Compute weights
        job_skills: list[tuple[int, float]] = []
        for skill_id, hits in skill_hits.items():
            total_count = sum(h[1] for h in hits)
            # Best paragraph weight (take max)
            best_para_weight = max(_PARAGRAPH_WEIGHTS.get(h[0], 0.5) for h in hits)
            # Best tone score from all contexts
            best_tone = max(_tone_score(h[2], h[0]) for h in hits)
            # Frequency factor
            freq = _frequency_factor(total_count)
            # Final weight
            weight = min(1.0, best_para_weight * best_tone * freq)
            # Round to 2 decimal places
            weight = round(weight, 2)
            if weight >= 0.05:  # filter noise
                job_skills.append((skill_id, weight))

        if not job_skills:
            stats["no_skills"] += 1
        else:
            stats["skills_extracted"] += len(job_skills)

        if write and job_skills:
            for skill_id, weight in job_skills:
                js = JobSkill(job_id=job.id, skill_id=skill_id, weight=weight)
                session.add(js)

        stats["jobs_processed"] += 1
        if (idx + 1) % 500 == 0:
            print(f"  {idx + 1}/{total} jobs processed, avg skills: {stats['skills_extracted'] / max(1, stats['jobs_processed'] - stats['no_skills']):.1f}")

    if write:
        await session.commit()

    print(f"\nResults: {stats['jobs_processed']} jobs, {stats['skills_extracted']} skills extracted, "
          f"{stats['no_skills']} jobs with no skills")
    return stats


# ---------------------------------------------------------------------------
# Clustering and normalized position skills
# ---------------------------------------------------------------------------

_CLUSTER_SIMILARITY_THRESHOLD = 0.3
_CLUSTER_SOURCE = "skill-clustering"


def _cluster_position_key(cluster_id: int) -> str:
    return f"skill-cluster-{cluster_id}"


def _cluster_position_name(centroid: np.ndarray, skill_ids: list[int], skill_names: dict[int, str]) -> str:
    top_indexes = np.argsort(centroid)[::-1]
    names = [
        skill_names[skill_ids[index]]
        for index in top_indexes
        if centroid[index] > 0.01 and skill_ids[index] in skill_names
    ]
    return " + ".join(names[:3]) or "Skill cluster"


async def aggregate_position_skills(
    session: AsyncSession,
    core_top_n: int = 5,
    plus_max: int = 5,
) -> dict[str, int]:
    """Rebuild normalized-position skills from their assigned original jobs."""
    rows = (
        await session.execute(
            text(
                """
                SELECT j.position_id, js.skill_id, COUNT(*) AS mention_count, MAX(js.weight) AS max_weight
                FROM zhiyin_job_skills js
                JOIN zhiyin_jobs j ON j.id = js.job_id
                WHERE j.position_id IS NOT NULL AND js.weight > 0
                GROUP BY j.position_id, js.skill_id
                """
            )
        )
    ).all()
    ranked: dict[int, list[tuple[int, float]]] = defaultdict(list)
    for position_id, skill_id, mention_count, max_weight in rows:
        ranked[int(position_id)].append((int(skill_id), int(mention_count) * float(max_weight)))

    await session.execute(delete(PositionSkill))
    positions = (await session.execute(select(Position.id))).scalars().all()
    inserted = 0
    for position_id in positions:
        skills = sorted(ranked.get(position_id, []), key=lambda item: (-item[1], item[0]))
        for sort_order, (skill_id, _) in enumerate(skills[:core_top_n]):
            session.add(
                PositionSkill(
                    position_id=position_id,
                    skill_id=skill_id,
                    weight=0.80,
                    skill_role="core",
                    sort_order=sort_order,
                )
            )
            inserted += 1
        for sort_order, (skill_id, _) in enumerate(skills[core_top_n : core_top_n + plus_max]):
            session.add(
                PositionSkill(
                    position_id=position_id,
                    skill_id=skill_id,
                    weight=0.40,
                    skill_role="plus",
                    sort_order=sort_order,
                )
            )
            inserted += 1
    await session.commit()
    return {"positions": len(positions), "skills": inserted}


async def run_clustering(session: AsyncSession) -> dict[str, int]:
    """Assign weighted original jobs to normalized positions deterministically."""
    from sklearn.cluster import MiniBatchKMeans
    from sklearn.preprocessing import normalize

    rows = (
        await session.execute(
            select(JobSkill.job_id, JobSkill.skill_id, JobSkill.weight)
            .where(JobSkill.weight > 0)
            .order_by(JobSkill.job_id, JobSkill.skill_id)
        )
    ).all()
    await session.execute(text("UPDATE zhiyin_jobs SET position_id = NULL"))
    if not rows:
        await session.commit()
        return {"clusters": 0, "matched": 0, "created": 0, "assigned": 0}

    skill_ids = sorted({row.skill_id for row in rows})
    skill_indexes = {skill_id: index for index, skill_id in enumerate(skill_ids)}
    job_vectors: dict[int, np.ndarray] = {}
    for job_id, skill_id, weight in rows:
        vector = job_vectors.setdefault(job_id, np.zeros(len(skill_ids), dtype=np.float32))
        vector[skill_indexes[skill_id]] = float(weight)

    job_ids = sorted(job_vectors)
    if len(job_ids) < 5:
        await session.commit()
        return {"clusters": 0, "matched": 0, "created": 0, "assigned": 0}
    vectors = np.array([job_vectors[job_id] for job_id in job_ids], dtype=np.float32)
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
    centroids = kmeans.cluster_centers_

    skill_names = dict((await session.execute(select(Skill.id, Skill.name))).all())
    positions = (await session.execute(select(Position))).scalars().all()
    position_vectors: dict[int, np.ndarray] = {}
    for position in positions:
        position_skills = (
            await session.execute(
                select(PositionSkill.skill_id, PositionSkill.weight).where(
                    PositionSkill.position_id == position.id
                )
            )
        ).all()
        if not position_skills:
            continue
        vector = np.zeros(len(skill_ids), dtype=np.float32)
        for skill_id, weight in position_skills:
            if skill_id in skill_indexes:
                vector[skill_indexes[skill_id]] = float(weight)
        if vector.any():
            position_vectors[position.id] = normalize(vector.reshape(1, -1), norm="l2")[0]

    cluster_positions: dict[int, int] = {}
    if position_vectors:
        position_ids = sorted(position_vectors)
        position_matrix = np.array([position_vectors[position_id] for position_id in position_ids])
        normalized_centroids = np.nan_to_num(normalize(centroids, norm="l2"), nan=0.0)
        similarities = normalized_centroids @ position_matrix.T
        for cluster_id in range(cluster_count):
            best_index = int(np.argmax(similarities[cluster_id]))
            if similarities[cluster_id, best_index] > _CLUSTER_SIMILARITY_THRESHOLD:
                cluster_positions[cluster_id] = position_ids[best_index]

    existing_by_key = {position.business_id: position for position in positions if position.business_id}
    cluster_sizes = np.bincount(labels, minlength=cluster_count)
    created = 0
    for cluster_id in range(cluster_count):
        if cluster_id in cluster_positions:
            continue
        key = _cluster_position_key(cluster_id)
        position = existing_by_key.get(key)
        if position is None:
            position = Position(
                business_id=key,
                name=_cluster_position_name(centroids[cluster_id], skill_ids, skill_names),
                industry="Technology",
                heat=int(cluster_sizes[cluster_id]),
                discover_time=date.today(),
                source=_CLUSTER_SOURCE,
                status=1,
                job_type=1,
            )
            session.add(position)
            await session.flush()
            existing_by_key[key] = position
            created += 1
        else:
            position.name = _cluster_position_name(centroids[cluster_id], skill_ids, skill_names)
            position.heat = int(cluster_sizes[cluster_id])
        cluster_positions[cluster_id] = position.id

    assignments = [
        {"job_id": job_id, "position_id": cluster_positions[int(labels[index])]}
        for index, job_id in enumerate(job_ids)
    ]
    await session.execute(
        text("UPDATE zhiyin_jobs SET position_id = :position_id WHERE id = :job_id"),
        assignments,
    )
    await session.commit()
    return {
        "clusters": cluster_count,
        "matched": cluster_count - created,
        "created": created,
        "assigned": len(assignments),
    }
# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def seed_skills(session: AsyncSession) -> list[dict]:
    """Seed skills table from SKILL_DICT. Returns list with db_id included."""
    skill_data: list[dict] = []
    for entry in SKILL_DICT:
        result = await session.execute(select(Skill).where(Skill.name == entry["name"]))
        existing = result.scalar_one_or_none()
        if existing:
            # Update aliases if needed
            existing.aliases = entry.get("aliases", [])
            existing.category = entry.get("category")
            skill_data.append({"db_id": existing.id, "name": entry["name"], "aliases": entry.get("aliases", [])})
        else:
            skill = Skill(
                name=entry["name"],
                category=entry.get("category"),
                aliases=entry.get("aliases", []),
            )
            session.add(skill)
            await session.flush()
            skill_data.append({"db_id": skill.id, "name": entry["name"], "aliases": entry.get("aliases", [])})

    await session.commit()
    print(f"Seeded {len(skill_data)} skills")
    return skill_data


async def main():
    import argparse

    parser = argparse.ArgumentParser(description="Job normalization pipeline")
    parser.add_argument("--write", action="store_true", help="Write job_skills to DB")
    parser.add_argument("--cluster", action="store_true", help="Run clustering after extraction")
    parser.add_argument("--all", action="store_true", help="Full pipeline: seed skills, extract, cluster")
    parser.add_argument("--limit", type=int, default=None, help="Limit jobs to process")
    args = parser.parse_args()

    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    # Seed skills
    async with factory() as session:
        skill_data = await seed_skills(session)

    # Extract skills
    do_write = args.write or args.all
    async with factory() as session:
        await extract_skills_from_jobs(session, skill_data, limit=args.limit, write=do_write)

    # Clustering
    if args.cluster or args.all:
        async with factory() as session:
            cluster_stats = await run_clustering(session)
            print(f"Clustering: {cluster_stats}")
        async with factory() as aggregate_session:
            aggregate_stats = await aggregate_position_skills(aggregate_session)
        print(f"Position skills: {aggregate_stats}")

    await engine.dispose()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
