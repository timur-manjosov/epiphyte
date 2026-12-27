"""Ephemeral offline credentials, also inherited by the process restart tests."""

import pytest

import identity


@pytest.fixture(autouse=True, scope="session")
def synthetic_key(tmp_path_factory):
    path = tmp_path_factory.mktemp("offline") / "test.key"
    path.touch(mode=0o600)
    path.write_bytes(bytes(range(32)))  # synthetic tests only
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv(identity.KEY_ENV, str(path))
        yield
