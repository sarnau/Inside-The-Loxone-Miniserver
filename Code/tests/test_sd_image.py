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
