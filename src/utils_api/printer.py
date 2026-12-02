"""Pretty-printing utilities for Python data structures, JSON, and XML."""

from __future__ import annotations

import contextlib
import copy
import json
import logging
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from typing import Any
from xml.parsers.expat import ExpatError

import xmltodict

from .exceptions import PrintDataError

logger = logging.getLogger(__name__)


def print_data(
    data: Any,
    output_format: str = "plain",
    numbering: bool = False,
    total: bool = False,
    include: str | Sequence[str] | None = None,
    exclude: str | Sequence[str] | None = None,
    missing: str = "...",
    title: str | None = None,
) -> None:
    """Pretty-print Python data structures, JSON, and XML.

    Args:
        data: Data to print (dict, list, str, ET.Element, etc.)
        output_format: Output format - "plain", "json", "xml", "xml_as_json", "json_as_xml"
        numbering: Add line numbers to list items
        total: Show total count with line numbers (e.g., "001/100")
        include: Include only these keys (str or list of str)
        exclude: Exclude these keys (str or list of str)
        missing: Placeholder for missing keys (default: "...")
        title: Optional title printed on its own line before data output

    Raises:
        PrintDataError: If parameters are invalid or printing fails

    XML input is parsed with entity expansion disabled.

    Examples:
        >>> print_data({"name": "Alice", "age": 30}, output_format="json")
        >>> print_data([{"id": 1}, {"id": 2}], numbering=True)
        >>> print_data(data, include=["name", "email"])
        >>> print_data(data, title="Users")

    """
    logger.debug(
        "Print operation starting",
        extra={
            "format": output_format,
            "numbering": numbering,
            "has_filter": include is not None or exclude is not None,
        },
    )

    # Validate parameters
    _validate_print_params(output_format, numbering, total, include, exclude, missing, title)

    # Print title before main output, when provided.
    if title is not None:
        print(title)

    # Handle XML formats
    if output_format in {"xml", "xml_as_json", "json_as_xml"}:
        _print_xml_formats(data, output_format, numbering, total, include, exclude, missing)
        return

    # Handle None or empty list/dict data
    if data is None:
        return
    if data == []:
        return
    if data == {}:
        return

    # Handle key filtering (keys or exclude)
    if include is not None or exclude is not None:
        _print_with_filtering(data, output_format, numbering, total, include, exclude, missing)
        return

    # Default printing (no filtering)
    _print_default(data, output_format, numbering, total)


def _validate_print_params(
    output_format: str,
    numbering: bool,
    total: bool,
    include: str | Sequence[str] | None,
    exclude: str | Sequence[str] | None,
    missing: str,
    title: str | None,
) -> None:
    """Validate print_data parameters."""
    if not isinstance(output_format, str):
        raise PrintDataError(f"output_format must be a string, got {type(output_format).__name__}")

    if output_format not in {"plain", "json", "xml", "xml_as_json", "json_as_xml"}:
        raise PrintDataError(
            f"output_format must be 'plain', 'json', 'xml', 'xml_as_json', or 'json_as_xml', got '{output_format}'"
        )

    if not isinstance(numbering, bool):
        raise PrintDataError(f"numbering must be a boolean, got {type(numbering).__name__}")

    if not isinstance(total, bool):
        raise PrintDataError(f"total must be a boolean, got {type(total).__name__}")

    if not isinstance(missing, str):
        raise PrintDataError(f"missing must be a string, got {type(missing).__name__}")

    if title is not None and not isinstance(title, str):
        raise PrintDataError(f"title must be a string or None, got {type(title).__name__}")

    # Validate include and exclude
    if include is not None and exclude is not None:
        raise PrintDataError("Cannot use both 'include' and 'exclude' parameters simultaneously")

    if include is not None:
        _validate_key_list(include, "include")

    if exclude is not None:
        _validate_key_list(exclude, "exclude")


def _validate_key_list(include: str | Sequence[str], param_name: str) -> None:
    """Validate include or exclude parameter."""
    if not isinstance(include, (str, list, tuple)):
        raise PrintDataError(f"{param_name} must be a string or sequence, got {type(include).__name__}")

    key_list = [include] if isinstance(include, str) else include
    if not all(isinstance(k, str) for k in key_list):
        raise PrintDataError(f"all elements in {param_name} must be strings")


def _print_xml_formats(
    data: Any,
    output_format: str,
    numbering: bool,
    total: bool,
    include: str | Sequence[str] | None,
    exclude: str | Sequence[str] | None,
    missing: str,
) -> None:
    """Handle XML format printing."""
    try:
        if output_format == "xml":
            _print_xml(data)
        elif output_format == "xml_as_json":
            _print_xml_as_json(data, numbering, total, include, exclude, missing)
        elif output_format == "json_as_xml":
            _print_json_as_xml(data)
    except (PrintDataError, ExpatError, ValueError) as e:
        raise PrintDataError(f"Failed to print XML: {e}") from e


def _print_xml(data: Any) -> None:
    """Print XML data with pretty formatting."""
    if isinstance(data, str):
        xml_dict = xmltodict.parse(data, disable_entities=True)
        xml_str = xmltodict.unparse(xml_dict, pretty=True)
        print(xml_str)
    elif isinstance(data, ET.Element):
        xml_str = ET.tostring(data, encoding="unicode")
        xml_dict = xmltodict.parse(xml_str, disable_entities=True)
        xml_str = xmltodict.unparse(xml_dict, pretty=True)
        print(xml_str)
    else:
        raise PrintDataError(f"Invalid type for XML data: {type(data).__name__}")


def _print_xml_as_json(
    data: Any,
    numbering: bool,
    total: bool,
    include: str | Sequence[str] | None,
    exclude: str | Sequence[str] | None,
    missing: str,
) -> None:
    """Convert XML to dict and print as JSON."""
    if isinstance(data, str):
        data_dict = xmltodict.parse(data, disable_entities=True)
    elif isinstance(data, ET.Element):
        xml_str = ET.tostring(data, encoding="unicode")
        data_dict = xmltodict.parse(xml_str, disable_entities=True)
    else:
        raise PrintDataError(f"Invalid type for XML data: {type(data).__name__}")

    print_data(
        data_dict,
        output_format="json",
        numbering=numbering,
        total=total,
        include=include,
        exclude=exclude,
        missing=missing,
    )


def _print_json_as_xml(data: Any) -> None:
    """Convert dict/list to XML and print."""
    if not isinstance(data, (dict, list)):
        raise PrintDataError(f"json_as_xml expects dict or list, got {type(data).__name__}")

    xml_data = data if isinstance(data, dict) else {"root": data}
    xml_str = xmltodict.unparse(xml_data, pretty=True)
    print(xml_str)


def _print_with_filtering(
    data: Any,
    output_format: str,
    numbering: bool,
    total: bool,
    include: str | Sequence[str] | None,
    exclude: str | Sequence[str] | None,
    missing: str,
) -> None:
    """Print data with key filtering (include or exclude)."""
    # Prepare key lists
    include_keys = _normalize_keys(include) if include is not None else None
    exclude_keys = _normalize_keys(exclude) if exclude is not None else None

    # Convert data to list of dicts
    data_list = _normalize_to_dict_list(data)

    total_count = len(data_list)
    width = max(3, len(str(total_count)))

    # Print each item
    for i, item in enumerate(data_list, start=1):
        filtered_item = _filter_dict(item, include_keys, exclude_keys, missing)
        formatted = _format_item(
            filtered_item,
            i,
            width,
            total_count,
            output_format,
            numbering,
            total,
        )
        print(formatted)


def _normalize_keys(include: str | Sequence[str]) -> list[str]:
    """Normalize include parameter to a list."""
    return [include] if isinstance(include, str) else list(include)


def _normalize_to_dict_list(data: Any) -> list[dict]:
    """Convert data to list of dicts for processing."""
    if isinstance(data, dict):
        return [data]

    if isinstance(data, list):
        if not data:
            return []

        if not all(isinstance(d, dict) for d in data):
            raise PrintDataError("All items in list must be dictionaries when using include/exclude parameter")
        return data

    raise PrintDataError(
        f"data must be a dict or list of dicts when using include/exclude parameter, got {type(data).__name__}"
    )


def _filter_dict(
    item: dict,
    include_keys: list[str] | None,
    exclude_keys: list[str] | None,
    missing: str,
) -> dict:
    """Filter dictionary by include or exclude keys, supporting nested keys with dot notation."""
    if include_keys is not None:
        return {k: _get_nested_value(item, k, missing) for k in include_keys}
    if exclude_keys is not None:
        return _exclude_nested_keys(item, exclude_keys)
    return item


def _get_nested_value(d: dict, path: str, missing: str):
    """Get a value from a nested dict using dot notation path."""
    keys = path.split(".")
    current = d
    for k in keys:
        if isinstance(current, dict) and k in current:
            current = current[k]
        else:
            return missing
    return current


def _exclude_nested_keys(d: dict, exclude_keys: list[str]) -> dict:
    """Return a copy of d with all exclude_keys (dot notation) removed."""
    result = copy.deepcopy(d)
    for path in exclude_keys:
        _remove_nested_key(result, path)
    return result


def _remove_nested_key(d: dict, path: str):
    """Remove a nested key from a dict using dot notation."""
    keys = path.split(".")
    current = d
    for k in keys[:-1]:
        if isinstance(current, dict) and k in current:
            current = current[k]
        else:
            return
    if isinstance(current, dict):
        current.pop(keys[-1], None)


def _format_item(
    item: Any,
    index: int | None,
    width: int,
    total_count: int | None,
    output_format: str,
    numbering: bool,
    total: bool,
) -> str:
    """Format a single item for printing."""
    # Build prefix
    prefix = ""
    if numbering and index is not None:
        if total and total_count is not None:
            prefix = f"{index:0{width}}/{total_count:0{width}}: "
        else:
            prefix = f"{index:0{width}}: "

    # Format content
    if output_format == "json":
        formatted = None
        with contextlib.suppress(TypeError, ValueError):
            formatted = json.dumps(item, indent=4, ensure_ascii=False, sort_keys=False, default=str)
        if formatted is None:
            return f"{prefix}{item}"
        # Indent continuation lines
        if prefix:
            formatted = formatted.replace("\n", "\n" + " " * len(prefix))
        return f"{prefix}{formatted}"

    return f"{prefix}{item}"


def _print_default(
    data: Any,
    output_format: str,
    numbering: bool,
    total: bool,
) -> None:
    """Print data without filtering."""
    if not isinstance(data, list):
        # Single item
        print(_format_item(data, None, 3, None, output_format, numbering, total))
        return

    # List of items
    total_count = len(data)
    width = max(3, len(str(total_count)))

    for i, item in enumerate(data, start=1):
        formatted = _format_item(item, i, width, total_count, output_format, numbering, total)
        print(formatted)
    return


__all__ = ["print_data"]
