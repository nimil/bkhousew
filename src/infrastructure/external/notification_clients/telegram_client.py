"""
Telegram 通知客户端
"""
import httpx
from src.infrastructure.external.notification_clients.base import BaseNotificationClient, NotificationMessage
from src.infrastructure.config.settings import notification_settings


class TelegramClient(BaseNotificationClient):
    """Telegram Bot 推送"""

    @property
    def name(self) -> str:
        return "telegram"

    def is_configured(self) -> bool:
        s = notification_settings
        return bool(s.telegram_bot_token and s.telegram_chat_id)

    async def send(self, message: NotificationMessage) -> bool:
        if not self.is_configured():
            return False

        s = notification_settings
        url = f"https://api.telegram.org/bot{s.telegram_bot_token}/sendMessage"
        text = f"*{message.title}*\n\n{message.body}"
        if message.url:
            text += f"\n\n[查看详情]({message.url})"

        payload = {
            "chat_id": s.telegram_chat_id,
            "text": text,
            "parse_mode": "Markdown",
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200
        except Exception:
            return False
