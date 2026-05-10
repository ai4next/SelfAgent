"""应用配置"""
from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """全局配置"""

    # 应用
    app_name: str = "AI Digital Twin"
    debug: bool = False
    secret_key: str = "change-me-in-production"
    allowed_hosts: list[str] = ["*"]

    # 数据库
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/ai_digital_twin"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Milvus
    milvus_host: str = "localhost"
    milvus_port: int = 19530

    # LLM
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com/v1"
    llm_model: str = "deepseek-chat"
    embedding_model: str = "BAAI/bge-m3"

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket_raw: str = "raw-content"
    minio_bucket_processed: str = "processed"

    # 微信支付
    wechat_app_id: str = ""
    wechat_mch_id: str = ""
    wechat_api_key: str = ""
    wechat_pay_notify_url: str = "https://your-domain.com/api/v1/orders/pay-callback"

    # 支付宝
    alipay_app_id: str = ""
    alipay_private_key: str = ""

    # 分账
    default_platform_ratio: float = 0.30
    default_ip_owner_ratio: float = 0.70
    min_withdrawal: float = 100.0

    # 服务端口
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()