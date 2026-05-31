"""
仪表盘统计服务
"""
import logging
from src.infrastructure.persistence.sqlite_connection import get_connection
from src.domain.models.task import DashboardStats

logger = logging.getLogger(__name__)


class DashboardService:
    """仪表盘统计"""

    def get_stats(self) -> DashboardStats:
        conn = get_connection()

        total_tasks = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        enabled_tasks = conn.execute("SELECT COUNT(*) FROM tasks WHERE enabled = 1").fetchone()[0]
        running_tasks = conn.execute("SELECT COUNT(*) FROM tasks WHERE is_running = 1").fetchone()[0]
        total_results = conn.execute("SELECT COUNT(*) FROM result_items WHERE status = 'active'").fetchone()[0]
        today_results = conn.execute(
            "SELECT COUNT(*) FROM result_items WHERE status = 'active' AND date(crawl_time) = date('now')"
        ).fetchone()[0]
        recommended_results = conn.execute(
            "SELECT COUNT(*) FROM result_items WHERE status = 'active' AND is_recommended = 1"
        ).fetchone()[0]

        # 价格下降统计
        price_down_count = conn.execute(
            """SELECT COUNT(DISTINCT p1.house_id)
            FROM price_snapshots p1
            JOIN price_snapshots p2 ON p1.house_id = p2.house_id
            WHERE p1.snapshot_day < p2.snapshot_day
            AND p2.snapshot_day >= date('now', '-7 days')
            AND p1.price > p2.price"""
        ).fetchone()[0]

        return DashboardStats(
            total_tasks=total_tasks,
            enabled_tasks=enabled_tasks,
            running_tasks=running_tasks,
            total_results=total_results,
            today_results=today_results,
            recommended_results=recommended_results,
            price_down_count=price_down_count,
        )

    def get_recent_results(self, limit: int = 10):
        """获取最新推荐房源"""
        conn = get_connection()
        rows = conn.execute(
            """SELECT * FROM result_items
            WHERE status = 'active' AND is_recommended = 1
            ORDER BY crawl_time DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
