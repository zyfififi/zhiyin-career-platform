from __future__ import annotations

import importlib
from types import SimpleNamespace

import pytest

chat_router_module = importlib.import_module('server.routers.chat_router')


def test_ai_interview_declares_required_user_dependency():
    route = next(route for route in chat_router_module.chat.routes if route.path == '/chat/ai-interview')

    assert any(dependency.call.__name__ == 'get_required_user' for dependency in route.dependant.dependencies)


@pytest.mark.asyncio
async def test_ai_interview_returns_model_reply(monkeypatch: pytest.MonkeyPatch):
    captured: dict[str, object] = {}

    async def fake_create_ai_interview_reply(messages):
        captured['messages'] = messages
        return 'Next question'

    monkeypatch.setattr(chat_router_module, 'create_ai_interview_reply', fake_create_ai_interview_reply)
    messages = [
        {'role': 'assistant', 'content': 'Greeting'},
        {'role': 'user', 'content': 'Ready'},
    ]

    response = await chat_router_module.ai_interview(
        chat_router_module.AiInterviewRequest(messages=messages),
        SimpleNamespace(uid='user-1'),
    )

    assert response == {'response': 'Next question'}
    assert captured['messages'] == messages


def test_ai_interview_rejects_non_user_final_message():
    with pytest.raises(ValueError):
        chat_router_module.AiInterviewRequest(messages=[{'role': 'assistant', 'content': 'Greeting'}])