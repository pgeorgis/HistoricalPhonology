import subprocess
from pathlib import Path
from typing import Callable, TypeVar

from histphon.server.paths import root_path
from histphon.server.utils import get_context_hash

T = TypeVar('T')

_cache: dict[tuple[str, str], tuple[object, object]] = {}


def get_git_dir() -> Path:
    output = subprocess.run(
        ['git', 'rev-parse', '--git-dir'],
        cwd=root_path, capture_output=True, text=True, check=True,
    ).stdout.strip()
    git_dir = Path(output)
    return git_dir if git_dir.is_absolute() else (root_path / git_dir).resolve()


def get_staged_cache_key() -> float:
    index_file = get_git_dir() / 'index'
    try:
        return index_file.stat().st_mtime
    except FileNotFoundError:
        return 0.0


def get_committed_cache_key() -> float:
    head_log_file = get_git_dir() / 'logs' / 'HEAD'
    try:
        return head_log_file.stat().st_mtime
    except FileNotFoundError:
        return 0.0


def get_local_cache_key(dataset: str) -> str:
    return get_context_hash(dataset)


def get_cached(scope: str, dataset: str, cache_key: object, compute: Callable[[], T]) -> T:
    entry_key = (scope, dataset)
    cached = _cache.get(entry_key)
    if cached is not None and cached[0] == cache_key:
        return cached[1]  # type: ignore[return-value]
    result = compute()
    _cache[entry_key] = (cache_key, result)
    return result


def clear_cache() -> None:
    """Test-only: reset all cached entries."""
    _cache.clear()
