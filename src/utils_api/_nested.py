"""Internal helpers for nested dictionary key lookup and exclusion using dot notation."""

from __future__ import annotations

import copy
from typing import Any


def get_nested_value(d: dict[str, Any], path: str, missing: str) -> Any:
    """Get a value from a nested dict using a dot-notation path."""
    current: Any = d
    for key in path.split("."):
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return missing
    return current


def remove_nested_key(d: dict[str, Any], path: str) -> None:
    """Remove a nested key from a dict in place using a dot-notation path."""
    keys = path.split(".")
    current: Any = d
    for key in keys[:-1]:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return
    if isinstance(current, dict):
        current.pop(keys[-1], None)


def exclude_nested_keys(d: dict[str, Any], exclude_keys: list[str]) -> dict[str, Any]:
    """Return a deep copy of `d` with all `exclude_keys` (dot notation) removed."""
    result = copy.deepcopy(d)
    for path in exclude_keys:
        remove_nested_key(result, path)
    return result
