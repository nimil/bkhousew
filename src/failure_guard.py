"""
任务失败保护机制
"""
import time
import logging
from typing import Dict

logger = logging.getLogger(__name__)

# 最大连续失败次数，超过后自动禁用任务
MAX_CONSECUTIVE_FAILURES = 5
# 失败冷却时间（秒）
FAILURE_COOLDOWN = 300


class FailureGuard:
    """任务失败保护 - 连续失败时自动禁用任务"""

    _instance: "FailureGuard" = None

    def __init__(self):
        self._failure_counts: Dict[int, int] = {}
        self._last_failure_time: Dict[int, float] = {}

    @classmethod
    def get_instance(cls) -> "FailureGuard":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def record_failure(self, task_id: int):
        """记录任务失败"""
        self._failure_counts[task_id] = self._failure_counts.get(task_id, 0) + 1
        self._last_failure_time[task_id] = time.time()

        count = self._failure_counts[task_id]
        if count >= MAX_CONSECUTIVE_FAILURES:
            logger.warning(
                f"Task {task_id} has failed {count} times consecutively, "
                f"consider disabling it"
            )

    def record_success(self, task_id: int):
        """记录任务成功，重置失败计数"""
        self._failure_counts.pop(task_id, None)
        self._last_failure_time.pop(task_id, None)

    def should_skip(self, task_id: int) -> bool:
        """判断是否应该跳过该任务（冷却中）"""
        count = self._failure_counts.get(task_id, 0)
        if count < MAX_CONSECUTIVE_FAILURES:
            return False

        last_failure = self._last_failure_time.get(task_id, 0)
        if time.time() - last_failure < FAILURE_COOLDOWN:
            return True

        return False

    def get_failure_count(self, task_id: int) -> int:
        return self._failure_counts.get(task_id, 0)

    def reset(self, task_id: int):
        """重置任务失败状态"""
        self._failure_counts.pop(task_id, None)
        self._last_failure_time.pop(task_id, None)
