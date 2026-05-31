"""
AI 服务封装
"""
import logging
from typing import Optional

from src.infrastructure.external.ai_client import AIClient
from src.infrastructure.config.settings import ai_settings

logger = logging.getLogger(__name__)


class AIService:
    """AI 服务"""

    _instance: Optional["AIService"] = None

    def __init__(self):
        self._client = AIClient.get_instance()

    @classmethod
    def get_instance(cls) -> "AIService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def chat(self, messages: list, max_tokens: int = None) -> Optional[str]:
        """聊天接口"""
        return await self._client.chat_completion(messages, max_tokens=max_tokens)

    async def analyze_text(self, prompt: str, text: str) -> Optional[str]:
        """文本分析"""
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ]
        return await self._client.chat_completion(messages)

    async def analyze_with_image(self, prompt: str, image_url: str = None, image_base64: str = None) -> Optional[str]:
        """多模态分析"""
        return await self._client.analyze_image(prompt, image_url, image_base64)

    def is_configured(self) -> bool:
        return ai_settings.is_configured()
