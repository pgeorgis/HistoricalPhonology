import re

from unidecode import unidecode


def strip_ch(string, to_remove):
    """Removes a set of characters from strings"""
    to_remove_regex = '|'.join(to_remove)
    string = re.sub(to_remove_regex, '', string)
    return string


def format_as_variable(string) -> str:
    """Processes a string to be compatible as a variable or attribute."""
    variable = unidecode(string)
    variable = re.sub(r"[\s\(\)]", "_", variable)
    variable = re.sub(r"'", "", variable)
    return variable


def match_dict(test_dict, filter_dict):
    """Returns True if a test dict matches all key-value pairs of a specified filter dict."""
    for key, value in filter_dict.items():
        if test_dict.get(key) != value:
            return False
    return True

def match_dicts_from_list(dict_list, filter_dict):
    """Returns matching dicts from a list according to a filter dict."""
    match_dict_x = lambda dict_x: match_dict(dict_x, filter_dict)
    return list(filter(match_dict_x, dict_list))
