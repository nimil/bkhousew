"""
ntfy.sh 通知客户端
"""
import httpx
from src.infrastructure.external.notification_clients.base import BaseNotificationClient, NotificationMessage
from src.infrastructure.config.settings import notification_settings


class NtfyClient(BaseNotificationClient):
    """ntfy.sh 通知"""

    @property
    def name(self) -> str:
        return "ntfy"

    def is_configured(self) -> bool:
        s = notification_settings
        return bool(s.ntfy_url and s.ntfy_topic)

    async def send(self, message: NotificationMessage) -> bool:
        if not self.is_configured():
            return False

        s = notification_settings
        url = f"{s.ntfy_url.rstrip('/')}/{s.ntfy_topic}"
        headers = {
            "Title": message.title,
            "Priority": s.ntfy_priority,
            "Click": message.url,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, data=message.body.encode("utf-8"), headers=headers)
                return resp.status_code == 200
        except Exception:
            return False
