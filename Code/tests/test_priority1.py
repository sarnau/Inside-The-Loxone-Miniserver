"""Offline regression tests for GitHub issues 11, 18 and 19."""
from contextlib import redirect_stderr, redirect_stdout
from functools import reduce
from io import StringIO
from operator import xor
from pathlib import Path
from http.client import HTTPConnection
from queue import Queue
import socket
from threading import Thread
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
import LoxoneMonitorServer as monitor
import analyzeLoxoneExtensionUpdates as analyzer
import unpackLoxoneExtensionUpdates as inventory


def frame(body=b'\x01hello\0', count=1, event=42):
    header = struct.pack('<HHBBHHHIIII', 0xFA1F, 28 + len(body), 0,
                         count, event, 0, 0, 0, 0, 0, 0)
    data = bytearray(header + body)
    data[4] = reduce(xor, data[5:], 0)
    return bytes(data)


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.out, self.err = StringIO(), StringIO()
        for ctx in (redirect_stdout(self.out), redirect_stderr(self.err),
                    patch.dict(monitor.strDict, clear=True)):
            ctx.__enter__()
            self.addCleanup(ctx.__exit__, None, None, None)

    def test_parameters_and_concatenation(self):
        body = (b'\x01' + 'Küche'.encode() + b'\0\x02\x02\0\xab\xcd'
                b'\x03\xff\0\0\0\x04\xc0\x00\x02\x01'
                b'\x05\x00\x11\x22\x33\x44\x55\x06\x02\0\0\0\x10')
        monitor.strDict[42] = '%s'
        monitor.parse_datagram(frame(body, 6) + frame() + b'\x1f\x1f')
        self.assertIn('Küche abcd 255 192.0.2.1 00:11:22:33:44:55 2 10', self.out.getvalue())
        self.assertEqual(len(self.out.getvalue().splitlines()), 2)
        self.assertFalse(self.err.getvalue())

    def test_truncated_parameters_do_not_hide_next_frame(self):
        for body in [b'', b'\x01missing', b'\x02\x01', b'\x02\x03\0ab',
                     b'\x03abc', b'\x04abc', b'\x05abcde', b'\x06abcd', b'\xff']:
            with self.subTest(body=body):
                self.assertEqual(monitor.parsePackage(frame(body) + frame()), frame())
        self.assertEqual(len(self.err.getvalue().splitlines()), 9)
        self.assertIn('unterminated', self.err.getvalue())
        self.assertIn('unknown parameter', self.err.getvalue())
        self.assertFalse(self.out.getvalue())

    def test_invalid_framing_stops(self):
        for data in [b'', b'\x1f', b'\x1f\xfa', b'\x1f\xfa\0', b'bad header'] + [
                b'\x1f\xfa' + struct.pack('<H', n) + bytes(24)
                for n in (0, 1, 4, 27, 29, 65535)]:
            with self.subTest(data=data):
                self.assertEqual(monitor.parsePackage(data), b'')
        monitor.parse_datagram(frame())
        self.assertIn('hello', self.out.getvalue())

    def test_checksum_count_and_diagnostic_limit(self):
        corrupt = bytearray(frame())
        corrupt[4] ^= 1
        monitor.parse_datagram(bytes(corrupt) + frame(count=2) + frame())
        self.assertEqual(self.err.getvalue().splitlines(), ['Monitor: checksum mismatch'])
        self.assertEqual(self.out.getvalue(), '2009-01-01 00:00:00.000 hello\n')

    def test_format_mismatch_and_non_text(self):
        monitor.strDict[42] = '%d'
        monitor.parse_datagram(frame(event=0xFFFF) + frame())
        self.assertIn("Event 42 ['hello']", self.out.getvalue())

    def test_busy_http_port_leaves_udp_running(self):
        with patch.object(monitor, 'HTTPServer', side_effect=OSError('busy')), \
                patch.object(monitor.socket, 'socket') as factory:
            udp = factory.return_value.__enter__.return_value
            udp.recvfrom.side_effect = [(frame(), ('127.0.0.1', 12345)), KeyboardInterrupt]
            self.assertEqual(monitor.main(['--proxy']), 0)
            udp.bind.assert_called_once_with(('127.0.0.1', 7777))
        self.assertIn('Continuing with UDP only', self.err.getvalue())
        self.assertIn('hello', self.out.getvalue())

    def test_proxy_advertises_logger_destination(self):
        with monitor.HTTPServer(('127.0.0.1', 0), monitor.Proxy) as server:
            server.destination = ('192.0.2.50', 7777)
            server.timeout = 3
            thread = Thread(target=server.handle_request, daemon=True)
            thread.start()
            client = HTTPConnection(*server.server_address, timeout=3)
            try:
                client.request('GET', '/?example')
                response = client.getresponse()
                self.assertEqual(response.status, 200)
                self.assertIn(b'<LogDest>/dev/udp/192.0.2.50/7777</LogDest>', response.read())
            finally:
                client.close()
                thread.join(timeout=4)

    def test_language_file_and_surplus_values(self):
        with tempfile.TemporaryDirectory(dir=CODE) as directory:
            path = Path(directory) / 'ENG.xml'
            path.write_text('<String IDV="42" Text="Reading %d"/>')
            monitor.load_strings(path)
            monitor.parse_datagram(frame(b'\x03\x07\0\0\0\x01extra\0', count=2))
            self.assertIn('Reading 7 extra', self.out.getvalue())

    def test_udp_loopback(self):
        # Wait for the process to confirm its bind before sending any packets.
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        with tempfile.TemporaryDirectory(dir=CODE) as directory:
            with subprocess.Popen([sys.executable, '-B', str(CODE / 'LoxoneMonitorServer.py'),
                                   '--port', str(port)], cwd=directory,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                output = Queue()

                def read_lines():
                    for line in proc.stdout:
                        output.put(line)

                reader = Thread(target=read_lines, daemon=True)
                reader.start()
                try:
                    self.assertIn(b'Listening on UDP', output.get(timeout=5))
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                        for packet in [frame(b'\x01missing'), frame()]:
                            sender.sendto(packet, ('127.0.0.1', port))
                    self.assertEqual(output.get(timeout=5), b'2009-01-01 00:00:00.000 hello\n')
                finally:
                    proc.terminate()
                    proc.wait(timeout=5)
                    reader.join(timeout=5)
                    errors = proc.stderr.read()
                self.assertIn(b'unterminated string', errors)


def image(product=0x33, reset=0x08001293):
    data = bytearray(512)
    struct.pack_into('<II', data, 0, 0x2000C028, reset)
    struct.pack_into('<5I', data, 448, 0xfeedbeef, 0, 128, 13011006, product)
    struct.pack_into('<I', data, 452, analyzer.stm32_crc32(data[456:]))
    return bytes(data)


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=CODE)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.update = self.root / 'update'
        self.update.mkdir()

    def run_cli(self, path):
        return subprocess.run([sys.executable, '-B', str(CODE / 'analyzeLoxoneExtensionUpdates.py'),
                               str(path)], text=True, capture_output=True, timeout=10)

    def test_input_forms_and_filenames(self):
        for name in ['10031127_1WireExtension_V2', '10031127_abc', 'malformed',
                     '10031127_odd.name', '14040925_60EC75FA33507CF271445B01D4455763B952D01EB7562DEB8DD7C2E4BFADF399']:
            (self.update / (name + '.upd')).write_bytes(image())
        a, b = self.run_cli(self.root), self.run_cli(self.update)
        self.assertEqual((a.returncode, b.returncode), (0, 0), a.stderr + b.stderr)
        self.assertEqual(a.stdout, b.stdout)
        self.assertEqual(len(a.stdout.splitlines()), 5)
        self.assertIn('Version:13.1.10.6', a.stdout)
        self.assertIn('Shading Actuator Air V2', a.stdout)

    def test_family_and_unknown_ids(self):
        for product, reset, category in [(0x33, 0x08001293, 'Air'), (0x8033, 0x08001293, 'Tree'),
                                         (0x33, 0x08000801, 'NAT'), (0x5678, 0x08001293, 'Unknown')]:
            info = inventory.firmware_info(image(product, reset))
            self.assertEqual(info['category'], category)
            self.assertEqual('Shading Actuator Air V2' in info['device_name'], category == 'Air')
        (self.update / 'unknown.upd').write_bytes(image(0x5678))
        result = self.run_cli(self.root)
        self.assertIn('0x00005678', result.stdout)
        self.assertNotIn('treeDev', result.stdout)

    def test_invalid_files_and_later_valid_image(self):
        for name, data in [('a', b''), ('b', bytes(512)),
                           ('c', struct.pack('<I', 0xc2c101ac) + b'\xff' * 508),
                           ('d', image()[:-4])]:
            (self.update / (name + '.upd')).write_bytes(data)
        (self.update / 'z.upd').write_bytes(image())
        result = self.run_cli(self.update)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 4)
        self.assertIn('z.upd', result.stdout)

    def test_legacy_and_zero_checksum(self):
        data = bytearray(512)
        struct.pack_into('<I', data, 4, 0x1001)
        struct.pack_into('<4I', data, 28, 0xfeedbeef, 1, 128, 128)
        (self.update / 'legacy.upd').write_bytes(data)
        result = self.run_cli(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn('ChecksumError:0x00000000', result.stdout)

    def test_empty_directory(self):
        self.assertEqual(self.run_cli(self.root).returncode, 2)


if __name__ == '__main__':
    unittest.main()
