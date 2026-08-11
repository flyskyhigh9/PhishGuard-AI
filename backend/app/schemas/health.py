from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    status: str
    app_name: str
    app_env: str
    demo_mode: bool
    api_version: str


class ModelInfoResponse(BaseModel):
    model_version: str
    model_available: bool
    model_type: str
    artifact_path: str | None
    status: str

    model_config = ConfigDict(protected_namespaces=())


class AIProviderStatusResponse(BaseModel):
    provider: str
    base_url: str
    model: str
    enabled: bool
    configured: bool
    sdk_available: bool
    risk_scoring_enabled: bool
    status: str
    usage: str

    model_config = ConfigDict(protected_namespaces=())


class AIProviderProbeResponse(BaseModel):
    provider: str
    model: str
    enabled: bool
    configured: bool
    ready: bool
    status: str
    duration_ms: int | None = None
    response_preview: str | None = None
    reasoning_received: bool = False

    model_config = ConfigDict(protected_namespaces=())
