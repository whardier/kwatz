"""Smoke test: kwatz_ingest_jira_cloud is installed and imports."""

import pytest

import kwatz_ingest_jira_cloud

pytestmark = pytest.mark.unit


def test_package_imports() -> None:
    assert kwatz_ingest_jira_cloud.__doc__
