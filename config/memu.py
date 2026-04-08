"""MemU configuration for memory service."""

import logging
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from config.settings import Settings

logger = logging.getLogger(__name__)


class MemUUser(BaseModel):
    user_id: str
    agent_id: str | None = None


def build_memu_llm_profiles(settings: Settings) -> dict[str, Any]:
    return {
        "default": {
            "api_key": settings.OPENAI_API_KEY,
            "base_url": settings.OPENAI_BASE_URL,
            "chat_model": settings.DEFAULT_LLM_MODEL,
        },
        "embedding": {
            "api_key": settings.EMBEDDING_API_KEY or settings.OPENAI_API_KEY,
            "base_url": settings.EMBEDDING_BASE_URL,
            "embed_model": settings.EMBEDDING_MODEL,
        },
    }


def load_prompt_overrides(path: str) -> dict[str, Any] | None:
    """Load custom prompt overrides from a YAML file.

    The YAML structure should match memu-py's MemorizeConfig.memory_type_prompts:
        profile:
          rules:
            ordinal: 30
            prompt: |
              # Rules
              ...
          examples:
            ordinal: 60
            prompt: |
              # Examples
              ...
        event:
          rules:
            ordinal: 30
            prompt: |
              ...
    """
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        logger.warning("PROMPT_CONFIG_PATH=%s does not exist, using defaults", path)
        return None
    try:
        with p.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if data and isinstance(data, dict):
            logger.info("Loaded prompt overrides from %s (types: %s)", path, list(data.keys()))
            return data
        logger.warning("PROMPT_CONFIG_PATH=%s is empty or invalid, using defaults", path)
        return None
    except Exception:
        logger.exception("Failed to load prompt overrides from %s", path)
        return None


def build_memu_config(settings: Settings) -> dict[str, Any]:
    config: dict[str, Any] = {
        "llm_profiles": build_memu_llm_profiles(settings),
        "database_config": {
            "metadata_store": {
                "provider": "postgres",
                "ddl_mode": "create",
                "dsn": settings.DATABASE_URL,
            }
        },
        "user_config": {"model": MemUUser},
    }

    prompt_overrides = load_prompt_overrides(settings.PROMPT_CONFIG_PATH)
    if prompt_overrides:
        config["memorize_config"] = {"memory_type_prompts": prompt_overrides}

    return config
