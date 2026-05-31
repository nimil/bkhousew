"""
通知客户端工厂
"""
from typing import List
from src.infrastructure.external.notification_clients.base import BaseNotificationClient
from src.infrastructure.external.notification_clients.ntfy_client import NtfyClient
from src.infrastructure.external.notification_clients.bark_client import BarkClient
from src.infrastructure.external.notification_clients.telegram_client import TelegramClient
from src.infrastructure.external.notification_clients.wecom_bot_client import WecomBotClient
from src.infrastructure.external.notification_clients.webhook_client import WebhookClient


class NotificationFactory:
    """通知客户端工厂 - 管理所有已配置的通知渠道"""

    _clients: List[BaseNotificationClient] = None

    @classmethod
    def initialize(cls):
        """初始化所有通知客户端"""
        cls._clients = [
            NtfyClient(),
            BarkClient(),
            TelegramClient(),
            WecomBotClient(),
            WebhookClient(),
        ]

    @classmethod
    def get_configured_clients(cls) -> List[BaseNotificationClient]:
        """获取所有已配置的客户端"""
        if cls._clients is None:
            cls.initialize()
        return [c for c in cls._clients if c.is_configured()]

    @classmethod
    def get_all_clients(cls) -> List[BaseNotificationClient]:
        """获取所有客户端"""
        if cls._clients is None:
            cls.initialize()
        return cls._clients
