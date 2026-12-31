# Sophos Utilities - Architecture Overview

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/utils-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Architectural overview of `utils_api`, showing module boundaries, workspace configuration discovery, and the shared exception hierarchy.

---

## 🧩 Module Architecture

```mermaid
flowchart TD
    Init["utils_api.__init__"] --> CSV["csv_utils (CSV I/O & dot-notation filtering)"]
    Init --> XML["xml_utils (dict / ElementTree XML I/O)"]
    Init --> Printer["printer (plain, JSON, XML formatting)"]
    Init --> Cfg["config (credentials, INI profiles & output dirs)"]
    CSV --> Nested["_nested (shared dot-notation key lookup & exclusion)"]
    Printer --> Nested
    CSV --> Exc["exceptions (DataUtilsError hierarchy)"]
    XML --> Exc
    Printer --> Exc
```

---

## 🧱 Design Principles

1. **Zero SDK Coupling**: `utils_api` has no dependency on `sfos-api`, `fusion-api`, `fortios-api`, or `netskope-api`, allowing any SDK or script to use it standalone.
2. **Workspace-Aware Configuration Discovery**: `find_credentials_file()` and `get_output_dir()` walk ancestor directories reliably across both standalone package clones and multi-repo workspaces.
3. **Predictable Error Hierarchy**: All I/O and formatting errors inherit from `DataUtilsError`, allowing callers to catch either specific errors (`CSVReadError`, `XMLWriteError`) or the base class.
