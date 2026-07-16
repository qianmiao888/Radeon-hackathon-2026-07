from saferemix.prompts import build_prompt, sanitize_prompt_addition


def test_prompt_addition_is_single_line_and_bounded() -> None:
    cleaned = sanitize_prompt_addition("detail\n\t" + "x" * 300)
    assert "\n" not in cleaned
    assert len(cleaned) <= 240


def test_artistic_prompt_avoids_recognizable_face() -> None:
    prompt = build_prompt("artistic_replacement", artistic_style="silhouette")
    assert "unrecognizable" in prompt.prompt
    assert "recognizable face" in prompt.negative_prompt
