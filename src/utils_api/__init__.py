"""Data utilities for CSV, XML, configuration, and pretty-printing."""

from __future__ import annotations

from .config import (
    find_credentials_file,
    get_output_dir,
    load_ini_profile,
)
from .csv_utils import (
    read_csv_to_list_of_dict,
    write_list_of_dict_to_csv,
)
from .exceptions import (
    CSVError,
    CSVReadError,
    CSVValidationError,
    CSVWriteError,
    DataUtilsError,
    PrintDataError,
    XMLDataError,
    XMLReadError,
    XMLWriteError,
)
from .printer import print_data
from .xml_utils import (
    read_xml,
    write_xml,
)

__version__ = "0.9.2"

__all__ = [
    "CSVError",
    "CSVReadError",
    "CSVValidationError",
    "CSVWriteError",
    "DataUtilsError",
    "PrintDataError",
    "XMLDataError",
    "XMLReadError",
    "XMLWriteError",
    "find_credentials_file",
    "get_output_dir",
    "load_ini_profile",
    "print_data",
    "read_csv_to_list_of_dict",
    "read_xml",
    "write_list_of_dict_to_csv",
    "write_xml",
]
