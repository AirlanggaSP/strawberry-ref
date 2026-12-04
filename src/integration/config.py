#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Konfigurasi aplikasi — muat .env (tanpa dependensi python-dotenv) dan
data/config/kondisi_optimal.json.

Urutan prioritas: environment proses > file .env > nilai default.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / ".env"
KONDISI_FILE = ROOT / "data" / "config" / "kondisi_optimal.json"

DEFAULT_ENV = {
    "WEATHER_PROVIDER": "dummy",
    "WEATHER_API_KEY": "",
    "WEATHER_LAT": "-6.82",
    "WEATHER_LON": "107.63",
    "WEATHER_DAYS": "60",
    "FLASK_DEBUG": "false",
}


def _parse_env_file(path):
    """Parser .env minimal: baris KEY=VALUE, abaikan komentar & kosong."""
    hasil = {}
    if not path.exists():
        return hasil
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        hasil[k.strip()] = v.strip()
    return hasil


class AppConfig:
    """Konfigurasi terpusat: cuaca (env), kondisi optimal (json), path."""

    def __init__(self, env_file=None, kondisi_file=None):
        self.root = ROOT
        env = {**DEFAULT_ENV, **_parse_env_file(env_file or ENV_FILE),
               **{k: v for k, v in os.environ.items() if k in DEFAULT_ENV}}
        self.weather_provider = env["WEATHER_PROVIDER"].lower().strip()
        self.weather_api_key = env["WEATHER_API_KEY"]
        self.weather_lat = float(env["WEATHER_LAT"])
        self.weather_lon = float(env["WEATHER_LON"])
        self.weather_days = int(float(env["WEATHER_DAYS"]))
        self.flask_debug = env["FLASK_DEBUG"].lower() in ("1", "true", "yes")

        kondisi = json.loads((kondisi_file or KONDISI_FILE).read_text(
            encoding="utf-8"))
        self.slider_range = kondisi["slider_range"]
        self.safe_bounds = kondisi["safe_bounds"]
        self.optimal = kondisi["optimal"]
        self.api_defaults = kondisi.get("api_mode_defaults", {})
        self.debounce_detik = float(kondisi.get("debounce_detik", 5))

        self.static_dir = self.root / "static"
        self.chart_dir = self.static_dir / "charts"
        self.chart_dir.mkdir(parents=True, exist_ok=True)
        self.dummy_csv = self.root / "data" / "dummy" / "cuaca_harian.csv"

    def meta_json(self):
        """Ringkasan konfigurasi utk /api/meta (tanpa rahasia)."""
        return {
            "weather_provider": self.weather_provider,
            "lat": self.weather_lat, "lon": self.weather_lon,
            "days": self.weather_days,
        }
