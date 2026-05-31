"""
运行日志查看 API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query

from src.domain.models.task import TaskLog
from src.api.dependencies import get_task_log, verify_token
from src.services.task_log_cleanup_service import TaskLogService

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.get("")
async def list_logs(
    task_name: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    service: TaskLogService = Depends(get_task_log),
    _=Depends(verify_token),
):
    logs = service.get_logs(task_name=task_name, level=level, limit=limit, offset=offset)
    return {"items": logs, "limit": limit, "offset": offset}


@router.post("/cleanup")
async def cleanup_logs(
    service: TaskLogService = Depends(get_task_log),
    _=Depends(verify_token),
):
    service.cleanup_old_logs()
    return {"message": "Old logs cleaned up"}
