"""
通用 Webhook 通知客户端
"""
import httpx
from src.infrastructure.external.notification_clients.base import BaseNotificationClient, NotificationMessage
from src.infrastructure.config.settings import notification_settings


class WebhookClient(BaseNotificationClient):
    """通用 Webhook 推送"""

    @property
    def name(self) -> str:
        return "webhook"

    def is_configured(self) -> bool:
        return bool(notification_settings.webhook_url)

    async def send(self, message: NotificationMessage) -> bool:
        if not self.is_configured():
            return False

        payload = {
            "title": message.title,
            "body": message.body,
            "url": message.url,
            "image_url": message.image_url,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(notification_settings.webhook_url, json=payload)
                return resp.status_code < 400
        except Exception:
            return False
