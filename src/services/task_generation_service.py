"""
AI 任务生成服务
"""
import json
import logging
from typing import Optional

from src.services.ai_service import AIService
from src.domain.models.task_generation import TaskGenerationResult

logger = logging.getLogger(__name__)

TASK_GENERATION_PROMPT = """你是一个房产监控任务配置助手。根据用户的自然语言描述，生成贝壳房源监控任务的配置参数。

请严格按照以下 JSON 格式输出：
{
    "task_name": "任务名称（简短描述）",
    "keyword": "搜索关键词",
    "city_code": "城市编码（如 bj/sh/gz/sz/cd/hz/wuhan/nanjing/tianjin/chongqing）",
    "district_code": "区域编码（如 haidian/pudong 等，留空表示不限）",
    "min_price": 最低价格（万元，null表示不限）,
    "max_price": 最高价格（万元，null表示不限）,
    "min_area": 最小面积（平方米，null表示不限）,
    "max_area": 最大面积（平方米，null表示不限）,
    "rooms": "户型（如 2室1厅，留空表示不限）",
    "floor_type": "楼层偏好（低/中/高，留空表示不限）",
    "orientation": "朝向（南/北/东/西，留空表示不限）",
    "decoration": "装修（毛坯/简装/精装/豪装，留空表示不限）",
    "house_type": "房源类型（ershoufang/xinfang/zufang）",
    "cron": "Cron表达式（默认 0 */2 * * *）",
    "confidence": 0.9
}

用户描述："""


class TaskGenerationService:
    """AI 任务生成服务"""

    def __init__(self):
        self._ai = AIService.get_instance()

    async def generate_task(self, description: str) -> Optional[TaskGenerationResult]:
        """根据自然语言描述生成任务配置"""
        if not self._ai.is_configured():
            return None

        try:
            response = await self._ai.chat(
                messages=[
                    {"role": "system", "content": TASK_GENERATION_PROMPT},
                    {"role": "user", "content": description},
                ],
                max_tokens=512,
            )

            if not response:
                return None

            # 解析 JSON
            from src.services.ai_response_parser import parse_ai_response
            data = parse_ai_response(response)
            if not data:
                return None

            return TaskGenerationResult(
                task_name=data.get("task_name", "未命名任务"),
                keyword=data.get("keyword", ""),
                city_code=data.get("city_code", "bj"),
                district_code=data.get("district_code", ""),
                min_price=data.get("min_price"),
                max_price=data.get("max_price"),
                min_area=data.get("min_area"),
                max_area=data.get("max_area"),
                rooms=data.get("rooms", ""),
                floor_type=data.get("floor_type", ""),
                orientation=data.get("orientation", ""),
                decoration=data.get("decoration", ""),
                house_type=data.get("house_type", "ershoufang"),
                cron=data.get("cron", "0 */2 * * *"),
                confidence=data.get("confidence", 0.0),
            )

        except Exception as e:
            logger.error(f"Task generation failed: {e}")
            return None
