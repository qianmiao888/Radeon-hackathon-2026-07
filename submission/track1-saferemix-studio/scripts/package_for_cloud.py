"""Build a secret-scanned, weight-free Radeon Cloud upload ZIP and manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAX_FILE_BYTES = 25 * 1024 * 1024
EXCLUDED_DIRECTORIES = frozenset(
    {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "runtime"}
)
EXCLUDED_SUFFIXES = frozenset(
    {".bin", ".ckpt", ".onnx", ".pt", ".pth", ".safetensors", ".zip", ".log", ".pyc"}
)
EXCLUDED_NAMES = frozenset({".env", ".env.local", "MANIFEST.json"})
REQUIRED_NAMES = frozenset(
    {
        "README.md",
        "LICENSE",
        "pyproject.toml",
        "requirements-common.txt",
        "requirements-cpu.txt",
        "requirements-diffusers.txt",
        "requirements-rocm.txt",
    }
)
REQUIRED_DIRECTORIES = frozenset({"configs", "docs", "scripts", "src/saferemix"})


class PackageError(RuntimeError):
    """Cloud package safety or completeness failure."""


@dataclass(frozen=True)
class PackageResult:
    zip_path: Path
    file_count: int
    total_bytes: int
    manifest: dict[str, object]


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_excluded(relative: Path) -> bool:
    return (
        any(part in EXCLUDED_DIRECTORIES for part in relative.parts)
        or relative.name in EXCLUDED_NAMES
        or relative.suffix.lower() in EXCLUDED_SUFFIXES
    )


def discover_package_files(
    project_root: Path, *, max_file_bytes: int = DEFAULT_MAX_FILE_BYTES
) -> list[Path]:
    files: list[Path] = []
    for path in sorted(project_root.rglob("*")):
        if path.is_symlink():
            raise PackageError(
                f"Refusing symbolic link in upload package: {path.relative_to(project_root)}"
            )
        if not path.is_file():
            continue
        relative = path.relative_to(project_root)
        if _is_excluded(relative):
            continue
        size = path.stat().st_size
        if size > max_file_bytes:
            raise PackageError(
                f"Refusing large file ({size} bytes): {relative.as_posix()}"
            )
        files.append(path)
    missing = sorted(name for name in REQUIRED_NAMES if not (project_root / name).is_file())
    if missing:
        raise PackageError(f"Required package files are missing: {', '.join(missing)}")
    missing_directories = sorted(
        name for name in REQUIRED_DIRECTORIES if not (project_root / name).is_dir()
    )
    if missing_directories:
        raise PackageError(
            f"Required package directories are missing: {', '.join(missing_directories)}"
        )
    return files


def suspected_secrets(path: Path) -> list[str]:
    if path.stat().st_size > 1024 * 1024:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    patterns = {
        "Hugging Face access token": r"\b" + "hf" + r"_[A-Za-z0-9]{20,}\b",
        "OpenAI-style secret": r"\b" + "sk" + r"-[A-Za-z0-9_-]{20,}\b",
        "GitHub personal access token": r"\b" + "ghp" + r"_[A-Za-z0-9]{20,}\b",
        "private key block": r"BEGIN [A-Z ]*PRIVATE KEY",
        "authorization credential": r"Authorization\s*:\s*(?!<|example|placeholder)\S+",
        "credential-like assignment": (
            r"(?:api[_-]?key|secret|token)\s*[:=]\s*[\"']?"
            r"(?!<|example|placeholder|null|none)[A-Za-z0-9_./+-]{16,}"
        ),
    }
    return [label for label, pattern in patterns.items() if re.search(pattern, text, re.I)]


def package_project(
    project_root: Path = PROJECT_ROOT,
    output_path: Path | None = None,
    *,
    max_file_bytes: int = DEFAULT_MAX_FILE_BYTES,
) -> PackageResult:
    project_root = project_root.resolve()
    files = discover_package_files(project_root, max_file_bytes=max_file_bytes)
    findings = {
        path.relative_to(project_root).as_posix(): suspected_secrets(path)
        for path in files
        if suspected_secrets(path)
    }
    if findings:
        detail = "; ".join(f"{path}: {', '.join(labels)}" for path, labels in findings.items())
        raise PackageError(f"Suspected credential material found: {detail}")

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    if output_path is None:
        output_path = project_root / "runtime" / "cloud_packages" / f"saferemix-cloud-{timestamp}.zip"
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    entries = [
        {
            "path": path.relative_to(project_root).as_posix(),
            "size": path.stat().st_size,
            "sha256": sha256_path(path),
        }
        for path in files
    ]
    manifest: dict[str, object] = {
        "project": "SafeRemix Studio",
        "created_at": datetime.now(UTC).isoformat(),
        "purpose": "Radeon Cloud migration package; actual ROCm inference pending",
        "file_count": len(entries),
        "total_bytes": sum(int(entry["size"]) for entry in entries),
        "files": entries,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    root_name = "track1-saferemix-studio"
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            relative = path.relative_to(project_root).as_posix()
            archive.write(path, arcname=f"{root_name}/{relative}")
        archive.writestr(f"{root_name}/MANIFEST.json", manifest_bytes)
    return PackageResult(
        zip_path=output_path,
        file_count=len(entries),
        total_bytes=int(manifest["total_bytes"]),
        manifest=manifest,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-file-mb", type=int, default=25)
    args = parser.parse_args()
    try:
        result = package_project(
            output_path=args.output,
            max_file_bytes=args.max_file_mb * 1024 * 1024,
        )
    except PackageError as exc:
        raise SystemExit(f"Cloud package refused: {exc}") from exc
    print(f"Cloud package: {result.zip_path}")
    print(f"Manifest entries: {result.file_count}")
    print(f"Uncompressed project bytes: {result.total_bytes}")
    print("Secret scan: passed; model-weight and runtime exclusions applied.")


if __name__ == "__main__":
    main()
