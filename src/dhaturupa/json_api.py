"""JSON API for dhaturupa.

Provides `_json` variants of all public methods that return
JSON strings instead of Python dicts / lists.

    >>> from dhaturupa.json_api import conjugate_json
    >>> print(conjugate_json('bhū'))
    {"dhatu": "bhū", "gana": 1, ...}
"""

from __future__ import annotations

import json
from typing import Any

from dhaturupa.conjugation import conjugate, get_all_lakaras
from dhaturupa.core import get_dhatu_info, list_dhatus, search_dhatus


def _to_json(obj: Any, pretty: bool = False) -> str:
    """Serialize *obj* to a JSON string with proper Unicode."""
    indent = 2 if pretty else None
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def conjugate_json(
    dhatu_root: str,
    lakara: str = 'laṭ',
    pada: str | None = None,
    *,
    pretty: bool = False,
) -> str | None:
    """Like ``conjugate()`` but returns a JSON string.

    >>> conjugate_json('bhū', pretty=True)
    '{\\n  "dhatu": "bhū", ...}'
    """
    result = conjugate(dhatu_root, lakara=lakara, pada=pada)
    if result is None:
        return None
    return _to_json(result, pretty=pretty)


def get_all_lakaras_json(
    dhatu_root: str,
    pada: str | None = None,
    *,
    pretty: bool = False,
) -> str | None:
    """Like ``get_all_lakaras()`` but returns a JSON string."""
    result = get_all_lakaras(dhatu_root, pada=pada)
    if result is None:
        return None
    return _to_json(result, pretty=pretty)


def get_dhatu_info_json(
    dhatu: str,
    *,
    pretty: bool = False,
) -> str | None:
    """Like ``get_dhatu_info()`` but returns a JSON string."""
    result = get_dhatu_info(dhatu)
    if result is None:
        return None
    return _to_json(result, pretty=pretty)


def list_dhatus_json(
    gana: int | None = None,
    *,
    pretty: bool = False,
) -> str:
    """Like ``list_dhatus()`` but returns a JSON string."""
    return _to_json(list_dhatus(gana=gana), pretty=pretty)


def search_dhatus_json(
    query: str,
    *,
    pretty: bool = False,
) -> str:
    """Like ``search_dhatus()`` but returns a JSON string."""
    return _to_json(search_dhatus(query), pretty=pretty)


def get_root_json(
    form: str,
    *,
    pretty: bool = False,
) -> str:
    """Like ``get_root()`` but returns a JSON string."""
    from dhaturupa.reverse import get_root
    return _to_json(get_root(form), pretty=pretty)

