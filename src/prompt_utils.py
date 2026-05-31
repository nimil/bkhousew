"""
Prompt 工具函数
"""
import os
from typing import List, Optional

from src.infrastructure.persistence.sqlite_connection import get_connection
from src.infrastructure.persistence.storage_names import get_prompts_dir


def list_prompts() -> List[dict]:
    """列出所有 Prompt 模板"""
    conn = get_connection()
    rows = conn.execute("SELECT id, name, is_default, updated_at FROM prompts ORDER BY name").fetchall()
    return [dict(row) for row in rows]


def get_prompt(name: str) -> Optional[str]:
    """获取 Prompt 内容"""
    conn = get_connection()
    row = conn.execute("SELECT content FROM prompts WHERE name = ?", (name,)).fetchone()
    return row[0] if row else None


def update_prompt(name: str, content: str):
    """更新 Prompt 内容"""
    conn = get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO prompts (name, content, is_default, updated_at) VALUES (?, ?, 0, CURRENT_TIMESTAMP)",
        (name, content),
    )
    conn.commit()

    # 同时更新文件系统
    filepath = os.path.join(get_prompts_dir(), name)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)


def create_prompt(name: str, content: str):
    """创建新 Prompt"""
    conn = get_connection()
    conn.execute(
        "INSERT INTO prompts (name, content, is_default) VALUES (?, ?, 0)",
        (name, content),
    )
    conn.commit()

    filepath = os.path.join(get_prompts_dir(), name)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)


def delete_prompt(name: str):
    """删除 Prompt"""
    conn = get_connection()
    row = conn.execute("SELECT is_default FROM prompts WHERE name = ?", (name,)).fetchone()
    if row and row[0]:
        raise ValueError("Cannot delete default prompt")
    conn.execute("DELETE FROM prompts WHERE name = ?", (name,))
    conn.commit()
