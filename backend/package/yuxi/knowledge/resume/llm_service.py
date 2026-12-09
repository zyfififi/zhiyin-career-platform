# =============================================================================
# 本模块源自 SmartResume 的 LLMClient，已适配 Yuxi 模型调用体系。
# 使用 Yuxi 的 select_model + LangChainChatAdapter 进行 LLM 调用。
# =============================================================================

import json
import os
import asyncio
from typing import Dict, Any, List

import json_repair
from yuxi.models.chat import select_model
from yuxi.models.providers.cache import model_cache
from yuxi.config import config as yuxi_config
from yuxi.utils import logger

from .prompts import get_prompts


def _resolve_model_spec(model_spec: str | None) -> str:
    """解析模型 spec：优先用传入值，否则用环境变量，最后回退到 Yuxi 默认模型。"""
    if model_spec:
        return model_spec
    env_spec = os.getenv("RESUME_MODEL_SPEC")
    if env_spec:
        return env_spec
    return yuxi_config.default_model


def _model_key_usable(model_spec: str) -> bool:
    """Avoid sending malformed provider keys through HTTP header encoding."""
    info = model_cache.get_model_info(model_spec)
    if info is None:
        return True
    if info.api_key and not info.api_key.isascii():
        logger.warning("模型密钥包含非 ASCII 字符，简历解析将使用本地规则兜底: {}", model_spec)
        return False
    return True


async def _call_single_type(
    model_spec: str,
    prompt_key: str,
    text_content: str,
    max_retries: int = 2,
) -> Dict[str, Any]:
    """调用 LLM 提取单类信息"""
    try:
        model = select_model(model_spec=model_spec)
    except Exception as e:
        logger.error(f"模型加载失败 [{prompt_key}]: {e}")
        raise RuntimeError(f"LLM model load failed [{prompt_key}]: {e}") from e

    system_prompt = get_prompts()[prompt_key]
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": [{"type": "text", "text": text_content}]},
    ]

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            response = await model.call(messages, stream=False)
            content = response.content
            content = content.replace('\\"', '"')

            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            if json_start != -1 and json_end > json_start:
                content = content[json_start:json_end]
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    content = content.replace("'", '"')
                    content = content.replace('True', 'true')
                    content = content.replace('False', 'false')
                    content = content.replace('None', 'null')
                    return json_repair.loads(content)
            raise RuntimeError(f"LLM call failed [{prompt_key}]: {e}") from e
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                continue
            logger.error(f"LLM 调用失败 [{prompt_key}]: {e}")
            raise RuntimeError(f"LLM call failed [{prompt_key}]: {e}") from e

    return {}


async def call_resume_llm(
    text_content: str,
    extract_types: List[str],
    model_spec: str | None = None,
) -> Dict[str, Any]:
    """
    使用 Yuxi 模型体系调用 LLM 进行结构化提取。
    """
    resolved_spec = _resolve_model_spec(model_spec)
    logger.info(f"简历解析使用模型: {resolved_spec}, 提取类型: {extract_types}")

    if not _model_key_usable(resolved_spec):
        return {}

    results = await asyncio.gather(*[
        _call_single_type(resolved_spec, prompt_key, text_content)
        for prompt_key in extract_types
    ])

    combined: Dict[str, Any] = {}
    for r in results:
        combined.update(r)
    return combined
