"""
仪表盘统计 API
"""
from fastapi import APIRouter, Depends

from src.api.dependencies import get_dashboard_service, verify_token
from src.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_stats(
    service: DashboardService = Depends(get_dashboard_service),
    _=Depends(verify_token),
):
    return service.get_stats()


@router.get("/recent-recommended")
async def get_recent_recommended(
    limit: int = 10,
    service: DashboardService = Depends(get_dashboard_service),
    _=Depends(verify_token),
):
    return service.get_recent_results(limit=limit)
