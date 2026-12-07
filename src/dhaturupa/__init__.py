"""dhaturupa - Sanskrit verb conjugation (dhāturūpa) package.

Generates conjugation tables for Sanskrit verb roots across
all tenses (lakāras), persons (puruṣa), and numbers (vacana).
"""

__version__ = "0.5.0"

from .conjugation import conjugate, get_all_lakaras
from .core import get_dhatu_info, list_dhatus, search_dhatus
from .reverse import get_root, get_root_summary, trace
from .json_api import (
    conjugate_json,
    get_all_lakaras_json,
    get_dhatu_info_json,
    get_root_json,
    get_root_summary_json,
    list_dhatus_json,
    search_dhatus_json,
    trace_json,
)
from .transliteration import iast_to_devanagari, devanagari_to_iast
from .formatter import format_table, format_all_lakaras

__all__ = [
    "conjugate",
    "get_all_lakaras",
    "get_dhatu_info",
    "get_root",
    "get_root_summary",
    "trace",
    "list_dhatus",
    "search_dhatus",
    "conjugate_json",
    "get_all_lakaras_json",
    "get_dhatu_info_json",
    "get_root_json",
    "get_root_summary_json",
    "trace_json",
    "list_dhatus_json",
    "search_dhatus_json",
    "iast_to_devanagari",
    "devanagari_to_iast",
    "format_table",
    "format_all_lakaras",
]
