"""Smoke test: kwatz_server is installed and imports."""

import pytest

import kwatz_server

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_server.__doc__
