from __future__ import annotations

import json
from pathlib import Path

import pytest

from saferemix.model_config import ModelConfig, ModelConfigError


def test_json_config_is_loaded(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"backend": "diffusers", "model_id": "owner/model"}),
        encoding="utf-8",
    )
    config = ModelConfig.from_json(path, environ={})
    assert config.backend == "diffusers"
    assert config.model_id == "owner/model"
    assert config.local_files_only is True


def test_environment_overrides_json(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"backend": "diffusers", "model_id": "owner/first"}),
        encoding="utf-8",
    )
    config = ModelConfig.from_json(
        path,
        environ={
            "SAFEREMIX_MODEL_ID": "owner/second",
            "SAFEREMIX_NUM_INFERENCE_STEPS": "9",
            "SAFEREMIX_LOCAL_FILES_ONLY": "false",
        },
    )
    assert config.model_id == "owner/second"
    assert config.default_steps == 9
    assert config.local_files_only is False


def test_invalid_dtype_is_rejected() -> None:
    with pytest.raises(ModelConfigError, match="dtype"):
        ModelConfig(dtype="int8").validate()


def test_invalid_backend_is_rejected() -> None:
    with pytest.raises(ModelConfigError, match="backend"):
        ModelConfig(backend="pretend-rocm").validate()


def test_model_path_rejects_git_directory(tmp_path: Path) -> None:
    unsafe = tmp_path / ".git" / "model"
    with pytest.raises(ModelConfigError, match="unsafe"):
        ModelConfig(backend="diffusers", model_path=str(unsafe)).validate()


def test_non_cpu_backend_requires_explicit_model() -> None:
    with pytest.raises(ModelConfigError, match="requires model_id or model_path"):
        ModelConfig(backend="rocm").validate()


def test_redacted_summary_uses_only_local_directory_name(tmp_path: Path) -> None:
    config = ModelConfig(
        backend="diffusers", model_path=str(tmp_path / "private" / "model")
    ).validate()
    assert config.redacted_summary()["model_path"] == "model"
