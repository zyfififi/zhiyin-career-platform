import pytest
import pytest_asyncio
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from yuxi.services import miniprogram_service
from yuxi.storage.postgres.models_business import Base, User, WechatIdentity
from yuxi.utils.auth_utils import AuthUtils

pytestmark = [pytest.mark.asyncio, pytest.mark.unit]


class _WechatResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"openid": "openid-demo", "unionid": "unionid-demo"}


class _WechatClient:
    def __init__(self, **_kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def get(self, *_args, **_kwargs):
        return _WechatResponse()


@pytest_asyncio.fixture()
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session
    await engine.dispose()


async def test_login_with_wechat_creates_then_reuses_identity(db, monkeypatch):
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_ID", "wx-test")
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_SECRET", "secret-test")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-with-32-bytes-minimum")
    monkeypatch.setenv("YUXI_INSTANCE_ID", "unit-test")
    monkeypatch.setattr(miniprogram_service.httpx, "AsyncClient", _WechatClient)

    first = await miniprogram_service.login_with_wechat(db, "code-1", "小程序用户")
    second = await miniprogram_service.login_with_wechat(db, "code-2", "另一个名字")

    assert first["is_new_user"] is True
    assert second["is_new_user"] is False
    assert first["access_token"]
    assert first["user"]["id"] == second["user"]["id"]
    identities = (await db.execute(WechatIdentity.__table__.select())).all()
    users = (await db.execute(User.__table__.select())).all()
    assert len(identities) == 1
    assert len(users) == 1


async def test_different_wechat_openids_create_isolated_users(db, monkeypatch):
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_ID", "wx-test")
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_SECRET", "secret-test")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-with-32-bytes-minimum")
    monkeypatch.setenv("YUXI_INSTANCE_ID", "unit-test")

    async def exchange_by_code(code, _app_id, _app_secret):
        return {"openid": f"openid-{code}"}

    monkeypatch.setattr(miniprogram_service, "_exchange_code", exchange_by_code)

    first = await miniprogram_service.login_with_wechat(db, "user-a")
    second = await miniprogram_service.login_with_wechat(db, "user-b")

    assert first["is_new_user"] is True
    assert second["is_new_user"] is True
    assert first["user"]["id"] != second["user"]["id"]
    assert first["user"]["uid"] != second["user"]["uid"]
    assert len((await db.execute(WechatIdentity.__table__.select())).all()) == 2
    assert len((await db.execute(User.__table__.select())).all()) == 2


async def test_login_rejects_unconfigured_wechat(monkeypatch, db):
    monkeypatch.delenv("WECHAT_MINIPROGRAM_APP_ID", raising=False)
    monkeypatch.delenv("WECHAT_MINIPROGRAM_APP_SECRET", raising=False)

    with pytest.raises(Exception) as error:
        await miniprogram_service.login_with_wechat(db, "code-1")

    assert getattr(error.value, "status_code", None) == 503


async def test_login_rejects_placeholder_app_secret(monkeypatch, db):
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_ID", "wx-test")
    monkeypatch.setenv("WECHAT_MINIPROGRAM_APP_SECRET", "从微信公众平台获取的真实AppSecret")

    with pytest.raises(Exception) as error:
        await miniprogram_service.login_with_wechat(db, "code-1")

    assert getattr(error.value, "status_code", None) == 503
    assert "AppSecret" in getattr(error.value, "detail", "")


async def test_account_login_accepts_existing_uid_or_phone_and_resets_failures(db, monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-with-32-bytes-minimum")
    monkeypatch.setenv("YUXI_INSTANCE_ID", "unit-test")
    user = User(
        username="职引用户",
        uid="zhiyin-001",
        phone_number="13800000000",
        password_hash=AuthUtils.hash_password("correct-password"),
        role="user",
    )
    db.add(user)
    await db.commit()

    with pytest.raises(HTTPException, match="账号或密码错误"):
        await miniprogram_service.login_with_account(db, "zhiyin-001", "wrong-password")
    by_phone = await miniprogram_service.login_with_account(db, "13800000000", "correct-password")
    by_uid = await miniprogram_service.login_with_account(db, "zhiyin-001", "correct-password")

    assert by_phone["access_token"]
    assert by_phone["user"]["uid"] == "zhiyin-001"
    assert by_uid["user"]["id"] == by_phone["user"]["id"]
    assert user.login_failed_count == 0


async def test_account_login_locks_after_repeated_password_failures(db):
    user = User(
        username="锁定测试用户",
        uid="locked-user",
        password_hash=AuthUtils.hash_password("correct-password"),
        role="user",
    )
    db.add(user)
    await db.commit()

    for _ in range(4):
        with pytest.raises(HTTPException) as error:
            await miniprogram_service.login_with_account(db, "locked-user", "wrong-password")
        assert error.value.status_code == 401

    with pytest.raises(HTTPException, match="账号已锁定") as locked:
        await miniprogram_service.login_with_account(db, "locked-user", "wrong-password")
    assert locked.value.status_code == 423


@pytest.mark.parametrize(
    ("errcode", "status_code", "message"),
    [
        (40029, 401, "重新点击登录"),
        (40125, 503, "AppSecret"),
        (40163, 401, "已被使用"),
        (45011, 429, "频繁"),
    ],
)
async def test_exchange_code_maps_wechat_errors(monkeypatch, errcode, status_code, message):
    class _ErrorResponse(_WechatResponse):
        def json(self):
            return {"errcode": errcode, "errmsg": "wechat error"}

    class _ErrorClient(_WechatClient):
        async def get(self, *_args, **_kwargs):
            return _ErrorResponse()

    monkeypatch.setattr(miniprogram_service.httpx, "AsyncClient", _ErrorClient)

    with pytest.raises(Exception) as error:
        await miniprogram_service._exchange_code("new-code", "wx-test", "secret-test")

    assert getattr(error.value, "status_code", None) == status_code
    assert message in getattr(error.value, "detail", "")
