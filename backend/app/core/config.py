import os
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PhishGuard AI"
    app_env: str = "development"
    demo_mode: bool = True
    api_v1_prefix: str = "/api/v1"

    database_url: str = (
        "sqlite:////tmp/phishguard.db"
        if os.environ.get("VERCEL")
        else "sqlite:///./phishguard.db"
    )

    analysis_timeout_ms: int = Field(default=8000, ge=1000)
    browser_navigation_timeout_ms: int = Field(default=5000, ge=1000)
    max_redirects: int = Field(default=5, ge=0)
    max_screenshot_bytes: int = Field(default=5_000_000, ge=1)
    max_response_bytes: int = Field(default=5_000_000, ge=1)
    rate_limit_analyze_per_minute: int = Field(default=20, ge=1)

    screenshot_dir: str = "../screenshots"
    brand_data_dir: str = "../data/brands"
    reference_data_dir: str = "../data/references"
    local_threat_dataset: str = "../data/sample/local_threats.json"

    enable_external_metadata: bool = False
    enable_browser_rendering: bool = False
    enable_visual_embeddings: bool = False
    enable_external_threat_feeds: bool = False

    phishtank_api_key: str = ""
    openphish_feed_url: str = ""
    whois_provider_api_key: str = ""

    model_version: str = "not_available"
    model_artifact_path: str = ""

    suspicious_threshold: float = Field(default=50.0, ge=0.0, le=100.0)
    high_risk_threshold: float = Field(default=85.0, ge=0.0, le=100.0)
    heuristic_weight_lexical: float = Field(default=0.35, ge=0.0, le=1.0)
    heuristic_weight_brand_mismatch: float = Field(default=0.25, ge=0.0, le=1.0)
    heuristic_weight_credential: float = Field(default=0.15, ge=0.0, le=1.0)
    heuristic_weight_threat_intel: float = Field(default=0.05, ge=0.0, le=1.0)
    heuristic_weight_demo_fixture: float = Field(default=0.20, ge=0.0, le=1.0)

    enable_ai_explanations: bool = False
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_api_key: SecretStr | None = None
    nvidia_model: str = "openai/gpt-oss-20b"
    nvidia_temperature: float = Field(default=1.0, ge=0.0, le=2.0)
    nvidia_top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    nvidia_max_tokens: int = Field(default=4_096, ge=1)
    nvidia_enable_thinking: bool = False
    nvidia_reasoning_budget: int = Field(default=0, ge=0)
    ai_request_timeout_s: float = Field(default=20.0, ge=1.0)

    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
