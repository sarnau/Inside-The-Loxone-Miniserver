"""Replay the documented vectors against the firmware results, without device binaries."""

import csv
from pathlib import Path
import struct
import unittest


def records(name):
    with (Path(__file__).resolve().parents[2] / "csv" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def stm32(data):
    crc = 0xFFFFFFFF
    for (word,) in struct.iter_unpack("<I", data):
        crc ^= word
        for _ in range(32):
            top = crc >> 31
            crc = (crc << 1) & 0xFFFFFFFF
            if top:
                crc ^= 0x04C11DB7
    return crc


def responder(packet):
    """RTU bytes before CRC. Model an illegal address at 0x1235."""
    unit, function, address, field = struct.unpack_from(">BBHH", packet)
    count = 1 if function in (5, 6) else field
    if address <= 0x1235 < address + count:
        return bytes((unit, function | 0x80, 2))
    if function in (1, 2):
        return bytes((unit, function, 1, 1))
    if function in (3, 4):
        return bytes((unit, function, 2 * count)) + b"\x56\x78" * count
    return packet[:6]


class PriorityTwo(unittest.TestCase):
    def test_discovery(self):
        rows = records("Gen1Discovery.csv")
        self.assertEqual(len(rows), 21)
        for row in rows:
            self.assertIn("Type:%d HwId:%X IPv6:%s", row["NormalFormat"])
            if row["Gen1"] == "10.0.9.24":
                self.assertFalse(row["StarFormat"])
            else:
                self.assertIn("IPv6:%s HwId:%X", row["StarFormat"])

    def test_page_checksums(self):
        first = bytes(range(256)) * 8
        last = bytes([0xA5]) * 2048
        first_crc, last_crc = stm32(first), stm32(last)
        table = struct.pack("<II", first_crc, last_crc)
        self.assertEqual(table.hex(), "2fdb067bb5e161bb")
        self.assertEqual(stm32(first + last), 0x220F9AA5)
        self.assertEqual(stm32(table), 0xC1A34954)
        rows = records("NATVerifyReplies.csv")
        self.assertEqual(len({r["SHA256"] for r in rows}), 334)
        for row in rows:
            for name, status, page, crc in (
                ("Success", 128, 0, last_crc),
                ("MismatchPage1", 129, 1, last_crc),
                ("MismatchPage0", 129, 0, first_crc),
            ):
                packet = struct.pack("<BBHIHHI", 16, status, int(row["Product"], 16),
                                     0, page, 0, crc)
                self.assertEqual(row[name], packet.hex(), row["SHA256"])

    def test_modbus(self):
        rows = records("ModbusRequests.csv")
        self.assertEqual(len({r["SHA256"] for r in rows}), 12)
        for row in rows:
            with self.subTest(generation=row["Generation"], firmware=row["Firmware"]):
                for key, fn in (("FC01", 1), ("FC02", 2), ("FC03", 3), ("Mixed", 3),
                                ("FC04", 4), ("W5D", 5), ("W5E", 6), ("W5F", 16)):
                    payload = {5: "ff00", 6: "5678", 16: "0001025678"}.get(fn, "0001")
                    for suffix, address in (("_A", 0x1234), ("_B", 0x1235)):
                        packet = bytes.fromhex(row[key + suffix])
                        header = struct.pack(">BBH", 17, fn, address)
                        self.assertEqual(packet, header + bytes.fromhex(payload))
                        if suffix == "_B":
                            self.assertEqual(responder(packet), bytes((17, fn | 128, 2)))
                        else:
                            self.assertEqual(responder(packet)[:2], bytes((17, fn)))
                for field in ("FC03_2064", "FC04_2064", "FC03_6064", "FC04_6064", "FC03_A064"):
                    fn = int(field[2:4])
                    single = row["Firmware"] == "15.0.3.20" and field.endswith("2064")
                    packet = bytes.fromhex(row[field])
                    self.assertEqual(packet, struct.pack(">BBHH", 17, fn, 0x1234, 1 if single else 2))
                    expected = bytes((17, fn, 2, 0x56, 0x78)) if single else bytes((17, fn | 128, 2))
                    self.assertEqual(responder(packet), expected)
                for suffix, address in (("_A", 0x1234), ("_B", 0x1235)):
                    packet = bytes.fromhex(row["W60" + suffix])
                    self.assertEqual(packet, struct.pack(">BBHHBI", 17, 16, address, 2, 4, 0x56789ABC))
                    self.assertEqual(responder(packet), bytes.fromhex("119002"))
