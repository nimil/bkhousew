"""
企业微信机器人通知客户端
"""
import httpx
from src.infrastructure.external.notification_clients.base import BaseNotificationClient, NotificationMessage
from src.infrastructure.config.settings import notification_settings


class WecomBotClient(BaseNotificationClient):
    """企业微信 Webhook 机器人推送"""

    @property
    def name(self) -> str:
        return "wecom_bot"

    def is_configured(self) -> bool:
        return bool(notification_settings.wecom_webhook_url)

    async def send(self, message: NotificationMessage) -> bool:
        if not self.is_configured():
            return False

        url = notification_settings.wecom_webhook_url
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "content": f"**{message.title}**\n\n{message.body}",
            },
        }
        if message.url:
            payload["markdown"]["content"] += f"\n\n[查看详情]({message.url})"

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200 and resp.json().get("errcode", -1) == 0
        except Exception:
            return False
