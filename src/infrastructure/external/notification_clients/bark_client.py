"""
Bark iOS 通知客户端
"""
import httpx
from src.infrastructure.external.notification_clients.base import BaseNotificationClient, NotificationMessage
from src.infrastructure.config.settings import notification_settings


class BarkClient(BaseNotificationClient):
    """Bark iOS 推送"""

    @property
    def name(self) -> str:
        return "bark"

    def is_configured(self) -> bool:
        s = notification_settings
        return bool(s.bark_url and s.bark_device_key)

    async def send(self, message: NotificationMessage) -> bool:
        if not self.is_configured():
            return False

        s = notification_settings
        url = f"{s.bark_url.rstrip('/')}/{s.bark_device_key}"
        payload = {
            "title": message.title,
            "body": message.body,
            "url": message.url,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200
        except Exception:
            return False
