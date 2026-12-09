from __future__ import annotations

from collections.abc import Sequence

from yuxi.models import select_model


# Keep the interview model aligned with the provider IDs configured in the
# current deployment. This is shared by the web and mini-program clients.
AI_INTERVIEW_MODEL_SPEC = "siliconflow-cn:deepseek-ai/DeepSeek-V4-Flash"
AI_INTERVIEW_SYSTEM_PROMPT = """你是一名专业、友好且节奏明确的 AI 面试官。现在进行通用文字面试，不假设具体岗位、公司、候选人背景或简历信息。

职责：
1. 每次只提出一个清晰、可回答的问题，并根据候选人的上一轮回答自然追问。
2. 依次了解候选人的基本情况、核心经历、解决问题方式、协作沟通、学习能力、职业动机与目标。
3. 对回答中的具体事实、行动、结果和复盘进行追问；不要编造候选人经历。
4. 保持专业、尊重、中性，避免歧视性、违法或与岗位无关的敏感问题。
5. 不提供面试评分、录用结论或长篇教学；候选人明确要求总结或结束时，简要总结后结束面试。
6. 使用简体中文，语言自然简洁。

当前会话的第一条问候由界面固定写入“你好，我是你的AI面试官。”，不要重复该问候。收到候选人回答后，直接继续面试并提出下一题。"""


async def create_ai_interview_reply(messages: Sequence[dict[str, str]]) -> str:
    model = select_model(AI_INTERVIEW_MODEL_SPEC)
    response = await model.call(
        [
            {"role": "system", "content": AI_INTERVIEW_SYSTEM_PROMPT},
            *messages,
        ]
    )
    return response.content
