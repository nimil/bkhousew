"""
Cron 表达式工具
"""
from croniter import croniter
from datetime import datetime
from typing import Optional


def validate_cron(expression: str) -> bool:
    """验证 Cron 表达式是否有效"""
    try:
        croniter(expression)
        return True
    except (ValueError, KeyError):
        return False


def get_next_run_time(expression: str, from_time: Optional[datetime] = None) -> Optional[datetime]:
    """获取下次运行时间"""
    try:
        if from_time is None:
            from_time = datetime.now()
        cron = croniter(expression, from_time)
        return cron.get_next(datetime)
    except (ValueError, KeyError):
        return None
