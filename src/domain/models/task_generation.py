"""
任务生成模型 - AI 自然语言创建任务
"""
from pydantic import BaseModel
from typing import Optional


class TaskGenerationRequest(BaseModel):
    """自然语言创建任务请求"""
    description: str


class TaskGenerationResult(BaseModel):
    """AI 生成的任务配置"""
    task_name: str
    keyword: str
    city_code: str = "bj"
    district_code: str = ""
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_area: Optional[float] = None
    max_area: Optional[float] = None
    rooms: str = ""
    floor_type: str = ""
    orientation: str = ""
    decoration: str = ""
    house_type: str = "ershoufang"
    cron: str = "0 */2 * * *"
    confidence: float = 0.0
