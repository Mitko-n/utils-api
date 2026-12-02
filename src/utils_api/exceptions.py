"""Custom exception classes for data utilities."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


# Base exception
class DataUtilsError(Exception):
    """Base exception class for data_utils module."""


# Print exceptions
class PrintDataError(DataUtilsError):
    """Exception raised for errors in print_data function."""


# CSV exceptions
class CSVError(DataUtilsError):
    """Base exception class for CSV operations."""


class CSVReadError(CSVError):
    """Exception raised when reading CSV files fails."""


class CSVWriteError(CSVError):
    """Exception raised when writing CSV files fails."""


class CSVValidationError(CSVError):
    """Exception raised when CSV data validation fails."""


# XML exceptions
class XMLDataError(DataUtilsError):
    """Base exception class for XML operations."""


class XMLReadError(XMLDataError):
    """Exception raised when reading XML files fails."""


class XMLWriteError(XMLDataError):
    """Exception raised when writing XML files fails."""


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
]
