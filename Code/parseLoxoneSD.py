#!/usr/bin/env python3
"""Print filesystem metadata from a Miniserver SD-card image.

Place ``LOXONE_SD.cdr.zip`` in the current directory; it must contain
``LOXONE_SD.cdr``. Run:
    python3 Code/parseLoxoneSD.py
"""

import binascii
import struct
import collections
import heapq
import itertools
import sys
import datetime
import zipfile



# STM32 CRC32 calculation, e.g. used for updates.
# Always requires 4 byte-aligned packages!
stm32_crc_table = None
def stm32_crc32(bytes_arr):
    global stm32_crc_table
    if stm32_crc_table is None:
        stm32_crc_table = {}
        poly = 0x04C11DB7
        for i in range(256):
            c = i << 24
            for j in range(8):
                c = (c << 1) ^ poly if (c & 0x80000000) else c << 1
            stm32_crc_table[i] = c & 0xFFFFFFFF
    length = len(bytes_arr)
    crc = 0xFFFFFFFF
    k = 0
    while length > 0:
        v = 0
        v |= ((bytes_arr[k + 0]) << 24) & 0xFF000000
        if length > 1:
            v |= ((bytes_arr[k + 1]) << 16) & 0x00FF0000
        if length > 2:
            v |= ((bytes_arr[k + 2]) << 8) & 0x0000FF00
        if length > 3:
            v |= ((bytes_arr[k + 3]) << 0) & 0x000000FF
        crc = ((crc << 8) & 0xFFFFFFFF) ^ stm32_crc_table[0xFF & ((crc >> 24) ^ v)]
        crc = ((crc << 8) & 0xFFFFFFFF) ^ stm32_crc_table[
            0xFF & ((crc >> 24) ^ (v >> 8))
        ]
        crc = ((crc << 8) & 0xFFFFFFFF) ^ stm32_crc_table[
            0xFF & ((crc >> 24) ^ (v >> 16))
        ]
        crc = ((crc << 8) & 0xFFFFFFFF) ^ stm32_crc_table[
            0xFF & ((crc >> 24) ^ (v >> 24))
        ]
        k += 4
        length -= 4
    return crc


def parseFSInfoStruct(data):
    """Return all six private words after checking the three FSInfo signatures."""
    if len(data) != 512:
        return None
    if any(struct.unpack_from('<I', data, offset)[0] != value for offset, value in
           ((0, 0x41615252), (0x1E4, 0x61417272), (0x1FC, 0xAA550000))):
        return None
    return struct.unpack_from('<6I', data, 0x1CC)


def parseFirmwareHeader(data):
    if len(data) < 24:
        return None
    magic, *fields = struct.unpack_from('<6I', data)
    return tuple(fields) if magic == 0xC2C101AC else None


def layout(read):
    volume = 0
    fields = parseFSInfoStruct(read(1))
    if fields is None:
        volume = struct.unpack_from('<I', read(0), 0x1C6)[0]
        fields = parseFSInfoStruct(read(volume + 1))
    if fields is None:
        raise ValueError('Gen1 FSInfo not found')
    base, image, start, end, cluster, mode = fields
    base += volume
    image += base
    if end <= start or cluster != 32:
        raise ValueError('Unsupported LXF geometry')
    return base, image, image + start, image + end, mode


def record(data):
    if len(data) != 512 or data[1:4] != b'FXL':
        return None
    if binascii.crc32(data[:508]) != struct.unpack_from('<I', data, 508)[0]:
        return None
    tag, high, low, link = struct.unpack_from('<4sIII', data)
    return tag[::-1].decode('ascii', 'replace'), (high << 32) | low, link, data[16:508]


def load_pair(read, sector):
    copies = [record(read(sector)), record(read(sector + 1))]
    return max((x for x in copies if x is not None), key=lambda x: x[1], default=None)


def directory_entries(tag, payload):
    if tag == 'LXFD':
        return struct.unpack_from('<44I', payload, 0x138)
    if tag == 'LXFC':
        return struct.unpack_from('<61I', payload, 0xF4)
    raise ValueError('Expected directory metadata')


def allocation_bits(payload, remaining):
    """Yield only addressable clusters, even in a partial final bitmap."""
    for index in range(min(remaining, 3904)):
        yield (payload[4 + index // 8] >> (index % 8)) & 1


def walk(read, start, count):
    """Follow metadata links in increasing sector order where possible."""
    pending = [32, 64]
    seen = set()
    while pending:
        sector = heapq.heappop(pending)
        if sector in seen:
            continue
        seen.add(sector)
        if sector < 32 or sector % 2 or sector + 1 >= count:
            raise ValueError(f'Invalid metadata reference {sector}')
        item = load_pair(read, start + sector)
        if item is None:
            raise ValueError(f'No valid metadata copy at LXF sector {sector}')
        tag, version, link, payload = item
        yield sector, tag, version, payload
        if link:
            heapq.heappush(pending, link)
        if tag in ('LXFD', 'LXFC'):
            for child in directory_entries(tag, payload):
                if child:
                    heapq.heappush(pending, child)


def inspect_image(stream, length):
    def read(sector):
        if sector < 0 or (sector + 1) * 512 > length:
            raise ValueError(f'Sector {sector} outside image')
        stream.seek(sector * 512)
        data = stream.read(512)
        if len(data) != 512:
            raise ValueError('Truncated image')
        return data

    base, image, start, end, mode = layout(read)
    if end * 512 > length:
        raise ValueError('LXF extends beyond the image')
    print(f'File LBA {base:#x}, image LBA {image:#x}, LXF [{start:#x}, {end:#x})')
    for offset in (0, 0x4000, 0x8000):
        if image + offset < start:
            header = parseFirmwareHeader(read(image + offset))
            if header:
                print(f'Firmware LBA {image + offset:#x}, build {header[1]}, payload sectors {header[0]}')
    # LXFT sectors are journal fragments, not interchangeable metadata copies.
    print(f'Transaction mode {mode}')
    for index in range(32 if mode == 2 else 2):
        item = record(read(start + index))
        if item and item[0] == 'LXFT':
            sequence = struct.unpack_from('<H', item[3], 0x1EA)[0]
            print(f'LXFT sector {index}, version {item[1]}, sequence {sequence}')

    clusters = (end - start) // 32
    allocated = 0
    covered = 0
    entries = collections.Counter()
    for sector, tag, version, data in walk(read, start, end - start):
        entries[tag] += 1
        detail = ''
        if tag == 'LXFA':
            bits = list(allocation_bits(data, clusters - covered))
            used = sum(bits)
            available = struct.unpack_from('<I', data)[0]
            if available != len(bits) - used:
                print(f'Warning: free count mismatch at LXF sector {sector}', file=sys.stderr)
            # Each bit covers a whole cluster of 32 sectors.
            for state, group in itertools.groupby(bits):
                first = covered
                covered += sum(1 for _ in group)
                print(f'  {"used" if state else "free"} LBAs '
                      f'[{start + first * 32:#x}, {start + covered * 32:#x})')
            allocated += used
        elif tag in ('LXFD', 'LXFF', 'LXFR'):
            name = data[:128].split(b'\0', 1)[0].decode('utf-8', 'replace')
            parent, created = struct.unpack_from('<II', data, 128)
            detail = f' {name!r} parent={parent} created={timestamp(created)}'
            if tag != 'LXFD':
                modified, size, capacity = struct.unpack_from('<III', data, 136)
                detail += f' modified={timestamp(modified)} bytes={size} capacity={capacity}'
        print(f'{tag} sector {sector} version {version}{detail}')
    if covered != clusters:
        raise ValueError('Incomplete allocation chain')
    print(f'Clusters: {allocated} used, {clusters - allocated} free')
    print('Reachable metadata:', dict(entries))


def timestamp(seconds):
    return datetime.datetime(2009, 1, 1) + datetime.timedelta(seconds=seconds)


if __name__ == '__main__':
    with zipfile.ZipFile('LOXONE_SD.cdr.zip') as archive:
        info = archive.getinfo('LOXONE_SD.cdr')
        with archive.open(info) as stream:
            inspect_image(stream, info.file_size)
