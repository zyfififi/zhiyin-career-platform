"""用户自服务切换业务角色。

设计要点：
1. 允许用户自助在白名单角色之间切换；不再依赖管理员代改
2. superadmin 永远不能被自降权——仅"视角切换"（persisted=False）
3. JWT 不持久化业务角色，每请求由路由/中间件按 DB 重读（保持现有 auth 架构不变）
"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from yuxi.storage.postgres.models_business import User

# 用户可自助切换的白名单角色（不包含 superadmin / user，user 是默认角色不需要切）
SELF_SWITCHABLE_ROLES: frozenset[str] = frozenset({"admin", "jobseeker", "hr"})

# 受保护的角色：自降权不被持久化
PROTECTED_ROLES: frozenset[str] = frozenset({"superadmin"})

ROLE_LABELS: dict[str, str] = {
    "admin": "管理员",
    "jobseeker": "求职者",
    "hr": "企业 HR",
    "superadmin": "超级管理员",
    "user": "普通用户",
}


def is_self_switchable_role(role: str) -> bool:
    return role in SELF_SWITCHABLE_ROLES


def role_label(role: str) -> str:
    return ROLE_LABELS.get(role, role)


async def switch_self_role(
    db: AsyncSession, user: User, target_role: str
) -> tuple[User, bool]:
    """切换当前用户的业务角色。

    返回 (user, persisted)：
    - persisted=True：目标角色已写入 DB
    - persisted=False：用户为 superadmin / 目标角色与当前一致——仅返回"视角角色"
    """
    if target_role not in SELF_SWITCHABLE_ROLES:
        raise ValueError(f"目标角色 {target_role!r} 不在白名单内")
    if user.role in PROTECTED_ROLES:
        # superadmin 仅作视角切换，不写库
        return user, False
    if user.role == target_role:
        # 没有变化，跳过 DB 写入
        return user, False
    user.role = target_role
    await db.commit()
    await db.refresh(user)
    return user, True