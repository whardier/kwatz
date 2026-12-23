"""Smoke test: kwatz_cli is installed and imports."""

import pytest

import kwatz_cli

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_cli.__doc__
