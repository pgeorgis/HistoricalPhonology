import pytest
from fastapi import HTTPException

from histphon.server import config


def test_get_own_version_defaults_to_local(monkeypatch):
    monkeypatch.delenv('HISTPHON_VERSION', raising=False)
    assert config.get_own_version() == 'local'


def test_get_own_version_reads_env(monkeypatch):
    monkeypatch.setenv('HISTPHON_VERSION', 'staged')
    assert config.get_own_version() == 'staged'


def test_require_local_version_passes_when_local(monkeypatch):
    monkeypatch.setenv('HISTPHON_VERSION', 'local')
    config.require_local_version()  # must not raise


def test_require_local_version_rejects_non_local(monkeypatch):
    monkeypatch.setenv('HISTPHON_VERSION', 'staged')
    with pytest.raises(HTTPException) as exc_info:
        config.require_local_version()
    assert exc_info.value.status_code == 403


def test_get_peer_url_reads_env(monkeypatch):
    monkeypatch.setenv('HISTPHON_STAGED_URL', 'http://127.0.0.1:8001')
    assert config.get_peer_url('staged') == 'http://127.0.0.1:8001'


def test_get_peer_url_raises_when_unset(monkeypatch):
    monkeypatch.delenv('HISTPHON_COMMITTED_URL', raising=False)
    with pytest.raises(HTTPException) as exc_info:
        config.get_peer_url('committed')
    assert exc_info.value.status_code == 500
