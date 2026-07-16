from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import pytest

from scripts.package_for_cloud import PackageError, package_project


def project_fixture(tmp_path: Path) -> Path:
    for name in (
        "README.md",
        "LICENSE",
        "pyproject.toml",
        "requirements-common.txt",
        "requirements-cpu.txt",
        "requirements-diffusers.txt",
        "requirements-rocm.txt",
    ):
        (tmp_path / name).write_text(f"example {name}\n", encoding="utf-8")
    for directory in ("configs", "docs", "scripts", "src/saferemix"):
        (tmp_path / directory).mkdir(parents=True, exist_ok=True)
    (tmp_path / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
    return tmp_path


def test_cloud_package_excludes_venv_and_model_weights(tmp_path: Path) -> None:
    root = project_fixture(tmp_path)
    (root / ".venv").mkdir()
    (root / ".venv" / "ignored.py").write_text("ignored")
    (root / "weights.safetensors").write_bytes(b"model")
    result = package_project(root, root.parent / "package.zip")
    with zipfile.ZipFile(result.zip_path) as archive:
        names = archive.namelist()
    assert not any(".venv" in name for name in names)
    assert not any(name.endswith(".safetensors") for name in names)


def test_manifest_contains_matching_sha256(tmp_path: Path) -> None:
    root = project_fixture(tmp_path)
    result = package_project(root, root.parent / "package.zip")
    with zipfile.ZipFile(result.zip_path) as archive:
        manifest = json.loads(archive.read("track1-saferemix-studio/MANIFEST.json"))
    entry = next(item for item in manifest["files"] if item["path"] == "src/module.py")
    expected = hashlib.sha256((root / "src" / "module.py").read_bytes()).hexdigest()
    assert entry["sha256"] == expected


def test_suspected_access_token_refuses_package(tmp_path: Path) -> None:
    root = project_fixture(tmp_path)
    suspicious = "hf" + "_" + "A" * 24
    (root / "src" / "credential.txt").write_text(suspicious, encoding="utf-8")
    with pytest.raises(PackageError, match="Suspected credential"):
        package_project(root, root.parent / "package.zip")


def test_unrelated_large_file_is_refused(tmp_path: Path) -> None:
    root = project_fixture(tmp_path)
    (root / "large.dat").write_bytes(b"12345")
    with pytest.raises(PackageError, match="large file"):
        package_project(root, root.parent / "package.zip", max_file_bytes=4)
