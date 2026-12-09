"""Import Zhiyin seed JSON data into PostgreSQL."""
import asyncio
import json
import os
import sys
from datetime import date, datetime

from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, "/app/package")
from yuxi.storage.postgres.models_zhiyin import (
    Position, Skill, PositionSkill,
    Company, LearningResource, UserProfile,
    CollectionSource, CollectionRecord,
    DashboardSnapshot,
)

DATA_DIR = "/app/package/yuxi/knowledge/zhiyin/data"


def _parse_date(val):
    if not val:
        return None
    try:
        return date.fromisoformat(val[:10])
    except (ValueError, TypeError):
        return None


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


async def import_positions(session):
    """Import positions.json → positions + skills + position_skills."""
    path = os.path.join(DATA_DIR, "positions.json")
    data = json.load(open(path, encoding="utf-8"))

    skill_map = {}  # name→id for dedup
    for pos_data in data["positions"]:
        # Create position
        pos = Position(
            business_id=pos_data["id"],
            name=pos_data["name"],
            industry=pos_data.get("industry"),
            heat=pos_data.get("heat", 0),
            discover_time=_parse_date(pos_data.get("discoverTime")),
            brief=pos_data.get("brief"),
            description=pos_data.get("responsibilities"),
            requirements=pos_data.get("requirements"),
            job_description=pos_data.get("description") or pos_data.get("responsibilities"),
            core_responsibility=pos_data.get("responsibilities"),
            applicable_industries=pos_data.get("applicableIndustries", []),
            definition=pos_data.get("definition", {}),
            evolution=pos_data.get("evolution", {}),
            status=1,
            job_type=0,
        )
        session.add(pos)
        await session.flush()
        pos_id = pos.id
        print(f"  Position: {pos.name} (id={pos_id}, biz_id={pos.business_id})")

        # Create skills and position-skill links
        for role, skill_names in [("core", pos_data.get("coreSkills", [])), ("plus", pos_data.get("plusSkills", []))]:
            for idx, skill_name in enumerate(skill_names):
                if skill_name in skill_map:
                    skill_id = skill_map[skill_name]
                else:
                    skill = Skill(name=skill_name)
                    session.add(skill)
                    await session.flush()
                    skill_id = skill.id
                    skill_map[skill_name] = skill_id
                    print(f"    Skill: {skill_name} (id={skill_id})")

                ps = PositionSkill(
                    position_id=pos_id,
                    skill_id=skill_id,
                    weight=0.80 if role == "core" else 0.40,
                    skill_role=role,
                    sort_order=idx,
                )
                session.add(ps)

    await session.commit()
    print(f"  ✓ {len(data['positions'])} positions, {len(skill_map)} skills imported")
    return skill_map


async def import_data_sources(session, skill_map):
    """Import data_sources.json → companies + user_profiles + collection_sources + collection_records."""
    path = os.path.join(DATA_DIR, "data_sources.json")
    data = json.load(open(path, encoding="utf-8"))

    # Companies
    for comp in data.get("company", []):
        c = Company(
            name=comp["name"],
            industry=comp.get("industry"),
            scale=comp.get("scale"),
            city=comp.get("location"),
            data_source="seed",
        )
        session.add(c)
    print(f"  Companies: {len(data.get('company', []))}")

    # User profiles
    for usr in data.get("user", []):
        u = UserProfile(
            user_uid=usr["username"],  # map username as uid for seed
            phone=usr.get("phone"),
            company=usr.get("company"),
            role=usr.get("role", "用户"),
            status=usr.get("status", "正常"),
        )
        session.add(u)
    print(f"  User profiles: {len(data.get('user', []))}")

    # Collection sources
    for src in data.get("collectionSources", []):
        s = CollectionSource(
            id=src["id"],
            name=src["name"],
            description=src.get("desc"),
            bg_color=src.get("bg"),
        )
        session.add(s)
    print(f"  Collection sources: {len(data.get('collectionSources', []))}")

    # Collection records
    for rec in data.get("collectionRecords", []):
        r = CollectionRecord(
            source_name=rec.get("source"),
            type=rec.get("type"),
            status=rec.get("status", "pending"),
            status_label=rec.get("statusLabel"),
            executed_at=_parse_dt(rec.get("time")),
        )
        session.add(r)
    print(f"  Collection records: {len(data.get('collectionRecords', []))}")

    await session.commit()


async def import_learning(session):
    """Import learning.json → learning_resources."""
    path = os.path.join(DATA_DIR, "learning.json")
    data = json.load(open(path, encoding="utf-8"))

    for rec in data.get("recommendations", []):
        r = LearningResource(
            title=rec["title"],
            category=rec.get("category"),
            level=rec.get("level"),
            provider=rec.get("provider"),
            duration=rec.get("duration"),
            skills=rec.get("skills", []),
        )
        session.add(r)

    await session.commit()
    print(f"  Learning resources: {len(data.get('recommendations', []))}")


async def import_dashboard(session):
    """Import dashboard.json → dashboard_snapshots."""
    path = os.path.join(DATA_DIR, "dashboard.json")
    data = json.load(open(path, encoding="utf-8"))

    for key, value in data.items():
        snap = DashboardSnapshot(
            snapshot_type=key,
            snapshot_key="seed",
            data=value,
        )
        session.add(snap)

    await session.commit()
    print(f"  Dashboard snapshots: {len(data)}")


async def main():
    db_url = os.getenv("POSTGRES_URL")
    if not db_url:
        print("ERROR: POSTGRES_URL not set")
        sys.exit(1)

    engine = create_async_engine(db_url, pool_pre_ping=True)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with factory() as session:
        print("=== Importing positions + skills + position_skills ===")
        skill_map = await import_positions(session)

    async with factory() as session:
        print("\n=== Importing data_sources (companies, users, collection) ===")
        await import_data_sources(session, skill_map)

    async with factory() as session:
        print("\n=== Importing learning resources ===")
        await import_learning(session)

    async with factory() as session:
        print("\n=== Importing dashboard snapshots ===")
        await import_dashboard(session)

    # Verify
    async with factory() as session:
        tables = {
            "zhiyin_positions": Position,
            "zhiyin_skills": Skill,
            "zhiyin_position_skills": PositionSkill,
            "zhiyin_companies": Company,
            "zhiyin_learning_resources": LearningResource,
            "zhiyin_user_profiles": UserProfile,
            "zhiyin_collection_sources": CollectionSource,
            "zhiyin_collection_records": CollectionRecord,
            "zhiyin_dashboard_snapshots": DashboardSnapshot,
        }
        print("\n=== Summary ===")
        for name, model in tables.items():
            r = await session.execute(select(func.count()).select_from(model))
            count = r.scalar()
            print(f"  {name}: {count} rows")

        r = await session.execute(select(func.count()).select_from(Position))
        r2 = await session.execute(select(func.count()).select_from(Skill))

    await engine.dispose()
    print("\nSeed import complete.")


if __name__ == "__main__":
    asyncio.run(main())
