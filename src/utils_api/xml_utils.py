"""XML file reading and writing utilities."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from pathlib import Path

import xmltodict

from .exceptions import XMLDataError, XMLReadError, XMLWriteError

logger = logging.getLogger(__name__)


def read_xml(file_path: str | Path) -> dict:
    """Read an XML file and return as a dictionary.

    Args:
        file_path: Path to the XML file

    Returns:
        Dictionary representation of the XML

    Raises:
        XMLReadError: If file cannot be read or parsed

    Entity declarations are disabled by the parser and cause parsing to fail.

    Example:
        >>> data = read_xml("config.xml")
        >>> print(data["root"]["name"])

    """
    logger.debug("XML read starting", extra={"file_path": str(file_path)})

    try:
        path = Path(file_path)

        if not path.exists():
            raise XMLReadError(f"XML file does not exist: {path.absolute()}")

        if not path.is_file():
            raise XMLReadError(f"Path is not a file: {path.absolute()}")

        with open(path, encoding="utf-8-sig") as f:
            content = f.read()

        result = xmltodict.parse(content, disable_entities=True)
        logger.debug("XML read completed", extra={"file_path": str(file_path)})
        return result

    except XMLReadError as exc:
        logger.warning("XML read failed", extra={"file_path": str(file_path), "error": str(exc)})
        raise
    except Exception as e:
        logger.error("XML read unexpected error", extra={"file_path": str(file_path), "error": str(e)})
        raise XMLReadError(f"Failed to read XML: {e}") from e


def write_xml(data: dict | ET.Element, file_path: str | Path) -> None:
    """Write a dictionary or Element to an XML file.

    Args:
        data: Dictionary or ElementTree.Element to write
        file_path: Path where XML file will be written

    Raises:
        XMLDataError: If data type is invalid
        XMLWriteError: If file cannot be written

    Examples:
        >>> data = {"root": {"name": "Alice", "age": 30}}
        >>> write_xml(data, "output.xml")

        >>> element = ET.Element("root")
        >>> write_xml(element, "output.xml")

    """
    logger.debug("XML write starting", extra={"file_path": str(file_path)})

    try:
        # Convert Element to dict if needed
        if isinstance(data, ET.Element):
            xml_str = ET.tostring(data, encoding="unicode")
            data = xmltodict.parse(xml_str, disable_entities=True)

        if not isinstance(data, dict):
            raise XMLDataError(f"Invalid data type for XML writing: {type(data).__name__}. Expected dict or ET.Element")

        # Generate pretty XML string
        xml_str = xmltodict.unparse(data, pretty=True)

        # Write to file
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8-sig") as f:
            f.write(xml_str)

        logger.debug("XML write completed", extra={"file_path": str(file_path), "size": len(xml_str)})

    except XMLDataError as exc:
        logger.warning("XML write failed", extra={"file_path": str(file_path), "error": str(exc)})
        raise
    except Exception as e:
        logger.error("XML write unexpected error", extra={"file_path": str(file_path), "error": str(e)})
        raise XMLWriteError(f"Failed to write XML: {e}") from e


__all__ = [
    "read_xml",
    "write_xml",
]
