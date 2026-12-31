"""Credential and INI profile discovery utilities."""

from __future__ import annotations

import configparser
from pathlib import Path


def _strip_ini_quotes(value: str) -> str:
    """Strip optional matching surrounding quotes from an INI value."""
    stripped = value.strip()
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ("'", '"'):
        return stripped[1:-1]
    return stripped


def find_credentials_file(
    filename: str = "config.ini",
    start_dir: str | Path | None = None,
) -> Path:
    """Locate `.credentials/<filename>` by walking up from `start_dir` or CWD.

    Args:
        filename: File name inside the `.credentials` directory (default: `"config.ini"`).
        start_dir: Optional starting directory or file path. Defaults to `Path.cwd()`.

    Returns:
        Resolved `Path` to the located credentials file.

    Raises:
        FileNotFoundError: If no `.credentials/<filename>` file is found in any ancestor directory.

    """
    search_roots: list[Path] = []
    if start_dir is not None:
        base = Path(start_dir).expanduser().resolve()
        search_roots.append(base.parent if base.is_file() else base)
    cwd = Path.cwd().resolve()
    if cwd not in search_roots:
        search_roots.append(cwd)

    seen: set[Path] = set()
    for root in search_roots:
        for candidate_dir in (root, *root.parents):
            if candidate_dir in seen:
                continue
            seen.add(candidate_dir)
            candidate = candidate_dir / ".credentials" / filename
            if candidate.is_file():
                return candidate

    raise FileNotFoundError(
        f"Could not find '.credentials/{filename}' in {search_roots[0]} or any parent directory. "
        "Copy '.credentials/config.ini.example' to '.credentials/config.ini' and populate your credentials."
    )


def load_ini_profile(
    profile: str,
    config_path: str | Path | None = None,
    *,
    start_dir: str | Path | None = None,
) -> dict[str, str]:
    """Load key/value pairs from a named profile in an INI credentials file.

    Args:
        profile: Section name (or `"DEFAULT"`) to read from the INI file.
        config_path: Optional explicit path to the INI file. When omitted,
            `find_credentials_file` is used to locate `.credentials/config.ini`.
        start_dir: Optional starting directory passed to `find_credentials_file`.

    Returns:
        Dictionary of stripped configuration values for the requested profile.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        ValueError: If `profile` is not present in the configuration file.

    """
    resolved_path = (
        Path(config_path).expanduser().resolve()
        if config_path is not None
        else find_credentials_file("config.ini", start_dir=start_dir)
    )
    if not resolved_path.is_file():
        raise FileNotFoundError(f"Config file not found: {resolved_path}")

    parser = configparser.ConfigParser()
    parser.read(resolved_path, encoding="utf-8")
    if profile not in parser or (profile == "DEFAULT" and not parser.defaults()):
        raise ValueError(f"Profile '{profile}' not found in {resolved_path}")

    return {key: _strip_ini_quotes(val) for key, val in parser[profile].items()}


def get_output_dir(
    relative_dir: str | Path | None = None,
    *,
    subdir: str = "output",
    start_dir: str | Path | None = None,
    create: bool = False,
) -> Path:
    """Resolve an artifact output directory anchored to a notebook/script location.

    Args:
        relative_dir: Optional directory path relative to the workspace root
            (located via the ancestor directory containing `.credentials`).
        subdir: Subdirectory name under the anchored directory (default: `"output"`).
        start_dir: Optional explicit file or directory path (e.g. `__file__`).
        create: Create the directory if it does not yet exist (default: `False`).

    Returns:
        Resolved `Path` to the target output directory.

    """
    base: Path | None = None
    if start_dir is not None:
        resolved = Path(start_dir).expanduser().resolve()
        base = resolved.parent if resolved.is_file() else resolved
    elif relative_dir is not None:
        cwd = Path.cwd().resolve()
        rel_path = Path(relative_dir)
        standalone_rel = Path(*rel_path.parts[1:]) if len(rel_path.parts) > 1 else None
        for candidate_dir in (cwd, *cwd.parents):
            if (candidate_dir / ".credentials").is_dir():
                rel_target = candidate_dir / rel_path
                if rel_target.is_dir():
                    base = rel_target
                    break
                if standalone_rel is not None:
                    standalone_target = candidate_dir / standalone_rel
                    if standalone_target.is_dir():
                        base = standalone_target
                        break

    if base is None:
        base = Path.cwd().resolve()

    out_dir = base / subdir if subdir else base
    if create:
        out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


__all__ = [
    "find_credentials_file",
    "get_output_dir",
    "load_ini_profile",
]
