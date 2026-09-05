import subprocess
from pathlib import Path

import pytest
from fastapi import HTTPException

from histphon.server import git_ops, stage_status


def test_resolve_rule_file_path_finds_the_real_transform_file():
    tips = stage_status.get_tips('BaltoSlavic')
    path = git_ops.resolve_rule_file_path('Czech', tips)
    assert path.name == 'WestSlavic.py'
    assert path.exists()


def test_resolve_rule_file_path_raises_for_lect_with_no_innovations():
    class Empty:
        innovations: list = []

    with pytest.raises(HTTPException):
        git_ops.resolve_rule_file_path('Empty', {'Empty': Empty()})


def _init_repo(path):
    subprocess.run(['git', 'init'], cwd=path, check=True, capture_output=True)
    subprocess.run(['git', 'config', 'user.email', 'test@test.com'], cwd=path, check=True, capture_output=True)
    subprocess.run(['git', 'config', 'user.name', 'Test'], cwd=path, check=True, capture_output=True)


def _no_commits_exist(path):
    # On a repo with zero commits, HEAD is unborn and `git log` exits non-zero
    # rather than printing empty output, so that has to be treated as "no commits" too.
    result = subprocess.run(
        ['git', 'log', '--oneline'], cwd=path,
        capture_output=True, text=True,
    )
    return result.returncode != 0 or result.stdout == ''


def test_regenerate_and_stage_logs_runs_run_test_and_adds_result(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)

    log_dir = tmp_path / 'datasets' / 'BaltoSlavic' / 'test' / 'Czech'
    captured_args = {}

    def fake_run_test(args, ancestral_tree, outdir=""):
        captured_args['args'] = args
        captured_args['outdir'] = outdir
        log_dir.mkdir(parents=True)
        (log_dir / 'Czech_from_Proto-Slavic.log').write_text('log contents')

    monkeypatch.setattr(git_ops, 'run_test', fake_run_test)
    monkeypatch.setattr(git_ops, 'get_dataset_test_params', lambda dataset: ({}, 'data.csv'))
    monkeypatch.setattr(git_ops, 'datasets_path', tmp_path / 'datasets')

    git_ops.regenerate_and_stage_logs('BaltoSlavic', {'Czech'})

    assert captured_args['args'].log_to_file is True
    assert captured_args['args'].langs == sorted({'Czech'})
    assert captured_args['outdir'] == str(tmp_path / 'datasets' / 'BaltoSlavic' / 'test')

    staged = subprocess.run(
        ['git', 'diff', '--cached', '--name-only'], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    ).stdout
    assert 'Czech_from_Proto-Slavic.log' in staged


def test_stage_rule_change_adds_rule_file(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)
    monkeypatch.setattr(git_ops, 'regenerate_and_stage_logs', lambda dataset, closure: None)

    rule_file = tmp_path / 'rule.py'
    rule_file.write_text('# rules')

    git_ops.stage_rule_change('BaltoSlavic', 'Czech', {'Czech'}, rule_file)

    staged = subprocess.run(
        ['git', 'diff', '--cached', '--name-only'], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    ).stdout
    assert 'rule.py' in staged


def test_commit_rule_change_rejects_when_rule_file_not_yet_staged(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)
    monkeypatch.setattr(git_ops, 'datasets_path', tmp_path / 'datasets')

    rule_file = tmp_path / 'rule.py'
    rule_file.write_text('# rules')

    with pytest.raises(HTTPException) as exc_info:
        git_ops.commit_rule_change('BaltoSlavic', 'Czech', {'Czech'}, rule_file, 'Improve Czech rules')
    assert exc_info.value.status_code == 409
    assert _no_commits_exist(tmp_path)


def test_commit_rule_change_rejects_when_local_drifted_after_staging(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)
    monkeypatch.setattr(git_ops, 'datasets_path', tmp_path / 'datasets')

    rule_file = tmp_path / 'rule.py'
    rule_file.write_text('# rules')
    subprocess.run(['git', 'add', str(rule_file)], cwd=tmp_path, check=True, capture_output=True)
    rule_file.write_text('# rules, edited after staging')

    with pytest.raises(HTTPException) as exc_info:
        git_ops.commit_rule_change('BaltoSlavic', 'Czech', {'Czech'}, rule_file, 'Improve Czech rules')
    assert exc_info.value.status_code == 409
    assert _no_commits_exist(tmp_path)


def test_commit_rule_change_rejects_when_untracked_log_file_appears_after_staging(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)
    datasets_dir = tmp_path / 'datasets'
    monkeypatch.setattr(git_ops, 'datasets_path', datasets_dir)

    rule_file = tmp_path / 'rule.py'
    rule_file.write_text('# rules')
    subprocess.run(['git', 'add', str(rule_file)], cwd=tmp_path, check=True, capture_output=True)

    log_dir = datasets_dir / 'BaltoSlavic' / 'test' / 'Czech'
    log_dir.mkdir(parents=True)
    (log_dir / 'some_new.log').write_text('unstaged log output')

    with pytest.raises(HTTPException) as exc_info:
        git_ops.commit_rule_change('BaltoSlavic', 'Czech', {'Czech'}, rule_file, 'Improve Czech rules')
    assert exc_info.value.status_code == 409
    assert _no_commits_exist(tmp_path)


def test_commit_rule_change_succeeds_when_local_exactly_matches_staged(tmp_path, monkeypatch):
    _init_repo(tmp_path)
    monkeypatch.setattr(git_ops, 'root_path', tmp_path)
    monkeypatch.setattr(git_ops, 'datasets_path', tmp_path / 'datasets')

    rule_file = tmp_path / 'rule.py'
    rule_file.write_text('# rules')
    subprocess.run(['git', 'add', str(rule_file)], cwd=tmp_path, check=True, capture_output=True)

    git_ops.commit_rule_change('BaltoSlavic', 'Czech', {'Czech'}, rule_file, 'Improve Czech rules')

    log = subprocess.run(
        ['git', 'log', '--oneline'], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    ).stdout
    assert 'Improve Czech rules' in log

    status = subprocess.run(
        ['git', 'status', '--porcelain'], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    ).stdout
    assert status == ''
