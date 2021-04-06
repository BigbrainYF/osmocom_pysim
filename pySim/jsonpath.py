import json
import pprint

from jsonpath_ng import jsonpath, parse

"""JSONpath utliity functions as needed within pysim.

As pySim-sell has the ability to represent SIM files as JSON strings,
adding JSONpath allows us to conveniently modify individual sub-fields
of a file or record in its JSON representation.
"""


def js_path_find(js_dict, js_path):
    """Find/Match a JSON path within a givne JSON-serializable dict.
    Args:
        js_dict : JSON-serializable dict to operate on
        js_path : JSONpath string
    Returns: Result of the JSONpath expression
    """
    jsonpath_expr = parse(js_path)
    return jsonpath_expr.find(js_dict)

def js_path_modify(js_dict, js_path, new_val):
    """Find/Match a JSON path within a givne JSON-serializable dict.
    Args:
        js_dict : JSON-serializable dict to operate on
        js_path : JSONpath string
        new_val : New value for field in js_dict at js_path
    """
    jsonpath_expr = parse(js_path)
    jsonpath_expr.find(js_dict)
    jsonpath_expr.update(js_dict, new_val)

