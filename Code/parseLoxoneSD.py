#!/usr/bin/env python3
"""Print Gen1 metadata after read-only simulation of LXF transaction recovery.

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


def prefer_first_version(first, second):
    """Gen1 CompareSectorVersion read rule, including ties and version zero."""
    if not second:
        return True
    if not first:
        return False
    # Compare high words first. Only subtract low words if the highs match.
    if first >> 32 != second >> 32:
        first, second = first >> 32, second >> 32
    return ((first - second) & 0x80000000) == 0


def load_pair(read, sector, pending_version=None):
    """Model EraseSector before choosing between the two valid copies."""
    first, second = record(read(sector)), record(read(sector + 1))
    if first and first[1] == pending_version:
        first = None
    if second and second[1] == pending_version:
        second = None
    if first is None:
        return second
    if second is None or prefer_first_version(first[1], second[1]):
        return first
    return second


def journal_sequence(block):
    return struct.unpack_from('<H', block, 0x1FA)[0]


def recover_journal(blocks, count):
    """Return LXF-relative metadata pairs and versions to exclude on read.

    Supply two sectors for a fixed journal or 32 for a rotating journal.
    A bad required fragment cancels all pending cleanup before any pair is read.
    """
    if len(blocks) not in (2, 32) or any(len(b) != 512 for b in blocks):
        raise ValueError('Incomplete journal area')
    # CreateRootOffset ranks tagged first sectors before checking the CRC.
    # Strictly greater wins, so ties and all-zero sequences keep the first.
    first = 0
    highest = 0
    for index in range(0, len(blocks), 2):
        block = blocks[index]
        if block[:4] == b'TFXL':
            sequence = journal_sequence(block)
            if sequence > highest:
                first, highest = index, sequence

    pending = {}
    for index in (first, first + 1):
        item = record(blocks[index])
        if not item or item[0] != 'LXFT':
            print(f'Warning: invalid LXFT sector {index}, skipping recovery', file=sys.stderr)
            return {}
        if index == first:
            version = item[1]
        payload = item[3]
        refs = struct.unpack_from('<98I', payload)
        for sector, flag in zip(refs, payload[0x188:0x1EA]):
            if not sector:
                return pending
            if flag:
                continue  # Raw data has no previous copy to restore.
            if sector < 32 or sector % 2 or sector + 1 >= count:
                raise ValueError(f'Invalid journal metadata reference {sector}')
            pending[sector] = version
    return pending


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


def walk(read, start, count, recovery=None):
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
        pending_version = recovery.get(sector) if recovery is not None else None
        item = load_pair(read, start + sector, pending_version)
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
    journal_size = 32 if mode == 2 else 2
    if end - start < journal_size:
        raise ValueError('Incomplete journal area')
    blocks = [read(start + i) for i in range(journal_size)]
    for index, block in enumerate(blocks):
        item = record(block)
        if item and item[0] == 'LXFT':
            sequence = journal_sequence(block)
            print(f'LXFT sector {index}, version {item[1]}, sequence {sequence}')

    recovery = recover_journal(blocks, end - start)
    for sector, version in recovery.items():
        print(f'Recovery: exclude version {version} at LXF pair {sector}/{sector + 1}')

    clusters = (end - start) // 32
    allocated = 0
    covered = 0
    entries = collections.Counter()
    for sector, tag, version, data in walk(read, start, end - start, recovery):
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
