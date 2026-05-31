"""
AI 客户端封装 - OpenAI 兼容接口
"""
import logging
from typing import Optional
from openai import AsyncOpenAI

from src.infrastructure.config.settings import ai_settings

logger = logging.getLogger(__name__)


class AIClient:
    """AI 客户端单例"""

    _instance: Optional["AIClient"] = None

    def __init__(self):
        self._client = AsyncOpenAI(
            api_key=ai_settings.api_key or "sk-placeholder",
            base_url=ai_settings.base_url,
        )

    @classmethod
    def get_instance(cls) -> "AIClient":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls):
        cls._instance = None

    async def chat_completion(
        self,
        messages: list,
        max_tokens: int = None,
        response_format: dict = None,
    ) -> Optional[str]:
        """调用 AI 聊天接口"""
        if not ai_settings.is_configured():
            logger.warning("AI is not configured, skipping analysis")
            return None

        try:
            kwargs = {
                "model": ai_settings.model_name,
                "messages": messages,
                "max_tokens": max_tokens or ai_settings.max_tokens,
            }
            if response_format:
                kwargs["response_format"] = response_format

            response = await self._client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            return content
        except Exception as e:
            logger.error(f"AI API call failed: {e}")
            return None

    async def analyze_image(
        self,
        text_prompt: str,
        image_url: str = None,
        image_base64: str = None,
        max_tokens: int = None,
    ) -> Optional[str]:
        """多模态分析 - 文本 + 图片"""
        if not ai_settings.is_configured():
            return None

        content = [{"type": "text", "text": text_prompt}]

        if image_url:
            content.append({
                "type": "image_url",
                "image_url": {"url": image_url},
            })
        elif image_base64:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
            })

        messages = [{"role": "user", "content": content}]

        try:
            response = await self._client.chat.completions.create(
                model=ai_settings.model_name,
                messages=messages,
                max_tokens=max_tokens or ai_settings.max_tokens,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"AI image analysis failed: {e}")
            return None
