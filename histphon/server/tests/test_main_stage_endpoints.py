import pytest
from fastapi.testclient import TestClient

from histphon.server import main
from histphon.server.stage_status import DirectionStatusDto, StageStatusDto


ACTION_HEADERS = {'X-HistPhon-Action': '1'}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('HISTPHON_VERSION', 'local')
    return TestClient(main.app, headers=ACTION_HEADERS)


ELIGIBLE_STATUS = StageStatusDto(
    local_to_staged=DirectionStatusDto(eligible=True, reasons=[]),
    staged_to_committed=DirectionStatusDto(eligible=True, reasons=[]),
)
INELIGIBLE_STATUS = StageStatusDto(
    local_to_staged=DirectionStatusDto(eligible=False, reasons=['nope']),
    staged_to_committed=DirectionStatusDto(eligible=False, reasons=['nope']),
)


def test_stage_status_rejects_non_local_instance(client, monkeypatch):
    monkeypatch.setenv('HISTPHON_VERSION', 'staged')
    response = client.get('/api/datasets/BaltoSlavic/lects/Czech/stage-status')
    assert response.status_code == 403


def test_stage_status_returns_computed_eligibility(client, monkeypatch):
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: ELIGIBLE_STATUS)
    response = client.get('/api/datasets/BaltoSlavic/lects/Czech/stage-status')
    assert response.status_code == 200
    assert response.json()['local_to_staged']['eligible'] is True


def test_stage_rejects_when_ineligible(client, monkeypatch):
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: INELIGIBLE_STATUS)
    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/stage')
    assert response.status_code == 409


def test_stage_succeeds_when_eligible(client, monkeypatch):
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: ELIGIBLE_STATUS)
    monkeypatch.setattr(main, 'get_descendant_closure', lambda tree, lect: {'Czech'})
    monkeypatch.setattr(main, 'get_tips', lambda dataset: {'Czech': object()})
    monkeypatch.setattr(main, 'resolve_rule_file_path', lambda lect, tips: '/fake/path.py')
    calls = []
    monkeypatch.setattr(main, 'stage_rule_change', lambda *args: calls.append(args))

    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/stage')

    assert response.status_code == 200
    assert response.json() == {'accepted': True}
    assert len(calls) == 1


def test_commit_rejects_empty_message(client, monkeypatch):
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: ELIGIBLE_STATUS)
    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/commit', json={'message': '   '})
    assert response.status_code == 400


def test_commit_succeeds_with_message(client, monkeypatch):
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: ELIGIBLE_STATUS)
    monkeypatch.setattr(main, 'get_descendant_closure', lambda tree, lect: {'Czech'})
    monkeypatch.setattr(main, 'get_tips', lambda dataset: {'Czech': object()})
    monkeypatch.setattr(main, 'resolve_rule_file_path', lambda lect, tips: '/fake/path.py')
    calls = []
    monkeypatch.setattr(main, 'commit_rule_change', lambda *args: calls.append(args))

    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/commit', json={'message': 'Improve Czech'})

    assert response.status_code == 200
    assert calls[0][-1] == 'Improve Czech'


def test_stage_checks_local_to_staged_not_staged_to_committed(client, monkeypatch):
    asymmetric_status = StageStatusDto(
        local_to_staged=DirectionStatusDto(eligible=True, reasons=[]),
        staged_to_committed=DirectionStatusDto(eligible=False, reasons=['not eligible for commit']),
    )
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: asymmetric_status)
    monkeypatch.setattr(main, 'get_descendant_closure', lambda tree, lect: {'Czech'})
    monkeypatch.setattr(main, 'get_tips', lambda dataset: {'Czech': object()})
    monkeypatch.setattr(main, 'resolve_rule_file_path', lambda lect, tips: '/fake/path.py')
    monkeypatch.setattr(main, 'stage_rule_change', lambda *args: None)

    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/stage')

    # local_to_staged is eligible even though staged_to_committed is not — stage must succeed.
    # If the route checked the wrong field, this would 409 instead.
    assert response.status_code == 200


def test_commit_checks_staged_to_committed_not_local_to_staged(client, monkeypatch):
    inverted_status = StageStatusDto(
        local_to_staged=DirectionStatusDto(eligible=False, reasons=['not eligible for stage']),
        staged_to_committed=DirectionStatusDto(eligible=True, reasons=[]),
    )
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: inverted_status)
    monkeypatch.setattr(main, 'get_descendant_closure', lambda tree, lect: {'Czech'})
    monkeypatch.setattr(main, 'get_tips', lambda dataset: {'Czech': object()})
    monkeypatch.setattr(main, 'resolve_rule_file_path', lambda lect, tips: '/fake/path.py')
    monkeypatch.setattr(main, 'commit_rule_change', lambda *args: None)

    response = client.post('/api/datasets/BaltoSlavic/lects/Czech/commit', json={'message': 'test'})

    # staged_to_committed is eligible even though local_to_staged is not — commit must succeed.
    # If the route checked the wrong field, this would 409 instead.
    assert response.status_code == 200


@pytest.mark.parametrize('action', ['stage', 'commit'])
def test_mutating_routes_reject_requests_without_the_action_header(monkeypatch, action):
    monkeypatch.setenv('HISTPHON_VERSION', 'local')
    calls = []
    monkeypatch.setattr(main, 'compute_stage_status', lambda dataset, lect: calls.append(lect))

    # No Content-Type and no custom header: what a browser sends cross-origin without a preflight.
    response = TestClient(main.app).post(
        f'/api/datasets/BaltoSlavic/lects/Czech/{action}',
        content=b'{"message": "x"}',
        headers={'Origin': 'https://evil.example'},
    )

    assert response.status_code == 422
    assert calls == []


@pytest.mark.parametrize('origin, expected_status', [
    ('http://localhost:4200', 200),
    ('https://evil.example', 400),
])
def test_preflight_for_the_action_header_only_passes_allowed_origins(client, origin, expected_status):
    response = client.options('/api/datasets/BaltoSlavic/lects/Czech/commit', headers={
        'Origin': origin,
        'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'content-type,x-histphon-action',
    })

    assert response.status_code == expected_status
