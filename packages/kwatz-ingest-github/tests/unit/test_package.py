"""Smoke test: kwatz_ingest_github is installed and imports."""

import pytest

import kwatz_ingest_github

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_ingest_github.__doc__
