"""
任务管理 API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException

from src.domain.models.task import Task, TaskCreate, TaskUpdate
from src.api.dependencies import (
    get_task_service, get_scheduler_service, get_process_service,
    get_task_generation, verify_token,
)
from src.services.task_service import TaskService
from src.services.scheduler_service import SchedulerService
from src.services.process_service import ProcessService
from src.services.task_generation_service import TaskGenerationService
from src.domain.models.task_generation import TaskGenerationRequest

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("", response_model=List[Task])
async def list_tasks(
    service: TaskService = Depends(get_task_service),
    _=Depends(verify_token),
):
    return service.get_all_tasks()


@router.post("", response_model=Task)
async def create_task(
    data: TaskCreate,
    service: TaskService = Depends(get_task_service),
    scheduler: SchedulerService = Depends(get_scheduler_service),
    _=Depends(verify_token),
):
    try:
        task = service.create_task(data)
        if task.enabled:
            scheduler.add_job(task)
        return task
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# 静态路径放在动态路径 /{task_id} 之前
@router.post("/generate")
async def generate_task(
    request: TaskGenerationRequest,
    generation_service: TaskGenerationService = Depends(get_task_generation),
    _=Depends(verify_token),
):
    result = await generation_service.generate_task(request.description)
    if not result:
        raise HTTPException(status_code=500, detail="Task generation failed")
    return result


@router.get("/{task_id}", response_model=Task)
async def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    _=Depends(verify_token),
):
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=Task)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    service: TaskService = Depends(get_task_service),
    scheduler: SchedulerService = Depends(get_scheduler_service),
    _=Depends(verify_token),
):
    try:
        task = service.update_task(task_id, data)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        # 更新调度
        if task.enabled:
            scheduler.add_job(task)
        else:
            scheduler.remove_job(f"task_{task.id}")
        return task
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    scheduler: SchedulerService = Depends(get_scheduler_service),
    _=Depends(verify_token),
):
    scheduler.remove_job(f"task_{task_id}")
    if not service.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted"}


@router.post("/{task_id}/toggle")
async def toggle_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    scheduler: SchedulerService = Depends(get_scheduler_service),
    _=Depends(verify_token),
):
    task = service.toggle_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.enabled:
        scheduler.add_job(task)
    else:
        scheduler.remove_job(f"task_{task.id}")
    return task


@router.post("/{task_id}/run")
async def run_task_now(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    scheduler: SchedulerService = Depends(get_scheduler_service),
    _=Depends(verify_token),
):
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.is_running:
        raise HTTPException(status_code=409, detail="Task is already running")
    # 异步执行任务
    import asyncio
    asyncio.create_task(scheduler.run_task_now(task_id))
    return {"message": "Task started"}
