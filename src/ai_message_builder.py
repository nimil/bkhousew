"""
AI 消息构建器 - 组装房源信息 + Prompt
"""
import os
import logging
from typing import List

from src.domain.models.task import Task
from src.infrastructure.persistence.storage_names import get_prompts_dir

logger = logging.getLogger(__name__)


class AIMessageBuilder:
    """AI 消息构建器"""

    def __init__(self):
        self._prompt_cache = {}

    def build_messages(self, house: dict, task: Task) -> List[dict]:
        """构建 AI 请求消息"""
        # 加载 Prompt
        base_prompt = self._load_prompt(task.ai_prompt_base_file)
        criteria_prompt = self._load_prompt(task.ai_prompt_criteria_file)

        # 组合系统 Prompt
        system_prompt = base_prompt
        if criteria_prompt:
            system_prompt += "\n\n" + criteria_prompt

        # 构建用户消息 - 房源信息
        house_info = self._format_house_info(house)
        user_message = f"请分析以下房源信息：\n\n{house_info}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        # 如果需要图片分析
        if task.analyze_images and house.get("image_url"):
            messages[-1]["content"] = [
                {"type": "text", "text": user_message},
                {"type": "image_url", "image_url": {"url": house["image_url"]}},
            ]

        return messages

    def _format_house_info(self, house: dict) -> str:
        """格式化房源信息"""
        parts = []

        field_map = {
            "title": "标题",
            "price_display": "价格",
            "unit_price_display": "单价",
            "area": "面积(㎡)",
            "rooms": "户型",
            "floor": "楼层",
            "orientation": "朝向",
            "decoration": "装修",
            "house_type": "房源类型",
            "building_age": "楼龄",
            "community": "小区",
            "district": "区域",
            "address": "地址",
        }

        for key, label in field_map.items():
            value = house.get(key, "")
            if value:
                parts.append(f"- {label}：{value}")

        return "\n".join(parts)

    def _load_prompt(self, filename: str) -> str:
        """加载 Prompt 文件"""
        if filename in self._prompt_cache:
            return self._prompt_cache[filename]

        # 先从文件系统加载
        filepath = os.path.join(get_prompts_dir(), filename)
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
                self._prompt_cache[filename] = content
                return content

        # 再从数据库加载
        try:
            from src.infrastructure.persistence.sqlite_connection import get_connection
            conn = get_connection()
            row = conn.execute(
                "SELECT content FROM prompts WHERE name = ?", (filename,)
            ).fetchone()
            if row:
                self._prompt_cache[filename] = row[0]
                return row[0]
        except Exception:
            pass

        logger.warning(f"Prompt file not found: {filename}")
        return ""
