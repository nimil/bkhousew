"""
APScheduler 定时调度服务
"""
import logging
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime

from src.services.task_service import TaskService
from src.services.process_service import ProcessService

logger = logging.getLogger(__name__)


class SchedulerService:
    """定时调度服务"""

    _instance: Optional["SchedulerService"] = None

    def __init__(self):
        self._scheduler = AsyncIOScheduler(timezone="Asia/Shanghai")
        self._task_service = TaskService()
        self._process_service = ProcessService.get_instance()

    @classmethod
    def get_instance(cls) -> "SchedulerService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def start(self):
        """启动调度器"""
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info("Scheduler started")
            self._load_tasks()

    def stop(self):
        """停止调度器"""
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped")

    def _load_tasks(self):
        """加载所有启用的任务"""
        tasks = self._task_service.get_enabled_tasks()
        for task in tasks:
            self.add_job(task)

    def add_job(self, task):
        """添加定时任务"""
        job_id = f"task_{task.id}"
        try:
            self.remove_job(job_id)
            self._scheduler.add_job(
                self._run_task,
                CronTrigger.from_crontab(task.cron, timezone="Asia/Shanghai"),
                id=job_id,
                args=[task.id],
                replace_existing=True,
            )
            self._task_service.update_next_run(task.id)
            logger.info(f"Scheduled job: {job_id} with cron: {task.cron}")
        except Exception as e:
            logger.error(f"Failed to schedule job {job_id}: {e}")

    def remove_job(self, job_id: str):
        """移除定时任务"""
        try:
            self._scheduler.remove_job(job_id)
        except Exception:
            pass

    async def _run_task(self, task_id: int):
        """执行任务"""
        task = self._task_service.get_task(task_id)
        if not task or not task.enabled or task.is_running:
            return

        logger.info(f"Starting task: {task.task_name} (id={task.id})")
        try:
            self._task_service.set_running(task.id, True)
            self._task_service.repo.update_last_run(task.id)
            await self._process_service.run_task(task)
        except Exception as e:
            logger.error(f"Task {task.task_name} failed: {e}")
        finally:
            self._task_service.set_running(task.id, False)
            self._task_service.update_next_run(task.id)

    async def run_task_now(self, task_id: int):
        """立即运行任务"""
        await self._run_task(task_id)

    def reload_all(self):
        """重新加载所有任务"""
        self._scheduler.remove_all_jobs()
        self._load_tasks()
        logger.info("All jobs reloaded")
