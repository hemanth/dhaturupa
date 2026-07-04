"""dhaturupa - Sanskrit verb conjugation (dhāturūpa) package.

Generates conjugation tables for Sanskrit verb roots across
all tenses (lakāras), persons (puruṣa), and numbers (vacana).
"""

__version__ = "0.2.0"

from dhaturupa.conjugation import conjugate, get_all_lakaras
from dhaturupa.core import get_dhatu_info, list_dhatus, search_dhatus
from dhaturupa.reverse import get_root, get_root_summary
from dhaturupa.json_api import (
    conjugate_json,
    get_all_lakaras_json,
    get_dhatu_info_json,
    get_root_json,
    list_dhatus_json,
    search_dhatus_json,
)

__all__ = [
    "conjugate",
    "get_all_lakaras",
    "get_dhatu_info",
    "get_root",
    "get_root_summary",
    "list_dhatus",
    "search_dhatus",
    "conjugate_json",
    "get_all_lakaras_json",
    "get_dhatu_info_json",
    "get_root_json",
    "list_dhatus_json",
    "search_dhatus_json",
]
