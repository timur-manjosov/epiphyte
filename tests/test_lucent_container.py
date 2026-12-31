"""Packaging checks are local. Real engine and rootless bind checks are a separate operation."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_container_context_is_an_exact_runtime_allowlist():
    rules = [
        row.strip()
        for row in (ROOT / ".dockerignore").read_text().splitlines()
        if row.strip() and not row.startswith("#")
    ]
    assert rules[0] == "**"
    assert all(rule.startswith("!") for rule in rules[1:])
    files = set()
    for entry in ("", "aureole", "jadeweave", "vesper"):
        files.update(p.relative_to(ROOT).as_posix() for p in (ROOT / entry).glob("*.py"))
    assert set(rules[1:]) == {"!requirements.lock", *("!" + path for path in files)}


def test_default_image_restarts_the_installed_writer_as_an_unprivileged_process():
    image = (ROOT / "Dockerfile").read_text()
    assert "EPIPHYTE_REQUIRE_EXISTING=1" in image
    assert "EPIPHYTE_TOKEN" not in image and "EPIPHYTE_VESPER_GIF" not in image
    assert "USER appuser" in image
    assert image.index("USER appuser") < image.index("WORKDIR /app/data")
    assert image.rstrip().endswith('CMD ["python", "/app/bot.py"]')
    compose = (ROOT / "docker-compose.yml").read_text()
    assert "create_host_path: false" in compose
    assert "EPIPHYTE_KEY_SOURCE" in compose
    assert "EPIPHYTE_REQUIRE_EXISTING" in compose
    assert "ports:" not in compose
