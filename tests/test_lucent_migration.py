"""Migration evidence is paired with the right Nord era, clock and observed population."""

from copy import deepcopy

import pytest

from lab import nord, passage


def _evidence():
    return dict(
        commit=nord.COMMIT,
        updated=nord.UPDATED,
        captured_at=nord.CAPTURE,
        logical={k: {"rows": j, "sha256": str(j)} for j, k in enumerate(nord.TABLES)},
        schema=dict.fromkeys(nord.TABLES, "v1"),
        plants=[{"recipe": {"label": r.label}, "raw": str(i)} for i, r in nord.cohort(False)],
        wal={"before": 1000, "closed": 0, "checkpoint": {"busy": False}},
        bytes=40000,
    )


@pytest.mark.parametrize("key", ["commit", "updated", "captured_at", "schema", "logical", "plants"])
def test_a_matching_count_cannot_substitute_for_restoring_the_same_history(key):
    source = _evidence()
    restored = deepcopy(source)
    restored["wal"]["before"] = 0
    restored["bytes"] += 4096
    passage.compare(source, restored)
    if key == "plants":
        restored[key][0]["raw"] = "unrelated"
    elif key == "logical":
        restored[key]["yearly_ring"]["sha256"] = "other"
    else:
        restored[key] = "different"
    with pytest.raises(ValueError, match=key):
        passage.compare(source, restored)
