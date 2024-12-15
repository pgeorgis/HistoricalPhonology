import re


def strip_ch(string, to_remove):
    """Removes a set of characters from strings"""
    to_remove_regex = '|'.join(to_remove)
    string = re.sub(to_remove_regex, '', string)
    return string


def make_hashable(obj):
    if isinstance(obj, list):
        return tuple(obj)
    elif isinstance(obj, set):
        return frozenset(obj)
    elif isinstance(obj, dict):
        return {k: make_hashable(v) for k, v in obj.items()}
    else:
        return obj
