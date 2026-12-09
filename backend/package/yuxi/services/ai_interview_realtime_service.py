from __future__ import annotations

import asyncio
import json
import os
from collections.abc import Awaitable, Callable
from typing import Any

import aiohttp
from fastapi import WebSocket

from yuxi.services.ai_interview_service import create_ai_interview_reply
from yuxi.utils import logger


DEFAULT_LIVETALKING_BASE_URL = "http://117.50.179.157:8010"
DEFAULT_LIVETALKING_AVATAR = "mhr"
DEFAULT_FUNASR_WS_URL = "wss://funasr:10095"
FUNASR_RECEIVE_TIMEOUT_SECONDS = 20


class LiveTalkingError(RuntimeError):
    pass


class LiveTalkingClient:
    def __init__(self, base_url: str | None = None, *, timeout_seconds: float = 20) -> None:
        self.base_url = (base_url or os.getenv("LIVETALKING_BASE_URL", DEFAULT_LIVETALKING_BASE_URL)).rstrip("/")
        self.timeout = aiohttp.ClientTimeout(total=timeout_seconds)
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> LiveTalkingClient:
        self._session = aiohttp.ClientSession(timeout=self.timeout)
        return self

    async def __aexit__(self, *_exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        if self._session is not None:
            await self._session.close()
            self._session = None

    async def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=self.timeout)
        try:
            async with self._session.post(f"{self.base_url}{path}", json=payload) as response:
                body = await response.text()
                if response.status >= 400:
                    raise LiveTalkingError(f"LiveTalking {path} returned HTTP {response.status}")
                try:
                    data = json.loads(body)
                except json.JSONDecodeError as exc:
                    raise LiveTalkingError(f"LiveTalking {path} returned invalid JSON") from exc
                if not isinstance(data, dict):
                    raise LiveTalkingError(f"LiveTalking {path} returned an invalid response")
                if data.get("code") not in (None, 0, 200):
                    raise LiveTalkingError(f"LiveTalking {path} returned business error {data['code']}")
                return data
        except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
            raise LiveTalkingError(f"LiveTalking {path} is unavailable") from exc

    async def offer(self, sdp: str, offer_type: str) -> dict[str, Any]:
        data = await self._post("/offer", {"sdp": sdp, "type": offer_type, "avatar": DEFAULT_LIVETALKING_AVATAR})
        if not isinstance(data.get("sdp"), str) or not isinstance(data.get("type"), str):
            raise LiveTalkingError("LiveTalking returned an invalid WebRTC answer")
        if not data.get("sessionid"):
            raise LiveTalkingError("LiveTalking did not return a sessionid")
        return data

    async def human(self, sessionid: str, text: str, *, interrupt: bool = False) -> dict[str, Any]:
        return await self._post(
            "/human",
            {"sessionid": sessionid, "text": text, "type": "echo", "interrupt": interrupt},
        )

    async def interrupt(self, sessionid: str) -> dict[str, Any]:
        return await self._post("/interrupt_talk", {"sessionid": sessionid})


class FunASRError(RuntimeError):
    pass


class FunASRClient:
    def __init__(self, url: str | None = None, *, timeout_seconds: float = FUNASR_RECEIVE_TIMEOUT_SECONDS) -> None:
        # funasr 镜像的 wss-server 只支持 TLS（wss://），这里把配置里的
        # ws:// 归一化为 wss://，连接时跳过自签名证书校验（见 connect）。
        self.url = (url or os.getenv("FUNASR_WS_URL", DEFAULT_FUNASR_WS_URL)).replace("ws://", "wss://", 1)
        self.timeout_seconds = timeout_seconds
        self._session: aiohttp.ClientSession | None = None
        self._socket: aiohttp.ClientWebSocketResponse | None = None

    async def connect(self) -> None:
        self._session = aiohttp.ClientSession()
        try:
            self._socket = await self._session.ws_connect(self.url, ssl=False)
            await self._socket.send_json(
                {
                    "mode": "2pass",
                    "wav_name": "ai-interview",
                    "is_speaking": True,
                    "chunk_size": [5, 10, 5],
                    "chunk_interval": 10,
                    "encoder_chunk_look_back": 4,
                    "decoder_chunk_look_back": 1,
                    "audio_fs": 16000,
                }
            )
        except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
            await self.close()
            raise FunASRError("FunASR 连接失败") from exc

    async def send_audio(self, pcm16: bytes) -> None:
        if not pcm16 or len(pcm16) % 2:
            raise FunASRError("音频必须是非空 PCM16 字节流")
        if self._socket is None or self._socket.closed:
            raise FunASRError("FunASR 连接不可用")
        await self._socket.send_bytes(pcm16)

    async def finish(self) -> str:
        if self._socket is None or self._socket.closed:
            raise FunASRError("FunASR 连接不可用")
        await self._socket.send_json({"is_speaking": False})
        try:
            while True:
                message = await asyncio.wait_for(self._socket.receive(), self.timeout_seconds)
                if message.type == aiohttp.WSMsgType.TEXT:
                    payload = json.loads(message.data)
                    if not isinstance(payload, dict):
                        continue
                    text = payload.get("text") or payload.get("sentence") or ""
                    mode = str(payload.get("mode", ""))
                    if text and (
                        mode in {"offline", "final"}
                        or "final" in mode
                        or payload.get("is_final")
                        or payload.get("is_speaking") is False
                    ):
                        return str(text).strip()
                elif message.type in {aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR}:
                    raise FunASRError("FunASR 连接已关闭")
        except (aiohttp.ClientError, asyncio.TimeoutError, json.JSONDecodeError) as exc:
            raise FunASRError("FunASR 识别超时或响应无效") from exc

    async def close(self) -> None:
        if self._socket is not None and not self._socket.closed:
            await self._socket.close()
        if self._session is not None:
            await self._session.close()
        self._socket = None
        self._session = None


class RealtimeInterviewSession:
    def __init__(self, websocket: WebSocket, *, user_uid: str) -> None:
        self.websocket = websocket
        self.user_uid = user_uid
        self.messages: list[dict[str, str]] = [
            {"role": "assistant", "content": "你好，我是你的AI面试官。"}
        ]
        self.live_talking_sessionid: str | None = None
        self.live_talking: LiveTalkingClient | None = None
        self.funasr: FunASRClient | None = None
        self.audio_active = False
        self.closed = False
        self.response_lock = asyncio.Lock()

    async def send(self, payload: dict[str, Any]) -> None:
        if not self.closed:
            await self.websocket.send_json(payload)

    async def handle_offer(self, payload: dict[str, Any]) -> None:
        sdp = payload.get("sdp")
        offer_type = payload.get("sdp_type")
        if not isinstance(sdp, str) or not sdp.strip() or offer_type != "offer":
            raise ValueError("无效的 WebRTC offer")
        if self.live_talking is None:
            self.live_talking = LiveTalkingClient()
        answer = await self.live_talking.offer(sdp, offer_type)
        self.live_talking_sessionid = str(answer["sessionid"])
        await self.send({"type": "webrtc_answer", "sdp": answer["sdp"], "sdp_type": answer["type"]})
        await self.live_talking.human(self.live_talking_sessionid, self.messages[0]["content"])
        logger.info("LiveTalking offer completed for realtime AI interview")
        await self.send({"type": "ready"})

    async def start_audio(self) -> None:
        if self.audio_active:
            raise ValueError("当前录音尚未结束")
        self.funasr = FunASRClient()
        try:
            await self.funasr.connect()
        except Exception:
            await self.funasr.close()
            self.funasr = None
            raise
        self.audio_active = True
        await self.send({"type": "state", "value": "recording"})

    async def receive_audio(self, data: bytes) -> None:
        if not self.audio_active or self.funasr is None:
            # 未处于激活录音态（例如 FunASR 连接失败）时静默丢弃音频，
            # 避免每个音频分片都向客户端刷错误，拖垮会话。
            return
        await self.funasr.send_audio(data)

    async def finish_audio(self) -> None:
        if not self.audio_active or self.funasr is None:
            raise ValueError("当前没有录音")
        self.audio_active = False
        funasr = self.funasr
        self.funasr = None
        try:
            transcript = await funasr.finish()
        finally:
            await funasr.close()
        if not transcript:
            await self.send({"type": "state", "value": "idle"})
            await self.send({"type": "error", "code": "EMPTY_TRANSCRIPT", "message": "没有识别到清晰语音，请再试一次"})
            return
        await self.send({"type": "transcript", "text": transcript})
        await self.reply(transcript)

    async def reply(self, text: str) -> None:
        if self.response_lock.locked():
            raise ValueError("上一轮回答仍在处理中")
        async with self.response_lock:
            self.messages.append({"role": "user", "content": text})
            response = await create_ai_interview_reply(self.messages)
            self.messages.append({"role": "assistant", "content": response})
            await self.send({"type": "assistant", "text": response})
            if self.live_talking_sessionid and self.live_talking:
                await self.live_talking.human(self.live_talking_sessionid, response)
            await self.send({"type": "state", "value": "idle"})

    async def handle_text(self, text: str) -> None:
        if not text.strip() or len(text) > 2000:
            raise ValueError("文字内容不能为空且不能超过 2000 个字符")
        # 文字输入和语音转写必须进入同一条面试对话链路。之前这里直接
        # echo 用户输入，页面看似有回复，但实际上没有调用面试模型，也
        # 没有追加 assistant 消息，后续追问因此失去上下文。
        await self.reply(text.strip())

    async def interrupt(self) -> None:
        if self.live_talking_sessionid and self.live_talking:
            await self.live_talking.interrupt(self.live_talking_sessionid)

    async def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        if self.funasr:
            await self.funasr.close()
            self.funasr = None
        if self.live_talking:
            await self.live_talking.close()
            self.live_talking = None


async def authenticate_realtime_token(token: str, user_lookup: Callable[[int], Awaitable[Any]]) -> Any:
    from yuxi.utils.auth_utils import AuthUtils

    try:
        payload = AuthUtils.verify_access_token(token)
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        return None
    return await user_lookup(user_id)


async def run_realtime_session(websocket: WebSocket, user_lookup: Callable[[int], Awaitable[Any]]) -> None:
    await websocket.accept()
    session: RealtimeInterviewSession | None = None
    try:
        first = await asyncio.wait_for(websocket.receive_json(), 10)
        if first.get("type") != "auth" or not isinstance(first.get("token"), str):
            await websocket.close(code=4401, reason="authentication required")
            return
        user = await authenticate_realtime_token(first["token"], user_lookup)
        if user is None or getattr(user, "is_deleted", False):
            await websocket.close(code=4401, reason="invalid token")
            return
        session = RealtimeInterviewSession(websocket, user_uid=str(user.uid))
        await session.send({"type": "state", "value": "authenticated"})
        while True:
            message = await websocket.receive()
            if message.get("type") == "websocket.disconnect":
                break
            # 单条消息处理失败（如 FunASR/LiveTalking 短暂不可用）不应拆除整个会话：
            # 只把错误回报给客户端，循环继续监听后续消息。
            try:
                if message.get("bytes") is not None:
                    await session.receive_audio(message["bytes"])
                    continue
                raw = message.get("text")
                if raw is None:
                    continue
                payload = json.loads(raw)
                event_type = payload.get("type")
                if event_type == "offer":
                    await session.handle_offer(payload)
                elif event_type == "audio_start":
                    await session.start_audio()
                elif event_type == "audio_end":
                    await session.finish_audio()
                elif event_type == "text":
                    await session.handle_text(str(payload.get("text", "")))
                elif event_type == "interrupt":
                    await session.interrupt()
                elif event_type == "close":
                    break
                else:
                    raise ValueError("未知的实时面试消息类型")
            except (ValueError, json.JSONDecodeError, FunASRError, LiveTalkingError, asyncio.TimeoutError) as exc:
                if session:
                    await session.send({"type": "error", "message": str(exc)})
            except Exception:
                logger.exception("Realtime AI interview message handling failed")
                if session:
                    await session.send({"type": "error", "message": "实时面试服务暂时不可用"})
    except (ValueError, json.JSONDecodeError, FunASRError, LiveTalkingError, asyncio.TimeoutError) as exc:
        if session:
            await session.send({"type": "error", "message": str(exc)})
    except Exception:
        logger.exception("Realtime AI interview session failed")
        if session:
            await session.send({"type": "error", "message": "实时面试服务暂时不可用"})
    finally:
        if session:
            await session.close()
