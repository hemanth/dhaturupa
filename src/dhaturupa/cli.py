"""Command-line interface for dhaturupa."""

import argparse
import json
import sys

from dhaturupa.conjugation import conjugate, get_all_lakaras
from dhaturupa.core import get_dhatu_info, list_dhatus, search_dhatus


def main():
    parser = argparse.ArgumentParser(
        prog='dhaturupa',
        description='Sanskrit verb conjugation (dhāturūpa) tool',
    )
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # conjugate command
    conj_parser = subparsers.add_parser('conjugate', aliases=['c'], help='Conjugate a dhatu root')
    conj_parser.add_argument('dhatu', help='The verb root in IAST (e.g., bhū, gam, kṛ)')
    conj_parser.add_argument('-l', '--lakara', default='laṭ', help='Tense/mood (default: laṭ)')
    conj_parser.add_argument('-p', '--pada', default=None, help='Voice: parasmaipada or ātmanepada')
    conj_parser.add_argument('--all-lakaras', action='store_true', help='Show all available lakaras')
    conj_parser.add_argument('--json', action='store_true', dest='output_json', help='Output as JSON')

    # info command
    info_parser = subparsers.add_parser('info', aliases=['i'], help='Show dhatu information')
    info_parser.add_argument('dhatu', help='The verb root')

    # list command
    list_parser = subparsers.add_parser('list', aliases=['ls'], help='List dhatus')
    list_parser.add_argument('-g', '--gana', type=int, default=None, help='Filter by gana (1-10)')

    # search command
    search_parser = subparsers.add_parser('search', aliases=['s'], help='Search dhatus')
    search_parser.add_argument('query', help='Search query (matches root or meaning)')

    # root command
    root_parser = subparsers.add_parser('root', aliases=['r'], help='Find the root of a conjugated form')
    root_parser.add_argument('form', help='A conjugated verb form (e.g., bhavati, gacchati)')

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    if args.command in ('conjugate', 'c'):
        _handle_conjugate(args)
    elif args.command in ('info', 'i'):
        _handle_info(args)
    elif args.command in ('list', 'ls'):
        _handle_list(args)
    elif args.command in ('search', 's'):
        _handle_search(args)
    elif args.command in ('root', 'r'):
        _handle_root(args)


def _handle_conjugate(args):
    if args.all_lakaras:
        result = get_all_lakaras(args.dhatu, pada=args.pada)
    else:
        result = conjugate(args.dhatu, lakara=args.lakara, pada=args.pada)
    
    if result is None:
        print(f"Error: Dhatu '{args.dhatu}' not found.", file=sys.stderr)
        sys.exit(1)
    
    if args.output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        _print_conjugation(result)


def _print_conjugation(result):
    """Pretty-print a conjugation table."""
    if isinstance(result, dict) and 'forms' in result:
        _print_single_table(result)
    elif isinstance(result, dict):
        # Multiple lakaras
        for lakara_name, table in result.items():
            if isinstance(table, dict) and 'forms' in table:
                _print_single_table(table)
                print()


def _print_single_table(table):
    """Print a single conjugation table."""
    print(f"\n{'='*60}")
    print(f"  धातु (Dhātu): {table['dhatu']}")
    print(f"  Meaning: {table['meaning']}")
    print(f"  Gaṇa: {table['gana']}")
    print(f"  Lakāra: {table['lakara']}")
    print(f"  Pada: {table['pada']}")
    print(f"  Stem: {table['stem']}")
    print(f"{'='*60}")
    
    forms = table['forms']
    headers = ['Puruṣa', 'Ekavacana', 'Dvivacana', 'Bahuvacana']
    purusha_names = ['Prathama (3rd)', 'Madhyama (2nd)', 'Uttama (1st)']
    purusha_keys = ['prathama', 'madhyama', 'uttama']
    
    # Calculate column widths
    col_widths = [max(len(h), 16) for h in headers]
    
    # Print header
    header_line = '  '.join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    print(f"  {header_line}")
    print(f"  {'─' * len(header_line)}")
    
    for name, key in zip(purusha_names, purusha_keys):
        row_data = forms.get(key, {})
        eka = row_data.get('ekavacana', '-')
        dvi = row_data.get('dvivacana', '-')
        bahu = row_data.get('bahuvacana', '-')
        row = f"  {name.ljust(col_widths[0])}  {eka.ljust(col_widths[1])}  {dvi.ljust(col_widths[2])}  {bahu.ljust(col_widths[3])}"
        print(row)
    print()


def _handle_info(args):
    info = get_dhatu_info(args.dhatu)
    if info is None:
        print(f"Error: Dhatu '{args.dhatu}' not found.", file=sys.stderr)
        sys.exit(1)
    print(f"\n  Dhātu: {info['dhatu']}")
    print(f"  Meaning: {info['meaning']}")
    print(f"  Gaṇa: {info['gana']} ({info['gana_name']})")
    print(f"  Pada: {info['pada']}")
    print()


def _handle_list(args):
    results = list_dhatus(gana=args.gana)
    if not results:
        print("No dhatus found.", file=sys.stderr)
        sys.exit(1)
    
    gana_label = f" (Gaṇa {args.gana})" if args.gana else ""
    print(f"\n  Dhātus{gana_label}: {len(results)} found\n")
    
    for item in results:
        print(f"  {item['dhatu']:12s}  Gaṇa {item['gana']:2d}  ({item['pada']:14s})  {item['meaning']}")
    print()


def _handle_search(args):
    results = search_dhatus(args.query)
    if not results:
        print(f"No dhatus matching '{args.query}' found.", file=sys.stderr)
        sys.exit(1)
    
    print(f"\n  Search results for '{args.query}': {len(results)} found\n")
    for item in results:
        print(f"  {item['dhatu']:12s}  Gaṇa {item['gana']:2d}  ({item['pada']:14s})  {item['meaning']}")
    print()


def _handle_root(args):
    from dhaturupa.reverse import get_root
    results = get_root(args.form)
    if not results:
        print(f"No root found for '{args.form}'.", file=sys.stderr)
        sys.exit(1)

    print(f"\n  Root analysis for '{args.form}': {len(results)} match(es)\n")
    for r in results:
        print(f"  √{r['dhatu']:8s}  ({r['meaning']})")
        print(f"    Gaṇa {r['gana']} ({r['gana_name']}), {r['lakara']}, "
              f"{r['purusha']} puruṣa, {r['vacana']}, {r['pada']}")
    print()


if __name__ == '__main__':
    main()

