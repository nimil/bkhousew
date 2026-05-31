"""
任务仓储实现
"""
import sqlite3
import json
from typing import List, Optional
from datetime import datetime

from src.domain.models.task import Task, TaskCreate, TaskUpdate


class SqliteTaskRepository:
    """任务数据持久化"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get_all(self) -> List[Task]:
        rows = self.conn.execute(
            "SELECT * FROM tasks ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_task(row) for row in rows]

    def get_by_id(self, task_id: int) -> Optional[Task]:
        row = self.conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        return self._row_to_task(row) if row else None

    def get_enabled_tasks(self) -> List[Task]:
        rows = self.conn.execute(
            "SELECT * FROM tasks WHERE enabled = 1 ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_task(row) for row in rows]

    def get_running_tasks(self) -> List[Task]:
        rows = self.conn.execute(
            "SELECT * FROM tasks WHERE is_running = 1"
        ).fetchall()
        return [self._row_to_task(row) for row in rows]

    def create(self, data: TaskCreate) -> Task:
        cursor = self.conn.execute(
            """INSERT INTO tasks (
                task_name, keyword, description, enabled, is_running,
                city_code, district_code, min_price, max_price,
                min_area, max_area, rooms, floor_type, orientation,
                decoration, house_type, max_pages, analyze_images,
                cron, decision_mode, keyword_rules,
                ai_prompt_base_file, ai_prompt_criteria_file
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                data.task_name, data.keyword, data.description,
                1 if data.enabled else 0, 0,
                data.city_code, data.district_code,
                data.min_price, data.max_price,
                data.min_area, data.max_area,
                data.rooms, data.floor_type, data.orientation,
                data.decoration, data.house_type,
                data.max_pages, 1 if data.analyze_images else 0,
                data.cron, data.decision_mode, data.keyword_rules,
                data.ai_prompt_base_file, data.ai_prompt_criteria_file,
            ),
        )
        self.conn.commit()
        return self.get_by_id(cursor.lastrowid)

    def update(self, task_id: int, data: TaskUpdate) -> Optional[Task]:
        task = self.get_by_id(task_id)
        if not task:
            return None

        updates = []
        values = []
        for field, value in data.model_dump(exclude_unset=True).items():
            if field in ("enabled", "is_running", "analyze_images"):
                value = 1 if value else 0
            updates.append(f"{field} = ?")
            values.append(value)

        if not updates:
            return task

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(task_id)

        self.conn.execute(
            f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", values
        )
        self.conn.commit()
        return self.get_by_id(task_id)

    def delete(self, task_id: int) -> bool:
        cursor = self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def set_running(self, task_id: int, running: bool):
        self.conn.execute(
            "UPDATE tasks SET is_running = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (1 if running else 0, task_id),
        )
        self.conn.commit()

    def update_last_run(self, task_id: int):
        self.conn.execute(
            "UPDATE tasks SET last_run_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (task_id,),
        )
        self.conn.commit()

    def update_next_run(self, task_id: int, next_run: datetime):
        self.conn.execute(
            "UPDATE tasks SET next_run_at = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (next_run.isoformat(), task_id),
        )
        self.conn.commit()

    def _row_to_task(self, row) -> Task:
        d = dict(row)
        d["enabled"] = bool(d.get("enabled", 0))
        d["is_running"] = bool(d.get("is_running", 0))
        d["analyze_images"] = bool(d.get("analyze_images", 1))
        return Task(**d)
