"""微信小程序身份交换与移动端聚合用例。"""

from __future__ import annotations

import hashlib
import os
import secrets
from typing import Any

import httpx
from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.services.operation_log_service import log_operation
from yuxi.storage.postgres.models_business import User, WechatIdentity
from yuxi.utils.auth_utils import AuthUtils
from yuxi.utils.datetime_utils import utc_now_naive

WECHAT_SESSION_URL = "https://api.weixin.qq.com/sns/jscode2session"

_APP_SECRET_PLACEHOLDER_MARKERS = (
    "真实appsecret",
    "your_app_secret",
    "your-app-secret",
    "replace_me",
    "replace-me",
    "changeme",
    "请填写",
    "待配置",
)


def _is_placeholder_secret(value: str) -> bool:
    normalized = value.strip().lower().replace(" ", "")
    return not normalized or any(marker in normalized for marker in _APP_SECRET_PLACEHOLDER_MARKERS)


def _wechat_config() -> tuple[str, str]:
    app_id = (os.getenv("WECHAT_MINIPROGRAM_APP_ID") or os.getenv("WECHAT_APP_ID") or "").strip()
    app_secret = (os.getenv("WECHAT_MINIPROGRAM_APP_SECRET") or os.getenv("WECHAT_APP_SECRET") or "").strip()
    if not app_id:
        raise HTTPException(status_code=503, detail="后端尚未配置微信小程序 AppID")
    if _is_placeholder_secret(app_secret):
        raise HTTPException(status_code=503, detail="请在后端配置真实的微信小程序 AppSecret")
    return app_id, app_secret


async def _exchange_code(code: str, app_id: str, app_secret: str) -> dict[str, Any]:
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(
                os.getenv("WECHAT_SESSION_URL", WECHAT_SESSION_URL),
                params={"appid": app_id, "secret": app_secret, "js_code": code, "grant_type": "authorization_code"},
            )
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="微信登录服务暂时不可用") from exc

    errcode = int(payload.get("errcode") or 0)
    if errcode != 0 or not payload.get("openid"):
        error_map = {
            40013: (503, "后端配置的微信小程序 AppID 不正确"),
            40029: (401, "微信登录凭证无效，请重新点击登录"),
            40125: (503, "后端配置的微信小程序 AppSecret 不正确"),
            40163: (401, "微信登录凭证已被使用，请重新点击登录"),
            40226: (403, "当前微信账号存在安全风险，暂时无法登录"),
            45011: (429, "微信登录请求过于频繁，请稍后再试"),
        }
        status_code, detail = error_map.get(errcode, (401, "微信登录凭证无效或已过期"))
        raise HTTPException(status_code=status_code, detail=detail)
    return payload


async def login_with_wechat(
    db: AsyncSession,
    code: str,
    nickname: str | None = None,
    avatar_url: str | None = None,
    privacy_policy_version: str | None = None,
) -> dict[str, Any]:
    """用 wx.login 的临时 code 换取平台 JWT，并建立可追溯的身份绑定。"""
    normalized_code = code.strip()
    if not normalized_code or len(normalized_code) > 512:
        raise HTTPException(status_code=422, detail="微信登录凭证格式不正确")

    app_id, app_secret = _wechat_config()
    session_payload = await _exchange_code(normalized_code, app_id, app_secret)
    openid = str(session_payload["openid"])
    unionid = str(session_payload["unionid"]) if session_payload.get("unionid") else None

    result = await db.execute(
        select(WechatIdentity).where(WechatIdentity.app_id == app_id, WechatIdentity.openid == openid)
    )
    identity = result.scalar_one_or_none()
    is_new_user = identity is None

    if identity is None:
        suffix = hashlib.sha256(f"{app_id}:{openid}".encode()).hexdigest()[:10]
        display_name = (nickname or "").strip()[:80] or f"微信用户-{suffix}"
        user = User(
            username=f"{display_name}-{suffix}",
            uid=f"wx_{suffix}",
            password_hash=AuthUtils.hash_password(secrets.token_urlsafe(32)),
            role="user",
            last_login=utc_now_naive(),
        )
        db.add(user)
        await db.flush()
        identity = WechatIdentity(app_id=app_id, openid=openid, unionid=unionid, user_id=user.id)
        db.add(identity)
    else:
        user_result = await db.execute(select(User).where(User.id == identity.user_id))
        user = user_result.scalar_one_or_none()
        if user is None or user.is_deleted:
            raise HTTPException(status_code=401, detail="账号已失效，请联系管理员")
        if unionid and not identity.unionid:
            identity.unionid = unionid
        user.last_login = utc_now_naive()

    if avatar_url and not user.avatar:
        user.avatar = avatar_url[:500]
    if privacy_policy_version:
        user.privacy_consent_version = privacy_policy_version
        user.privacy_consent_at = utc_now_naive()
        user.privacy_consent_source = "miniprogram"
    identity.last_login = utc_now_naive()
    await db.commit()
    await db.refresh(user)

    return {
        "access_token": AuthUtils.create_access_token({"sub": str(user.id)}),
        "token_type": "bearer",
        "user": user.to_dict(),
        "is_new_user": is_new_user,
    }


async def login_with_account(
    db: AsyncSession,
    identifier: str,
    password: str,
    privacy_policy_version: str | None = None,
) -> dict[str, Any]:
    """Authenticate an existing Zhiyin account for the mini-program."""
    normalized_identifier = identifier.strip()
    if not normalized_identifier or not password:
        raise HTTPException(status_code=422, detail="请输入职引账号和密码")

    user = (
        await db.execute(
            select(User).where(
                or_(User.uid == normalized_identifier, User.phone_number == normalized_identifier),
            )
        )
    ).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401, detail="账号或密码错误")
    if user.is_deleted:
        raise HTTPException(status_code=403, detail="该账号已注销")
    if user.is_login_locked():
        raise HTTPException(status_code=423, detail=f"登录被锁定，请等待 {user.get_remaining_lock_time()} 秒后再试")

    if not AuthUtils.verify_password(user.password_hash, password):
        user.increment_failed_login()
        await db.commit()
        await log_operation(db, user.id, "小程序登录失败", f"密码错误，失败次数: {user.login_failed_count}")
        if user.is_login_locked():
            raise HTTPException(status_code=423, detail=f"由于多次登录失败，账号已锁定 {user.get_remaining_lock_time()} 秒")
        raise HTTPException(status_code=401, detail="账号或密码错误")

    user.reset_failed_login()
    user.last_login = utc_now_naive()
    if privacy_policy_version:
        user.privacy_consent_version = privacy_policy_version
        user.privacy_consent_at = utc_now_naive()
        user.privacy_consent_source = "miniprogram"
    await db.commit()
    await db.refresh(user)
    await log_operation(db, user.id, "小程序职引账号登录")
    return {
        "access_token": AuthUtils.create_access_token({"sub": str(user.id)}),
        "token_type": "bearer",
        "user": user.to_dict(),
        "is_new_user": False,
    }
