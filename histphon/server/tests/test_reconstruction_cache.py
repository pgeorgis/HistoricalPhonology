import subprocess

import pytest

from histphon.server import reconstruction_cache


@pytest.fixture(autouse=True)
def _reset_cache():
    reconstruction_cache.clear_cache()
    yield
    reconstruction_cache.clear_cache()


def test_get_cached_returns_cached_value_when_key_unchanged():
    calls = []

    def compute():
        calls.append(1)
        return 'result'

    assert reconstruction_cache.get_cached('scope', 'dataset', 'key1', compute) == 'result'
    assert reconstruction_cache.get_cached('scope', 'dataset', 'key1', compute) == 'result'
    assert len(calls) == 1


def test_get_cached_recomputes_when_key_changes():
    calls = []

    def compute():
        calls.append(1)
        return f'result-{len(calls)}'

    reconstruction_cache.get_cached('scope', 'dataset', 'key1', compute)
    reconstruction_cache.get_cached('scope', 'dataset', 'key2', compute)
    assert len(calls) == 2


def test_get_cached_is_independent_per_scope_and_dataset():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    reconstruction_cache.get_cached('local', 'BaltoSlavic', 'k', compute)
    reconstruction_cache.get_cached('staged', 'BaltoSlavic', 'k', compute)
    reconstruction_cache.get_cached('local', 'Romance', 'k', compute)
    assert len(calls) == 3


def _init_repo(path):
    subprocess.run(['git', 'init'], cwd=path, check=True, capture_output=True)
    subprocess.run(['git', 'config', 'user.email', 'test@test.com'], cwd=path, check=True, capture_output=True)
    subprocess.run(['git', 'config', 'user.name', 'Test'], cwd=path, check=True, capture_output=True)


def test_get_staged_cache_key_changes_after_git_add(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(reconstruction_cache, 'root_path', tmp_path)

    key_before = reconstruction_cache.get_staged_cache_key()
    (tmp_path / 'file.txt').write_text('hello')
    subprocess.run(['git', 'add', 'file.txt'], cwd=tmp_path, check=True, capture_output=True)
    key_after = reconstruction_cache.get_staged_cache_key()

    assert key_before != key_after


def test_get_committed_cache_key_changes_after_commit(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(reconstruction_cache, 'root_path', tmp_path)
    (tmp_path / 'file.txt').write_text('hello')
    subprocess.run(['git', 'add', 'file.txt'], cwd=tmp_path, check=True, capture_output=True)

    key_before = reconstruction_cache.get_committed_cache_key()
    subprocess.run(['git', 'commit', '-m', 'first'], cwd=tmp_path, check=True, capture_output=True)
    key_after = reconstruction_cache.get_committed_cache_key()

    assert key_before != key_after
