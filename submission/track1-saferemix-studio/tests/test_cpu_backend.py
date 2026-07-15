from __future__ import annotations

import numpy as np
from PIL import Image

from saferemix.backends import CpuPlaceholderBackend


def test_natural_remove_has_correct_size(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    result = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "natural_remove", seed=1
    )
    assert result.size == synthetic_image.size


def test_artistic_replacement_has_correct_size(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    result = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "artistic_replacement", seed=1
    )
    assert result.size == synthetic_image.size


def test_masked_region_changes_without_widespread_unmasked_damage(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    result = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "artistic_replacement", seed=7
    )
    before = np.asarray(synthetic_image, dtype=np.int16)
    after = np.asarray(result, dtype=np.int16)
    active = np.asarray(synthetic_mask) > 0
    difference = np.mean(np.abs(after - before), axis=2)
    assert float(np.mean(difference[active])) > 1.0
    assert float(np.count_nonzero(difference[~active] > 1) / (~active).sum()) == 0.0


def test_empty_mask_returns_unchanged_copy(synthetic_image: Image.Image) -> None:
    result = CpuPlaceholderBackend().edit(
        synthetic_image,
        Image.new("L", synthetic_image.size, 0),
        "natural_remove",
    )
    assert np.array_equal(np.asarray(result), np.asarray(synthetic_image))
