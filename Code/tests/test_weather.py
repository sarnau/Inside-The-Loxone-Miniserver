"""Offline comparisons with the complete synthetic HTTP examples."""

import csv
from datetime import datetime, timezone
from http.client import HTTPConnection
import json
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
import LoxoneWeather as weather

FIXTURES = CODE / "tests" / "fixtures" / "weather"


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((FIXTURES / "synthetic.json").read_text(encoding="utf-8"))

    def render(self, fmt):
        return weather.render(self.data, fmt, 13.41, 52.52)[1]

    def test_complete_replies(self):
        for fmt, name in (("0", "xml"), ("1", "station"), ("2", "station")):
            head, body = (FIXTURES / (name + ".http")).read_bytes().split(b"\r\n\r\n", 1)
            self.assertIn(f"Content-Length: {len(body)}".encode(), head.split(b"\r\n"))
            self.assertEqual(self.render(fmt), body)
        xml = ET.fromstring(self.render("0"))
        self.assertEqual(xml.tag, "metdata_feature_collection")
        self.assertEqual(len(xml), 181)
        self.assertEqual(xml[-1].findtext("timepoint"), "2026-11-01T12:00:00")
        rows = self.render("1").decode().splitlines()[6:-1]
        self.assertEqual(len(rows), 181)
        for node, row in zip(xml, rows):
            cols = row.split(";")
            self.assertEqual(cols[-1], "")
            self.assertEqual(len(cols), 20)
            self.assertTrue(all(cols[:-1]))
            self.assertEqual(float(cols[5]), round(float(node.findtext("FF")) * 3.6, 4))
            self.assertEqual(float(cols[6]), (float(node.findtext("DD")) + 180) % 360)
            self.assertEqual(float(cols[11]), float(node.findtext("RR1H", "0")))
            self.assertEqual(cols[17], node.findtext("WW"))

    def test_rain(self):
        hours = weather.normalize(self.data)
        self.assertEqual([h.fields["RR1H"] for h in hours[:3]], [None, 0, 1.5])
        xml = ET.fromstring(self.render("0"))
        self.assertEqual([node.findtext("RR1H") for node in xml[:3]], [None, "0", "1.5"])
        rows = self.render("1").decode().splitlines()
        self.assertEqual(rows[6].split(";")[11:15], ["0", "72", "0", "1012"])
        self.assertEqual(rows[8].split(";")[11:15], ["1.5", "95", "0", "1012"])

    def test_partial_series_and_units(self):
        hourly = self.data["hourly"]
        hourly["time"] = hourly["time"][:4]
        hourly["temperature_2m"][1] = None
        hourly["precipitation"] = [2]
        del hourly["wind_gusts_10m"]
        xml = ET.fromstring(self.render("0"))
        self.assertEqual(len(xml), 3)
        self.assertIsNone(xml[0].find("FFX"))
        self.assertIsNone(xml[1].find("RR1H"))
        self.assertTrue(xml[1].findtext("timepoint").endswith("T02:00:00"))
        self.assertEqual(self.render("1").decode().splitlines()[6].split(";")[7], "0")
        self.data["hourly_units"]["wind_speed_10m"] = "km/h"
        with self.assertRaises(ValueError):
            self.render("1")

    def test_dst_folds_and_gaps(self):
        for month, day, local in [(3, 29, [1, 3]), (10, 25, [2, 2])]:
            start = int(datetime(2026, month, day, tzinfo=timezone.utc).timestamp())
            self.data["hourly"]["time"] = [start, start + 3600]
            hours = weather.normalize(self.data)
            self.assertEqual([h.utc.astimezone(ZoneInfo("Europe/Berlin")).hour for h in hours], local)
            self.assertEqual([r.split(";")[2] for r in self.render("1").decode().splitlines()[6:-1]],
                             ["00", "01"])
            self.assertEqual([r.findtext("timepoint")[11:13] for r in ET.fromstring(self.render("0"))],
                             ["00", "01"])

    def test_live_request_parameters(self):
        with patch.object(weather, "urlopen") as fetch:
            fetch.return_value.__enter__.return_value.read.return_value = b"{}"
            weather.download(13.41, 52.52, 38)
        query = parse_qs(urlsplit(fetch.call_args.args[0]).query)
        self.assertEqual(query["latitude"], ["52.52"])
        self.assertEqual(query["longitude"], ["13.41"])
        self.assertEqual(query["forecast_hours"], ["181"])
        self.assertEqual(query["wind_speed_unit"], ["ms"])
        self.assertNotIn("user", query)

    def test_http(self):
        with weather.HTTPServer(("127.0.0.1", 0), weather.WeatherHandler) as server:
            server.provider = lambda lon, lat, height: self.data
            for query, status in [("coord=1,2&format=0", 200), ("coord=1,2&format=2&new_api=1", 200),
                                  ("coord=1,999", 400), ("coord=NaN,2", 400), ("format=1", 400),
                                  ("coord=1,2&format=9", 400), ("coord=1,2", 502)]:
                if status == 502:
                    self.data["hourly"]["time"] = []
                server.timeout = 3
                thread = threading.Thread(target=server.handle_request)
                thread.start()
                client = HTTPConnection(*server.server_address, timeout=3)
                try:
                    client.request("GET", "/forecast/?" + query)
                    response = client.getresponse()
                    self.assertEqual(response.status, status)
                    self.assertEqual(len(response.read()), int(response.getheader("Content-Length")))
                finally:
                    client.close()
                    thread.join()

    def test_gen1_results(self):
        with (CODE.parent / "csv" / "WeatherServiceGen1.csv").open() as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 21)
        for row in rows:
            self.assertEqual([row[k] for k in ("Missing", "Zero", "Three", "Cursor")],
                             ["0.0", "0.0", "3.0", "4"])
            self.assertEqual(row["Columns"], "20" if row["CSVColumn20"] else "19")
