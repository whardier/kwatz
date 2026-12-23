"""Smoke test: kwatz_core is installed and imports."""

import pytest

import kwatz_core

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_core.__doc__
