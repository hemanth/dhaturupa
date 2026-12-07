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
from dhaturupa.reverse import get_root, get_root_summary, trace


def _to_json(obj: Any, pretty: bool = False) -> str:
    """Serialize *obj* to a JSON string with proper Unicode."""
    indent = 2 if pretty else None
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def conjugate_json(
    dhatu: str,
    lakara: str = 'laṭ',
    pada: str | None = None,
    *,
    pretty: bool = False,
) -> str:
    """Like ``conjugate()`` but returns a JSON string.

    >>> conjugate_json('bhū', pretty=True)
    '{\\n  "dhatu": "bhū", ...}'
    """
    result = conjugate(dhatu, lakara=lakara, pada=pada)
    if result is None:
        return 'null'
    return _to_json(result, pretty=pretty)


def get_all_lakaras_json(
    dhatu: str,
    pada: str | None = None,
    *,
    pretty: bool = False,
) -> str:
    """Like ``get_all_lakaras()`` but returns a JSON string."""
    result = get_all_lakaras(dhatu, pada=pada)
    if result is None:
        return 'null'
    return _to_json(result, pretty=pretty)


def get_dhatu_info_json(
    dhatu: str,
    *,
    pretty: bool = False,
) -> str:
    """Like ``get_dhatu_info()`` but returns a JSON string."""
    result = get_dhatu_info(dhatu)
    if result is None:
        return 'null'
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
    return _to_json(get_root(form), pretty=pretty)


def get_root_summary_json(
    form: str,
    *,
    pretty: bool = False,
) -> str:
    """Like ``get_root_summary()`` but returns a JSON string."""
    return _to_json(get_root_summary(form), pretty=pretty)


def trace_json(
    form: str,
    context: str | None = None,
    *,
    top_k: int = 5,
    pretty: bool = False,
) -> str:
    """Like ``trace()`` but returns a JSON string."""
    return _to_json(trace(form, context=context, top_k=top_k), pretty=pretty)

