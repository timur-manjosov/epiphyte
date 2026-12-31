"""The offline comparison must refuse drifting biological inputs and incomplete work."""

import copy

import pytest

from lab import batches, control


def _side():
    return dict(
        saved=48,
        inputs=["input"] * 16,
        final=["output"] * 16,
        nodes=list(range(1, 17)),
        portraits=["sample"] * 4,
        animations=0,
        through_delivery_ms=[3000.0, 3300.0, 3400.0],
        biology_ms=[100.0, 130.0, 150.0],
        renders=42,
        calls={"uploads": 42, "edits": 42, "bytes": 7_000_000},
    )


@pytest.mark.parametrize(
    "change", ["saved", "inputs", "final", "nodes", "portraits", "animations", "short", "renders", "uploads"]
)
def test_original_batch_refuses_a_lost_hour_even_with_the_same_final_digest(change):
    before = _side()
    after = copy.deepcopy(before)
    after["calls"]["bytes"] += 200_000
    after["through_delivery_ms"] = [1900.0, 2300.0, 2000.0]
    control.service(before, after, 3)
    if change == "short":
        after["through_delivery_ms"].pop()
    elif change == "uploads":
        after["calls"]["uploads"] -= 1
    elif isinstance(after[change], list):
        after[change][0] = "drift"
    else:
        after[change] += 1
    with pytest.raises(ValueError):
        control.service(before, after, 3)


def test_deployment_fixture_ages_only_the_first_dry_seed():
    import structure as s

    cases = batches.upgrade_inputs([(s.germinate(i), 0.0) for i in range(1, 17)])
    assert [plant.step_count for plant, _ in cases].count(24) == 1
    assert cases[0][0].step_count == 24 and s.is_germ(cases[0][0])
    with pytest.raises(ValueError):
        batches.upgrade_inputs(cases[:-1])
