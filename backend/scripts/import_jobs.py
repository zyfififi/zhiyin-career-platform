"""Import 25K jobs from JSON into zhiyin_jobs table — resilient version."""
import asyncio
import json
import os
import sys
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import Job

BATCH_SIZE = 500
JSON_PATH = "/tmp/jobs_data.json"

# Max lengths matching DB column constraints
MAX_LENS = {
    "source_job_id": 200,
    "title": 300,
    "company_name": 200,
    "city": 300,
    "salary": 200,
    "education": 50,
    "experience": 50,
    "job_type": 200,
    "industry": 200,
    "company_size": 50,
    "source": 200,
    "job_url": 500,
}


def _safe_truncate(val, max_len):
    if isinstance(val, str) and len(val) > max_len:
        return val[:max_len]
    return val


def _parse_dt(val):
    if not val:
        return None
    try:
        return datetime.strptime(val, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        pass
    try:
        return datetime.fromisoformat(val.replace("Z", "+00:00")).replace(tzinfo=None)
    except (ValueError, TypeError):
        return None


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    print(f"Loading {JSON_PATH}...")
    with open(JSON_PATH, encoding="utf-8") as f:
        records = json.load(f)
    print(f"Loaded {len(records)} records")

    async with factory() as session:
        result = await session.execute(select(func.count(Job.id)))
        if result.scalar() > 0:
            print("Table already has data. Truncating first...")
            await session.execute(select(1))  # noop
        await session.close()

    # Truncate before re-import
    async with factory() as session:
        from sqlalchemy import text
        await session.execute(text("TRUNCATE TABLE zhiyin_jobs RESTART IDENTITY CASCADE"))
        await session.commit()

    total = 0
    truncated = 0
    batch = []
    async with factory() as session:
        for i, rec in enumerate(records):
            try:
                job = Job(
                    source_job_id=_safe_truncate(rec.get("job_id"), MAX_LENS["source_job_id"]),
                    title=_safe_truncate(rec.get("job_name"), MAX_LENS["title"]),
                    company_name=_safe_truncate(rec.get("company"), MAX_LENS["company_name"]),
                    city=_safe_truncate(rec.get("city"), MAX_LENS["city"]),
                    salary=_safe_truncate(rec.get("salary"), MAX_LENS["salary"]),
                    education=_safe_truncate(rec.get("education"), MAX_LENS["education"]),
                    experience=_safe_truncate(rec.get("experience"), MAX_LENS["experience"]),
                    job_type=_safe_truncate(rec.get("job_type"), MAX_LENS["job_type"]),
                    industry=_safe_truncate(rec.get("industry"), MAX_LENS["industry"]),
                    company_size=_safe_truncate(rec.get("company_size"), MAX_LENS["company_size"]),
                    job_description=rec.get("job_description"),
                    publish_time=_parse_dt(rec.get("publish_time")),
                    crawl_time=_parse_dt(rec.get("crawl_time")),
                    source=_safe_truncate(rec.get("source"), MAX_LENS["source"]),
                    job_url=_safe_truncate(rec.get("job_url"), MAX_LENS["job_url"]),
                    raw_data=rec,
                )
                # Check if any field was truncated
                for field, max_len in MAX_LENS.items():
                    raw_val = rec.get(field) or ""
                    if isinstance(raw_val, str) and len(raw_val) > max_len:
                        truncated += 1
                        break

                batch.append(job)
                if len(batch) >= BATCH_SIZE:
                    session.add_all(batch)
                    await session.flush()
                    total += len(batch)
                    print(f"Flushed {total}/{len(records)}{' (truncated '+str(truncated)+')' if truncated else ''}")
                    batch = []
            except Exception as e:
                print(f"ERROR at record {i} (job_id={rec.get('job_id')}): {e}")
                raise

        if batch:
            session.add_all(batch)
            await session.flush()
            total += len(batch)
            print(f"Flushed {total}/{len(records)}")

        await session.commit()

    async with factory() as session:
        result = await session.execute(select(func.count(Job.id)))
        print(f"Done. zhiyin_jobs count: {result.scalar()}. Truncated values: {truncated}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
