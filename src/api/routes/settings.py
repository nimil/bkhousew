"""
系统设置 API
"""
import json
import logging
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional, List

from src.api.dependencies import get_config_service, get_notification_config, verify_token
from src.services.config_service import ConfigService
from src.services.notification_config_service import NotificationConfigService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingUpdate(BaseModel):
    key: str
    value: str


@router.get("")
async def get_settings(
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    return service.get_all()


@router.put("")
async def update_setting(
    data: SettingUpdate,
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    service.set(data.key, data.value)
    return {"message": "Setting updated"}


@router.delete("/{key}")
async def delete_setting(
    key: str,
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    service.delete(key)
    return {"message": "Setting deleted"}


@router.get("/notification-channels")
async def get_notification_channels(
    service: NotificationConfigService = Depends(get_notification_config),
    _=Depends(verify_token),
):
    return service.get_all_channels()


@router.post("/notification-channels/{channel_name}/test")
async def test_notification_channel(
    channel_name: str,
    service: NotificationConfigService = Depends(get_notification_config),
    _=Depends(verify_token),
):
    return await service.test_channel(channel_name)


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login")
async def login(data: LoginRequest):
    from src.infrastructure.config.settings import app_settings
    from src.api.dependencies import create_access_token

    if data.username != app_settings.web_username or data.password != app_settings.web_password:
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": data.username})
    return {"access_token": token, "token_type": "bearer"}


# ===== 贝壳 Cookie 配置 =====

COOKIE_CONFIG_KEY = "beike_cookies"


class CookieItem(BaseModel):
    name: str
    value: str
    domain: str = ".ke.com"
    path: str = "/"


class CookieConfigUpdate(BaseModel):
    cookies: List[CookieItem]


@router.get("/beike-cookies")
async def get_beike_cookies(
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    """获取贝壳 Cookie 配置"""
    raw = service.get(COOKIE_CONFIG_KEY)
    if raw:
        try:
            cookies = json.loads(raw)
            return {"cookies": cookies, "configured": True}
        except json.JSONDecodeError:
            pass
    return {"cookies": [], "configured": False}


@router.put("/beike-cookies")
async def update_beike_cookies(
    data: CookieConfigUpdate,
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    """保存贝壳 Cookie 配置"""
    cookies_list = [c.model_dump() for c in data.cookies]
    service.set(COOKIE_CONFIG_KEY, json.dumps(cookies_list, ensure_ascii=False))
    logger.info(f"Updated beike cookies: {len(cookies_list)} items")
    return {"message": "Cookies updated", "count": len(cookies_list)}


@router.delete("/beike-cookies")
async def delete_beike_cookies(
    service: ConfigService = Depends(get_config_service),
    _=Depends(verify_token),
):
    """删除贝壳 Cookie 配置"""
    service.delete(COOKIE_CONFIG_KEY)
    return {"message": "Cookies deleted"}
