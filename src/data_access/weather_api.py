#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Klien API cuaca — data cuaca nyata dari internet (configurasi via .env).

Dukungan penyedia:
  - open_meteo  : arsip historis Open-Meteo (gratis, tanpa API key).
  - openweather : OpenWeatherMap (butuh WEATHER_API_KEY di .env).

Semua fungsi mengembalikan list dict harian dengan skema:
  {"tanggal": "YYYY-MM-DD", "suhu": C, "rh": %, "peff": mm, "n_jam": jam}
Melempar WeatherApiError bila gagal (jaringan/API) — loader yang memutuskan
fallback ke data dummy.
"""
import json
import urllib.request
import urllib.error
from datetime import date, timedelta

USER_AGENT = "strawberry-simulation/2.0 (tugas-kuliah-dasarpemrograman)"


class WeatherApiError(Exception):
    """Gagal memanggil API cuaca."""


def _http_get_json(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
            json.JSONDecodeError, OSError) as exc:
        raise WeatherApiError(f"HTTP gagal: {exc}") from exc


# ---------------------------------------------------------------------------
# Open-Meteo (arsip historis, gratis)
# ---------------------------------------------------------------------------
def fetch_open_meteo(lat, lon, days):
    """Ambil `days` hari terakhir dari arsip Open-Meteo."""
    end = date.today()
    start = end - timedelta(days=days - 1)
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={start.isoformat()}&end_date={end.isoformat()}"
        "&daily=temperature_2m_mean,relative_humidity_2m_mean,"
        "precipitation_sum,sunshine_duration&timezone=auto"
    )
    data = _http_get_json(url)
    daily = data.get("daily") or {}
    times = daily.get("time") or []
    if not times:
        raise WeatherApiError("Open-Meteo mengembalikan data kosong")
    rows = []
    for i, tgl in enumerate(times):
        def _val(key):
            vals = daily.get(key) or []
            return vals[i] if i < len(vals) else None
        sun_s = _val("sunshine_duration")
        rows.append({
            "tanggal": tgl,
            "suhu": _val("temperature_2m_mean"),
            "rh": _val("relative_humidity_2m_mean"),
            "peff": _val("precipitation_sum") or 0.0,
            # detik -> jam
            "n_jam": round(sun_s / 3600.0, 2) if sun_s is not None else None,
        })
    return rows


# ---------------------------------------------------------------------------
# OpenWeatherMap (butuh API key di .env)
# ---------------------------------------------------------------------------
def fetch_openweather(api_key, lat, lon, days):
    """One Call 3.0 (history) — pakai data harian `days` hari terakhir."""
    from datetime import datetime, timezone
    if not api_key:
        raise WeatherApiError("WEATHER_API_KEY kosong (butuh untuk openweather)")
    end_ts = int(datetime.now(timezone.utc).timestamp())
    start_ts = int((datetime.now(timezone.utc)
                    - timedelta(days=days - 1)).timestamp())
    url = (
        "https://api.openweathermap.org/data/3.0/onecall/timemachine"
        f"?lat={lat}&lon={lon}&start={start_ts}&end={end_ts}"
        f"&units=metric&appid={api_key}"
    )
    data = _http_get_json(url)
    rows = []
    for item in data.get("data", []):
        rows.append({
            "tanggal": date.fromtimestamp(item["dt"]).isoformat(),
            "suhu": item.get("temp"),
            "rh": item.get("humidity"),
            "peff": (item.get("rain") or {}).get("1d", 0.0),
            # OWM tidak menyediakan lama penyinaran -> None (validator mengisi)
            "n_jam": None,
        })
    if not rows:
        raise WeatherApiError("OpenWeatherMap mengembalikan data kosong")
    return rows


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------
def fetch_weather(provider, api_key, lat, lon, days):
    """Panggil penyedia sesuai konfigurasi. Return list dict harian."""
    if provider == "open_meteo":
        return fetch_open_meteo(lat, lon, days)
    if provider == "openweather":
        return fetch_openweather(api_key, lat, lon, days)
    raise WeatherApiError(f"Penyedia API tidak dikenal: {provider}")
