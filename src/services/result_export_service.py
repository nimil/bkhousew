"""
结果导出服务 (CSV/Excel)
"""
import csv
import io
import logging
from typing import List

from src.infrastructure.persistence.sqlite_connection import get_connection

logger = logging.getLogger(__name__)


class ResultExportService:
    """结果导出"""

    def export_csv(
        self,
        task_id: int = None,
        task_name: str = None,
        keyword: str = None,
        is_recommended: bool = None,
        house_type: str = None,
        min_price: float = None,
        max_price: float = None,
    ) -> str:
        """导出为 CSV"""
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
        rows = conn.execute(
            f"SELECT * FROM result_items WHERE {where} ORDER BY crawl_time DESC",
            params,
        ).fetchall()

        output = io.StringIO()
        writer = csv.writer(output)

        # 表头
        headers = [
            "标题", "价格(万)", "单价(元/平)", "面积(㎡)", "户型",
            "楼层", "朝向", "装修", "小区", "区域", "地址",
            "推荐", "AI分析", "链接",
        ]
        writer.writerow(headers)

        for row in rows:
            d = dict(row)
            writer.writerow([
                d.get("title", ""),
                d.get("price", ""),
                d.get("unit_price", ""),
                d.get("area", ""),
                d.get("rooms", ""),
                d.get("floor", ""),
                d.get("orientation", ""),
                d.get("decoration", ""),
                d.get("community", ""),
                d.get("district", ""),
                d.get("address", ""),
                "是" if d.get("is_recommended") else "否",
                d.get("ai_summary", ""),
                d.get("link", ""),
            ])

        return output.getvalue()
