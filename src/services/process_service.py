"""
爬虫进程管理服务 - 启动/停止/状态追踪
"""
import logging
import asyncio
import sys
import traceback
from typing import Optional
from concurrent.futures import ThreadPoolExecutor

from src.domain.models.task import Task
from src.scraper import BeikeScraper
from src.services.result_storage_service import ResultStorageService
from src.services.house_analysis_dispatcher import HouseAnalysisDispatcher
from src.services.notification_service import NotificationService
from src.services.price_history_service import PriceHistoryService
from src.services.task_log_cleanup_service import TaskLogService
from src.utils import generate_run_id

logger = logging.getLogger(__name__)

# 线程池用于在独立线程中运行 Playwright（绕过 uvicorn 事件循环限制）
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="scraper")


def _run_scraper_in_thread(task_dict: dict, run_id: str) -> list:
    """在独立线程中运行 scraper，使用自己的 ProactorEventLoop

    Windows 上 uvicorn 的事件循环不支持 asyncio 子进程，
    所以必须在线程中创建独立的 ProactorEventLoop 来运行 Playwright。
    """
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        scraper = BeikeScraper()
        task = Task(**task_dict)
        return loop.run_until_complete(scraper.scrape(task, run_id))
    finally:
        try:
            loop.run_until_complete(loop.shutdown_asyncgens())
        except Exception:
            pass
        loop.close()


class ProcessService:
    """爬虫进程管理"""

    _instance: Optional["ProcessService"] = None

    def __init__(self):
        self._running_tasks: dict = {}  # task_id -> run_id
        self._storage = ResultStorageService()
        self._analyzer = HouseAnalysisDispatcher()
        self._notifier = NotificationService()
        self._price_service = PriceHistoryService()
        self._log_service = TaskLogService()

    @classmethod
    def get_instance(cls) -> "ProcessService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def run_task(self, task: Task):
        """运行爬虫任务"""
        run_id = generate_run_id()
        self._running_tasks[task.id] = run_id

        await self._log_service.log(task.task_name, run_id, "INFO", f"开始执行任务: {task.task_name}")

        try:
            # 1. 爬取房源数据 - 在独立线程中运行以绕过 uvicorn 事件循环限制
            await self._log_service.log(task.task_name, run_id, "INFO", "开始爬取贝壳房源...")
            task_dict = {
                "id": task.id,
                "task_name": task.task_name,
                "keyword": task.keyword,
                "description": task.description,
                "enabled": task.enabled,
                "city_code": task.city_code,
                "district_code": task.district_code,
                "min_price": task.min_price,
                "max_price": task.max_price,
                "min_area": task.min_area,
                "max_area": task.max_area,
                "rooms": task.rooms,
                "floor_type": task.floor_type,
                "orientation": task.orientation,
                "decoration": task.decoration,
                "house_type": task.house_type,
                "max_pages": task.max_pages,
                "analyze_images": task.analyze_images,
                "cron": task.cron,
                "decision_mode": task.decision_mode,
                "keyword_rules": task.keyword_rules,
                "ai_prompt_base_file": task.ai_prompt_base_file,
                "ai_prompt_criteria_file": task.ai_prompt_criteria_file,
            }
            loop = asyncio.get_event_loop()
            houses = await loop.run_in_executor(_executor, _run_scraper_in_thread, task_dict, run_id)

            if not houses:
                await self._log_service.log(task.task_name, run_id, "WARNING", "未爬取到房源数据")
                return

            await self._log_service.log(task.task_name, run_id, "INFO", f"爬取到 {len(houses)} 条房源")

            # 2. 存储结果
            new_count = 0
            for house in houses:
                house["task_name"] = task.task_name
                house["keyword"] = task.keyword
                house["task_id"] = task.id
                if self._storage.save_result(house):
                    new_count += 1

            await self._log_service.log(task.task_name, run_id, "INFO", f"新增 {new_count} 条房源，跳过 {len(houses) - new_count} 条重复")

            # 3. 记录价格快照
            for house in houses:
                self._price_service.record_snapshot(house, task.task_name, run_id)

            # 4. AI 分析
            new_houses = [h for h in houses if self._storage.is_new_result(h.get("link_unique_key", ""), task.id)]
            if new_houses:
                await self._log_service.log(task.task_name, run_id, "INFO", f"开始 AI 分析 {len(new_houses)} 条新房源...")
                analysis_results = await self._analyzer.analyze_batch(new_houses, task)

                # 5. 更新分析结果 + 发送通知
                for house, analysis in zip(new_houses, analysis_results):
                    if analysis:
                        self._storage.update_analysis(house["link_unique_key"], analysis, task.id)
                        if analysis.get("is_recommended"):
                            await self._notifier.notify_house(house, analysis)

            await self._log_service.log(task.task_name, run_id, "INFO", f"任务执行完成")

        except Exception as e:
            tb = traceback.format_exc()
            await self._log_service.log(task.task_name, run_id, "ERROR", f"任务执行失败: {str(e)}\n{tb}")
            raise
        finally:
            self._running_tasks.pop(task.id, None)
            self._storage.clear_new_keys()

    def is_task_running(self, task_id: int) -> bool:
        return task_id in self._running_tasks

    def get_running_task_ids(self) -> list:
        return list(self._running_tasks.keys())
