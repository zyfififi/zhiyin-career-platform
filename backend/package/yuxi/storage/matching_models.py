"""Versioned job-matching snapshot models stored in the owner MySQL database."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class MatchingBase(DeclarativeBase):
    pass


class MatchingRun(MatchingBase):
    __tablename__ = "zhiyin_matching_runs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="publishing")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    algorithm_version: Mapped[str] = mapped_column(String(64), nullable=False)
    job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    matchable_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    position_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skill_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    job_skill_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime)


class MatchingPosition(MatchingBase):
    __tablename__ = "zhiyin_matching_positions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    source_position_id: Mapped[int] = mapped_column(Integer, nullable=False)
    business_id: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    industry: Mapped[str | None] = mapped_column(String(200))
    source: Mapped[str | None] = mapped_column(String(100))
    heat: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    raw_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    matchable_job_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skill_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    matchable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (
        UniqueConstraint("run_id", "business_id", name="uq_matching_position_business"),
        UniqueConstraint("run_id", "source_position_id", name="uq_matching_position_source"),
        Index("idx_matching_positions_run_name", "run_id", "name"),
    )


class MatchingSkill(MatchingBase):
    __tablename__ = "zhiyin_matching_skills"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    source_skill_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100))
    aliases: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    __table_args__ = (
        UniqueConstraint("run_id", "source_skill_id", name="uq_matching_skill_source"),
        UniqueConstraint("run_id", "name", name="uq_matching_skill_name"),
    )


class MatchingJob(MatchingBase):
    __tablename__ = "zhiyin_matching_jobs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    source_job_id: Mapped[int] = mapped_column(Integer, nullable=False)
    position_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_positions.id", ondelete="SET NULL")
    )
    source_external_id: Mapped[str | None] = mapped_column(String(200))
    title: Mapped[str | None] = mapped_column(String(300))
    company_name: Mapped[str | None] = mapped_column(String(200))
    city: Mapped[str | None] = mapped_column(String(300))
    salary: Mapped[str | None] = mapped_column(String(200))
    education: Mapped[str | None] = mapped_column(String(50))
    experience: Mapped[str | None] = mapped_column(String(50))
    job_type: Mapped[str | None] = mapped_column(String(200))
    industry: Mapped[str | None] = mapped_column(String(200))
    company_size: Mapped[str | None] = mapped_column(String(50))
    job_description: Mapped[str | None] = mapped_column(Text)
    publish_time: Mapped[datetime | None] = mapped_column(DateTime)
    source: Mapped[str | None] = mapped_column(String(200))
    job_url: Mapped[str | None] = mapped_column(String(500))
    skill_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    matchable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (
        UniqueConstraint("run_id", "source_job_id", name="uq_matching_job_source"),
        Index("idx_matching_jobs_run_position", "run_id", "position_id"),
        Index("idx_matching_jobs_filters", "run_id", "city", "education"),
    )


class MatchingJobSkill(MatchingBase):
    __tablename__ = "zhiyin_matching_job_skills"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    job_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_jobs.id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_skills.id", ondelete="CASCADE"), nullable=False
    )
    weight: Mapped[float] = mapped_column(Numeric(4, 3), nullable=False)

    __table_args__ = (
        UniqueConstraint("run_id", "job_id", "skill_id", name="uq_matching_job_skill"),
        Index("idx_matching_job_skills_job", "run_id", "job_id"),
    )


class MatchingPositionSkill(MatchingBase):
    __tablename__ = "zhiyin_matching_position_skills"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    position_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_positions.id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("zhiyin_matching_skills.id", ondelete="CASCADE"), nullable=False
    )
    weight: Mapped[float] = mapped_column(Numeric(4, 3), nullable=False)
    skill_role: Mapped[str] = mapped_column(String(10), nullable=False, default="core")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint("run_id", "position_id", "skill_id", name="uq_matching_position_skill"),
        Index("idx_matching_position_skills_position", "run_id", "position_id"),
    )
for table in MatchingBase.metadata.tables.values():
    table.kwargs["mysql_charset"] = "utf8mb4"
    table.kwargs["mysql_collate"] = "utf8mb4_unicode_ci"