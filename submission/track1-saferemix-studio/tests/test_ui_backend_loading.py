from saferemix.ui import build_app


def test_ui_build_does_not_load_a_model(monkeypatch) -> None:
    def forbidden(*args, **kwargs):
        raise AssertionError("UI construction attempted model loading")

    monkeypatch.setattr(
        "saferemix.backends.diffusers_inpaint.DiffusersInpaintBackend._load_pipeline",
        forbidden,
    )
    app = build_app()
    assert app is not None
