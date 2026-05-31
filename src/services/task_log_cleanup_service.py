"""
任务日志服务
"""
import sqlite3
import logging
from typing import List, Optional
from datetime import datetime, timedelta

from src.infrastructure.persistence.sqlite_connection import get_connection
from src.domain.models.task import TaskLog
from src.infrastructure.config.settings import app_settings

logger = logging.getLogger(__name__)


class TaskLogService:
    """任务日志管理"""

    async def log(self, task_name: str, run_id: str, level: str, message: str):
        """记录日志"""
        conn = get_connection()
        conn.execute(
            "INSERT INTO task_logs (task_name, run_id, level, message) VALUES (?, ?, ?, ?)",
            (task_name, run_id, level, message),
        )
        conn.commit()

    def get_logs(
        self,
        task_name: str = None,
        level: str = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[TaskLog]:
        """查询日志"""
        conn = get_connection()
        conditions = []
        params = []

        if task_name:
            conditions.append("task_name = ?")
            params.append(task_name)
        if level:
            conditions.append("level = ?")
            params.append(level)

        where = " AND ".join(conditions) if conditions else "1=1"
        params.extend([limit, offset])

        rows = conn.execute(
            f"SELECT * FROM task_logs WHERE {where} ORDER BY created_at DESC LIMIT ? OFFSET ?",
            params,
        ).fetchall()
        return [TaskLog(**dict(row)) for row in rows]

    def cleanup_old_logs(self):
        """清理过期日志"""
        retention_days = app_settings.task_log_retention_days
        cutoff = (datetime.now() - timedelta(days=retention_days)).isoformat()
        conn = get_connection()
        cursor = conn.execute(
            "DELETE FROM task_logs WHERE created_at < ?", (cutoff,)
        )
        conn.commit()
        if cursor.rowcount > 0:
            logger.info(f"Cleaned up {cursor.rowcount} old log entries")
