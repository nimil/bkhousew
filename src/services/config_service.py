"""
配置管理服务
"""
import json
import logging
from typing import Optional

from src.infrastructure.persistence.sqlite_connection import get_connection

logger = logging.getLogger(__name__)


class ConfigService:
    """系统配置管理"""

    def get(self, key: str, default: str = None) -> Optional[str]:
        conn = get_connection()
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row[0] if row else default

    def set(self, key: str, value: str):
        conn = get_connection()
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (key, value),
        )
        conn.commit()

    def get_all(self) -> dict:
        conn = get_connection()
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return {row[0]: row[1] for row in rows}

    def delete(self, key: str):
        conn = get_connection()
        conn.execute("DELETE FROM settings WHERE key = ?", (key,))
        conn.commit()
