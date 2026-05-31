"""
关键词判断引擎 - 非 AI 模式下的规则匹配
"""
import logging
from typing import Optional

from src.domain.models.task import Task

logger = logging.getLogger(__name__)


class KeywordRuleEngine:
    """关键词规则引擎"""

    def evaluate(self, house: dict, keyword_rules: str) -> dict:
        """根据关键词规则评估房源"""
        result = {
            "is_recommended": False,
            "keyword_hit_count": 0,
            "analysis_source": "keyword",
            "summary": "",
        }

        if not keyword_rules:
            return result

        rules = self._parse_rules(keyword_rules)
        if not rules:
            return result

        # 组合所有文本
        text_fields = [
            house.get("title", ""),
            house.get("community", ""),
            house.get("district", ""),
            house.get("rooms", ""),
            house.get("orientation", ""),
            house.get("decoration", ""),
            house.get("tags", ""),
        ]
        full_text = " ".join(filter(None, text_fields)).lower()

        hit_count = 0
        hit_keywords = []

        for keyword in rules["positive"]:
            if keyword.lower() in full_text:
                hit_count += 1
                hit_keywords.append(keyword)

        for keyword in rules["negative"]:
            if keyword.lower() in full_text:
                result["is_recommended"] = False
                result["summary"] = f"排除关键词命中: {keyword}"
                return result

        result["keyword_hit_count"] = hit_count

        # 如果正面关键词命中数 >= 阈值，推荐
        if hit_count >= rules.get("threshold", 1):
            result["is_recommended"] = True
            result["summary"] = f"关键词命中: {', '.join(hit_keywords)}"

        return result

    def _parse_rules(self, rules_text: str) -> dict:
        """解析关键词规则
        
        格式示例:
        +地铁;+学区;+精装;-顶楼;threshold=2
        
        + 开头为正面关键词（命中越多越好）
        - 开头为排除关键词（命中则直接排除）
        threshold=N 为推荐阈值
        """
        positive = []
        negative = []
        threshold = 1

        for rule in rules_text.split(";"):
            rule = rule.strip()
            if not rule:
                continue

            if rule.startswith("+"):
                positive.append(rule[1:].strip())
            elif rule.startswith("-"):
                negative.append(rule[1:].strip())
            elif rule.startswith("threshold="):
                try:
                    threshold = int(rule.split("=")[1])
                except ValueError:
                    pass

        return {
            "positive": positive,
            "negative": negative,
            "threshold": threshold,
        }
