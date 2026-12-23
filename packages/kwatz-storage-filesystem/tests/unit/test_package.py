"""Smoke test: kwatz_storage_filesystem is installed and imports."""

import pytest

import kwatz_storage_filesystem

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_storage_filesystem.__doc__
