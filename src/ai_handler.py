"""
AI 分析处理器 - 调用 AI 模型分析房源价值
"""
import logging
from typing import Optional

from src.domain.models.task import Task
from src.services.ai_service import AIService
from src.services.ai_response_parser import parse_ai_response
from src.ai_message_builder import AIMessageBuilder
from src.infrastructure.config.settings import ai_settings

logger = logging.getLogger(__name__)


class AIHandler:
    """AI 房源分析处理器"""

    def __init__(self):
        self._ai = AIService.get_instance()
        self._message_builder = AIMessageBuilder()

    async def analyze_house(self, house: dict, task: Task) -> Optional[dict]:
        """分析单个房源"""
        if not self._ai.is_configured():
            logger.debug("AI not configured, skipping analysis")
            return None

        if ai_settings.skip_analysis:
            return None

        try:
            # 构建 AI 请求
            messages = self._message_builder.build_messages(house, task)

            # 调用 AI
            response = await self._ai.chat(messages, max_tokens=ai_settings.max_tokens)

            if not response:
                return None

            # 解析响应
            result = parse_ai_response(response)
            if result:
                result["analysis_source"] = "ai"
                return result

            return None

        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            return None
