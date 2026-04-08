"""MemU service factory for creating MemoryService instances."""

from typing import Any

from memu.app import MemoryService

from config.memu import build_memu_config
from config.settings import Settings


def _deep_merge(base: dict, override: dict) -> dict:
    """Merge override into base dict recursively. Override wins on conflicts."""
    merged = {**base}
    for key, val in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(val, dict):
            merged[key] = _deep_merge(merged[key], val)
        else:
            merged[key] = val
    return merged


def create_memory_service(
    settings: Settings | None = None,
    memorize_config: dict[str, Any] | None = None,
    retrieve_config: dict[str, Any] | None = None,
) -> MemoryService:
    if settings is None:
        settings = Settings()

    memu_config = build_memu_config(settings)

    kwargs = {**memu_config}
    if memorize_config:
        base = kwargs.get("memorize_config", {})
        kwargs["memorize_config"] = _deep_merge(base, memorize_config)
    if retrieve_config:
        kwargs["retrieve_config"] = retrieve_config

    return MemoryService(**kwargs)
