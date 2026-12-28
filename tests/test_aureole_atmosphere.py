"""An empty sky owns no biological or server inputs."""

import random
from concurrent.futures import ThreadPoolExecutor

from PIL import ImageChops

from aureole import atmosphere
from jadeweave import SIZE


def test_a_deep_cool_room_with_separate_working_surfaces():
    saved = random.getstate()
    a = atmosphere.room()
    assert a.mode == "RGB" and a.size == SIZE
    for x in (100, 240, 380):
        high, middle, mist, bottom = [a.getpixel((x, y)) for y in (30, 240, 400, 582)]
        assert all(r < g and r < b < 150 for r, g, b in (high, middle, mist, bottom))
        assert min(sum(middle), sum(mist)) > max(sum(high), sum(bottom))
    assert sum(a.getpixel((240, 240))) > sum(a.getpixel((20, 240)))

    def alter(i):
        image = atmosphere.room()
        assert ImageChops.difference(image, a).getbbox() is None
        image.paste((i, 7, 9), (0, 0, *SIZE))
        return image.getpixel((80, 80))

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(alter, range(8))) == [(i, 7, 9) for i in range(8)]
    assert a == atmosphere.room()
    assert saved == random.getstate()
