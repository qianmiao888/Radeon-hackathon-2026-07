"""Offline prompt templates for controlled masked editing."""

from __future__ import annotations

import re
from dataclasses import dataclass

MAX_ADDITIONAL_DESCRIPTION = 240
SUPPORTED_ART_STYLES = frozenset({"silhouette", "paper-cut", "geometric illustration"})


@dataclass(frozen=True)
class PromptPair:
    prompt: str
    negative_prompt: str
    sanitized_addition: str


NATURAL_REMOVE = (
    "Remove the masked subject and complete the background naturally. Preserve perspective, "
    "lighting, texture, edges, and surrounding colors. Keep the unmasked composition unchanged."
)
ARTISTIC_REPLACEMENT = (
    "Replace only the masked region with an unrecognizable {style} artistic element. Preserve "
    "the overall composition, perspective, lighting, and surrounding colors."
)
NEGATIVE = (
    "text, watermark, logo, signature, letters, recognizable face, realistic person, new person, "
    "identity, distorted background, changed unmasked region"
)


def sanitize_prompt_addition(value: str | None) -> str:
    if not value:
        return ""
    visible = "".join(character for character in str(value) if character.isprintable())
    single_line = re.sub(r"\s+", " ", visible).strip()
    return single_line[:MAX_ADDITIONAL_DESCRIPTION]


def build_prompt(
    mode: str,
    *,
    additional_description: str | None = None,
    artistic_style: str = "paper-cut",
) -> PromptPair:
    addition = sanitize_prompt_addition(additional_description)
    if mode == "natural_remove":
        prompt = NATURAL_REMOVE
    elif mode == "artistic_replacement":
        style = artistic_style.strip().lower()
        if style not in SUPPORTED_ART_STYLES:
            raise ValueError(
                "Unsupported artistic style. Choose silhouette, paper-cut, or geometric illustration."
            )
        prompt = ARTISTIC_REPLACEMENT.format(style=style)
    else:
        raise ValueError("Unsupported edit mode.")
    if addition:
        prompt = f"{prompt} Additional bounded description: {addition}."
    return PromptPair(prompt=prompt, negative_prompt=NEGATIVE, sanitized_addition=addition)
