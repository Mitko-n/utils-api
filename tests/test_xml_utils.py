from __future__ import annotations

import builtins
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, cast

import pytest

from utils_api import XMLDataError, XMLReadError, XMLWriteError
from utils_api.xml_utils import read_xml, write_xml


def test_read_xml_supports_utf8_bom_and_namespaces(tmp_path: Path) -> None:
    file_path = tmp_path / "namespaced.xml"
    file_path.write_bytes('\ufeff<ns:root xmlns:ns="urn:example"><ns:item>value</ns:item></ns:root>'.encode("utf-8"))

    assert read_xml(file_path) == {
        "ns:root": {
            "@xmlns:ns": "urn:example",
            "ns:item": "value",
        }
    }


def test_read_write_xml_round_trip_and_create_parent_directory(tmp_path: Path) -> None:
    data = {"root": {"name": "Alice", "details": {"active": "true"}}}
    file_path = tmp_path / "nested" / "config.xml"

    write_xml(data, file_path)

    assert file_path.read_bytes().startswith(b"\xef\xbb\xbf")
    assert read_xml(file_path) == data


def test_write_xml_accepts_element_tree_element(tmp_path: Path) -> None:
    root = ET.Element("root", {"version": "1"})
    ET.SubElement(root, "child").text = "value"
    file_path = tmp_path / "element.xml"

    write_xml(root, file_path)

    assert read_xml(file_path) == {"root": {"@version": "1", "child": "value"}}


def test_read_xml_rejects_missing_malformed_and_entity_xml(tmp_path: Path) -> None:
    with pytest.raises(XMLReadError, match="does not exist"):
        read_xml(tmp_path / "missing.xml")

    malformed = tmp_path / "malformed.xml"
    malformed.write_text("<root>", encoding="utf-8")
    with pytest.raises(XMLReadError, match="Failed to read XML"):
        read_xml(malformed)

    entity_document = tmp_path / "entity.xml"
    entity_document.write_text(
        '<!DOCTYPE root [<!ENTITY example "expanded">]><root>&example;</root>',
        encoding="utf-8",
    )
    with pytest.raises(XMLReadError, match="entities are disabled"):
        read_xml(entity_document)


def test_read_xml_rejects_directory_and_wraps_permission_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(XMLReadError, match="not a file"):
        read_xml(tmp_path)

    file_path = tmp_path / "restricted.xml"
    file_path.write_text("<root />", encoding="utf-8")
    real_open = builtins.open

    def denied_open(path: Any, *args: Any, **kwargs: Any) -> Any:
        if Path(path) == file_path:
            raise PermissionError("access denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", denied_open)
    with pytest.raises(XMLReadError, match="access denied"):
        read_xml(file_path)


def test_write_xml_rejects_invalid_data_and_wraps_permission_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(XMLDataError, match=r"Expected dict or ET\.Element"):
        write_xml(cast(Any, 1), tmp_path / "invalid.xml")

    file_path = tmp_path / "restricted.xml"
    real_open = builtins.open

    def denied_open(path: Any, *args: Any, **kwargs: Any) -> Any:
        if Path(path) == file_path:
            raise PermissionError("access denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", denied_open)
    with pytest.raises(XMLWriteError, match="access denied"):
        write_xml({"root": "value"}, file_path)
