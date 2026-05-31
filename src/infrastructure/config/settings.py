"""
统一配置管理模块
使用 Pydantic Settings 进行类型安全的配置管理
"""
try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
    _USING_PYDANTIC_SETTINGS = True
except ImportError:
    from pydantic import BaseSettings
    _USING_PYDANTIC_SETTINGS = False

from pydantic import Field
from typing import Optional


def _env_field(default, env_name: str, **kwargs):
    if _USING_PYDANTIC_SETTINGS:
        return Field(default, validation_alias=env_name, **kwargs)
    return Field(default, env=env_name, **kwargs)


if _USING_PYDANTIC_SETTINGS:
    class _EnvSettings(BaseSettings):
        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            extra="ignore",
            protected_namespaces=(),
        )
else:
    class _EnvSettings(BaseSettings):
        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            extra = "ignore"
            protected_namespaces = ()


class AISettings(_EnvSettings):
    """AI模型配置"""
    api_key: Optional[str] = _env_field(None, "AI_API_KEY")
    base_url: str = _env_field("https://api.openai.com/v1", "AI_BASE_URL")
    model_name: str = _env_field("gpt-4o", "AI_MODEL")
    max_tokens: int = _env_field(1024, "AI_MAX_TOKENS")
    skip_analysis: bool = _env_field(False, "SKIP_AI_ANALYSIS")

    def is_configured(self) -> bool:
        return bool(self.api_key and self.base_url and self.model_name)


class NotificationSettings(_EnvSettings):
    """通知服务配置"""
    ntfy_url: Optional[str] = _env_field(None, "NTFY_URL")
    ntfy_topic: Optional[str] = _env_field(None, "NTFY_TOPIC")
    ntfy_priority: str = _env_field("default", "NTFY_PRIORITY")
    bark_url: Optional[str] = _env_field(None, "BARK_URL")
    bark_device_key: Optional[str] = _env_field(None, "BARK_DEVICE_KEY")
    telegram_bot_token: Optional[str] = _env_field(None, "TELEGRAM_BOT_TOKEN")
    telegram_chat_id: Optional[str] = _env_field(None, "TELEGRAM_CHAT_ID")
    wecom_webhook_url: Optional[str] = _env_field(None, "WECOM_WEBHOOK_URL")
    webhook_url: Optional[str] = _env_field(None, "WEBHOOK_URL")

    def has_any_notification_configured(self) -> bool:
        return any([
            self.ntfy_url and self.ntfy_topic,
            self.bark_url and self.bark_device_key,
            self.telegram_bot_token and self.telegram_chat_id,
            self.wecom_webhook_url,
            self.webhook_url,
        ])


class ScraperSettings(_EnvSettings):
    """爬虫相关配置"""
    headless: bool = _env_field(True, "SCRAPER_HEADLESS")
    request_interval: int = _env_field(3, "SCRAPER_REQUEST_INTERVAL", ge=1)
    max_retries: int = _env_field(3, "SCRAPER_MAX_RETRIES", ge=1)
    proxy_url: Optional[str] = _env_field(None, "SCRAPER_PROXY_URL")
    max_pages: int = _env_field(5, "SCRAPER_MAX_PAGES", ge=1)


class AppSettings(_EnvSettings):
    """应用主配置"""
    host: str = _env_field("0.0.0.0", "APP_HOST")
    port: int = _env_field(8765, "APP_PORT")
    log_level: str = _env_field("INFO", "APP_LOG_LEVEL")
    db_path: str = _env_field("./data/housewatch.db", "DB_PATH")
    web_username: str = _env_field("admin", "LOGIN_USERNAME")
    web_password: str = _env_field("admin123", "LOGIN_PASSWORD")
    jwt_secret: str = _env_field("change-this-to-a-random-secret", "JWT_SECRET")
    task_log_retention_days: int = _env_field(7, "TASK_LOG_RETENTION_DAYS", ge=1)


# 全局单例
ai_settings = AISettings()
notification_settings = NotificationSettings()
scraper_settings = ScraperSettings()
app_settings = AppSettings()
