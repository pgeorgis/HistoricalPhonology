import pytest

from histphon.server import stage_status


def concept(name, hyp, distance, oldest_etymon='ETYMON'):
    return {'concept': name, 'oldestEtymon': oldest_etymon, 'hyp': hyp, 'distance': distance}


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
        with pytest.raises(ValueError):
            stage_status.get_descendant_closure({}, 'Nonexistent')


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
