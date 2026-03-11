"""Misc helper utilities."""

from __future__ import annotations

import typing as _t
from pathlib import Path


def root_dir() -> Path:
    """Return project root based on this file location."""
    return Path(__file__).resolve().parents[2]


T = _t.TypeVar("T")
