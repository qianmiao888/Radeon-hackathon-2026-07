"""Validated, secret-free model and backend configuration."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from typing import Mapping

SUPPORTED_BACKENDS = frozenset({"cpu", "diffusers", "rocm"})
SUPPORTED_DTYPES = frozenset({"float32", "float16", "bfloat16"})


class ModelConfigError(ValueError):
    """A configuration error that can be shown without exposing credentials."""


@dataclass(frozen=True)
class ModelConfig:
    backend: str = "cpu"
    model_id: str | None = None
    model_path: str | None = None
    revision: str | None = None
    variant: str | None = None
    dtype: str = "float32"
    device: str = "auto"
    local_files_only: bool = True
    enable_attention_slicing: bool = False
    enable_vae_slicing: bool = False
    enable_cpu_offload: bool = False
    safety_checker_enabled: bool = True
    default_steps: int = 20
    default_guidance_scale: float = 7.5
    default_strength: float = 0.95
    allow_cpu_fallback: bool = False

    def validate(self, *, config_directory: Path | None = None) -> "ModelConfig":
        backend = str(self.backend).strip().lower()
        dtype = str(self.dtype).strip().lower()
        device = str(self.device).strip().lower()
        if backend not in SUPPORTED_BACKENDS:
            raise ModelConfigError(
                f"Unsupported backend '{self.backend}'. Choose cpu, diffusers, or rocm."
            )
        if dtype not in SUPPORTED_DTYPES:
            raise ModelConfigError(
                f"Unsupported dtype '{self.dtype}'. Choose float32, float16, or bfloat16."
            )
        if device != "auto" and device != "cpu" and not _is_accelerator_device(device):
            raise ModelConfigError("Device must be auto, cpu, cuda, or cuda:<index>.")
        boolean_fields = (
            "local_files_only",
            "enable_attention_slicing",
            "enable_vae_slicing",
            "enable_cpu_offload",
            "safety_checker_enabled",
            "allow_cpu_fallback",
        )
        if any(not isinstance(getattr(self, name), bool) for name in boolean_fields):
            raise ModelConfigError("Boolean model configuration fields must use true or false.")
        for name in ("model_id", "model_path", "revision", "variant"):
            value = getattr(self, name)
            if value is not None and not isinstance(value, str):
                raise ModelConfigError(f"{name} must be a string or null.")
        try:
            steps = int(self.default_steps)
            guidance = float(self.default_guidance_scale)
            strength = float(self.default_strength)
        except (TypeError, ValueError) as exc:
            raise ModelConfigError("Inference parameters must be numeric.") from exc
        if isinstance(self.default_steps, bool) or not 1 <= steps <= 200:
            raise ModelConfigError("Inference steps must be between 1 and 200.")
        if not 0.0 <= guidance <= 30.0:
            raise ModelConfigError("Guidance scale must be between 0 and 30.")
        if not 0.0 <= strength <= 1.0:
            raise ModelConfigError("Strength must be between 0 and 1.")

        model_id = _clean_optional(self.model_id)
        model_path = _clean_optional(self.model_path)
        if backend != "cpu" and not (model_id or model_path):
            raise ModelConfigError(
                f"The {backend} backend requires model_id or model_path. "
                "Provide an explicit model configuration; no model is selected automatically."
            )
        if model_id and _looks_like_url(model_id):
            raise ModelConfigError("model_id must be a repository ID, not a URL.")
        if model_path:
            if _looks_like_url(model_path):
                raise ModelConfigError("model_path must be a local filesystem path, not a URL.")
            candidate = Path(model_path).expanduser()
            if not candidate.is_absolute() and config_directory is not None:
                candidate = config_directory / candidate
            try:
                candidate = candidate.resolve(strict=False)
            except OSError as exc:
                raise ModelConfigError("The configured model path is invalid.") from exc
            if ".git" in candidate.parts or "\x00" in str(candidate):
                raise ModelConfigError("The configured model path is unsafe.")
            model_path = str(candidate)

        return replace(
            self,
            backend=backend,
            dtype=dtype,
            device=device,
            model_id=model_id,
            model_path=model_path,
            revision=_clean_optional(self.revision),
            variant=_clean_optional(self.variant),
            default_steps=steps,
            default_guidance_scale=guidance,
            default_strength=strength,
        )

    def redacted_summary(self) -> dict[str, object]:
        data = asdict(self)
        if self.model_path:
            data["model_path"] = Path(self.model_path).name
        return data

    @classmethod
    def from_json(
        cls,
        path: str | Path,
        *,
        environ: Mapping[str, str] | None = None,
    ) -> "ModelConfig":
        config_path = Path(path).expanduser().resolve(strict=False)
        try:
            payload = json.loads(config_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise ModelConfigError(f"Model configuration was not found: {config_path}") from exc
        except (OSError, json.JSONDecodeError) as exc:
            raise ModelConfigError("Model configuration is not readable JSON.") from exc
        if not isinstance(payload, dict):
            raise ModelConfigError("Model configuration must be a JSON object.")
        known = {field.name for field in fields(cls)}
        unknown = sorted(set(payload) - known)
        if unknown:
            raise ModelConfigError(f"Unknown model configuration fields: {', '.join(unknown)}")
        try:
            config = cls(**payload)
        except TypeError as exc:
            raise ModelConfigError("Model configuration fields have invalid values.") from exc
        return config.with_environment(environ).validate(
            config_directory=config_path.parent
        )

    @classmethod
    def from_environment(
        cls, environ: Mapping[str, str] | None = None
    ) -> "ModelConfig":
        return cls().with_environment(environ).validate()

    def with_environment(
        self, environ: Mapping[str, str] | None = None
    ) -> "ModelConfig":
        env = os.environ if environ is None else environ
        updates: dict[str, object] = {}
        text_fields = {
            "SAFEREMIX_BACKEND": "backend",
            "SAFEREMIX_MODEL_ID": "model_id",
            "SAFEREMIX_MODEL_PATH": "model_path",
            "SAFEREMIX_MODEL_REVISION": "revision",
            "SAFEREMIX_MODEL_VARIANT": "variant",
            "SAFEREMIX_MODEL_DTYPE": "dtype",
            "SAFEREMIX_DEVICE": "device",
        }
        bool_fields = {
            "SAFEREMIX_LOCAL_FILES_ONLY": "local_files_only",
            "SAFEREMIX_ENABLE_ATTENTION_SLICING": "enable_attention_slicing",
            "SAFEREMIX_ENABLE_VAE_SLICING": "enable_vae_slicing",
            "SAFEREMIX_ENABLE_CPU_OFFLOAD": "enable_cpu_offload",
            "SAFEREMIX_SAFETY_CHECKER_ENABLED": "safety_checker_enabled",
            "SAFEREMIX_ALLOW_CPU_FALLBACK": "allow_cpu_fallback",
        }
        number_fields = {
            "SAFEREMIX_NUM_INFERENCE_STEPS": ("default_steps", int),
            "SAFEREMIX_GUIDANCE_SCALE": ("default_guidance_scale", float),
            "SAFEREMIX_STRENGTH": ("default_strength", float),
        }
        for key, name in text_fields.items():
            if key in env:
                updates[name] = env[key]
        for key, name in bool_fields.items():
            if key in env:
                updates[name] = _parse_bool(env[key], key)
        for key, (name, converter) in number_fields.items():
            if key in env:
                try:
                    updates[name] = converter(env[key])
                except ValueError as exc:
                    raise ModelConfigError(f"{key} has an invalid numeric value.") from exc
        return replace(self, **updates)


def load_model_config(
    path: str | Path | None = None,
    *,
    backend: str | None = None,
    environ: Mapping[str, str] | None = None,
) -> ModelConfig:
    env = dict(os.environ if environ is None else environ)
    if backend is not None:
        env["SAFEREMIX_BACKEND"] = backend
    return (
        ModelConfig.from_json(path, environ=env)
        if path
        else ModelConfig().with_environment(env).validate()
    )


def _parse_bool(value: str, name: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ModelConfigError(f"{name} must be 1/0, true/false, yes/no, or on/off.")


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned or None


def _is_accelerator_device(device: str) -> bool:
    if device == "cuda":
        return True
    if not device.startswith("cuda:"):
        return False
    return device.removeprefix("cuda:").isdigit()


def _looks_like_url(value: str) -> bool:
    lowered = value.lower()
    return "://" in lowered or lowered.startswith("git@")
