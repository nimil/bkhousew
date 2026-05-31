"""
任务领域模型
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TaskCreate(BaseModel):
    """创建任务 DTO"""
    task_name: str = Field(..., min_length=1, max_length=100)
    keyword: str = Field(default="", max_length=200)
    description: str = Field(default="", max_length=500)
    enabled: bool = Field(default=True)

    # 房产筛选条件
    city_code: str = Field(default="bj", max_length=20)
    district_code: str = Field(default="", max_length=50)
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_area: Optional[float] = None
    max_area: Optional[float] = None
    rooms: str = Field(default="", max_length=50)  # e.g. "2室1厅"
    floor_type: str = Field(default="", max_length=20)  # 低/中/高
    orientation: str = Field(default="", max_length=20)  # 南/北/东/西
    decoration: str = Field(default="", max_length=20)  # 毛坯/简装/精装
    house_type: str = Field(default="ershoufang", max_length=30)  # ershoufang/xinfang/zufang

    # 爬虫配置
    max_pages: int = Field(default=5, ge=1, le=20)
    analyze_images: bool = Field(default=True)

    # 调度配置
    cron: str = Field(default="0 */2 * * *")

    # AI 配置
    decision_mode: str = Field(default="ai")  # ai/keyword/both
    keyword_rules: str = Field(default="")
    ai_prompt_base_file: str = Field(default="base_prompt.txt")
    ai_prompt_criteria_file: str = Field(default="house_analysis_prompt.txt")


class TaskUpdate(BaseModel):
    """更新任务 DTO"""
    task_name: Optional[str] = None
    keyword: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None

    city_code: Optional[str] = None
    district_code: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_area: Optional[float] = None
    max_area: Optional[float] = None
    rooms: Optional[str] = None
    floor_type: Optional[str] = None
    orientation: Optional[str] = None
    decoration: Optional[str] = None
    house_type: Optional[str] = None

    max_pages: Optional[int] = None
    analyze_images: Optional[bool] = None
    cron: Optional[str] = None
    decision_mode: Optional[str] = None
    keyword_rules: Optional[str] = None
    ai_prompt_base_file: Optional[str] = None
    ai_prompt_criteria_file: Optional[str] = None


class Task(BaseModel):
    """任务实体"""
    id: int
    task_name: str
    keyword: str = ""
    description: str = ""
    enabled: bool = True
    is_running: bool = False

    # 房产筛选条件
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

    # 爬虫配置
    max_pages: int = 5
    analyze_images: bool = True

    # 调度配置
    cron: str = "0 */2 * * *"

    # AI 配置
    decision_mode: str = "ai"
    keyword_rules: str = ""
    ai_prompt_base_file: str = "base_prompt.txt"
    ai_prompt_criteria_file: str = "house_analysis_prompt.txt"

    # 时间戳
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    last_run_at: Optional[str] = None
    next_run_at: Optional[str] = None


class HouseResult(BaseModel):
    """房源结果模型"""
    id: int
    task_id: int = 0
    keyword: str = ""
    task_name: str = ""
    crawl_time: Optional[str] = None
    title: str = ""
    link: str = ""
    link_unique_key: str = ""

    # 价格
    price: Optional[float] = None
    price_display: str = ""
    unit_price: Optional[float] = None
    unit_price_display: str = ""

    # 房产属性
    area: Optional[float] = None
    rooms: str = ""
    floor: str = ""
    orientation: str = ""
    decoration: str = ""
    house_type: str = ""
    building_age: str = ""
    community: str = ""
    address: str = ""
    district: str = ""

    # AI 分析结果
    is_recommended: bool = False
    analysis_source: str = ""
    keyword_hit_count: int = 0
    ai_summary: str = ""

    # 系统
    status: str = "active"
    image_url: str = ""


class PriceSnapshot(BaseModel):
    """价格快照模型"""
    id: int
    keyword_slug: str = ""
    task_name: str = ""
    snapshot_time: Optional[str] = None
    snapshot_day: Optional[str] = None
    run_id: str = ""
    house_id: str = ""
    title: str = ""
    price: Optional[float] = None
    unit_price: Optional[float] = None
    community: str = ""
    district: str = ""
    link: str = ""


class TaskLog(BaseModel):
    """任务日志模型"""
    id: int
    task_name: str = ""
    run_id: str = ""
    level: str = "INFO"
    message: str = ""
    created_at: Optional[str] = None


class DashboardStats(BaseModel):
    """仪表盘统计"""
    total_tasks: int = 0
    enabled_tasks: int = 0
    running_tasks: int = 0
    total_results: int = 0
    today_results: int = 0
    recommended_results: int = 0
    price_down_count: int = 0
