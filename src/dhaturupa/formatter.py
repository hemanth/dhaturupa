"""Output formatting for dhaturupa conjugation tables."""

from __future__ import annotations
from dhaturupa.transliteration import iast_to_devanagari


def format_table(conjugation: dict, script: str = 'iast') -> str:
    """Format a conjugation result as a readable table string.
    
    Args:
        conjugation: Conjugation result dict from conjugate().
        script: Output script - 'iast' or 'devanagari'.
    
    Returns:
        Formatted string table.
    """
    convert = iast_to_devanagari if script == 'devanagari' else lambda x: x
    
    lines = []
    lines.append(f"{'═' * 64}")
    lines.append(f"  धातु (Dhātu): {convert(conjugation['dhatu'])}")
    lines.append(f"  Meaning: {conjugation['meaning']}")
    lines.append(f"  Gaṇa: {conjugation['gana']}")
    lines.append(f"  Lakāra: {conjugation['lakara']}")
    lines.append(f"  Pada: {conjugation['pada']}")
    lines.append(f"  Stem: {convert(conjugation['stem'])}")
    lines.append(f"{'═' * 64}")
    
    forms = conjugation['forms']
    purusha_data = [
        ('Prathama (3rd)', 'prathama'),
        ('Madhyama (2nd)', 'madhyama'),
        ('Uttama (1st)', 'uttama'),
    ]
    
    headers = ['Puruṣa', 'Ekavacana', 'Dvivacana', 'Bahuvacana']
    col_w = [18, 16, 16, 16]
    
    header_str = ''.join(h.ljust(col_w[i]) for i, h in enumerate(headers))
    lines.append(f"  {header_str}")
    lines.append(f"  {'─' * sum(col_w)}")
    
    for label, key in purusha_data:
        row = forms.get(key, {})
        eka = convert(row.get('ekavacana', '-'))
        dvi = convert(row.get('dvivacana', '-'))
        bahu = convert(row.get('bahuvacana', '-'))
        lines.append(f"  {label:<18s}{eka:<16s}{dvi:<16s}{bahu:<16s}")
    
    lines.append('')
    return '\n'.join(lines)


def format_all_lakaras(all_results: dict, script: str = 'iast') -> str:
    """Format all lakara conjugation tables."""
    sections = []
    for lakara_name, table in all_results.items():
        if isinstance(table, dict) and 'forms' in table:
            sections.append(format_table(table, script=script))
    return '\n'.join(sections)
