"""
SQLite 连接管理
"""
import sqlite3
import threading
import os
from pathlib import Path


_local = threading.local()


def get_db_path() -> str:
    from src.infrastructure.config.settings import app_settings
    return app_settings.db_path


def get_connection() -> sqlite3.Connection:
    """获取线程本地数据库连接"""
    if not hasattr(_local, "connection") or _local.connection is None:
        db_path = get_db_path()
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.row_factory = sqlite3.Row
        _local.connection = conn
    return _local.connection


def close_connection():
    """关闭线程本地连接"""
    if hasattr(_local, "connection") and _local.connection is not None:
        _local.connection.close()
        _local.connection = None
