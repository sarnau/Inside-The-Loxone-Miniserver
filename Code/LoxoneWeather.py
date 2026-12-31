#!/usr/bin/env python3
"""Local weather simulator. See LoxoneMiniserverNetworking.md for format limits."""

import argparse
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Dict, Optional
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree as ET


@dataclass(frozen=True)
class Hour:
    utc: datetime
    fields: Dict[str, Optional[float]]


# Internal field, Open-Meteo hourly variable and required unit.
VARIABLES = {
    "TT": ("temperature_2m", "°C"),
    "HI": ("apparent_temperature", "°C"),
    "FF": ("wind_speed_10m", "m/s"),
    "DD": ("wind_direction_10m", "°"),
    "FFX": ("wind_gusts_10m", "m/s"),
    "LC": ("cloud_cover_low", "%"),
    "MC": ("cloud_cover_mid", "%"),
    "HC": ("cloud_cover_high", "%"),
    "RR1H": ("precipitation", "mm"),
    "probability": ("precipitation_probability", "%"),
    "snow_cm": ("snowfall", "cm"),
    "PP0": ("pressure_msl", "hPa"),
    "RH": ("relative_humidity_2m", "%"),
    "cape": ("cape", "J/kg"),
    "code": ("weather_code", "wmo code"),
    "RAD": ("shortwave_radiation", "W/m²"),
    "TD": ("dew_point_2m", "°C"),
}

# Approximate pictograms. Leave unrecognized codes unknown.
ICONS = {0: 1, 1: 4, 2: 7, 3: 22, 45: 16, 48: 16, 51: 33, 53: 33, 55: 23,
         56: 35, 57: 35, 61: 33, 63: 23, 65: 25, 66: 35, 67: 35, 71: 34,
         73: 24, 75: 26, 77: 34, 80: 31, 81: 31, 82: 25, 85: 32, 86: 29,
         95: 27, 96: 28, 99: 30}


def download(longitude, latitude, elevation):
    params = dict(latitude=latitude, longitude=longitude, timezone="GMT", timeformat="unixtime",
                  wind_speed_unit="ms", forecast_hours=181,
                  hourly=",".join(name for name, _ in VARIABLES.values()))
    if elevation is not None:
        params["elevation"] = elevation
    url = "https://api.open-meteo.com/v1/forecast?" + urlencode(params, safe=",")
    with urlopen(url, timeout=15) as response:
        return json.load(response)


def normalize(report):
    """Align optional series by index. Never stretch a daily value over missing hours."""
    series = report["hourly"]
    units = report["hourly_units"]
    if units["time"] != "unixtime":
        raise ValueError("Expected Unix seconds")
    times = series["time"]
    if not isinstance(times, list) or not times:
        raise ValueError("Empty forecast")
    hours = []
    for i, stamp in enumerate(times[:181]):
        if type(stamp) is not int or stamp % 3600 or (i and stamp <= times[i - 1]):
            raise ValueError("Expected increasing UTC hours")
        fields = {}
        for key, (name, unit) in VARIABLES.items():
            items = series.get(name, [])
            if not isinstance(items, list) or (items and units.get(name) != unit):
                raise ValueError("Invalid series or unit for " + name)
            value = items[i] if i < len(items) else None
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                raise ValueError("Invalid value for " + name)
            fields[key] = value
        if fields["TT"] is None:
            continue
        fields["WW"] = ICONS.get(fields.pop("code"))
        snow, total = fields.pop("snow_cm"), fields["RR1H"]
        fields["fraction"] = None
        if snow is not None and total is not None:
            fields["fraction"] = min(1, max(0, snow / (0.7 * total))) if total > 0 else 0
        hours.append(Hour(datetime.fromtimestamp(stamp, timezone.utc), fields))
    if not hours:
        raise ValueError("No hours with a temperature")
    return hours


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def xml_body(hours, expiry):
    root = ET.Element("metdata_feature_collection", p="m", valid_until=expiry)
    for hour in hours:
        row = ET.SubElement(root, "metdata")
        ET.SubElement(row, "timepoint").text = hour.utc.strftime("%Y-%m-%dT%H:%M:%S")
        for key in "TT FF DD RR1H PP0 RH HI RAD WW FFX LC MC HC TD".split():
            value = hour.fields.get(key)
            if value is None:
                continue
            if key == "DD":
                value = (value + 180) % 360
            ET.SubElement(row, key).text = number(value)
    ET.indent(root)
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8") + b"\n"


STATION = "id;name;longitude;latitude;height (m.asl.);country;timezone;utc-timedifference;sunrise;sunset;"
COLUMNS = ("local date;weekday;local time;temperature(C);feeledTemperature(C);windspeed(km/h);"
           "winddirection(degr);wind gust(km/h);low clouds(%);medium clouds(%);high clouds(%);"
           "precipitation(mm);probability of Precip(%);snowFraction;sea level pressure(hPa);"
           "relative humidity(%);CAPE;picto-code;radiation (W/m2);")
CSV_KEYS = "TT HI FF DD FFX LC MC HC RR1H probability fraction PP0 RH cape WW RAD".split()


def station_body(hours, expiry, lon, lat, height):
    east, north = ("E" if lon >= 0 else "W"), ("N" if lat >= 0 else "S")
    lines = ["<mb_metadata>", STATION, COLUMNS,
             f"</mb_metadata><valid_until>{expiry}</valid_until>", "<station>",
             f";Open-Meteo;{abs(lon):.4f}°{east};{abs(lat):.4f}°{north};{height};;GMT;UTC+0.0;;;"]
    for hour in hours:
        dt = hour.utc
        day = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[dt.weekday()]
        row = [dt.strftime("%d.%m.%Y"), day, dt.strftime("%H")]
        for key in CSV_KEYS:
            value = hour.fields.get(key)
            if value is None:
                value = 0  # Gen1 Tokenize skips consecutive delimiters.
            if key in ("FF", "FFX"):
                value *= 3.6
            row.append(number(value))
        lines.append(";".join(row) + ";")
    lines.append("</station>")
    return ("\n".join(lines) + "\n").encode("utf-8")


def render(report, fmt, lon, lat, height=None):
    hours = normalize(report)
    # Synthetic validity date for local tests, unrelated to a service account.
    expiry = hours[-1].utc.date().isoformat()
    if fmt == "0":
        return "text/xml", xml_body(hours, expiry)
    if fmt in ("1", "2"):
        if height is None:
            height = float(report.get("elevation", 0))
        if not math.isfinite(height):
            raise ValueError("Invalid elevation")
        return "text/plain", station_body(hours, expiry, lon, lat, number(height))
    raise ValueError("Unknown format")


class WeatherHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # The query may contain a serial number and location.

    def do_GET(self):
        try:
            request = urlsplit(self.path)
            if request.path != "/forecast/":
                self.send_error(404)
                return
            query = parse_qs(request.query, max_num_fields=32, keep_blank_values=True)
            lon, lat = map(float, query["coord"][0].split(","))
            height = float(query["asl"][0]) if "asl" in query else None
            fmt = query.get("format", ["0"])[0]
            if (not -180 <= lon <= 180 or not -90 <= lat <= 90 or fmt not in ("0", "1", "2")
                    or (height is not None and not math.isfinite(height))):
                raise ValueError
        except (ValueError, KeyError):
            self.send_error(400, "Invalid forecast request")
            return
        try:
            report = self.server.provider(lon, lat, height)
            mime, body = render(report, fmt, lon, lat, height)
        except (OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError):
            self.send_error(502, "Forecast unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=6066)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path, help="Local Open-Meteo JSON")
    source.add_argument("--live", action="store_true", help="Send location to Open-Meteo (non-commercial)")
    args = parser.parse_args()
    provider = download
    if args.file:
        report = json.loads(args.file.read_text(encoding="utf-8"))
        normalize(report)
        provider = lambda lon, lat, height: report
    with HTTPServer((args.bind, args.port), WeatherHandler) as server:
        server.provider = provider
        print("Weather data by Open-Meteo (https://open-meteo.com/) or local fixture")
        server.serve_forever()


if __name__ == "__main__":
    main()
