from __future__ import annotations

import json
from types import SimpleNamespace

import aiohttp
import pytest

from yuxi.services import ai_interview_realtime_service as realtime


class FakeWebSocket:
    def __init__(self) -> None:
        self.sent: list[dict] = []

    async def send_json(self, payload: dict) -> None:
        self.sent.append(payload)


@pytest.mark.asyncio
async def test_livetalking_offer_uses_standard_payload(monkeypatch: pytest.MonkeyPatch):
    client = realtime.LiveTalkingClient()

    async def fake_post(path: str, payload: dict):
        assert path == "/offer"
        assert payload == {"sdp": "offer-sdp", "type": "offer", "avatar": "mhr"}
        return {"sdp": "answer-sdp", "type": "answer", "sessionid": "live-1"}

    monkeypatch.setattr(client, "_post", fake_post)

    assert await client.offer("offer-sdp", "offer") == {
        "sdp": "answer-sdp",
        "type": "answer",
        "sessionid": "live-1",
    }


@pytest.mark.asyncio
async def test_livetalking_human_uses_echo_payload(monkeypatch: pytest.MonkeyPatch):
    client = realtime.LiveTalkingClient()

    async def fake_post(path: str, payload: dict):
        assert path == "/human"
        assert payload == {
            "sessionid": "live-1",
            "text": "请介绍一下自己",
            "type": "echo",
            "interrupt": False,
        }
        return {}

    monkeypatch.setattr(client, "_post", fake_post)

    assert await client.human("live-1", "请介绍一下自己") == {}


@pytest.mark.asyncio
async def test_funasr_rejects_non_pcm16_bytes():
    client = realtime.FunASRClient()
    with pytest.raises(realtime.FunASRError, match="PCM16"):
        await client.send_audio(b"odd")


@pytest.mark.asyncio
async def test_funasr_accepts_offline_mode_as_final_transcript():
    client = realtime.FunASRClient()

    class FakeFunASRSocket:
        closed = False

        async def send_json(self, payload: dict):
            assert payload == {"is_speaking": False}

        async def receive(self):
            return SimpleNamespace(
                type=aiohttp.WSMsgType.TEXT,
                data='{"is_final": false, "mode": "offline", "text": "你好"}',
            )

    client._socket = FakeFunASRSocket()

    assert await client.finish() == "你好"


@pytest.mark.asyncio
async def test_realtime_session_returns_transcript_and_drives_avatar(monkeypatch: pytest.MonkeyPatch):
    websocket = FakeWebSocket()
    session = realtime.RealtimeInterviewSession(websocket, user_uid="user-1")
    session.live_talking_sessionid = "live-1"

    calls: list[tuple[str, str]] = []

    async def fake_reply(messages):
        assert messages[-1] == {"role": "user", "content": "我的回答"}
        return "下一题是什么？"

    class FakeLiveTalking:
        async def human(self, sessionid: str, text: str, *, interrupt: bool = False):
            calls.append((sessionid, text))
            return {}

    monkeypatch.setattr(realtime, "create_ai_interview_reply", fake_reply)
    session.live_talking = FakeLiveTalking()

    await session.reply("我的回答")

    assert calls == [("live-1", "下一题是什么？")]
    assert websocket.sent == [
        {"type": "assistant", "text": "下一题是什么？"},
        {"type": "state", "value": "idle"},
    ]


@pytest.mark.asyncio
async def test_realtime_auth_rejects_invalid_token(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr("yuxi.utils.auth_utils.AuthUtils.verify_access_token", lambda _token: (_ for _ in ()).throw(ValueError()))

    async def lookup_user(_user_id: int):
        return SimpleNamespace(uid="user-1")

    assert await realtime.authenticate_realtime_token("bad-token", lookup_user) is None

from server.routers import chat_router


class SequencedWebSocket:
    """Fake starlette WebSocket that replays a fixed message sequence."""

    def __init__(self, messages: list[dict]) -> None:
        self.messages = list(messages)
        self.sent: list[dict] = []
        self.closed = False

    async def accept(self) -> None:
        pass

    async def receive_json(self):
        return {"type": "auth", "token": "test-token"}

    async def receive(self) -> dict:
        if not self.messages:
            return {"type": "websocket.disconnect"}
        return self.messages.pop(0)

    async def send_json(self, payload: dict) -> None:
        self.sent.append(payload)

    async def close(self, code: int = 1000, reason: str | None = None) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_realtime_loop_survives_message_errors(monkeypatch: pytest.MonkeyPatch):
    """FunASR connect failure must not tear down the session; later messages still process."""
    async def fake_reply(messages):
        return "答复"

    async def fake_connect(self):
        raise realtime.FunASRError("FunASR 连接失败")

    monkeypatch.setattr(realtime.FunASRClient, "connect", fake_connect)
    monkeypatch.setattr(realtime, "create_ai_interview_reply", fake_reply)
    monkeypatch.setattr(
        "yuxi.utils.auth_utils.AuthUtils.verify_access_token",
        lambda _token: {"sub": "1"},
    )

    ws = SequencedWebSocket([
        {"type": "websocket.receive", "text": json.dumps({"type": "audio_start"})},
        {"type": "websocket.receive", "text": json.dumps({"type": "text", "text": "你好"})},
    ])

    async def lookup_user(user_id):
        assert user_id == 1
        return SimpleNamespace(uid="user-1", is_deleted=False)

    await realtime.run_realtime_session(ws, lookup_user)

    # 错误被报给客户端，但会话没有被拆除
    assert {"type": "error", "message": "FunASR 连接失败"} in ws.sent
    assert ws.closed is False
    # 错误之后的消息仍被正常处理
    assert {"type": "assistant", "text": "答复"} in ws.sent


@pytest.mark.asyncio
async def test_offer_sends_greeting_before_marking_session_ready():
    websocket = FakeWebSocket()
    session = realtime.RealtimeInterviewSession(websocket, user_uid="user-1")
    calls: list[tuple[str, str]] = []

    class FakeLiveTalking:
        async def offer(self, sdp: str, offer_type: str):
            assert (sdp, offer_type) == ("offer-sdp", "offer")
            return {"sdp": "answer-sdp", "type": "answer", "sessionid": "live-1"}

        async def human(self, sessionid: str, text: str, *, interrupt: bool = False):
            calls.append((sessionid, text))
            return {}

    session.live_talking = FakeLiveTalking()

    await session.handle_offer({"sdp": "offer-sdp", "sdp_type": "offer"})

    assert session.live_talking_sessionid == "live-1"
    assert calls == [("live-1", "你好，我是你的AI面试官。")]
    assert websocket.sent == [
        {"type": "webrtc_answer", "sdp": "answer-sdp", "sdp_type": "answer"},
        {"type": "ready"},
    ]


@pytest.mark.asyncio
async def test_realtime_router_uses_postgres_session_for_authenticated_user(monkeypatch: pytest.MonkeyPatch):
    user = SimpleNamespace(id=1, uid="user-1", is_deleted=False)

    class FakeResult:
        def scalar_one_or_none(self):
            return user

    class FakeDatabaseSession:
        async def execute(self, _statement):
            return FakeResult()

    class FakeSessionContext:
        async def __aenter__(self):
            return FakeDatabaseSession()

        async def __aexit__(self, *_args):
            return False

    class FakePostgresManager:
        def get_async_session_context(self):
            return FakeSessionContext()

    async def fake_run(_websocket, lookup_user):
        assert await lookup_user(1) is user

    monkeypatch.setattr(chat_router, "pg_manager", FakePostgresManager())
    monkeypatch.setattr(chat_router, "run_realtime_session", fake_run)

    await chat_router.ai_interview_realtime(object())
