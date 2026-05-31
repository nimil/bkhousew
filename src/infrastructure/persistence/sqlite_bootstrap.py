"""
数据库引导 - 建表与迁移
"""
import sqlite3
import logging

logger = logging.getLogger(__name__)

SCHEMA_VERSION = 2

TASKS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    keyword TEXT NOT NULL DEFAULT '',
    description TEXT DEFAULT '',
    enabled INTEGER NOT NULL DEFAULT 1,
    is_running INTEGER NOT NULL DEFAULT 0,
    
    -- 房产筛选条件
    city_code TEXT DEFAULT 'bj',
    district_code TEXT DEFAULT '',
    min_price REAL,
    max_price REAL,
    min_area REAL,
    max_area REAL,
    rooms TEXT DEFAULT '',
    floor_type TEXT DEFAULT '',
    orientation TEXT DEFAULT '',
    decoration TEXT DEFAULT '',
    house_type TEXT DEFAULT 'ershoufang',
    
    -- 爬虫配置
    max_pages INTEGER DEFAULT 5,
    analyze_images INTEGER DEFAULT 1,
    
    -- 调度配置
    cron TEXT DEFAULT '0 */2 * * *',
    
    -- AI 配置
    decision_mode TEXT DEFAULT 'ai',
    keyword_rules TEXT DEFAULT '',
    ai_prompt_base_file TEXT DEFAULT 'base_prompt.txt',
    ai_prompt_criteria_file TEXT DEFAULT 'house_analysis_prompt.txt',
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_run_at TIMESTAMP,
    next_run_at TIMESTAMP
);
"""

RESULT_ITEMS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS result_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER DEFAULT 0,
    keyword TEXT NOT NULL,
    task_name TEXT NOT NULL,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    title TEXT NOT NULL,
    link TEXT NOT NULL,
    link_unique_key TEXT NOT NULL,
    
    -- 价格
    price REAL,
    price_display TEXT DEFAULT '',
    unit_price REAL,
    unit_price_display TEXT DEFAULT '',
    
    -- 房产属性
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
    
    -- AI 分析结果
    is_recommended INTEGER DEFAULT 0,
    analysis_source TEXT DEFAULT '',
    keyword_hit_count INTEGER DEFAULT 0,
    ai_summary TEXT DEFAULT '',
    
    -- 系统
    status TEXT DEFAULT 'active',
    raw_json TEXT DEFAULT '',
    
    -- 图片
    image_url TEXT DEFAULT ''
);
"""

PRICE_SNAPSHOTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS price_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_slug TEXT NOT NULL,
    task_name TEXT NOT NULL,
    snapshot_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    snapshot_day DATE NOT NULL,
    run_id TEXT DEFAULT '',
    house_id TEXT NOT NULL,
    title TEXT NOT NULL,
    price REAL,
    unit_price REAL,
    community TEXT DEFAULT '',
    district TEXT DEFAULT '',
    link TEXT NOT NULL
);
"""

TASK_LOGS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS task_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    run_id TEXT DEFAULT '',
    level TEXT DEFAULT 'INFO',
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

SETTINGS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

PROMPTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    content TEXT NOT NULL,
    is_default INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

SCHEMA_VERSION_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY
);
"""

INDEXES_SQL = [
    "CREATE INDEX IF NOT EXISTS idx_result_items_keyword ON result_items(keyword)",
    "CREATE INDEX IF NOT EXISTS idx_result_items_task_name ON result_items(task_name)",
    "CREATE INDEX IF NOT EXISTS idx_result_items_task_id ON result_items(task_id)",
    "CREATE INDEX IF NOT EXISTS idx_result_items_link_unique_key ON result_items(link_unique_key)",
    "CREATE INDEX IF NOT EXISTS idx_result_items_is_recommended ON result_items(is_recommended)",
    "CREATE INDEX IF NOT EXISTS idx_result_items_crawl_time ON result_items(crawl_time)",
    "CREATE INDEX IF NOT EXISTS idx_price_snapshots_house_id ON price_snapshots(house_id)",
    "CREATE INDEX IF NOT EXISTS idx_price_snapshots_snapshot_day ON price_snapshots(snapshot_day)",
    "CREATE INDEX IF NOT EXISTS idx_task_logs_task_name ON task_logs(task_name)",
    "CREATE INDEX IF NOT EXISTS idx_task_logs_created_at ON task_logs(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_tasks_enabled ON tasks(enabled)",
]


def bootstrap_database(conn: sqlite3.Connection):
    """初始化数据库表结构"""
    cursor = conn.cursor()

    # 创建版本表
    cursor.execute(SCHEMA_VERSION_TABLE_SQL)

    # 检查当前版本
    current_version = 0
    try:
        row = cursor.execute("SELECT MAX(version) FROM schema_version").fetchone()
        if row and row[0] is not None:
            current_version = row[0]
    except sqlite3.OperationalError:
        pass

    if current_version < SCHEMA_VERSION:
        logger.info(f"Bootstrapping database: v{current_version} -> v{SCHEMA_VERSION}")

        # 创建所有表
        cursor.execute(TASKS_TABLE_SQL)
        cursor.execute(RESULT_ITEMS_TABLE_SQL)
        cursor.execute(PRICE_SNAPSHOTS_TABLE_SQL)
        cursor.execute(TASK_LOGS_TABLE_SQL)
        cursor.execute(SETTINGS_TABLE_SQL)
        cursor.execute(PROMPTS_TABLE_SQL)

        # 创建索引
        for index_sql in INDEXES_SQL:
            cursor.execute(index_sql)

        # 更新版本
        cursor.execute("DELETE FROM schema_version")
        cursor.execute("INSERT INTO schema_version (version) VALUES (?)", (SCHEMA_VERSION,))

        # 插入默认 Prompt
        _insert_default_prompts(cursor)

        conn.commit()
        logger.info("Database bootstrap complete")
    else:
        logger.info(f"Database schema is up to date (v{current_version})")

    # 增量迁移
    _run_migrations(conn, current_version)


def _insert_default_prompts(cursor):
    """插入默认 Prompt 模板"""
    import os

    prompts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "prompts")
    defaults = [
        ("base_prompt.txt", "base_prompt.txt"),
        ("house_analysis_prompt.txt", "house_analysis_prompt.txt"),
    ]

    for filename, name in defaults:
        filepath = os.path.join(prompts_dir, filename)
        content = ""
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

        try:
            cursor.execute(
                "INSERT OR IGNORE INTO prompts (name, content, is_default) VALUES (?, ?, 1)",
                (name, content)
            )
        except sqlite3.IntegrityError:
            pass


def _run_migrations(conn: sqlite3.Connection, current_version: int):
    """增量迁移 - 兼容已有数据"""
    cursor = conn.cursor()

    if current_version < 2:
        # v1 -> v2: 添加 task_id 列，修改唯一约束为 (task_id, link_unique_key)
        logger.info("Running migration v1 -> v2: adding task_id to result_items")

        # 检查 task_id 列是否已存在
        columns = [row[1] for row in cursor.execute("PRAGMA table_info(result_items)").fetchall()]
        if "task_id" not in columns:
            cursor.execute("ALTER TABLE result_items ADD COLUMN task_id INTEGER DEFAULT 0")
            logger.info("Added task_id column to result_items")

        # 检查是否有旧的全局 UNIQUE 约束，需要重建表
        try:
            existing_schema = cursor.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name='result_items'"
            ).fetchone()

            schema_sql = existing_schema[0] if existing_schema else ""
            has_global_unique = "link_unique_key TEXT NOT NULL UNIQUE" in schema_sql
            has_composite_unique = "UNIQUE(task_id, link_unique_key)" in schema_sql

            if has_global_unique and not has_composite_unique:
                logger.info("Rebuilding result_items to change UNIQUE constraint to (task_id, link_unique_key)")

                # 先备份数据
                cursor.execute("CREATE TABLE result_items_backup AS SELECT * FROM result_items")
                backup_count = cursor.execute("SELECT COUNT(*) FROM result_items_backup").fetchone()[0]
                logger.info(f"Backed up {backup_count} rows")

                cursor.execute("DROP TABLE result_items")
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
                        unit_price_display DEFAULT '',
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
                # 迁移数据 - 同一 link_unique_key 只保留最新一条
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
                cursor.execute("DROP TABLE result_items_backup")

                # 重建索引
                for index_sql in INDEXES_SQL:
                    if "result_items" in index_sql:
                        try:
                            cursor.execute(index_sql)
                        except Exception:
                            pass

                logger.info("Migration v1 -> v2 complete")
            elif has_composite_unique:
                logger.info("result_items already has correct UNIQUE constraint, skipping rebuild")
        except Exception as e:
            logger.warning(f"Migration v1 -> v2 partial failure (non-critical): {e}")
            # 尝试清理备份表
            try:
                cursor.execute("DROP TABLE IF EXISTS result_items_backup")
            except Exception:
                pass

        conn.commit()
