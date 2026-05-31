"""
房源分析分发器 - 并发控制
"""
import asyncio
import logging
from typing import List

from src.ai_handler import AIHandler
from src.keyword_rule_engine import KeywordRuleEngine
from src.domain.models.task import Task

logger = logging.getLogger(__name__)

MAX_CONCURRENT_ANALYSIS = 3


class HouseAnalysisDispatcher:
    """房源分析分发器"""

    def __init__(self):
        self._ai_handler = AIHandler()
        self._keyword_engine = KeywordRuleEngine()
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENT_ANALYSIS)

    async def analyze_batch(self, houses: List[dict], task: Task) -> List[dict]:
        """批量分析房源"""
        results = []
        tasks = []

        for house in houses:
            tasks.append(self._analyze_one(house, task))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        final = []
        for r in results:
            if isinstance(r, Exception):
                logger.error(f"Analysis failed: {r}")
                final.append(None)
            else:
                final.append(r)

        return final

    async def _analyze_one(self, house: dict, task: Task) -> dict:
        """分析单个房源"""
        async with self._semaphore:
            result = {}

            # 关键词规则分析
            if task.decision_mode in ("keyword", "both"):
                kw_result = self._keyword_engine.evaluate(house, task.keyword_rules)
                result.update(kw_result)
                result["analysis_source"] = "keyword"

            # AI 分析
            if task.decision_mode in ("ai", "both"):
                ai_result = await self._ai_handler.analyze_house(house, task)
                if ai_result:
                    if task.decision_mode == "both":
                        result["is_recommended"] = result.get("is_recommended", False) or ai_result.get("is_recommended", False)
                    else:
                        result.update(ai_result)
                    result["analysis_source"] = "ai"

            return result
