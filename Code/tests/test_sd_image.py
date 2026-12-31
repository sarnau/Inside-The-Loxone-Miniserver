"""Synthetic Gen1 SD image checks. No archived customer data is needed."""
import binascii
import contextlib
import importlib.util
import io
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location('sd', Path(__file__).resolve().parents[1] / 'parseLoxoneSD.py')
sd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)


def info():
    data = bytearray(512)
    struct.pack_into('<I', data, 0, 0x41615252)
    struct.pack_into('<6I', data, 460, 3, 5, 8, 136, 32, 2)
    struct.pack_into('<I', data, 484, 0x61417272)
    struct.pack_into('<I', data, 508, 0xAA550000)
    return data


def metadata(tag, version=1, link=0, payload=bytes(492)):
    data = struct.pack('<4sIII', tag[::-1], version >> 32, version & 0xFFFFFFFF, link) + payload
    return data + struct.pack('<I', binascii.crc32(data))


def journal(entries=(), version=10, sequence=0):
    data = bytearray(492)
    for i, (sector, flag) in enumerate(entries):
        struct.pack_into('<I', data, i * 4, sector)
        data[0x188 + i] = flag
    struct.pack_into('<H', data, 0x1EA, sequence)
    return metadata(b'LXFT', version, payload=data)


class SDImageTests(unittest.TestCase):
    def test_partition_and_direct_offsets(self):
        self.assertEqual(sd.layout({1: info()}.__getitem__), (3, 8, 16, 144, 2))
        mbr = bytearray(512)
        struct.pack_into('<I', mbr, 454, 2048)
        read = {0: mbr, 1: bytes(512), 2049: info()}.__getitem__
        self.assertEqual(sd.layout(read), (2051, 2056, 2064, 2192, 2))
        for index in (0, 484, 508):
            broken = info()
            broken[index] ^= 1
            self.assertIsNone(sd.parseFSInfoStruct(broken))

    def test_six_word_header(self):
        header = struct.pack('<6I', 0xC2C101AC, 6905, 10020326, 123, 3535355, 9451500)
        self.assertEqual(sd.parseFirmwareHeader(header.ljust(512, b'\0')),
                         (6905, 10020326, 123, 3535355, 9451500))
        self.assertIsNone(sd.parseFirmwareHeader(header[:23]))

    def test_pairs_and_crc(self):
        a = metadata(b'LXFF', 0xFFFFFFFF)
        b = metadata(b'LXFF', 1 << 32)
        self.assertEqual(sd.load_pair([a, b].__getitem__, 0)[1], 1 << 32)
        self.assertEqual(sd.load_pair([a, b[:-1] + bytes([b[-1] ^ 1])].__getitem__, 0)[1], 0xFFFFFFFF)
        self.assertEqual(sd.load_pair([metadata(b'LXFF', 0), bytes(512)].__getitem__, 0)[1], 0)

    def test_bitmap_word_boundaries(self):
        payload = struct.pack('<III', 31, 1 << 31, 1).ljust(492, b'\0')
        self.assertEqual(list(sd.allocation_bits(payload, 33)), [0] * 31 + [1, 1])
        self.assertEqual(len(list(sd.allocation_bits(payload, 4000))), 3904)

    def test_directory_tail_and_links(self):
        for tag, count in [('LXFD', 44), ('LXFC', 61)]:
            data = bytearray(492)
            struct.pack_into('<II', data, 484, 128, 999)
            self.assertEqual(sd.directory_entries(tag, data), (0,) * (count - 1) + (128,))
        sectors = {32: metadata(b'LXFD', link=34), 34: metadata(b'LXFC', link=34, payload=data),
                   64: metadata(b'LXFA'), 128: metadata(b'LXFF', link=130), 130: metadata(b'LXFE')}
        read = lambda sector: sectors.get(sector, bytes(512))
        self.assertEqual([x[0] for x in sd.walk(read, 0, 160)], [32, 34, 64, 128, 130])
        with self.assertRaises(ValueError):
            list(sd.walk(read, 0, 128))

    def test_in_memory_image(self):
        image = bytearray(144 * 512)
        image[512:1024] = info()
        for sector, block in [(16, metadata(b'LXFT')), (48, metadata(b'LXFD')),
                              (80, metadata(b'LXFA', payload=struct.pack('<II', 1, 7).ljust(492, b'\0')))]:
            image[sector * 512:(sector + 1) * 512] = block
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            sd.inspect_image(io.BytesIO(image), len(image))
        self.assertIn('Clusters: 3 used, 1 free', output.getvalue())
        self.assertIn('used LBAs [0x10, 0x70)', output.getvalue())


class RecoveryTests(unittest.TestCase):
    def test_signed_word_comparison(self):
        for first, second, winner in [
            (9, 9, 0), (0, 0, 0), (0, 0xFFFFFFFF, 1), (0xFFFFFFFF, 0, 0),
            (1, 0xFFFFFFFE, 0), (0xFFFFFFFE, 1, 1),
            (1 << 32, 0xFFFFFFFF, 0), (1 << 32, 0xFFFFFFFE << 32, 0),
            (0x80000000, 1, 0), (0x80000001, 1, 1), (1, 0x80000001, 1),
        ]:
            with self.subTest(first=first, second=second):
                pair = [metadata(b'LXFF', first), metadata(b'LXFF', second, link=2)]
                self.assertEqual(sd.load_pair(pair.__getitem__, 0)[2], winner * 2)

    def test_recovery_excludes_both_sides_independently(self):
        old = metadata(b'LXFR', 9)
        new = metadata(b'LXFR', 10)
        for pair in ([old, new], [new, old]):
            self.assertEqual(sd.load_pair(pair.__getitem__, 0, 10), sd.record(old))
        for pair in ([new, new], [new, bytes(512)], [bytes(512), new]):
            self.assertIsNone(sd.load_pair(pair.__getitem__, 0, 10))
        pair = [new, metadata(b'LXFR', 11)]
        self.assertEqual(sd.load_pair(pair.__getitem__, 0, 10)[1], 11)

    def test_stop_at_first_zero_even_with_stale_second_list(self):
        stale = journal([(64, 0)], version=1705)
        for entries in ([], [(32, 0), (0, 0), (64, 0)], [(128, 1)] * 97):
            with self.subTest(length=len(entries)):
                first = journal(entries, version=1715)
                expected = {32: 1715} if len(entries) == 3 else {}
                self.assertEqual(sd.recover_journal([first, stale], 256), expected)

    def test_full_fragment_uses_first_version_and_skips_data(self):
        first = journal([(256, 1)] * 97 + [(32, 0)])
        second = journal([(64, 0), (128, 2)], version=8)
        self.assertEqual(sd.recover_journal([first, second], 512), {32: 10, 64: 10})
        full = journal([(256, 1)] * 97 + [(130, 0)])
        self.assertEqual(sd.recover_journal([first, full], 512), {32: 10, 130: 10})

    def test_rotating_journal_uses_highest_sequence_and_first_tie(self):
        blocks = [bytes(512)] * 32
        blocks[0] = journal([(64, 0)], version=100, sequence=1)
        blocks[1] = journal([(32, 0)], sequence=65535)
        blocks[28] = journal([(128, 0)], sequence=65534)
        blocks[30] = journal([(32, 0)], sequence=65534)
        self.assertEqual(sd.recover_journal(blocks, 256), {128: 10})
        blocks[30] = journal([(32, 0)], sequence=65535)
        self.assertEqual(sd.recover_journal(blocks, 256), {32: 10})

    def test_crc_failure_does_not_fall_back_or_apply_partial_list(self):
        blocks = [bytes(512)] * 32
        blocks[0] = journal([(32, 0)], sequence=1)
        blocks[2] = bytearray(journal([(64, 0)], sequence=2))
        blocks[2][-1] ^= 1
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(sd.recover_journal(blocks, 256), {})
            self.assertIn('invalid LXFT sector 2', errors.getvalue())
            first = journal([(32, 0)] * 98)
            for bad in [bytes(512), metadata(b'LXFF'), blocks[2]]:
                self.assertEqual(sd.recover_journal([first, bad], 256), {})
            self.assertEqual(sd.recover_journal([journal([(32, 0)]), blocks[2]], 256), {32: 10})

    def test_invalid_references_and_short_journal(self):
        for sector in (2, 33, 128):
            with self.assertRaisesRegex(ValueError, 'Invalid journal'):
                sd.recover_journal([journal([(sector, 0)]), bytes(512)], 128)
        with self.assertRaisesRegex(ValueError, 'Incomplete journal'):
            sd.recover_journal([journal()], 128)

    def test_recovery_precedes_traversal_and_does_not_modify_image(self):
        image = bytearray(144 * 512)
        image[512:1024] = info()
        alloc = struct.pack('<II', 1, 7).ljust(492, bytes(1))
        blocks = {0: journal([(64, 0)], sequence=1),
                  2: journal([(32, 0), (96, 1)], sequence=2),
                  32: metadata(b'LXFD', 9), 33: metadata(b'LXFD', 10, link=200),
                  64: metadata(b'LXFA', 10, payload=alloc)}
        for sector, block in blocks.items():
            offset = (16 + sector) * 512
            image[offset:offset + 512] = block
        stream = io.BytesIO(image)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            sd.inspect_image(stream, len(image))
        self.assertEqual(stream.getvalue(), image)
        self.assertIn('LXFD sector 32 version 9', output.getvalue())
        self.assertIn('LXFA sector 64 version 10', output.getvalue())
        self.assertIn('Recovery: exclude version 10 at LXF pair 32/33', output.getvalue())
        self.assertNotIn('pair 96/97', output.getvalue())
        with self.assertRaisesRegex(ValueError, 'No valid metadata copy'):
            list(sd.walk(lambda i: blocks.get(i, bytes(512)), 0, 128, {32: 10, 64: 10}))
