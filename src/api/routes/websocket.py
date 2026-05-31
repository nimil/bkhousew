"""
WebSocket 实时推送
"""
import json
import logging
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)

router = APIRouter()


class ConnectionManager:
    """WebSocket 连接管理器"""

    _instance: "ConnectionManager" = None

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    @classmethod
    def get_instance(cls) -> "ConnectionManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected, total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected, total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """广播消息到所有连接"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        self.active_connections -= disconnected

    async def send_event(self, event_type: str, data: dict):
        """发送事件"""
        await self.broadcast({
            "type": event_type,
            "data": data,
        })


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    manager = ConnectionManager.get_instance()
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # 客户端消息处理（如心跳）
            try:
                msg = json.loads(data)
                if msg.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
