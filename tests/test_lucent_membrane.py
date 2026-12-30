"""Only the integer row schedule may be shared across different folding blades."""

import math
from dataclasses import replace
from itertools import pairwise

import pytest

from jadeweave import foliage
from jadeweave.leaves import Blade


def test_cosine_rows_are_bounded_and_do_not_change_either_cusp() -> None:
    foliage._rows.cache_clear()
    for n in range(3, 701):
        count = max(7, round(1.26 * math.sqrt(n)))
        expected = [round(n * (1 - math.cos(math.pi * i / count)) / 2) for i in range(count + 1)]
        rows = foliage._rows(n)
        assert tuple(dict.fromkeys(expected)) == rows
        assert rows[0] == 0 and rows[-1] == n
        assert all(lo < hi for lo, hi in pairwise(rows))
    info = foliage._rows.cache_info()
    assert info.currsize <= info.maxsize <= 128


@pytest.mark.parametrize("face", [-1, 1])
@pytest.mark.parametrize("n", [103, 116, 159, 160, 233, 557])
def test_row_reuse_never_aliases_the_shape_or_relief(face: int, n: int) -> None:
    blade = Blade((240, 180), 0.1, n / 2, 0.23, 0.7, 0.035, 0.16, 0.28, face, 0.12, 0)
    before, midrib, edges = foliage._tile(blade)
    other, crease, border = foliage._tile(replace(blade, bow=0.07, twist=-0.11))
    assert midrib != crease and edges != border and before.tobytes() != other.tobytes()
    after, rib, bounds = foliage._tile(blade)
    assert (rib, bounds) == (midrib, edges)
    assert before.tobytes() == after.tobytes()
    rows = foliage._rows(n)
    for (x, y), row in zip(midrib, rows, strict=True):
        drift, width, shift = blade.section(row / n)
        assert (x, y) == (before.width / 2 + n * (drift + width * shift), 2 + row)
    assert foliage._rows(n) is rows
    assert {round(q[1]) for q in edges} == set(rows)
