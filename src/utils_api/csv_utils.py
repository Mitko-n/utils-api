"""CSV file reading and writing utilities."""

from __future__ import annotations

import copy
import csv
import logging
from collections.abc import Sequence
from pathlib import Path
from typing import Any, TextIO, cast

from .exceptions import CSVReadError, CSVValidationError, CSVWriteError

logger = logging.getLogger(__name__)


def read_csv_to_list_of_dict(csv_file_path: str | Path | TextIO) -> list[dict[str, str]]:
    """Read a CSV file or text stream and return a list of dictionaries.

    Args:
        csv_file_path: Path to the CSV file or an open text stream (e.g. `io.StringIO`).

    Returns:
        List of dictionaries where keys are column headers and values are strings.

    Raises:
        CSVValidationError: If input is invalid, headers are blank or duplicated, or a row has extra values.
        CSVReadError: If file cannot be read

    Spaces immediately after delimiters are skipped; trailing spaces are preserved.
    Missing cells are returned as empty strings.

    Example:
        >>> data = read_csv_to_list_of_dict("data.csv")
        >>> print(data[0])
        {'name': 'Alice', 'age': '30'}

    """
    logger.debug("CSV read starting", extra={"file_path": str(csv_file_path)})

    if csv_file_path is None:
        raise CSVValidationError("csv_file_path cannot be None")

    if hasattr(csv_file_path, "read"):
        try:
            reader = csv.DictReader(cast(TextIO, csv_file_path), skipinitialspace=True)
            result, headers = _read_csv_rows(reader)
            logger.debug(
                "CSV read completed",
                extra={"file_path": "<stream>", "rows": len(result), "columns": headers},
            )
            return result
        except CSVValidationError:
            raise
        except Exception as e:
            logger.error("CSV read unexpected error", extra={"file_path": "<stream>", "error": str(e)})
            raise CSVReadError(f"Failed to read CSV: {e}") from e

    if not isinstance(csv_file_path, (str, Path)):
        raise CSVValidationError(f"csv_file_path must be string or Path, got {type(csv_file_path).__name__}")

    try:
        path = Path(csv_file_path)

        if not path.exists():
            raise CSVReadError(f"CSV file does not exist: {path.absolute()}")

        if not path.is_file():
            raise CSVReadError(f"Path is not a file: {path.absolute()}")

        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, skipinitialspace=True)
            result, headers = _read_csv_rows(reader)
            logger.debug(
                "CSV read completed",
                extra={"file_path": str(csv_file_path), "rows": len(result), "columns": headers},
            )
            return result

    except (CSVReadError, CSVValidationError) as exc:
        logger.warning("CSV read failed", extra={"file_path": str(csv_file_path), "error": str(exc)})
        raise
    except Exception as e:
        logger.error("CSV read unexpected error", extra={"file_path": str(csv_file_path), "error": str(e)})
        raise CSVReadError(f"Failed to read CSV: {e}") from e


def _read_csv_rows(reader: csv.DictReader) -> tuple[list[dict[str, str]], list[str]]:
    """Validate headers and normalize short rows while preserving CSV strings."""
    fieldnames = reader.fieldnames
    if fieldnames is None:
        raise CSVValidationError("CSV appears to be empty or has no headers")

    headers = list(fieldnames)
    if headers and headers[0].startswith("\ufeff"):
        headers[0] = headers[0].removeprefix("\ufeff")
    if not headers or any(not header.strip() for header in headers):
        raise CSVValidationError("CSV appears to be empty or has no headers")
    if len(set(headers)) != len(headers):
        raise CSVValidationError("CSV contains duplicate headers")
    reader.fieldnames = headers

    result: list[dict[str, str]] = []
    for row_number, row in enumerate(reader, start=2):
        if None in row:
            raise CSVValidationError(f"CSV row {row_number} has more values than headers")
        result.append({key: "" if value is None else value for key, value in row.items()})
    return result, headers


def write_list_of_dict_to_csv(
    list_of_dict: list[dict[str, Any]],
    csv_file_path: str | Path,
    include: str | Sequence[str] | None = None,
    exclude: str | Sequence[str] | None = None,
    missing: str = "...",
) -> None:
    """Write a list of dictionaries to a CSV file.

    Args:
        list_of_dict: List of dictionaries to write
        csv_file_path: Path where CSV file will be written
        include: Include only these keys (str or list of str)
        exclude: Exclude these keys (str or list of str)
        missing: Placeholder for missing keys (default: "...").

    `None` values are written as empty cells; absent keys use `missing`. Other non-string
    values are stringified by the CSV writer.

    Raises:
        CSVValidationError: If parameters are invalid
        CSVWriteError: If file cannot be written

    Examples:
        >>> data = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
        >>> write_list_of_dict_to_csv(data, "output.csv")

        >>> # Include only specific keys
        >>> write_list_of_dict_to_csv(data, "output.csv", include=["name"])

        >>> # Exclude specific keys
        >>> write_list_of_dict_to_csv(data, "output.csv", exclude="age")

    """
    logger.debug("CSV write starting", extra={"file_path": str(csv_file_path), "rows": len(list_of_dict)})

    # Validate parameters
    _validate_csv_write_params(list_of_dict, csv_file_path, include, exclude)

    try:
        if not list_of_dict:
            if include is not None:
                key_list = [include] if isinstance(include, str) else list(include)
                fieldnames = key_list
            else:
                fieldnames = []
            _write_csv_file(csv_file_path, fieldnames, [], missing)
            logger.debug("CSV write completed (empty)", extra={"file_path": str(csv_file_path)})
            return

        # Determine which keys to use
        if include is not None:
            fieldnames, data_to_write = _prepare_with_include_keys(list_of_dict, include, missing)
        elif exclude is not None:
            fieldnames, data_to_write = _prepare_with_exclude_keys(list_of_dict, exclude)
        else:
            fieldnames, data_to_write = _prepare_with_all_keys(list_of_dict)

        # Write CSV file
        _write_csv_file(csv_file_path, fieldnames, data_to_write, missing)
        logger.debug(
            "CSV write completed",
            extra={"file_path": str(csv_file_path), "rows": len(data_to_write), "columns": len(fieldnames)},
        )

    except (CSVValidationError, CSVWriteError) as exc:
        logger.warning("CSV write failed", extra={"file_path": str(csv_file_path), "error": str(exc)})
        raise
    except Exception as e:
        logger.error("CSV write unexpected error", extra={"file_path": str(csv_file_path), "error": str(e)})
        raise CSVWriteError(f"Failed to write CSV: {e}") from e


def _validate_csv_write_params(
    list_of_dict: list[dict[str, Any]],
    csv_file_path: str | Path,
    include: str | Sequence[str] | None,
    exclude: str | Sequence[str] | None,
) -> None:
    """Validate parameters for CSV writing."""
    if not isinstance(list_of_dict, list):
        raise CSVValidationError(f"list_of_dict must be a list, got {type(list_of_dict).__name__}")

    if not all(isinstance(item, dict) for item in list_of_dict):
        raise CSVValidationError("All items in list_of_dict must be dictionaries")

    if not isinstance(csv_file_path, (str, Path)):
        raise CSVValidationError(f"csv_file_path must be string or Path, got {type(csv_file_path).__name__}")

    if include is not None and exclude is not None:
        raise CSVValidationError("Cannot use both 'include' and 'exclude' parameters simultaneously")


def _prepare_with_include_keys(
    list_of_dict: list[dict[str, Any]],
    include: str | Sequence[str],
    missing: str,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Prepare CSV data with only specified keys, supporting nested keys with dot notation."""
    key_list = [include] if isinstance(include, str) else list(include)
    filtered_data = [{k: _get_nested_value(row, k, missing) for k in key_list} for row in list_of_dict]
    return key_list, filtered_data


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


def _prepare_with_exclude_keys(
    list_of_dict: list[dict[str, Any]],
    exclude: str | Sequence[str],
) -> tuple[list[str], list[dict[str, Any]]]:
    """Prepare CSV data excluding specified keys, supporting nested keys with dot notation."""
    exclude_list = [exclude] if isinstance(exclude, str) else list(exclude)
    # Collect all fieldnames in order, excluding specified keys (top-level only)
    fieldnames: list[str] = []
    seen: set[str] = set()
    for row in list_of_dict:
        for k in row:
            if k not in [e for e in exclude_list if "." not in e] and k not in seen:
                seen.add(k)
                fieldnames.append(k)
    # Filter data (remove nested keys as well)
    filtered_data = [_exclude_nested_keys(row, exclude_list) for row in list_of_dict]
    return fieldnames, filtered_data


def _exclude_nested_keys(d: dict, exclude_keys: list[str]):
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


def _prepare_with_all_keys(list_of_dict: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, Any]]]:
    """Prepare CSV data with all keys preserved in order."""
    fieldnames: list[str] = []
    seen: set[str] = set()

    for row in list_of_dict:
        for k in row:
            if k not in seen:
                seen.add(k)
                fieldnames.append(k)

    return fieldnames, list_of_dict


def _write_csv_file(
    csv_file_path: str | Path,
    fieldnames: list[str],
    data: list[dict[str, Any]],
    missing: str,
) -> None:
    """Write data to CSV file."""
    path = Path(csv_file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, restval=missing)
        writer.writeheader()
        writer.writerows(data)


__all__ = [
    "read_csv_to_list_of_dict",
    "write_list_of_dict_to_csv",
]
