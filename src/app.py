"""
FastAPI 应用入口 - 生命周期管理、路由注册、SPA 服务
"""
import os
import sys
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

# Windows 上必须使用 ProactorEventLoop 才能支持子进程（Playwright 需要）
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.infrastructure.persistence.sqlite_connection import get_connection
from src.infrastructure.persistence.sqlite_bootstrap import bootstrap_database
from src.services.scheduler_service import SchedulerService

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    logger.info("HouseWatch starting up...")

    # 初始化数据库
    conn = get_connection()
    bootstrap_database(conn)
    logger.info("Database initialized")

    # 启动调度器
    scheduler = SchedulerService.get_instance()
    scheduler.start()
    logger.info("Scheduler started")

    yield

    # 关闭
    logger.info("HouseWatch shutting down...")
    scheduler.stop()
    logger.info("Scheduler stopped")


app = FastAPI(
    title="HouseWatch - 贝壳房源智能监控",
    description="基于 AI 驱动的贝壳找房房源智能监控与分析平台",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
from src.api.routes import tasks, results, logs, settings, prompts, dashboard, websocket

app.include_router(tasks.router)
app.include_router(results.router)
app.include_router(logs.router)
app.include_router(settings.router)
app.include_router(prompts.router)
app.include_router(dashboard.router)
app.include_router(websocket.router)


# SPA 静态文件服务
STATIC_DIR = Path(__file__).parent.parent / "web-ui" / "dist"
if STATIC_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """SPA fallback - 所有非 API 路由返回 index.html"""
        from fastapi.responses import FileResponse

        # 尝试匹配静态文件
        file_path = STATIC_DIR / full_path
        if full_path and file_path.is_file():
            return FileResponse(file_path)

        # 回退到 index.html
        index_path = STATIC_DIR / "index.html"
        if index_path.is_file():
            return FileResponse(index_path)

        return {"message": "HouseWatch API is running. Frontend not built yet."}
