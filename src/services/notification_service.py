"""
多渠道通知服务
"""
import logging
from typing import List

from src.infrastructure.external.notification_clients.base import NotificationMessage
from src.infrastructure.external.notification_clients.factory import NotificationFactory

logger = logging.getLogger(__name__)


class NotificationService:
    """多渠道通知服务"""

    _instance: "NotificationService" = None

    def __init__(self):
        NotificationFactory.initialize()

    @classmethod
    def get_instance(cls) -> "NotificationService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def notify_house(self, house: dict, analysis: dict = None):
        """发送房源通知"""
        clients = NotificationFactory.get_configured_clients()
        if not clients:
            return

        title = f"🏠 推荐房源: {house.get('community', house.get('title', ''))}"
        body_parts = [
            f"💰 {house.get('price_display', '未知价格')}",
            f"📐 {house.get('area', '?')}㎡ | {house.get('rooms', '?')}",
            f"📍 {house.get('district', '')} {house.get('community', '')}",
        ]

        if analysis and analysis.get("summary"):
            body_parts.append(f"🤖 {analysis['summary']}")

        body = "\n".join(body_parts)
        message = NotificationMessage(
            title=title,
            body=body,
            url=house.get("link", ""),
            image_url=house.get("image_url", ""),
        )

        for client in clients:
            try:
                success = await client.send(message)
                if success:
                    logger.info(f"Notification sent via {client.name}")
                else:
                    logger.warning(f"Notification failed via {client.name}")
            except Exception as e:
                logger.error(f"Notification error via {client.name}: {e}")

    async def send_custom(self, title: str, body: str, url: str = ""):
        """发送自定义通知"""
        clients = NotificationFactory.get_configured_clients()
        message = NotificationMessage(title=title, body=body, url=url)

        for client in clients:
            try:
                await client.send(message)
            except Exception as e:
                logger.error(f"Notification error via {client.name}: {e}")
