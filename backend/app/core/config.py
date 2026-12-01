from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    llm_chat_model: str = ""
    llm_chat_api_key: str = ""
    llm_chat_base_url: str = ""

    llm_title_model: str = ""
    llm_title_api_key: str = ""
    llm_title_base_url: str = ""

    embedding_model: str = ""
    embedding_api_key: str = ""
    embedding_base_url: str = ""

    rerank_api_url: str = ""
    rerank_api_key: str = ""
    rerank_model: str = ""

    database_url: str = ""
    redis_url: str = ""

    minio_endpoint: str = ""
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = ""

    aliyun_access_key_id: str = ""
    aliyun_access_key_secret: str = ""
    aliyun_sms_sign_name: str = ""
    aliyun_sms_template_code: str = ""

    jwt_secret: str = ""
    jwt_expire_minutes: int = 1440

    chunk_size: int = 200
    chunk_overlap: int = 50
    short_memory_window: int = 8

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
