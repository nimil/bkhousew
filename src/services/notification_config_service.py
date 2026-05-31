"""
通知配置管理服务
"""
import logging
from typing import Dict, List

from src.infrastructure.external.notification_clients.factory import NotificationFactory

logger = logging.getLogger(__name__)


class NotificationConfigService:
    """通知配置管理"""

    def get_all_channels(self) -> List[Dict]:
        """获取所有通知渠道状态"""
        clients = NotificationFactory.get_all_clients()
        return [
            {
                "name": client.name,
                "configured": client.is_configured(),
            }
            for client in clients
        ]

    async def test_channel(self, channel_name: str) -> Dict:
        """测试通知渠道"""
        clients = NotificationFactory.get_all_clients()
        for client in clients:
            if client.name == channel_name:
                if not client.is_configured():
                    return {"success": False, "message": f"渠道 {channel_name} 未配置"}
                try:
                    from src.infrastructure.external.notification_clients.base import NotificationMessage
                    msg = NotificationMessage(
                        title="HouseWatch 测试通知",
                        body="这是一条测试通知，如果您收到了说明配置正确。",
                    )
                    success = await client.send(msg)
                    return {
                        "success": success,
                        "message": "测试成功" if success else "测试失败",
                    }
                except Exception as e:
                    return {"success": False, "message": str(e)}

        return {"success": False, "message": f"未知渠道: {channel_name}"}
