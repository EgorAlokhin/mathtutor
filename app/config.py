"""Application configuration.

All secrets (API keys, session secret) are loaded from environment / a git-ignored
``.env`` file. Nothing sensitive is hardcoded in source.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "MathTutor"

    # --- Secrets (set in .env; never commit) ---
    anthropic_api_key: str = ""
    desmos_api_key: str = ""
    brave_api_key: str = ""        # Brave Search — grounds advanced topics; optional
    session_secret: str = "dev-insecure-secret-change-me"

    # --- Storage ---
    database_url: str = "sqlite:///data/mathtutor.db"

    # --- Claude model IDs per complexity tier (see app/llm/router.py) ---
    model_haiku: str = "claude-haiku-4-5-20251001"   # simple arithmetic / basic algebra
    model_sonnet: str = "claude-sonnet-4-6"          # statistics, calculus, standard linear algebra
    model_opus: str = "claude-opus-4-8"              # analysis, proofs, advanced linear algebra

    # --- Behaviour / cost controls (user asked to keep API usage modest) ---
    enable_web_search: bool = True       # cross-check complex topics against the internet
    web_search_max_uses: int = 4
    use_classifier_tiebreak: bool = True  # cheap Haiku call only when the heuristic is unsure
    max_tokens_default: int = 1800
    request_timeout_s: float = 120.0

    @property
    def has_anthropic(self) -> bool:
        """True when a plausibly-real Anthropic key is configured."""
        return self.anthropic_api_key.strip().startswith("sk-ant-")

    @property
    def has_brave(self) -> bool:
        return bool(self.brave_api_key.strip())


settings = Settings()
