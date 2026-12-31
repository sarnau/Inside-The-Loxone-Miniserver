#!/usr/bin/env python3
"""Extract extension firmware updates and write a CSV inventory.

Usage:
    python Code/unpackLoxoneExtensionUpdates.py path/to/unpacked-update path/to/new-output

Pass the unpacked directory or its update subdirectory. The output
directory must not already exist.
For non-Tree STM32 images with an ID, a reset handler in 0x08000800-0x08000FFF
is used as a wired NAT heuristic. The verified Shading Actuator Air V2 ID/vector pair is classified as Air.
Other non-Tree STM32 images retain an Unknown family.
"""

import argparse
import csv
import struct
import sys
from pathlib import Path, PurePosixPath

import analyzeLoxoneExtensionUpdates as analyzer


MAGIC = 0xFEEDBEEF
FIELDS = (
    'source', 'entry', 'output', 'format', 'product', 'device_id', 'device_name', 'version', 'cpu_guess',
    'category', 'load_address', 'end_address_exclusive', 'initial_stack_pointer',
    'reset_handler', 'size_bytes', 'checksum_type', 'checksum_expected',
    'checksum_actual', 'checksum_status', 'notes',
)


def hex32(value):
    return '0x%08X' % value


def decompress_lz4_block(data, expected_size):
    """Decode a raw LZ4 block, requiring the declared output size."""
    output = bytearray()
    pos = 0

    def length(base):
        nonlocal pos
        if base == 15:
            while True:
                if pos >= len(data):
                    raise ValueError('truncated LZ4 length')
                extra = data[pos]
                pos += 1
                base += extra
                if extra != 255:
                    break
        return base

    while pos < len(data):
        token = data[pos]
        pos += 1
        literal_length = length(token >> 4)
        if pos + literal_length > len(data) or len(output) + literal_length > expected_size:
            raise ValueError('invalid LZ4 literal length')
        output.extend(data[pos:pos + literal_length])
        pos += literal_length
        if pos == len(data):
            break
        if pos + 2 > len(data):
            raise ValueError('truncated LZ4 match offset')
        offset = data[pos] | (data[pos + 1] << 8)
        pos += 2
        if not offset or offset > len(output):
            raise ValueError('invalid LZ4 match offset')
        match_length = length(token & 15) + 4
        if len(output) + match_length > expected_size:
            raise ValueError('invalid LZ4 match length')
        start = len(output) - offset
        for i in range(match_length):
            output.append(output[start + i])
    if len(output) != expected_size:
        raise ValueError('LZ4 output size does not match the declared size')
    return bytes(output)


def firmware_info(data):
    """Recognize the image layouts used by the existing extension analyzer."""
    if len(data) < 512:
        raise ValueError('image is shorter than its vector table')
    words = struct.unpack_from('<%dI' % (min(len(data) // 4, 197)), data)
    if words[7] == MAGIC:
        marker = 7
        image_size = words[9] * 4
        if image_size > len(data) or image_size < 40:
            raise ValueError('invalid image length')
        if 0x1000 <= words[1] < 0x4000:
            cpu, category = 'LM3S2678', 'Legacy'
        elif 0x08000000 <= words[1] < 0x08004000:
            cpu, category = 'ZWIR4502', 'Air'
        else:
            raise ValueError('unrecognized reset vector for legacy image')
        checksum = 0
        for (word,) in struct.iter_unpack('<I', data[36:image_size]):
            checksum ^= word
        checksum_type = 'XOR32'
        device_id = ''
        device_name = ''
    elif any(index + 4 < len(words) and words[index] == MAGIC for index in (112, 118, 192)):
        marker = next(index for index in (112, 118, 192)
                      if index + 4 < len(words) and words[index] == MAGIC)
        checksum = analyzer.stm32_crc32(data[(marker + 2) * 4:])
        checksum_type = 'STM32 CRC32'
        cpu = 'STM32-compatible (heuristic)'
        category = analyzer.stm32DeviceCategory(words[1], words[marker + 4])
        device_id = hex32(words[marker + 4]) if words[marker + 4] else ''
        device_name = analyzer.device_name(category, words[marker + 4])
    else:
        raise ValueError('unrecognized firmware image format')
    base = words[1] & ~0x7FF
    expected = words[marker + 1]
    return {
        'format': 'firmware image',
        'device_id': device_id,
        'device_name': device_name,
        'version': analyzer.versionStr(words[marker + 3]),
        'cpu_guess': cpu,
        'category': category,
        'load_address': hex32(base),
        'end_address_exclusive': hex32(base + len(data)),
        'initial_stack_pointer': hex32(words[0]),
        'reset_handler': hex32(words[1]),
        'size_bytes': len(data),
        'checksum_type': checksum_type,
        'checksum_expected': hex32(expected),
        'checksum_actual': hex32(checksum),
        'checksum_status': 'ok' if checksum == expected else 'mismatch',
        'notes': 'Image includes its vector table and embedded metadata.' + (
            ' Device family is unknown: an unset Tree bit does not distinguish Air from wired NAT.'
            if category == 'Unknown' else
            ' Wired NAT family inferred from reset handler in 0x08000800-0x08000FFF; not an explicit family tag.'
            if category == 'NAT' else ''),
    }


def container_entries(data):
    if len(data) < 16:
        raise ValueError('truncated container header')
    magic, count, version, _declared_size = struct.unpack_from('<4I', data)
    if magic != MAGIC:
        raise ValueError('unrecognized container')
    has_trailer = bool(count & 0x100)
    if has_trailer and count & ~0x1FF:
        raise ValueError('unsupported container flags')
    entry_count = count & 0xFF if has_trailer else count
    trailer_size = 16 if has_trailer else 0
    payload_end = len(data) - trailer_size
    if entry_count > (payload_end - 16) // 64:
        raise ValueError('invalid container entry count')
    offset = 16
    entries = []
    for _ in range(entry_count):
        if offset + 64 > payload_end:
            raise ValueError('truncated container entry header')
        kind, entry_version, size, crc, stored_size, stored_crc, name = struct.unpack_from(
            '<6I40s', data, offset)
        raw_name = name.split(b'\0', 1)[0].decode('ascii')
        path = PurePosixPath(raw_name.lstrip('/'))
        if (not raw_name.startswith('/') or not path.parts or
                any(part in ('', '.', '..') or '\\' in part or ':' in part for part in path.parts)):
            raise ValueError('unsafe container entry name: %r' % raw_name)
        offset += 64
        if stored_size > payload_end - offset:
            raise ValueError('truncated container entry: %s' % raw_name)
        payload = data[offset:offset + stored_size]
        offset += stored_size
        if kind & 0x100:
            payload = decompress_lz4_block(payload, size)
        elif len(payload) != size:
            raise ValueError('unexpected uncompressed entry size: %s' % raw_name)
        entries.append((path, payload, entry_version, crc, stored_crc, stored_size))
    if offset != payload_end:
        raise ValueError('unexpected trailing data in container')
    return version, entries


def filename_product(path):
    if '_' not in path.stem:
        return path.stem
    return analyzer.productByFilename(path.name)


def write_output(root, relative, data):
    target = root.joinpath(*relative.parts)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as output:
        output.write(data)


def process_file(path, root):
    data = path.read_bytes()
    source = path.name
    product = filename_product(path)
    rows = []
    failed = False
    if data[:4] == struct.pack('<I', MAGIC):
        version, entries = container_entries(data)
        has_trailer = bool(struct.unpack_from('<I', data, 4)[0] & 0x100)
        container_notes = '%d entries; container CRC algorithm unverified' % len(entries)
        if has_trailer:
            container_notes += '; 16-byte trailer not verified'
        rows.append(dict(source=source, format='multi-file container',
                         product=product, version=analyzer.versionStr(version),
                         size_bytes=len(data), notes=container_notes))
        for entry, payload, entry_version, crc, stored_crc, stored_size in entries:
            relative = Path(path.stem, *entry.parts)
            info = dict(source=source, entry=str(entry), output=str(relative),
                        format='container entry', product=product,
                        version=analyzer.versionStr(entry_version), size_bytes=len(payload),
                        checksum_type='container CRC (algorithm unverified)',
                        checksum_expected=hex32(crc), checksum_status='not verified',
                        notes='Stored: %d bytes; stored CRC: %s' % (stored_size, hex32(stored_crc)))
            if entry.suffix.lower() == '.upd':
                try:
                    image = firmware_info(payload)
                except ValueError:
                    info['notes'] += '; embedded update image format unrecognized'
                else:
                    info.update(image)
                    info['notes'] += (' Container CRCs unverified: unpacked %s, stored %s.'
                                      % (hex32(crc), hex32(stored_crc)))
                    if info['checksum_status'] == 'mismatch':
                        failed = True
            write_output(root, relative, payload)
            rows.append(info)
    else:
        info = firmware_info(data)
        relative = Path(path.stem + '.bin')
        write_output(root, relative, data)
        info.update(source=source, output=str(relative), product=product)
        rows.append(info)
        failed = info['checksum_status'] == 'mismatch'
    return rows, failed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('directory', type=Path, help='Unpacked firmware directory or update subdirectory')
    parser.add_argument('output', type=Path, help='New output directory (must not already exist)')
    args = parser.parse_args(argv)
    directory = args.directory / 'update' if (args.directory / 'update').is_dir() else args.directory
    if not directory.is_dir():
        parser.error('input directory does not exist: %s' % directory)
    files = sorted(directory.glob('*.upd'))
    if not files:
        parser.error('no .upd files found in %s' % directory)
    try:
        args.output.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        parser.error('cannot create output directory: %s' % exc)
    errors = 0
    report = args.output / 'inventory.csv'
    with report.open('x', encoding='utf-8-sig', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=FIELDS)
        writer.writeheader()
        for path in files:
            try:
                rows, failed = process_file(path, args.output)
            except (OSError, ValueError, UnicodeError, struct.error) as exc:
                print('%s: %s' % (path, exc), file=sys.stderr)
                writer.writerow(dict(source=path.name, checksum_status='error', notes=str(exc)))
                errors += 1
                continue
            writer.writerows(rows)
            if failed:
                print('%s: checksum mismatch' % path, file=sys.stderr)
                errors += 1
    print('Processed %d updates; report: %s' % (len(files), report))
    if errors:
        print('%d update(s) failed; see report and stderr' % errors, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
