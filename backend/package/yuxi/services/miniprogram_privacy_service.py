"""Privacy consent and account data deletion for the mini-program."""

from __future__ import annotations

import secrets
from typing import Any
from urllib.parse import unquote, urlparse
from uuid import uuid4

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.storage.postgres.models_business import (
    MiniprogramHrJob,
    MiniprogramJobActivity,
    MiniprogramJobApplication,
    User,
    UserConfig,
    WechatIdentity,
)
from yuxi.storage.postgres.models_zhiyin import MatchResult, ResumeRecord, UserProfile
from yuxi.storage.minio import get_minio_client
from yuxi.utils.datetime_utils import format_utc_datetime, utc_now_naive

PRIVACY_POLICY_VERSION = "2026-08-17"


def serialize_privacy_consent(user: User) -> dict[str, Any]:
    return {
        "granted": bool(user.privacy_consent_version == PRIVACY_POLICY_VERSION and user.privacy_consent_at),
        "policyVersion": PRIVACY_POLICY_VERSION,
        "agreedVersion": user.privacy_consent_version,
        "agreedAt": format_utc_datetime(user.privacy_consent_at),
        "source": user.privacy_consent_source,
    }


async def set_privacy_consent(
    db: AsyncSession,
    user: User,
    accepted: bool,
    policy_version: str,
) -> dict[str, Any]:
    if accepted:
        user.privacy_consent_version = policy_version
        user.privacy_consent_at = utc_now_naive()
        user.privacy_consent_source = "miniprogram"
    else:
        user.privacy_consent_version = None
        user.privacy_consent_at = None
        user.privacy_consent_source = None
    await db.commit()
    await db.refresh(user)
    return serialize_privacy_consent(user)


async def delete_account_data(db: AsyncSession, user: User) -> dict[str, Any]:
    """Delete personal records and anonymize the account while preserving audit integrity."""
    now = utc_now_naive()
    resume_ids = select(ResumeRecord.resume_id).where(ResumeRecord.user_id == user.id)

    avatar_url = user.avatar or ""
    parsed_avatar = urlparse(avatar_url)
    avatar_parts = [part for part in unquote(parsed_avatar.path).split("/") if part]
    if len(avatar_parts) >= 4 and avatar_parts[:3] == ["public", "avatar", str(user.id)]:
        try:
            await get_minio_client().adelete_file("public", "/".join(avatar_parts[1:]))
        except Exception:
            # Account deletion must complete even if an old object is already gone.
            pass

    await db.execute(delete(MatchResult).where(MatchResult.resume_id.in_(resume_ids)))
    await db.execute(delete(ResumeRecord).where(ResumeRecord.user_id == user.id))
    await db.execute(delete(UserProfile).where(UserProfile.user_uid == user.uid))
    await db.execute(delete(MiniprogramJobActivity).where(MiniprogramJobActivity.user_id == user.id))
    await db.execute(delete(MiniprogramJobApplication).where(MiniprogramJobApplication.applicant_user_id == user.id))
    await db.execute(
        update(MiniprogramHrJob)
        .where(MiniprogramHrJob.owner_user_id == user.id)
        .values(status="closed", updated_at=now)
    )
    await db.execute(delete(WechatIdentity).where(WechatIdentity.user_id == user.id))
    await db.execute(delete(UserConfig).where(UserConfig.uid == user.uid))

    user.username = f"已注销用户-{user.id}-{secrets.token_hex(4)}"
    user.uid = f"deleted-{user.id}-{uuid4().hex[:10]}"
    user.phone_number = None
    user.avatar = None
    user.password_hash = secrets.token_urlsafe(32)
    user.privacy_consent_version = None
    user.privacy_consent_at = None
    user.privacy_consent_source = None
    user.is_deleted = 1
    user.deleted_at = now
    await db.commit()
    return {"deleted": True, "deletedAt": format_utc_datetime(now)}
