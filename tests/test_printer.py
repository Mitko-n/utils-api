from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from typing import Any, cast

import pytest

from utils_api import PrintDataError
from utils_api.printer import print_data


def test_print_data_plain_json_title_and_numbering(capsys: pytest.CaptureFixture[str]) -> None:
    print_data([{"id": 1}, {"id": 2}], numbering=True, total=True, title="Records")

    assert capsys.readouterr().out == "Records\n001/002: {'id': 1}\n002/002: {'id': 2}\n"

    print_data({"name": "Zoë"}, output_format="json")
    assert json.loads(capsys.readouterr().out) == {"name": "Zoë"}


def test_print_data_xml_formats_and_element_input(capsys: pytest.CaptureFixture[str]) -> None:
    print_data("<root><item>value</item></root>", output_format="xml")
    assert "<root>" in capsys.readouterr().out

    print_data("<root><item>value</item></root>", output_format="xml_as_json")
    assert json.loads(capsys.readouterr().out) == {"root": {"item": "value"}}

    element = ET.fromstring("<root><item>value</item></root>")
    print_data(element, output_format="xml")
    assert "<item>value</item>" in capsys.readouterr().out

    print_data(element, output_format="xml_as_json")
    assert json.loads(capsys.readouterr().out) == {"root": {"item": "value"}}

    print_data({"root": {"item": "value"}}, output_format="json_as_xml")
    assert "<item>value</item>" in capsys.readouterr().out

    print_data([{"item": "value"}], output_format="json_as_xml")
    assert "<root>" in capsys.readouterr().out


def test_print_data_filters_nested_keys_and_uses_missing_value(capsys: pytest.CaptureFixture[str]) -> None:
    rows = [{"user": {"name": "Alice", "password": "hidden"}}]
    print_data(rows, output_format="json", include=["user.name", "user.email"], missing="N/A")
    assert json.loads(capsys.readouterr().out) == {"user.name": "Alice", "user.email": "N/A"}

    print_data(rows, output_format="json", exclude=["user.password"])
    output = capsys.readouterr().out
    assert "password" not in output
    assert "Alice" in output


@pytest.mark.parametrize("data", [None, [], {}])
def test_print_data_empty_values_only_print_title(data: object, capsys: pytest.CaptureFixture[str]) -> None:
    print_data(data, title="Empty")
    assert capsys.readouterr().out == "Empty\n"


def test_print_data_rejects_invalid_format_filter_and_xml(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(PrintDataError, match="output_format must be"):
        print_data({}, output_format=cast(Any, "yaml"))
    with pytest.raises(PrintDataError, match="Cannot use both"):
        print_data({"id": 1}, include=["id"], exclude=["id"])
    with pytest.raises(PrintDataError, match="all elements"):
        print_data({"id": 1}, include=cast(Any, [1]))
    with pytest.raises(PrintDataError, match="Failed to print XML"):
        print_data("<root>", output_format="xml")
    with pytest.raises(PrintDataError, match="entities are disabled"):
        print_data(
            '<!DOCTYPE root [<!ENTITY example "expanded">]><root>&example;</root>',
            output_format="xml_as_json",
        )
    with pytest.raises(PrintDataError, match="json_as_xml expects"):
        print_data("not a mapping", output_format="json_as_xml")
    assert capsys.readouterr().out == ""
