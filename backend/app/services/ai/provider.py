import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from pydantic import SecretStr

from app.core.config import Settings

try:
    from openai import OpenAI, OpenAIError
except ImportError:  # pragma: no cover - covered by provider status.
    OpenAI = None  # type: ignore[assignment]
    OpenAIError = None  # type: ignore[assignment]


class AIProviderUnavailable(RuntimeError):
    """Raised when the optional external AI provider cannot be used."""


AI_PROVIDER_EXCEPTIONS = (
    (AIProviderUnavailable, ValueError, OpenAIError)
    if OpenAIError is not None
    else (AIProviderUnavailable, ValueError)
)


@dataclass(frozen=True)
class AIProviderStatus:
    provider: str
    base_url: str
    model: str
    enabled: bool
    configured: bool
    sdk_available: bool
    risk_scoring_enabled: bool
    status: str
    usage: str


@dataclass(frozen=True)
class AICompletionResult:
    content: str
    reasoning_content: str | None
    model: str
    duration_ms: int


def _has_secret(secret: SecretStr | None) -> bool:
    return bool(secret and secret.get_secret_value().strip())


def get_ai_provider_status(settings: Settings) -> AIProviderStatus:
    configured = _has_secret(settings.nvidia_api_key)
    sdk_available = OpenAI is not None

    if not settings.enable_ai_explanations:
        status = "Disabled by configuration."
    elif not configured:
        status = "NVIDIA API key is not configured."
    elif not sdk_available:
        status = "OpenAI-compatible SDK is not installed."
    else:
        status = "Ready."

    return AIProviderStatus(
        provider="nvidia",
        base_url=settings.nvidia_base_url,
        model=settings.nvidia_model,
        enabled=settings.enable_ai_explanations,
        configured=configured,
        sdk_available=sdk_available,
        risk_scoring_enabled=False,
        status=status,
        usage=(
            "Optional explanation assistant only. This provider is not used "
            "for phishing risk scoring in the MVP foundation."
        ),
    )


class NvidiaAIProvider:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _client(self) -> OpenAI:
        status = get_ai_provider_status(self.settings)
        if status.status != "Ready.":
            raise AIProviderUnavailable(status.status)

        assert OpenAI is not None
        assert self.settings.nvidia_api_key is not None
        return OpenAI(
            base_url=self.settings.nvidia_base_url,
            api_key=self.settings.nvidia_api_key.get_secret_value(),
            timeout=self.settings.ai_request_timeout_s,
        )

    def completion(self, prompt: str, max_tokens: int | None = None) -> AICompletionResult:
        if not prompt.strip():
            raise ValueError("Prompt must not be empty.")

        request: dict[str, Any] = {
            "model": self.settings.nvidia_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.settings.nvidia_temperature,
            "top_p": self.settings.nvidia_top_p,
            "max_tokens": max_tokens or self.settings.nvidia_max_tokens,
            "stream": False,
        }
        if self.settings.nvidia_enable_thinking or self.settings.nvidia_reasoning_budget:
            request["extra_body"] = {
                "chat_template_kwargs": {
                    "enable_thinking": self.settings.nvidia_enable_thinking
                },
                "reasoning_budget": self.settings.nvidia_reasoning_budget,
            }

        start = time.perf_counter()
        completion = self._client().chat.completions.create(**request)
        duration_ms = round((time.perf_counter() - start) * 1000)
        message = completion.choices[0].message
        reasoning = getattr(message, "reasoning_content", None)
        return AICompletionResult(
            content=message.content or "",
            reasoning_content=reasoning,
            model=self.settings.nvidia_model,
            duration_ms=duration_ms,
        )

    def stream_completion(self, prompt: str) -> Iterator[tuple[str, str]]:
        if not prompt.strip():
            raise ValueError("Prompt must not be empty.")

        request: dict[str, Any] = {
            "model": self.settings.nvidia_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.settings.nvidia_temperature,
            "top_p": self.settings.nvidia_top_p,
            "max_tokens": self.settings.nvidia_max_tokens,
            "stream": True,
        }
        if self.settings.nvidia_enable_thinking or self.settings.nvidia_reasoning_budget:
            request["extra_body"] = {
                "chat_template_kwargs": {
                    "enable_thinking": self.settings.nvidia_enable_thinking
                },
                "reasoning_budget": self.settings.nvidia_reasoning_budget,
            }

        completion = self._client().chat.completions.create(**request)

        for chunk in completion:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            reasoning = getattr(delta, "reasoning_content", None)
            if reasoning:
                yield ("reasoning", reasoning)
            if delta.content is not None:
                yield ("content", delta.content)


def build_analysis_explanation_prompt(signals: dict, evidence: list[str]) -> str:
    return (
        "You are PhishGuard AI's analyst-facing explanation assistant. "
        "Summarize the deterministic phishing analysis below in 4 short bullets. "
        "Do not change the risk score or classification. Do not claim proof of "
        "malicious intent. Clearly say ML/visual/metadata are not evaluated when "
        "that is what the signals show.\n\n"
        f"Classification: {signals.get('classification')}\n"
        f"Risk score: {signals.get('risk_score')}\n"
        f"Target brand: {signals.get('brand', {}).get('target_brand')}\n"
        f"Lexical score: {signals.get('lexical', {}).get('lexical_score')}\n"
        f"Credential score: {signals.get('credential', {}).get('credential_intention_score')}\n"
        f"Brand mismatch: {signals.get('brand', {}).get('brand_domain_mismatch')}\n"
        f"ML status: {signals.get('ml', {}).get('status')}\n"
        f"Visual status: {signals.get('visual', {}).get('status')}\n"
        "Evidence:\n"
        + "\n".join(f"- {item}" for item in evidence[:10])
    )
