import pytest

from yuxi.services.ai_interview_service import (
    AI_INTERVIEW_MODEL_SPEC,
    AI_INTERVIEW_SYSTEM_PROMPT,
    create_ai_interview_reply,
)


@pytest.mark.asyncio
async def test_ai_interview_uses_fixed_model_and_system_prompt(monkeypatch):
    captured = {}

    class FakeModel:
        async def call(self, messages):
            captured['messages'] = messages
            return type('Response', (), {'content': '请介绍一下你自己。'})()

    def fake_select_model(model_spec):
        captured['model_spec'] = model_spec
        return FakeModel()

    monkeypatch.setattr('yuxi.services.ai_interview_service.select_model', fake_select_model)
    history = [
        {'role': 'assistant', 'content': '你好，我是你的AI面试官。'},
        {'role': 'user', 'content': '我准备好了。'},
    ]

    response = await create_ai_interview_reply(history)

    assert response == '请介绍一下你自己。'
    assert captured['model_spec'] == AI_INTERVIEW_MODEL_SPEC
    assert captured['messages'] == [
        {'role': 'system', 'content': AI_INTERVIEW_SYSTEM_PROMPT},
        *history,
    ]
