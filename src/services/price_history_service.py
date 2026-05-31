"""
房源价格历史追踪服务
"""
import sqlite3
import logging
from datetime import date
from typing import List, Optional

from src.infrastructure.persistence.sqlite_connection import get_connection
from src.domain.models.task import PriceSnapshot
from src.utils import generate_unique_key

logger = logging.getLogger(__name__)


class PriceHistoryService:
    """价格历史追踪"""

    def record_snapshot(self, house: dict, task_name: str, run_id: str):
        """记录价格快照"""
        conn = get_connection()
        link = house.get("link", "")
        house_id = generate_unique_key(link)
        today = date.today().isoformat()

        # 检查今天是否已记录
        existing = conn.execute(
            "SELECT id FROM price_snapshots WHERE house_id = ? AND snapshot_day = ?",
            (house_id, today),
        ).fetchone()

        if existing:
            # 更新今日快照
            conn.execute(
                "UPDATE price_snapshots SET price = ?, unit_price = ? WHERE house_id = ? AND snapshot_day = ?",
                (house.get("price"), house.get("unit_price"), house_id, today),
            )
        else:
            conn.execute(
                """INSERT INTO price_snapshots (
                    keyword_slug, task_name, snapshot_time, snapshot_day, run_id,
                    house_id, title, price, unit_price, community, district, link
                ) VALUES (?, ?, CURRENT_TIMESTAMP, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    house.get("keyword", ""),
                    task_name,
                    today,
                    run_id,
                    house_id,
                    house.get("title", ""),
                    house.get("price"),
                    house.get("unit_price"),
                    house.get("community", ""),
                    house.get("district", ""),
                    link,
                ),
            )

        conn.commit()

    def get_price_history(self, house_id: str, days: int = 30) -> List[PriceSnapshot]:
        """获取价格历史"""
        conn = get_connection()
        rows = conn.execute(
            """SELECT * FROM price_snapshots
            WHERE house_id = ? AND snapshot_day >= date('now', ?)
            ORDER BY snapshot_day ASC""",
            (house_id, f"-{days} days"),
        ).fetchall()
        return [PriceSnapshot(**dict(row)) for row in rows]

    def get_community_price_trend(self, community: str, district: str = "", days: int = 30) -> List[dict]:
        """获取小区价格趋势"""
        conn = get_connection()
        conditions = ["community = ?"]
        params = [community]

        if district:
            conditions.append("district = ?")
            params.append(district)

        params.append(f"-{days} days")

        rows = conn.execute(
            f"""SELECT snapshot_day, AVG(unit_price) as avg_unit_price, COUNT(*) as count
            FROM price_snapshots
            WHERE {' AND '.join(conditions)} AND snapshot_day >= date('now', ?)
            GROUP BY snapshot_day
            ORDER BY snapshot_day ASC""",
            params,
        ).fetchall()
        return [dict(row) for row in rows]

    def get_price_changes(self, days: int = 7) -> List[dict]:
        """获取价格变动（降价的房源）"""
        conn = get_connection()
        rows = conn.execute(
            """SELECT
                p1.house_id, p1.title, p1.community, p1.district, p1.link,
                p1.price as old_price, p2.price as new_price,
                p1.unit_price as old_unit_price, p2.unit_price as new_unit_price,
                p2.snapshot_day as change_date
            FROM price_snapshots p1
            JOIN price_snapshots p2 ON p1.house_id = p2.house_id
            WHERE p1.snapshot_day < p2.snapshot_day
            AND p2.snapshot_day >= date('now', ?)
            AND p1.price > p2.price
            GROUP BY p1.house_id
            ORDER BY (p1.price - p2.price) DESC""",
            (f"-{days} days",),
        ).fetchall()
        return [dict(row) for row in rows]
