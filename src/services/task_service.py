"""
任务业务逻辑服务
"""
import logging
from typing import List, Optional
from datetime import datetime

from src.domain.models.task import Task, TaskCreate, TaskUpdate
from src.infrastructure.persistence.sqlite_task_repository import SqliteTaskRepository
from src.infrastructure.persistence.sqlite_connection import get_connection
from src.core.cron_utils import validate_cron, get_next_run_time

logger = logging.getLogger(__name__)


class TaskService:
    """任务管理服务"""

    def __init__(self):
        self._repo: Optional[SqliteTaskRepository] = None

    @property
    def repo(self) -> SqliteTaskRepository:
        if self._repo is None:
            self._repo = SqliteTaskRepository(get_connection())
        return self._repo

    def get_all_tasks(self) -> List[Task]:
        return self.repo.get_all()

    def get_task(self, task_id: int) -> Optional[Task]:
        return self.repo.get_by_id(task_id)

    def create_task(self, data: TaskCreate) -> Task:
        if not validate_cron(data.cron):
            raise ValueError(f"Invalid cron expression: {data.cron}")
        task = self.repo.create(data)
        logger.info(f"Task created: {task.task_name} (id={task.id})")
        return task

    def update_task(self, task_id: int, data: TaskUpdate) -> Optional[Task]:
        if data.cron and not validate_cron(data.cron):
            raise ValueError(f"Invalid cron expression: {data.cron}")
        task = self.repo.update(task_id, data)
        if task:
            logger.info(f"Task updated: {task.task_name} (id={task.id})")
        return task

    def delete_task(self, task_id: int) -> bool:
        result = self.repo.delete(task_id)
        if result:
            logger.info(f"Task deleted: id={task_id}")
        return result

    def toggle_task(self, task_id: int) -> Optional[Task]:
        task = self.repo.get_by_id(task_id)
        if not task:
            return None
        return self.repo.update(task_id, TaskUpdate(enabled=not task.enabled))

    def set_running(self, task_id: int, running: bool):
        self.repo.set_running(task_id, running)

    def get_enabled_tasks(self) -> List[Task]:
        return self.repo.get_enabled_tasks()

    def get_running_tasks(self) -> List[Task]:
        return self.repo.get_running_tasks()

    def update_next_run(self, task_id: int):
        task = self.repo.get_by_id(task_id)
        if task:
            next_run = get_next_run_time(task.cron)
            if next_run:
                self.repo.update_next_run(task_id, next_run)
