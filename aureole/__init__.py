"""A shared room for Epiphyte's current grown portrait."""

VERSION = "aureole/1"


def check_phase(phase: int) -> None:
    """Keep the renderer and key on exactly the same four-value domain."""
    if type(phase) is not int or not 0 <= phase < 4:
        raise ValueError("Expected an atmospheric phase from 0 to 3")
