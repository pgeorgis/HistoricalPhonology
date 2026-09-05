import pytest
from fastapi import HTTPException

from histphon.server import stage_status


def concept(name, hyp, distance, oldest_etymon='ETYMON', etymon_orth='ORTH', etymon_phon='PHON'):
    return {
        'concept': name,
        'oldestEtymon': oldest_etymon,
        'etymonOrth': etymon_orth,
        'etymonPhon': etymon_phon,
        'hyp': hyp,
        'distance': distance,
    }


def ancestor(name, accuracy, correct=(), incorrect=()):
    return {
        'name': name,
        'accuracy': accuracy,
        'correct_concepts': list(correct),
        'incorrect_concepts': list(incorrect),
    }


def reconstructions(*results):
    return {'reconstructions': [{'name': name, 'ancestors': list(ancestors)} for name, ancestors in results]}


class TestGetDescendantClosure:
    """
    stage_status.py does `from histphon.test_reconstruction import parse_ancestral_tree`, which
    binds the name in stage_status's own namespace at import time — so these tests must patch
    `stage_status.parse_ancestral_tree`, not `histphon.test_reconstruction.parse_ancestral_tree`
    (patching the latter would leave stage_status's already-bound reference untouched).
    """

    def test_leaf_lect_closure_is_itself(self, monkeypatch):
        monkeypatch.setattr(stage_status, 'parse_ancestral_tree', lambda data: ({}, {'Russian': object()}, {}))
        assert stage_status.get_descendant_closure({}, 'Russian') == {'Russian'}

    def test_lect_with_descendants_includes_them(self, monkeypatch):
        ancestor_keys = {'Old Polish': {'Polish', 'Silesian'}}
        tips = {'Old Polish': object(), 'Polish': object(), 'Silesian': object()}
        monkeypatch.setattr(stage_status, 'parse_ancestral_tree', lambda data: (ancestor_keys, tips, {}))
        assert stage_status.get_descendant_closure({}, 'Old Polish') == {'Old Polish', 'Polish', 'Silesian'}

    def test_unknown_lect_raises(self, monkeypatch):
        monkeypatch.setattr(stage_status, 'parse_ancestral_tree', lambda data: ({}, {}, {}))
        with pytest.raises(HTTPException):
            stage_status.get_descendant_closure({}, 'Nonexistent')

    def test_get_descendant_closure_only_returns_real_languages(self):
        """
        Regression test for a real bug the mocked tests above cannot catch: parse_ancestral_tree's
        ancestor_keys[value] set is seeded from subtree/group dict keys (e.g. 'East Slavic',
        'West Slavic', 'South Slavic' for Proto-Slavic in the BaltoSlavic dataset) before the
        transitive tip labels are unioned in, so it can contain names that are not real tips.
        get_descendant_closure must filter these out.
        """
        from histphon.server.utils import get_dataset_test_params

        tree, _ = get_dataset_test_params('BaltoSlavic')
        _, tips, _ = stage_status.parse_ancestral_tree(tree)

        # Sanity-check the premise against the real tree: Proto-Slavic's raw ancestor_keys set
        # does contain non-tip group names, which is exactly what get_descendant_closure must strip.
        ancestor_keys, _, _ = stage_status.parse_ancestral_tree(tree)
        assert ancestor_keys['Proto-Slavic'] - set(tips) == {'East Slavic', 'West Slavic', 'South Slavic'}

        closure = stage_status.get_descendant_closure(tree, 'Proto-Slavic')
        assert closure <= set(tips)
        assert 'Proto-Slavic' in closure


class TestEvaluateDirection:
    def test_clean_improvement_confined_to_closure_is_eligible(self):
        source = reconstructions(('Czech', [ancestor('Proto-Slavic', 90, correct=[concept('WATER', 'voda', 0)])]))
        target = reconstructions(('Czech', [ancestor('Proto-Slavic', 80, incorrect=[concept('WATER', 'vada', 2)])]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)

        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)

        assert result.eligible is True
        assert result.reasons == []

    def test_regression_in_closure_language_blocks(self):
        source = reconstructions(('Czech', [ancestor(
            'Proto-Slavic', 90,
            correct=[concept('FIRE', 'ohen', 0)],
            incorrect=[concept('WATER', 'vada', 2)],
        )]))
        target = reconstructions(('Czech', [ancestor(
            'Proto-Slavic', 80,
            correct=[concept('FIRE', 'ohen', 0), concept('WATER', 'voda', 0)],
        )]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)

        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)

        assert result.eligible is False
        assert any('Czech' in reason for reason in result.reasons)

    def test_form_change_outside_closure_blocks(self):
        source = reconstructions(
            ('Czech', [ancestor('Proto-Slavic', 90, correct=[concept('WATER', 'voda', 0)])]),
            ('Slovak', [ancestor('Proto-Slavic', 85, correct=[concept('WATER', 'voda', 0)])]),
        )
        target = reconstructions(
            ('Czech', [ancestor('Proto-Slavic', 80, incorrect=[concept('WATER', 'vada', 2)])]),
            ('Slovak', [ancestor('Proto-Slavic', 85, incorrect=[concept('WATER', 'vada', 2)])]),
        )
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)

        # Closure is only Czech — Slovak's form changed too (e.g. a shared rule edit) and must block.
        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)

        assert result.eligible is False
        assert any('Slovak' in reason for reason in result.reasons)

    def test_tie_is_not_a_strict_improvement(self):
        source = reconstructions(('Czech', [ancestor('Proto-Slavic', 80, correct=[concept('WATER', 'voda', 0)])]))
        target = reconstructions(('Czech', [ancestor('Proto-Slavic', 80, correct=[concept('WATER', 'voda', 0)])]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)

        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)

        assert result.eligible is False

    def test_improvement_holds_when_a_concept_is_correct_in_both_versions(self):
        source = reconstructions(('Czech', [ancestor(
            'Proto-Slavic', 95,
            correct=[concept('FIRE', 'ohen', 0, 'E1'), concept('WATER', 'voda', 0, 'E2')],
        )]))
        target = reconstructions(('Czech', [ancestor(
            'Proto-Slavic', 85,
            correct=[concept('FIRE', 'ohen', 0, 'E1')],
            incorrect=[concept('WATER', 'vada', 2, 'E2')],
        )]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)
        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)
        assert result.eligible is True

    def test_missing_scenario_in_source_blocks_improvement(self):
        source = reconstructions(('Czech', [ancestor('Proto-Slavic', 95, correct=[concept('WATER', 'voda', 0)])]))
        target = reconstructions(('Czech', [
            ancestor('Proto-Slavic', 85, correct=[concept('WATER', 'vada', 2)]),
            ancestor('Proto-BaltoSlavic', 80, correct=[concept('WATER', 'vada', 2)]),
        ]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)
        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)
        assert result.eligible is False

    def test_empty_target_scenarios_does_not_vacuously_pass(self):
        source = reconstructions(('Czech', [ancestor('Proto-Slavic', 90, correct=[concept('WATER', 'voda', 0)])]))
        target = reconstructions(('Czech', []))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)
        result = stage_status.evaluate_direction({'Czech'}, source_index, target_index)
        assert result.eligible is False

    def test_form_change_outside_closure_detected_despite_shared_oldest_etymon(self):
        source = reconstructions(('Slovak', [ancestor(
            'Proto-Slavic', 85,
            correct=[
                concept('STAR', 'gwaizda', 0, 'ETYM', 'ORTHA', 'PHONA'),
                concept('STAR', 'dzvezda', 0, 'ETYM', 'ORTHB', 'PHONB'),
            ],
        )]))
        target = reconstructions(('Slovak', [ancestor(
            'Proto-Slavic', 85,
            correct=[concept('STAR', 'gwaizda', 0, 'ETYM', 'ORTHA', 'PHONA')],
            incorrect=[concept('STAR', 'CHANGED', 2, 'ETYM', 'ORTHB', 'PHONB')],
        )]))
        source_index = stage_status.index_by_language(source)
        target_index = stage_status.index_by_language(target)
        result = stage_status.evaluate_direction(set(), source_index, target_index)
        assert result.eligible is False
        assert any('Slovak' in reason for reason in result.reasons)


class TestComputeStageStatus:
    def test_uses_correct_source_target_order_per_direction(self, monkeypatch):
        local_data = reconstructions(('Czech', [ancestor('Proto-Slavic', 95, correct=[concept('WATER', 'voda', 0)])]))
        staged_data = reconstructions(('Czech', [ancestor('Proto-Slavic', 85, correct=[concept('WATER', 'voda', 0)])]))
        committed_data = reconstructions(('Czech', [ancestor('Proto-Slavic', 75, correct=[concept('WATER', 'voda', 0)])]))

        monkeypatch.setattr(stage_status, 'get_dataset_test_params', lambda dataset: ({}, 'data.csv'))
        monkeypatch.setattr(stage_status, 'parse_ancestral_tree', lambda tree: ({}, {'Czech': object()}, {}))
        monkeypatch.setattr(stage_status, 'fetch_local_reconstruction', lambda dataset: local_data)
        monkeypatch.setattr(
            stage_status, 'fetch_peer_reconstruction',
            lambda version, dataset: staged_data if version == 'staged' else committed_data,
        )

        result = stage_status.compute_stage_status('BaltoSlavic', 'Czech')

        # local(95) > staged(85) > committed(75): correctly-ordered comparisons make both directions eligible.
        # A source/target swap in either evaluate_direction call would flip at least one to False.
        assert result.local_to_staged.eligible is True
        assert result.staged_to_committed.eligible is True
