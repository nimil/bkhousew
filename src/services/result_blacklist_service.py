"""
结果黑名单过滤服务
"""
import sqlite3
import logging

from src.infrastructure.persistence.sqlite_connection import get_connection

logger = logging.getLogger(__name__)


class ResultBlacklistService:
    """结果黑名单 - 标记不感兴趣的房源"""

    def blacklist(self, result_id: int) -> bool:
        """加入黑名单"""
        conn = get_connection()
        cursor = conn.execute(
            "UPDATE result_items SET status = 'blacklisted' WHERE id = ?",
            (result_id,),
        )
        conn.commit()
        return cursor.rowcount > 0

    def unblacklist(self, result_id: int) -> bool:
        """移出黑名单"""
        conn = get_connection()
        cursor = conn.execute(
            "UPDATE result_items SET status = 'active' WHERE id = ?",
            (result_id,),
        )
        conn.commit()
        return cursor.rowcount > 0

    def is_blacklisted(self, link_unique_key: str) -> bool:
        """检查是否在黑名单"""
        conn = get_connection()
        row = conn.execute(
            "SELECT id FROM result_items WHERE link_unique_key = ? AND status = 'blacklisted'",
            (link_unique_key,),
        ).fetchone()
        return row is not None
