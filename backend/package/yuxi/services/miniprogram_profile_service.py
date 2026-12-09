"""Persistent personal profile support for the Zhiyin mini program."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.storage.postgres.models_business import User
from yuxi.storage.postgres.models_zhiyin import UserProfile


PROFILE_REQUIRED_FIELDS = ("displayName", "phone", "email", "currentCity", "targetPosition", "skills")


def _text(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    return [] if value in (None, "") else [value]


def _education_summary(items: list[Any]) -> str:
    summaries: list[str] = []
    for item in items[:3]:
        if not isinstance(item, dict):
            text = _text(item)
        else:
            text = " · ".join(
                value
                for value in (
                    _text(item.get("school") or item.get("schoolName")),
                    _text(item.get("major")),
                    _text(item.get("degree") or item.get("education")),
                )
                if value
            )
        if text:
            summaries.append(text)
    return "；".join(summaries)


def _work_summary(items: list[Any]) -> str:
    summaries: list[str] = []
    for item in items[:3]:
        if not isinstance(item, dict):
            text = _text(item)
        else:
            text = " · ".join(
                value
                for value in (
                    _text(item.get("company") or item.get("companyName")),
                    _text(item.get("position") or item.get("title")),
                    _text(item.get("period") or item.get("employmentPeriod")),
                )
                if value
            )
        if text:
            summaries.append(text)
    return "；".join(summaries)


async def get_user_profile(db: AsyncSession, user: User) -> UserProfile | None:
    result = await db.execute(select(UserProfile).where(UserProfile.user_uid == user.uid))
    return result.scalar_one_or_none()


def serialize_user_profile(user: User, profile: UserProfile | None) -> dict[str, Any]:
    data = profile.to_dict() if profile else {}
    data.update(
        {
            "displayName": data.get("displayName") or user.username or "职引用户",
            "avatar": user.avatar,
            "phone": data.get("phone") or "",
            "email": data.get("email") or "",
            "company": data.get("company") or "",
            "currentCity": data.get("currentCity") or "",
            "targetPosition": data.get("targetPosition") or "",
            "skills": data.get("skills") or [],
            "education": data.get("education") or [],
            "workExperience": data.get("workExperience") or [],
            "educationSummary": data.get("educationSummary") or "",
            "workSummary": data.get("workSummary") or "",
        }
    )
    data["missingFields"] = [field for field in PROFILE_REQUIRED_FIELDS if not data.get(field)]
    return data


async def update_user_profile(db: AsyncSession, user: User, values: dict[str, Any]) -> dict[str, Any]:
    profile = await get_user_profile(db, user)
    if profile is None:
        profile = UserProfile(user_uid=user.uid, role="用户", status="正常", register_source="微信小程序")
        db.add(profile)

    direct_fields = {
        "display_name": "display_name",
        "phone": "phone",
        "email": "email",
        "company": "company",
        "current_city": "current_city",
        "target_position": "target_position",
    }
    for request_field, model_field in direct_fields.items():
        if request_field in values:
            setattr(profile, model_field, _text(values[request_field]))
    if "skills" in values:
        profile.skills = list(dict.fromkeys(_text(item) for item in _list(values["skills"]) if _text(item)))

    profile_data = dict(profile.profile_data or {})
    if "education_summary" in values:
        profile_data["educationSummary"] = _text(values["education_summary"])
    if "work_summary" in values:
        profile_data["workSummary"] = _text(values["work_summary"])
    profile.profile_data = profile_data

    await db.commit()
    await db.refresh(profile)
    return serialize_user_profile(user, profile)


async def merge_resume_into_profile(
    db: AsyncSession,
    user: User,
    basic_info: dict[str, Any],
    full_data: dict[str, Any],
) -> dict[str, Any]:
    """Fill profile blanks from a parsed resume without replacing manual values."""
    profile = await get_user_profile(db, user)
    if profile is None:
        profile = UserProfile(user_uid=user.uid, role="用户", status="正常", register_source="简历解析")
        db.add(profile)

    basic = full_data.get("basicInfo") if isinstance(full_data.get("basicInfo"), dict) else basic_info
    candidates = {
        "display_name": _text(basic.get("name")),
        "phone": _text(basic.get("phone")),
        "email": _text(basic.get("email")),
        "current_city": _text(basic.get("city")),
        "target_position": _text(basic.get("targetPosition")),
    }
    for field, value in candidates.items():
        if value and not _text(getattr(profile, field, None)):
            setattr(profile, field, value)

    skills = [_text(item) for item in _list(full_data.get("skills")) if _text(item)]
    if skills and not profile.skills:
        profile.skills = list(dict.fromkeys(skills))

    profile_data = dict(profile.profile_data or {})
    education = _list(full_data.get("education"))
    work_experience = _list(full_data.get("workExperience"))
    if education and not profile_data.get("education"):
        profile_data["education"] = education
    if work_experience and not profile_data.get("workExperience"):
        profile_data["workExperience"] = work_experience
    if education and not profile_data.get("educationSummary"):
        profile_data["educationSummary"] = _education_summary(education)
    if work_experience and not profile_data.get("workSummary"):
        profile_data["workSummary"] = _work_summary(work_experience)
    profile.profile_data = profile_data

    await db.commit()
    await db.refresh(profile)
    return serialize_user_profile(user, profile)
