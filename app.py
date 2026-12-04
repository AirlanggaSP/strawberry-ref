#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simulasi Pertumbuhan Stroberi — entry point.

Jalankan dari root proyek:
    python3 app.py
Server: http://localhost:5000

Sumber data cuaca dikendalikan .env (WEATHER_PROVIDER):
  dummy | open_meteo | openweather  — lihat .env.example & docs/arsitektur.md
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.integration.app_service import create_app  # noqa: E402
from src.integration.config import AppConfig  # noqa: E402

app = create_app(AppConfig())

if __name__ == "__main__":
    cfg = AppConfig()
    print(f"Data cuaca: provider={cfg.weather_provider} "
          f"({cfg.weather_days} hari) | charts: {cfg.chart_dir}")
    app.run(host="0.0.0.0", port=5000, debug=cfg.flask_debug)
