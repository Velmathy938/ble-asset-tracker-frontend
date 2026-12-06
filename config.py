"""Startup configuration. Mode selection is explicit: DEMO_FIXTURES=true|false."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional
from urllib.parse import urlparse

DEFAULT_API_BASE_URL = "http://127.0.0.1:8000"
_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


class ConfigError(ValueError):
    """Raised when configuration is invalid; the app shows it and stops."""


@dataclass(frozen=True)
class Config:
    api_base_url: str
    demo_fixtures: bool
    poll_seconds: float


def _parse_bool(name: str, raw: str) -> bool:
    value = raw.strip().lower()
    if value in _TRUE:
        return True
    if value in _FALSE:
        return False
    raise ConfigError(f"{name} must be true or false, got {raw!r}")


def load_config(env: Optional[Mapping[str, str]] = None) -> Config:
    if env is None:
        try:
            from dotenv import load_dotenv

            load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
        except ImportError:  # python-dotenv is optional at runtime
            pass
        env = os.environ

    base = env.get("API_BASE_URL", DEFAULT_API_BASE_URL).strip().rstrip("/")
    parsed = urlparse(base)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ConfigError(f"API_BASE_URL must be an http(s) URL, got {base!r}")

    demo = _parse_bool("DEMO_FIXTURES", env.get("DEMO_FIXTURES", "false"))

    raw_poll = env.get("POLL_SECONDS", "2").strip()
    try:
        poll = float(raw_poll)
    except ValueError:
        raise ConfigError(f"POLL_SECONDS must be a number, got {raw_poll!r}") from None
    if not (0.5 <= poll <= 60):
        raise ConfigError(f"POLL_SECONDS must be between 0.5 and 60, got {poll}")

    return Config(api_base_url=base, demo_fixtures=demo, poll_seconds=poll)
