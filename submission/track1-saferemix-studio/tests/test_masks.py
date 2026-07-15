from __future__ import annotations

import numpy as np
from PIL import Image

from saferemix.masks import (
    combine_masks,
    create_face_mask,
    expand_mask,
    feather_mask,
    load_manual_mask,
)


def test_automatic_mask_matches_image_size() -> None:
    mask = create_face_mask((120, 80), ((20, 15, 30, 35),))
    assert mask.size == (120, 80)
    assert np.count_nonzero(np.asarray(mask)) > 0


def test_manual_mask_is_resized_and_binarized() -> None:
    manual = Image.fromarray(np.array([[0, 127], [128, 255]], dtype=np.uint8))
    result = load_manual_mask(manual, (4, 4))
    assert result.size == (4, 4)
    assert set(np.unique(np.asarray(result))) == {0, 255}


def test_masks_are_combined() -> None:
    first = create_face_mask((60, 40), ((5, 5, 10, 10),), shape="rectangle")
    second = create_face_mask((60, 40), ((40, 20, 10, 10),), shape="rectangle")
    result = np.asarray(combine_masks(first, second))
    assert result[8, 8] == 255
    assert result[25, 45] == 255


def test_expansion_increases_coverage(synthetic_mask: Image.Image) -> None:
    expanded = expand_mask(synthetic_mask, 6)
    assert np.count_nonzero(np.asarray(expanded)) > np.count_nonzero(
        np.asarray(synthetic_mask)
    )


def test_feathering_creates_soft_values(synthetic_mask: Image.Image) -> None:
    feathered = feather_mask(synthetic_mask, 5)
    values = np.unique(np.asarray(feathered))
    assert any(0 < value < 255 for value in values)


def test_empty_masks_remain_empty() -> None:
    empty = Image.new("L", (40, 30), 0)
    assert np.count_nonzero(np.asarray(expand_mask(empty, 5))) == 0
    assert np.count_nonzero(np.asarray(combine_masks(empty, empty))) == 0
