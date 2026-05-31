"""
AI API 兼容层 - 处理不同 AI 提供商的请求格式差异
"""
import json
import logging
from typing import Optional

from src.infrastructure.external.ai_client import AIClient

logger = logging.getLogger(__name__)


def build_ai_request(
    prompt: str,
    content: str,
    image_url: str = None,
    response_format: dict = None,
) -> dict:
    """构建 AI 请求"""
    messages = []

    if prompt:
        messages.append({"role": "system", "content": prompt})

    user_content = []
    user_content.append({"type": "text", "text": content})

    if image_url:
        user_content.append({
            "type": "image_url",
            "image_url": {"url": image_url},
        })

    messages.append({"role": "user", "content": user_content if image_url else content})

    request = {"messages": messages}
    if response_format:
        request["response_format"] = response_format

    return request


async def call_ai(request: dict, max_tokens: int = None) -> Optional[str]:
    """调用 AI API"""
    client = AIClient.get_instance()
    return await client.chat_completion(
        messages=request.get("messages", []),
        max_tokens=max_tokens,
        response_format=request.get("response_format"),
    )
