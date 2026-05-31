"""
通用工具函数
"""
import hashlib
import re
import uuid
from datetime import datetime
from typing import Optional


def generate_run_id() -> str:
    """生成唯一运行 ID"""
    return datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]


def generate_unique_key(url: str) -> str:
    """根据 URL 生成唯一键"""
    return hashlib.md5(url.encode()).hexdigest()


def slugify(text: str) -> str:
    """将文本转换为 URL-safe slug"""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    return text[:50]


def parse_price_display(price: Optional[float], unit: str = "万") -> str:
    """格式化价格显示"""
    if price is None:
        return ""
    if price >= 10000:
        return f"{price / 10000:.1f}亿"
    return f"{price:.0f}{unit}"


def parse_area_display(area: Optional[float]) -> str:
    """格式化面积显示"""
    if area is None:
        return ""
    return f"{area:.1f}㎡"
