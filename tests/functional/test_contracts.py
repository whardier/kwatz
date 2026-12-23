"""A planted violation is rejected.

Each case plants one forbidden import and checks that the rule meant to stop it does. The contract cases run over a
copy of the workspace, so the real tree is never edited.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
TOOLS = Path(sys.executable).parent


def run_contracts(tmp_path: Path, module: str, code: str, *options: str) -> subprocess.CompletedProcess[str]:
    """Copy the workspace into tmp_path, plant `code` as `<module>.planted`, and run lint-imports over the copy."""
    shutil.copy(ROOT / "pyproject.toml", tmp_path)
    shutil.copytree(ROOT / "packages", tmp_path / "packages", ignore=shutil.ignore_patterns("__pycache__"))
    parts = module.split(".")
    source = tmp_path / "packages" / parts[0].replace("_", "-") / "src"
    source.joinpath(*parts, "planted.py").write_text(f"{code}\n", encoding="utf-8")
    # PYTHONPATH comes before the installed packages, so the contracts read the copy and not the real tree.
    env = os.environ | {"PYTHONPATH": os.pathsep.join(str(path) for path in tmp_path.glob("packages/*/src"))}
    command = [str(TOOLS / "lint-imports"), "--no-cache", *options]
    return subprocess.run(command, cwd=tmp_path, env=env, capture_output=True, text=True, check=False)


# Each case names the contract it expects to break, so it cannot pass because some other contract broke.
@pytest.mark.parametrize(
    ("contract", "module", "code"),
    [
        pytest.param("no-httpx", "kwatz_core", "import httpx", id="httpx"),
        pytest.param("no-httpx", "kwatz_core", "from httpx2 import AsyncClient", id="httpx2"),
        pytest.param("no-httpx", "kwatz_core", "import httpxyz", id="httpxyz"),
        pytest.param("core-layers", "kwatz_core.domain", "import kwatz_core.use_cases", id="domain-imports-use-cases"),
        pytest.param("core-no-outside-libraries", "kwatz_core", "import pydantic", id="core-imports-pydantic"),
        pytest.param("packages", "kwatz_core", "import kwatz_ingest_github", id="core-imports-adapter"),
        pytest.param(
            "packages",
            "kwatz_core",
            "from typing import TYPE_CHECKING\n\nif TYPE_CHECKING:\n    import kwatz_ingest_github",
            id="core-imports-adapter-for-typing",
        ),
        pytest.param("packages", "kwatz_ingest_github", "import kwatz_ingest_jira_cloud", id="github-imports-jira"),
        pytest.param("packages", "kwatz_ingest_jira_cloud", "import kwatz_ingest_github", id="jira-imports-github"),
        pytest.param(
            "packages", "kwatz_ingest_jira_cloud", "import kwatz_ingest_confluence_cloud", id="jira-imports-confluence"
        ),
        pytest.param(
            "packages", "kwatz_ingest_confluence_cloud", "import kwatz_ingest_jira_cloud", id="confluence-imports-jira"
        ),
        pytest.param(
            "packages", "kwatz_ingest_github", "import kwatz_ingest_confluence_cloud", id="github-imports-confluence"
        ),
        pytest.param(
            "packages", "kwatz_ingest_confluence_cloud", "import kwatz_ingest_github", id="confluence-imports-github"
        ),
        # A local import is the usual way around a layer rule.
        pytest.param(
            "packages",
            "kwatz_ingest_github",
            "def load() -> None:\n    import kwatz_storage_filesystem",
            id="source-imports-storage-in-a-function",
        ),
        pytest.param("packages", "kwatz_storage_filesystem", "import kwatz_ingest_github", id="storage-imports-source"),
        pytest.param("packages", "kwatz_storage_filesystem", "import kwatz_server", id="storage-imports-server"),
        pytest.param("packages", "kwatz_cli", "import kwatz_server", id="cli-imports-server"),
        pytest.param("cli-is-a-client", "kwatz_cli", "import kwatz_storage_filesystem", id="cli-imports-storage"),
        pytest.param("cli-is-a-client", "kwatz_cli", "import kwatz_ingest_github", id="cli-imports-github"),
        pytest.param("cli-is-a-client", "kwatz_cli", "import kwatz_ingest_jira_cloud", id="cli-imports-jira"),
        pytest.param(
            "cli-is-a-client", "kwatz_cli", "import kwatz_ingest_confluence_cloud", id="cli-imports-confluence"
        ),
    ],
)
def test_import_contract_rejects(tmp_path: Path, contract: str, module: str, code: str) -> None:
    result = run_contracts(tmp_path, module, code, "--contract", contract)
    assert result.returncode == 1, result.stdout + result.stderr
    assert f"{module}.planted" in result.stdout, result.stdout + result.stderr


# The other direction: every contract at once lets these through, so a contract drawn too tightly is noticed.
@pytest.mark.parametrize(
    ("module", "code"),
    [
        pytest.param("kwatz_core.use_cases", "import kwatz_core.domain", id="use-cases-import-domain"),
        pytest.param("kwatz_ingest_github", "import kwatz_core", id="adapter-imports-core"),
        pytest.param("kwatz_server", "import kwatz_storage_filesystem", id="server-imports-adapter"),
        pytest.param("kwatz_cli", "import kwatz_core", id="cli-imports-core"),
    ],
)
def test_import_contracts_allow(tmp_path: Path, module: str, code: str) -> None:
    result = run_contracts(tmp_path, module, code)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("name", ["httpx", "httpx2", "httpxyz"])
def test_ruff_rejects_in_test_code(name: str) -> None:
    command = [str(TOOLS / "ruff"), "check", "--stdin-filename", "packages/kwatz-core/tests/unit/test_planted.py", "-"]
    result = subprocess.run(command, cwd=ROOT, input=f"import {name}\n", capture_output=True, text=True, check=False)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "TID251" in result.stdout, result.stdout + result.stderr
