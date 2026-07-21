"""Core lookup and query functions for dhatu data."""

from __future__ import annotations
from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES


def _make_dhatu_dict(root: str, data: dict) -> dict:
    return {
        'dhatu': root,
        'gana': data['gana'],
        'gana_name': GANA_NAMES.get(data['gana'], ''),
        'pada': _expand_pada(data['pada']),
        'meaning': data['meaning'],
    }


def get_dhatu_info(dhatu: str) -> dict | None:
    """Get detailed information about a dhatu root.
    
    Args:
        dhatu: The verb root in IAST transliteration.
    
    Returns:
        Dict with dhatu info or None if not found.
    """
    data = DHATU_DATA.get(dhatu)
    if data is None:
        return None
    return _make_dhatu_dict(dhatu, data)


def _expand_pada(pada_code: str) -> str:
    """Expand pada abbreviation to full name."""
    mapping = {
        'P': 'parasmaipada',
        'A': 'ātmanepada',
        'U': 'ubhayapada',
    }
    return mapping.get(pada_code, pada_code)


def list_dhatus(gana: int | None = None) -> list[dict]:
    """List all dhatus, optionally filtered by gana.
    
    Args:
        gana: Optional gana number (1-10) to filter by.
    
    Returns:
        List of dhatu info dicts.
    """
    if gana is not None and (not isinstance(gana, int) or not (1 <= gana <= 10)):
        raise ValueError("gana must be an int between 1 and 10")
        
    results = []
    for root, data in DHATU_DATA.items():
        if gana is not None and data['gana'] != gana:
            continue
        results.append(_make_dhatu_dict(root, data))
    return results


def search_dhatus(query: str) -> list[dict]:
    """Search dhatus by meaning or root.
    
    Args:
        query: Search string to match against dhatu roots and meanings.
    
    Returns:
        List of matching dhatu info dicts.
    """
    if not isinstance(query, str) or not query:
        return []
        
    query_lower = query.lower()
    results = []
    for root, data in DHATU_DATA.items():
        if query_lower in root.lower() or query_lower in data['meaning'].lower():
            results.append(_make_dhatu_dict(root, data))
    return results
