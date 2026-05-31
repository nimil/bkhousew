"""
通知客户端基类
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class NotificationMessage:
    title: str
    body: str
    url: str = ""
    image_url: str = ""


class BaseNotificationClient(ABC):
    """通知客户端抽象基类"""

    @abstractmethod
    async def send(self, message: NotificationMessage) -> bool:
        """发送通知，返回是否成功"""
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """检查是否已配置"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """客户端名称"""
        pass
