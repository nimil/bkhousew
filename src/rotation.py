"""
代理轮换池管理
"""
import logging
import random
from typing import Optional, List

from src.infrastructure.config.settings import scraper_settings

logger = logging.getLogger(__name__)


class ProxyRotation:
    """代理轮换池"""

    def __init__(self):
        self._proxies: List[str] = []
        self._current_index = 0
        self._load_proxies()

    def _load_proxies(self):
        """加载代理列表"""
        proxy_url = scraper_settings.proxy_url
        if proxy_url:
            # 支持逗号分隔的多个代理
            self._proxies = [p.strip() for p in proxy_url.split(",") if p.strip()]
            logger.info(f"Loaded {len(self._proxies)} proxies")

    def get_proxy(self) -> Optional[str]:
        """获取当前代理"""
        if not self._proxies:
            return None
        proxy = self._proxies[self._current_index % len(self._proxies)]
        return proxy

    def rotate(self) -> Optional[str]:
        """轮换到下一个代理"""
        if not self._proxies:
            return None
        self._current_index = (self._current_index + 1) % len(self._proxies)
        return self.get_proxy()

    def get_random_proxy(self) -> Optional[str]:
        """随机选择代理"""
        if not self._proxies:
            return None
        return random.choice(self._proxies)

    def add_proxy(self, proxy: str):
        """添加代理"""
        if proxy and proxy not in self._proxies:
            self._proxies.append(proxy)

    def remove_proxy(self, proxy: str):
        """移除代理"""
        if proxy in self._proxies:
            self._proxies.remove(proxy)

    @property
    def proxy_count(self) -> int:
        return len(self._proxies)
