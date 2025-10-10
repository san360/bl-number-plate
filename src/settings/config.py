"""Application configuration and secrets management.

Refactor notes:
 - Removed direct dependency on Streamlit at import time to satisfy Streamlit's
     requirement that `st.set_page_config` be the first Streamlit call.
 - Replaced `@st.cache_data` with `functools.lru_cache` to avoid invoking any
     Streamlit APIs before the page is configured.
 - Lazily accesses `st.secrets` only when available, importing Streamlit inside
     the helper instead of at module import. This keeps configuration pure and
     aligns with SRP (config loading independent of UI framework state).
"""

import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Any


@dataclass(frozen=True)
class APIConfig:
    """API configuration settings."""
    base_url: str
    timeout_seconds: int
    max_retries: int
    rate_limit_per_minute: int


@dataclass(frozen=True)
class UIConfig:
    """UI configuration settings."""
    page_title: str
    page_icon: str
    layout: str


@dataclass(frozen=True)
class ValidationConfig:
    """Validation rules configuration."""
    min_digits: int
    max_digits: int
    allow_zero_ending: bool
    max_custom_numbers: int


@dataclass(frozen=True)
class CacheConfig:
    """Caching configuration."""
    plate_check_ttl_seconds: int
    api_response_ttl_seconds: int


@dataclass(frozen=True)
class AppConfig:
    """Main application configuration."""
    app_name: str
    app_version: str
    debug_mode: bool
    api: APIConfig
    ui: UIConfig
    validation: ValidationConfig
    cache: CacheConfig


def _get_secret_or_env(key: str, default: Any = None) -> Any:
    """Get value from Streamlit secrets (lazily) or environment variable.

    Streamlit is imported lazily so that no Streamlit API is touched during
    module import, preventing premature initialization before
    `st.set_page_config` is called in `main.py`.
    """
    # Attempt to read from Streamlit secrets if Streamlit is available
    try:  # pragma: no cover - defensive import guard
        import streamlit as st  # type: ignore
        value: Any = st.secrets
        for part in key.split('.'):  # Navigate nested keys
            value = value[part]
        return value
    except Exception:
        # Fallback to environment variables
        env_key = key.replace('.', '_').upper()
        env_value: Any = os.getenv(env_key, default)

        if isinstance(env_value, str):
            lowered = env_value.lower()
            if lowered in ("true", "1", "yes", "on"):
                return True
            if lowered in ("false", "0", "no", "off"):
                return False
            # Attempt int conversion, ignore if not int-like
            try:
                return int(env_value)
            except ValueError:
                return env_value
        return env_value


def load_config() -> AppConfig:
    """Load application configuration from secrets and environment."""
    
    # Load API configuration
    api_config = APIConfig(
        base_url=_get_secret_or_env("api.base_url", "https://eauktion.bl.ch"),
        timeout_seconds=_get_secret_or_env("api.timeout_seconds", 30),
        max_retries=_get_secret_or_env("api.max_retries", 3),
        rate_limit_per_minute=_get_secret_or_env("api.rate_limit_per_minute", 60),
    )
    
    # Load UI configuration
    ui_config = UIConfig(
        page_title=_get_secret_or_env("ui.page_title", "Number Plate Checker - Kanton Basel-Landschaft only"),
        page_icon=_get_secret_or_env("ui.page_icon", "🚗"),
        layout=_get_secret_or_env("ui.layout", "wide"),
    )
    
    # Load validation configuration
    validation_config = ValidationConfig(
        min_digits=_get_secret_or_env("validation.min_digits", 5),
        max_digits=_get_secret_or_env("validation.max_digits", 6),
        allow_zero_ending=_get_secret_or_env("validation.allow_zero_ending", False),
        max_custom_numbers=_get_secret_or_env("validation.max_custom_numbers", 1000),
    )
    
    # Load cache configuration
    cache_config = CacheConfig(
        plate_check_ttl_seconds=_get_secret_or_env("cache.plate_check_ttl_seconds", 300),
        api_response_ttl_seconds=_get_secret_or_env("cache.api_response_ttl_seconds", 60),
    )
    
    return AppConfig(
        app_name=_get_secret_or_env("general.app_name", "Number Plate Checker"),
        app_version=_get_secret_or_env("general.app_version", "1.0.0"),
        debug_mode=_get_secret_or_env("general.debug_mode", False),
        api=api_config,
        ui=ui_config,
        validation=validation_config,
        cache=cache_config,
    )


@lru_cache(maxsize=1)
def get_config() -> AppConfig:
    """Get cached application configuration without touching Streamlit APIs.

    Using `lru_cache` keeps this function framework-agnostic and ensures we do
    not call Streamlit before page configuration.
    """
    return load_config()