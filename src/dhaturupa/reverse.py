"""Reverse lookup — find the dhātu root for a conjugated word form.

Builds a form → root index from all dhātus × lakāras × padas so that
any generated form can be traced back to its root and morphology.

    >>> from dhaturupa.reverse import get_root
    >>> get_root('bhavati')
    [{'dhatu': 'bhū', 'gana': 1, 'meaning': 'to be, to become',
      'lakara': 'laṭ', 'pada': 'parasmaipada',
      'purusha': 'prathama', 'vacana': 'ekavacana'}]
"""

from __future__ import annotations

import functools

from dhaturupa.conjugation import conjugate, TIN_PRATYAYA
from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES


@functools.cache
def _build_index() -> dict[str, list[dict]]:
    """Build the reverse index (lazily, on first call).

    Maps every generated form string to a list of analyses, since
    different roots can theoretically produce the same surface form.
    """
    index: dict[str, list[dict]] = {}

    purusha_keys = ['prathama', 'madhyama', 'uttama']
    vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']

    for dhatu_root, dhatu_data in DHATU_DATA.items():
        pada_code = dhatu_data['pada']
        padas = []
        if pada_code in ('P', 'U'):
            padas.append('parasmaipada')
        if pada_code in ('A', 'U'):
            padas.append('ātmanepada')

        for lakara in TIN_PRATYAYA:
            for pada in padas:
                result = conjugate(dhatu_root, lakara=lakara, pada=pada)
                if result is None:
                    continue

                for p_key in purusha_keys:
                    for v_key in vacana_keys:
                        form = result['forms'][p_key][v_key]
                        if not form:
                            continue

                        entry = {
                            'dhatu': dhatu_root,
                            'gana': dhatu_data['gana'],
                            'gana_name': GANA_NAMES.get(dhatu_data['gana'], ''),
                            'meaning': dhatu_data['meaning'],
                            'lakara': lakara,
                            'pada': pada,
                            'purusha': p_key,
                            'vacana': v_key,
                            'form': form,
                        }

                        index.setdefault(form, []).append(entry)

    return index


def get_root(form: str) -> list[dict]:
    """Look up the dhātu root(s) for a conjugated word form.

    Args:
        form: A conjugated Sanskrit verb form in IAST (e.g. ``'bhavati'``).

    Returns:
        A list of matching analyses. Each dict contains:
        ``dhatu``, ``gana``, ``meaning``, ``lakara``, ``pada``,
        ``purusha``, ``vacana``. Returns an empty list if no match.

    Example::

        >>> get_root('bhavati')
        [{'dhatu': 'bhū', 'meaning': 'to be, to become',
          'lakara': 'laṭ', 'purusha': 'prathama', 'vacana': 'ekavacana', ...}]
    """
    return [dict(entry) for entry in _build_index().get(form, [])]


def get_root_summary(form: str) -> list[str]:
    """Return human-readable summaries for a conjugated form.

    >>> get_root_summary('bhavati')
    ['√bhū (to be, to become) — laṭ, prathama purusha, ekavacana, parasmaipada']
    """
    results = get_root(form)
    summaries = []
    for r in results:
        summaries.append(
            f"√{r['dhatu']} ({r['meaning']}) — "
            f"{r['lakara']}, {r['purusha']} puruṣa, "
            f"{r['vacana']}, {r['pada']}"
        )
    return summaries
