#!/usr/bin/env python3
"""Update NAT overview tables from an extension firmware inventory.

Usage:
    python Code/generateNATOverviews.py path/to/inventory.csv

Only the marked inventory sections of the existing overview files are changed.
Entries without reported IDs are omitted; names sharing an ID are merged.
Records with an Unknown or missing device family are excluded. Links are
discovered from IDs in document headings and device-list items.
"""

import argparse
import csv
import re
from pathlib import Path


START = '<!-- inventory:start -->'
END = '<!-- inventory:end -->'
ROOT = Path(__file__).resolve().parent.parent / 'NAT'
DOCUMENT_ID = re.compile(r'^(?:#{1,6}|-)\s+.+?\( *(0x[0-9a-fA-F]+) *\)\s*$', re.MULTILINE)
AIR_NAME = re.compile(r'(?:^|[^A-Za-z])Air(?=[^a-z]|$)|[a-z]Air(?=[^a-z]|$)')
AIR_VARIANTS = {
    'NanoIO_Keypad', 'NanoIO_Keypad_P2', 'NanoIO_Keypad_P2_V2',
    'NanoIO_Keypad_V2', 'NanoIO_Touch', 'NanoIO_Touch_V2',
}


def read_inventory(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'source', 'entry', 'product', 'device_name', 'device_id', 'category', 'format'}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError('inventory is missing required columns')
        groups = {'extension': [], 'tree': []}
        seen = set()
        for line, row in enumerate(reader, 2):
            if any(row[field] is None for field in required):
                raise ValueError('line %d: incomplete inventory row' % line)
            if row['entry']:
                continue
            source = row['source']
            match = re.fullmatch(r'[^_]+_([A-Za-z0-9._-]+)\.upd', source, re.IGNORECASE)
            if not match:
                raise ValueError('line %d: invalid update filename %r' % (line, source))
            name = match.group(1)
            if name in seen:
                raise ValueError('line %d: duplicate update name %s' % (line, name))
            seen.add(name)
            if name in AIR_VARIANTS or row['category'].casefold() in ('air', 'unknown', '') or any(
                    AIR_NAME.search(row[field]) for field in ('source', 'product', 'device_name')):
                continue
            identifier = row['device_id'].strip()
            if not identifier:
                continue
            try:
                number = int(identifier, 0)
            except ValueError as exc:
                raise ValueError('line %d: invalid device ID %r' % (line, identifier)) from exc
            if number < 0:
                raise ValueError('line %d: negative device ID' % line)
            is_tree = row['category'].casefold() == 'tree' or (
                row['format'] == 'multi-file container' and
                re.search(r'Tree(?:_V\d+)?$', name) is not None)
            groups['tree' if is_tree else 'extension'].append((name, identifier, number))
    if not seen:
        raise ValueError('inventory has no update files')
    for key, entries in groups.items():
        by_id = {}
        for name, _, number in sorted(entries, key=lambda item: (item[0].casefold(), item[0])):
            by_id.setdefault(number, []).append(name)
        groups[key] = [(names, '0x%08X' % number) for number, names in sorted(by_id.items())]
    return groups


def document_links(nat_dir, folder):
    directory = nat_dir / folder
    if not directory.is_dir():
        raise ValueError('documentation directory does not exist: %s' % directory)
    links = {}
    for path in sorted(directory.glob('*.md')):
        for value in DOCUMENT_ID.findall(path.read_text(encoding='utf-8')):
            identifier = int(value, 16)
            link = path.relative_to(nat_dir).as_posix()
            if identifier in links and links[identifier] != link:
                raise ValueError('ambiguous documentation for ID 0x%X: %s and %s' %
                                 (identifier, links[identifier], link))
            links[identifier] = link
    return links


def render_table(entries, links):
    lines = [
        'Names and IDs come from the firmware inventory. Only reported IDs are listed;',
        'names sharing an ID are combined in one row.',
        'Air-labelled firmware, known Nano IO Air variants, and records without a known family are excluded.',
        '',
        '| Name | ID |',
        '| --- | --- |',
    ]
    for names, identifier in entries:
        labels = []
        link = links.get(int(identifier, 0))
        for name in names:
            labels.append('[%s](%s)' % (name, link) if link else name.replace('|', r'\|'))
        lines.append('| %s | `%s` |' % (', '.join(labels), identifier))
    return '\n'.join(lines)


def replace_inventory(text, table):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError('overview must contain exactly one pair of inventory markers')
    start = text.index(START) + len(START)
    end = text.index(END)
    if start > end:
        raise ValueError('inventory markers are in the wrong order')
    return text[:start] + '\n' + table + '\n' + text[end:]


def generate(inventory, nat_dir):
    groups = read_inventory(inventory)
    updated = []
    for key, filename, folder in (('extension', 'LoxoneLinkNATExtension.md', 'Extensions'),
                                  ('tree', 'LoxoneLinkNATTreeDevices.md', 'TreeDevices')):
        path = nat_dir / filename
        text = path.read_text(encoding='utf-8')
        links = document_links(nat_dir, folder)
        updated.append((path, replace_inventory(text, render_table(groups[key], links))))
    for path, text in updated:
        path.write_text(text, encoding='utf-8')
    return len(groups['extension']), len(groups['tree'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('inventory', type=Path, help='CSV inventory generated by unpackLoxoneExtensionUpdates.py')
    args = parser.parse_args()
    try:
        extensions, tree = generate(args.inventory, ROOT)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.exit(1, 'error: %s\n' % exc)
    print('Updated NAT overviews: %d other/extension and %d Tree entries.' % (extensions, tree))


if __name__ == '__main__':
    main()
