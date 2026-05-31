"""
结果存储服务
"""
import sqlite3
import json
import logging
from typing import List, Optional

from src.infrastructure.persistence.sqlite_connection import get_connection
from src.domain.models.task import HouseResult
from src.utils import generate_unique_key

logger = logging.getLogger(__name__)


class ResultStorageService:
    """房源结果存储"""

    def __init__(self):
        self._new_keys: set = set()

    def clear_new_keys(self):
        """清理 new_keys 缓存，防止内存泄漏"""
        self._new_keys.clear()

    def save_result(self, house: dict) -> bool:
        """保存房源结果，返回是否为新结果"""
        conn = get_connection()
        link = house.get("link", "")
        unique_key = house.get("link_unique_key") or generate_unique_key(link)
        task_id = house.get("task_id", 0)

        # 检查是否已存在 - 按 task_id + link_unique_key 联合去重
        existing = conn.execute(
            "SELECT id FROM result_items WHERE task_id = ? AND link_unique_key = ?",
            (task_id, unique_key),
        ).fetchone()

        if existing:
            return False

        try:
            conn.execute(
                """INSERT INTO result_items (
                    task_id, keyword, task_name, crawl_time, title, link, link_unique_key,
                    price, price_display, unit_price, unit_price_display,
                    area, rooms, floor, orientation, decoration, house_type,
                    building_age, community, address, district,
                    is_recommended, analysis_source, keyword_hit_count, ai_summary,
                    status, raw_json, image_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    task_id,
                    house.get("keyword", ""),
                    house.get("task_name", ""),
                    house.get("crawl_time"),
                    house.get("title", ""),
                    link,
                    unique_key,
                    house.get("price"),
                    house.get("price_display", ""),
                    house.get("unit_price"),
                    house.get("unit_price_display", ""),
                    house.get("area"),
                    house.get("rooms", ""),
                    house.get("floor", ""),
                    house.get("orientation", ""),
                    house.get("decoration", ""),
                    house.get("house_type", ""),
                    house.get("building_age", ""),
                    house.get("community", ""),
                    house.get("address", ""),
                    house.get("district", ""),
                    1 if house.get("is_recommended") else 0,
                    house.get("analysis_source", ""),
                    house.get("keyword_hit_count", 0),
                    house.get("ai_summary", ""),
                    "active",
                    json.dumps(house, ensure_ascii=False),
                    house.get("image_url", ""),
                ),
            )
            conn.commit()
            self._new_keys.add(f"{task_id}:{unique_key}")
            return True
        except sqlite3.IntegrityError:
            return False

    def is_new_result(self, unique_key: str, task_id: int = 0) -> bool:
        return f"{task_id}:{unique_key}" in self._new_keys

    def update_analysis(self, unique_key: str, analysis: dict, task_id: int = 0):
        """更新 AI 分析结果"""
        conn = get_connection()
        conn.execute(
            """UPDATE result_items SET
                is_recommended = ?,
                analysis_source = ?,
                keyword_hit_count = ?,
                ai_summary = ?
            WHERE task_id = ? AND link_unique_key = ?""",
            (
                1 if analysis.get("is_recommended") else 0,
                analysis.get("analysis_source", "ai"),
                analysis.get("keyword_hit_count", 0),
                analysis.get("summary", ""),
                task_id,
                unique_key,
            ),
        )
        conn.commit()

    def get_results(
        self,
        task_id: int = None,
        task_name: str = None,
        keyword: str = None,
        is_recommended: bool = None,
        house_type: str = None,
        min_price: float = None,
        max_price: float = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[HouseResult]:
        """查询房源结果"""
        conn = get_connection()
        conditions = ["status = 'active'"]
        params = []

        if task_id is not None:
            conditions.append("task_id = ?")
            params.append(task_id)
        if task_name:
            conditions.append("task_name = ?")
            params.append(task_name)
        if keyword:
            conditions.append("keyword LIKE ?")
            params.append(f"%{keyword}%")
        if is_recommended is not None:
            conditions.append("is_recommended = ?")
            params.append(1 if is_recommended else 0)
        if house_type:
            conditions.append("house_type = ?")
            params.append(house_type)
        if min_price is not None:
            conditions.append("price >= ?")
            params.append(min_price)
        if max_price is not None:
            conditions.append("price <= ?")
            params.append(max_price)

        where = " AND ".join(conditions)
        params.extend([limit, offset])

        rows = conn.execute(
            f"SELECT * FROM result_items WHERE {where} ORDER BY crawl_time DESC LIMIT ? OFFSET ?",
            params,
        ).fetchall()
        return [HouseResult(**dict(row)) for row in rows]

    def get_result_by_id(self, result_id: int) -> Optional[HouseResult]:
        conn = get_connection()
        row = conn.execute("SELECT * FROM result_items WHERE id = ?", (result_id,)).fetchone()
        return HouseResult(**dict(row)) if row else None

    def count_results(
        self,
        task_id: int = None,
        task_name: str = None,
        keyword: str = None,
        is_recommended: bool = None,
        house_type: str = None,
        min_price: float = None,
        max_price: float = None,
    ) -> int:
        conn = get_connection()
        conditions = ["status = 'active'"]
        params = []

        if task_id is not None:
            conditions.append("task_id = ?")
            params.append(task_id)
        if task_name:
            conditions.append("task_name = ?")
            params.append(task_name)
        if keyword:
            conditions.append("keyword LIKE ?")
            params.append(f"%{keyword}%")
        if is_recommended is not None:
            conditions.append("is_recommended = ?")
            params.append(1 if is_recommended else 0)
        if house_type:
            conditions.append("house_type = ?")
            params.append(house_type)
        if min_price is not None:
            conditions.append("price >= ?")
            params.append(min_price)
        if max_price is not None:
            conditions.append("price <= ?")
            params.append(max_price)

        where = " AND ".join(conditions)
        row = conn.execute(f"SELECT COUNT(*) FROM result_items WHERE {where}", params).fetchone()
        return row[0] if row else 0

    def delete_result(self, result_id: int) -> bool:
        conn = get_connection()
        cursor = conn.execute("UPDATE result_items SET status = 'deleted' WHERE id = ?", (result_id,))
        conn.commit()
        return cursor.rowcount > 0
