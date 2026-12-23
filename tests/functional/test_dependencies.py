"""A package declares every Kwatz package and outside library that it imports.

The workspace shares one environment, so an import of something undeclared still works here and fails only where the
package is installed alone. deptry reads one project's metadata at a time, so it runs once per package.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
TOOLS = Path(sys.executable).parent
# A package is a directory with a pyproject.toml. An aborted merge leaves a package's caches behind, and uv itself
# refuses a directory that holds other files and no pyproject.toml.
PACKAGES = sorted(path.parent.name for path in (ROOT / "packages").glob("*/pyproject.toml"))


def run_deptry(package: Path) -> subprocess.CompletedProcess[str]:
    """Check one package's source against its own pyproject.toml."""
    # DEP002, declared but unused, is ignored: the packages declare kwatz-core before they contain code that imports it.
    command = [str(TOOLS / "deptry"), "src", "--config", "pyproject.toml", "--ignore", "DEP002"]
    return subprocess.run(command, cwd=package, capture_output=True, text=True, check=False)


@pytest.mark.parametrize("name", PACKAGES)
def test_package_imports_only_what_it_declares(name: str) -> None:
    result = run_deptry(ROOT / "packages" / name)
    assert result.returncode == 0, result.stdout + result.stderr


# Not kwatz_core: the CLI may declare it later, and the case would then fail for a change that is right.
@pytest.mark.parametrize("module", ["kwatz_ingest_github", "aiohttp"])
def test_an_undeclared_import_is_reported(tmp_path: Path, module: str) -> None:
    package = tmp_path / "kwatz-cli"
    shutil.copytree(ROOT / "packages" / "kwatz-cli", package, ignore=shutil.ignore_patterns("__pycache__"))
    (package / "src" / "kwatz_cli" / "planted.py").write_text(f"import {module}\n", encoding="utf-8")
    result = run_deptry(package)
    assert result.returncode == 1, result.stdout + result.stderr
    assert f"'{module}'" in result.stderr, result.stdout + result.stderr
