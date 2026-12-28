"""A replay may share optics with another job, never its lifecycle or its clock."""

import datetime
import hashlib
import json
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import firstlight
import flow
import structure as s
from aureole import atmosphere, halo, water
from scripts.jadeweave_study import scarred, standard, start


def test_key_and_raster_do_not_sample_wall_or_elapsed_time(monkeypatch):
    # The worker may yield to the loop (sleep(0)). A clock reading in a
    # painter, even a harmless one omitted from the key, is a regression.
    def forbidden(*args, **kwargs):
        raise AssertionError("Implicit time in a deterministic projection")

    class NoCivilTime(datetime.datetime):
        now = today = utcnow = forbidden

    host = standard(360, 1).plant
    args = host, 0.79, 0.93, (), True, 3
    key, png = flow.fingerprint(*args), flow.paint(*args)
    atmosphere._sky.cache_clear()
    with monkeypatch.context() as m:
        m.setattr(datetime, "datetime", NoCivilTime)
        for name in ("time", "time_ns", "monotonic", "monotonic_ns", "perf_counter", "perf_counter_ns"):
            m.setattr(time, name, forbidden)
        assert flow.fingerprint(*args) == key and flow.paint(*args) == png


def test_overlapping_unrelated_readings_keep_their_own_light_and_water():
    first = start(1).advance(2, 1).plant
    scar = scarred(6, 7).plant
    dry = scarred(6, 7).advance(550, 0).plant
    assert s.is_dead(dry)
    work = [
        (first, 1.0, 0, (), True, 0),
        (scar, 0.81, 1.0, (), False, 1),
        (dry, 1.0, 1.0, (), False, 2),
        (scar, 0.0, 1.0, (), True, 3),
        (first, 0.15, 0.9, (), True, 3),
        (scar, 0.81, 1.0, (), False, 2),
    ]

    def run(i):
        return flow.fingerprint(*work[i]), flow.paint(*work[i])

    state = random.getstate()
    saved = [s.serialize(p) for p in (first, scar, dry)]
    masks = (atmosphere._SPOT, *atmosphere._DUST, water._SHEEN, water._GLINT)
    original = [mask.tobytes() for mask in masks]
    expected = [run(i) for i in range(len(work))]
    assert len({key for key, _ in expected}) == len({png for _, png in expected}) == len(work)
    skies = [atmosphere.room(i).tobytes() for i in range(4)]
    atmosphere._sky.cache_clear()
    order = [1, 1, 5, 2, 0, 4, 3, 5, 4, 2, 1, 0]
    with ThreadPoolExecutor(max_workers=flow.RENDERS) as executor:
        assert list(executor.map(run, order)) == [expected[i] for i in order]
    assert [atmosphere.room(i).tobytes() for i in range(4)] == skies
    assert [mask.tobytes() for mask in masks] == original
    assert saved == [s.serialize(p) for p in (first, scar, dry)]
    assert not flow._hashing and state == random.getstate()


def test_restart_from_a_full_host_and_guest_in_different_hash_domains():
    p = standard(2688).plant
    assert p.epiphyte and (len(p.nodes), len(p.epiphyte.structure.nodes)) == (11926, 266)
    args = p, 0.79, 1.0, (), True, 2
    saved = json.dumps(s.serialize(p), allow_nan=False).encode()
    original = flow.fingerprint(*args)
    geometry = flow.digest(halo.signature(firstlight.identity(p.seed)).contours())
    expected = original + geometry + hashlib.sha256(flow.paint(*args)).digest()
    assert saved == json.dumps(s.serialize(p), allow_nan=False).encode()
    assert p == s.deserialize(json.loads(saved))
    script = """
import hashlib, json, os, random, sys
random.seed(int(os.environ['PYTHONHASHSEED']))
import firstlight, flow, structure as s
from aureole import atmosphere, halo

record = json.load(sys.stdin)
plant = s.deserialize(record)
s.validate(plant)
for q in range(4):
    atmosphere.room(q).paste((19, 53, 26), (0, 0, 480, 600))
args = plant, 0.79, 1.0, (), True, 2
png = flow.paint(*args)
key = flow.fingerprint(*args)
geometry = flow.digest(halo.signature(firstlight.identity(plant.seed)).contours())
assert record == s.serialize(plant)
sys.stdout.buffer.write(key + geometry + hashlib.sha256(png).digest())
"""
    for salt, tz in (("19", "UTC+9"), ("46798323", "UTC-11")):
        actual = subprocess.check_output(
            [sys.executable, "-c", script],
            env={"PYTHONHASHSEED": salt, "TZ": tz},
            cwd=Path(__file__).resolve().parents[1],
            input=saved,
        )
        assert actual == expected
