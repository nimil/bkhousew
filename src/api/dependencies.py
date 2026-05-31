"""
API 依赖注入 - 全局服务实例管理
"""
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasicCredentials, HTTPBearer

from src.services.task_service import TaskService
from src.services.scheduler_service import SchedulerService
from src.services.process_service import ProcessService
from src.services.result_storage_service import ResultStorageService
from src.services.dashboard_service import DashboardService
from src.services.notification_config_service import NotificationConfigService
from src.services.notification_service import NotificationService
from src.services.price_history_service import PriceHistoryService
from src.services.config_service import ConfigService
from src.services.task_generation_service import TaskGenerationService
from src.services.result_export_service import ResultExportService
from src.services.result_blacklist_service import ResultBlacklistService
from src.services.task_log_cleanup_service import TaskLogService
from src.infrastructure.config.settings import app_settings

security = HTTPBearer(auto_error=False)


# 服务单例
_task_service: Optional[TaskService] = None
_scheduler_service: Optional[SchedulerService] = None
_process_service: Optional[ProcessService] = None
_result_storage: Optional[ResultStorageService] = None
_dashboard_service: Optional[DashboardService] = None
_notification_config: Optional[NotificationConfigService] = None
_notification_service: Optional[NotificationService] = None
_price_history: Optional[PriceHistoryService] = None
_config_service: Optional[ConfigService] = None
_task_generation: Optional[TaskGenerationService] = None
_result_export: Optional[ResultExportService] = None
_result_blacklist: Optional[ResultBlacklistService] = None
_task_log: Optional[TaskLogService] = None


def get_task_service() -> TaskService:
    global _task_service
    if _task_service is None:
        _task_service = TaskService()
    return _task_service


def get_scheduler_service() -> SchedulerService:
    global _scheduler_service
    if _scheduler_service is None:
        _scheduler_service = SchedulerService.get_instance()
    return _scheduler_service


def get_process_service() -> ProcessService:
    global _process_service
    if _process_service is None:
        _process_service = ProcessService.get_instance()
    return _process_service


def get_result_storage() -> ResultStorageService:
    global _result_storage
    if _result_storage is None:
        _result_storage = ResultStorageService()
    return _result_storage


def get_dashboard_service() -> DashboardService:
    global _dashboard_service
    if _dashboard_service is None:
        _dashboard_service = DashboardService()
    return _dashboard_service


def get_notification_config() -> NotificationConfigService:
    global _notification_config
    if _notification_config is None:
        _notification_config = NotificationConfigService()
    return _notification_config


def get_notification_service() -> NotificationService:
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService.get_instance()
    return _notification_service


def get_price_history() -> PriceHistoryService:
    global _price_history
    if _price_history is None:
        _price_history = PriceHistoryService()
    return _price_history


def get_config_service() -> ConfigService:
    global _config_service
    if _config_service is None:
        _config_service = ConfigService()
    return _config_service


def get_task_generation() -> TaskGenerationService:
    global _task_generation
    if _task_generation is None:
        _task_generation = TaskGenerationService()
    return _task_generation


def get_result_export() -> ResultExportService:
    global _result_export
    if _result_export is None:
        _result_export = ResultExportService()
    return _result_export


def get_result_blacklist() -> ResultBlacklistService:
    global _result_blacklist
    if _result_blacklist is None:
        _result_blacklist = ResultBlacklistService()
    return _result_blacklist


def get_task_log() -> TaskLogService:
    global _task_log
    if _task_log is None:
        _task_log = TaskLogService()
    return _task_log


# JWT 认证
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, app_settings.jwt_secret, algorithm="HS256")


def verify_token(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = jwt.decode(credentials.credentials, app_settings.jwt_secret, algorithms=["HS256"])
        return payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
