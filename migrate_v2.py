"""
数据库 v1 → v2 迁移修复脚本
解决 result_items 表缺少 task_id 列和 UNIQUE 约束错误的问题
"""
import sqlite3
import logging
import os
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "housewatch.db")


def migrate_v2(conn: sqlite3.Connection):
    """执行 v1 → v2 迁移"""
    cursor = conn.cursor()

    # 检查当前状态
    columns = [row[1] for row in cursor.execute("PRAGMA table_info(result_items)").fetchall()]
    has_task_id = "task_id" in columns

    # 检查 UNIQUE 约束
    schema = cursor.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='result_items'"
    ).fetchone()
    has_global_unique = schema and "link_unique_key TEXT NOT NULL UNIQUE" in schema[0]
    has_composite_unique = schema and "UNIQUE(task_id, link_unique_key)" in schema[0]

    logger.info(f"Current state: task_id column={has_task_id}, "
                f"global_unique={has_global_unique}, composite_unique={has_composite_unique}")

    if has_task_id and has_composite_unique and not has_global_unique:
        logger.info("Database is already at v2, nothing to do")
        return

    logger.info("Starting v2 migration: rebuilding result_items table")

    # 1. 添加 task_id 列（如果缺失）
    if not has_task_id:
        logger.info("Adding task_id column")
        cursor.execute("ALTER TABLE result_items ADD COLUMN task_id INTEGER DEFAULT 0")

    # 2. 重建表以修复 UNIQUE 约束
    logger.info("Rebuilding table with correct UNIQUE constraint")

    # 创建备份
    cursor.execute("CREATE TABLE result_items_backup AS SELECT * FROM result_items")
    backup_count = cursor.execute("SELECT COUNT(*) FROM result_items_backup").fetchone()[0]
    logger.info(f"Backed up {backup_count} rows")

    # 删除旧表
    cursor.execute("DROP TABLE result_items")

    # 创建新表
    cursor.execute("""
        CREATE TABLE result_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER DEFAULT 0,
            keyword TEXT NOT NULL,
            task_name TEXT NOT NULL,
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            link_unique_key TEXT NOT NULL,
            price REAL,
            price_display TEXT DEFAULT '',
            unit_price REAL,
            unit_price_display TEXT DEFAULT '',
            area REAL,
            rooms TEXT DEFAULT '',
            floor TEXT DEFAULT '',
            orientation TEXT DEFAULT '',
            decoration TEXT DEFAULT '',
            house_type TEXT DEFAULT '',
            building_age TEXT DEFAULT '',
            community TEXT DEFAULT '',
            address TEXT DEFAULT '',
            district TEXT DEFAULT '',
            is_recommended INTEGER DEFAULT 0,
            analysis_source TEXT DEFAULT '',
            keyword_hit_count INTEGER DEFAULT 0,
            ai_summary TEXT DEFAULT '',
            status TEXT DEFAULT 'active',
            raw_json TEXT DEFAULT '',
            image_url TEXT DEFAULT '',
            UNIQUE(task_id, link_unique_key)
        )
    """)

    # 迁移数据 - 同一 task_id + link_unique_key 只保留最新一条
    cursor.execute("""
        INSERT INTO result_items (
            task_id, keyword, task_name, crawl_time, title, link, link_unique_key,
            price, price_display, unit_price, unit_price_display,
            area, rooms, floor, orientation, decoration, house_type,
            building_age, community, address, district,
            is_recommended, analysis_source, keyword_hit_count, ai_summary,
            status, raw_json, image_url
        )
        SELECT
            task_id, keyword, task_name, crawl_time, title, link, link_unique_key,
            price, price_display, unit_price, unit_price_display,
            area, rooms, floor, orientation, decoration, house_type,
            building_age, community, address, district,
            is_recommended, analysis_source, keyword_hit_count, ai_summary,
            status, raw_json, image_url
        FROM (
            SELECT *, ROW_NUMBER() OVER (
                PARTITION BY COALESCE(task_id, 0), link_unique_key
                ORDER BY id DESC
            ) as rn
            FROM result_items_backup
        )
        WHERE rn = 1
    """)

    # 删除备份表
    cursor.execute("DROP TABLE IF EXISTS result_items_backup")

    # 重建索引
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_result_items_keyword ON result_items(keyword)",
        "CREATE INDEX IF NOT EXISTS idx_result_items_task_name ON result_items(task_name)",
        "CREATE INDEX IF NOT EXISTS idx_result_items_task_id ON result_items(task_id)",
        "CREATE INDEX IF NOT EXISTS idx_result_items_link_unique_key ON result_items(link_unique_key)",
        "CREATE INDEX IF NOT EXISTS idx_result_items_is_recommended ON result_items(is_recommended)",
        "CREATE INDEX IF NOT EXISTS idx_result_items_crawl_time ON result_items(crawl_time)",
    ]
    for idx_sql in indexes:
        try:
            cursor.execute(idx_sql)
        except Exception as e:
            logger.warning(f"Index creation failed (non-critical): {e}")

    conn.commit()
    logger.info("v2 migration complete")

    # 更新 schema version
    current = cursor.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
    if current < 2:
        cursor.execute("INSERT OR REPLACE INTO schema_version (version) VALUES (2)")
        conn.commit()
        logger.info("Schema version updated to 2")


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        logger.error(f"Database not found: {DB_PATH}")
        sys.exit(1)

    logger.info(f"Connecting to {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    migrate_v2(conn)

    # 验证
    cols = [row[1] for row in conn.execute("PRAGMA table_info(result_items)").fetchall()]
    count = conn.execute("SELECT COUNT(*) FROM result_items").fetchone()[0]
    ver = conn.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
    logger.info(f"Verification: columns={len(cols)}, rows={count}, version={ver}")
    logger.info(f"Has task_id: {'task_id' in cols}")

    conn.close()
    logger.info("Done")
