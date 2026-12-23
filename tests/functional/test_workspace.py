"""Every package is named in the root settings and versioned from its own tags.

A package that is added under packages/ and left out of the root settings would escape the contracts, the runtime type
checks, or coverage without any other test noticing.
"""

import re
import tomllib
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
# A package is a directory with a pyproject.toml. An aborted merge leaves a package's caches behind, and uv itself refuses
# a directory that holds other files and no pyproject.toml.
PACKAGES = sorted(path.parent.name for path in (ROOT / "packages").glob("*/pyproject.toml"))


def read(path: Path) -> dict[str, Any]:
    """Parse one TOML file."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_root_settings_name_every_package() -> None:
    tool = read(ROOT / "pyproject.toml")["tool"]
    contracts = {contract["id"]: contract for contract in tool["importlinter"]["contracts"]}
    # One layer can name several packages, split by "|" or ":".
    layered = [name.strip() for layer in contracts["packages"]["layers"] for name in re.split(r"[|:]", layer)]
    registered = {
        "root_packages": tool["importlinter"]["root_packages"],
        "packages layers": layered,
        "no-httpx source_modules": contracts["no-httpx"]["source_modules"],
        "typeguard-packages": tool["pytest"]["typeguard-packages"],
        "coverage source": tool["coverage"]["run"]["source"],
    }
    expected = sorted(name.replace("-", "_") for name in PACKAGES)
    assert {key: sorted(names) for key, names in registered.items()} == dict.fromkeys(registered, expected)


# The packages contract puts the CLI above the adapters, so only this list keeps a new adapter away from it. The core is
# allowed, and the packages contract already keeps the CLI and the server apart.
def test_the_cli_is_barred_from_every_adapter() -> None:
    contracts = read(ROOT / "pyproject.toml")["tool"]["importlinter"]["contracts"]
    barred = next(contract["forbidden_modules"] for contract in contracts if contract["id"] == "cli-is-a-client")
    adapters = {name.replace("-", "_") for name in PACKAGES} - {"kwatz_core", "kwatz_server", "kwatz_cli"}
    assert sorted(barred) == sorted(adapters)


# uv passes over a directory whose name begins with a dot, so nothing else would notice code in one.
def test_no_directory_is_hidden_from_uv() -> None:
    assert list((ROOT / "packages").glob(".*/")) == []


@pytest.mark.parametrize("name", PACKAGES)
def test_package_is_versioned_from_its_own_tags(name: str) -> None:
    metadata = read(ROOT / "packages" / name / "pyproject.toml")
    version = metadata["tool"]["hatch"]["version"]
    command = version["raw-options"]["scm"]["git"]["describe_command"]
    assert metadata["project"]["name"] == name
    match = re.fullmatch(version["tag-pattern"], f"{name}/v1.2.3")
    assert match is not None, version["tag-pattern"]
    assert match["version"] == "1.2.3"
    assert command[command.index("--match") + 1] == f"{name}/v[0-9]*"
