#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Orkestrator sumber data cuaca — hubungan API cuaca & data dummy.

Sesuai flowchart ("Muat data kondisi optimal & threshold"):
  provider = .env WEATHER_PROVIDER (dummy | open_meteo | openweather)
  - API  : weather_api.fetch_weather -> validator -> skema motor
           (co2 & dosis NPK tidak tersedia di API cuaca -> konstanta dari
            data/config/kondisi_optimal.json)
  - dummy: dummy_weather_loader (CSV sementara; co2/NPK/observasi dari CSV)
  - API gagal -> fallback otomatis ke dummy (tercatat sebagai peringatan)

Return (records, meta) dengan meta = {"sumber", "warnings", "n_hari"}.
"""
import statistics

from src.data_access import weather_api
from src.data_access.dummy_weather_loader import load_dummy_weather
from src.data_access.weather_validator import validate_weather


def _mean(vals):
    vals = [float(v) for v in vals if v is not None]
    return round(statistics.mean(vals), 2) if vals else None


def load_dummy_full(csv_path=None):
    """Dummy: validasi bagian cuaca, teruskan kolom co2/NPK/observasi."""
    raw = load_dummy_weather(csv_path)
    weather, warnings = validate_weather(raw)
    # gabungkan kembali kolom tambahan mengikuti urutan yang tervalidasi
    by_tgl = {r["tanggal"]: r for r in raw if r.get("tanggal")}
    records = []
    for w in weather:
        extra = by_tgl.get(w["tanggal"], {})
        records.append({**w,
                        "co2": extra.get("co2"),
                        "n_mg": extra.get("n_mg"),
                        "p_mg": extra.get("p_mg"),
                        "k_mg": extra.get("k_mg"),
                        "tinggi_obs": extra.get("tinggi_obs"),
                        "bobot_obs": extra.get("bobot_obs")})
    meta = {"sumber": "dummy", "warnings": warnings, "n_hari": len(records)}
    return records, meta


def load_api_full(provider, api_key, lat, lon, days, api_defaults):
    """API: cuaca nyata + konstanta CO2/NPK dari kondisi_optimal.json."""
    warnings = []
    try:
        raw = weather_api.fetch_weather(provider, api_key, lat, lon, days)
        weather, w = validate_weather(raw, target_hari=days)
        warnings.extend(w)
    except weather_api.WeatherApiError as exc:
        warnings.append(f"API cuaca gagal ({exc}) -> fallback data dummy")
        records, meta = load_dummy_full()
        meta["sumber"] = f"dummy (fallback dari {provider})"
        meta["warnings"] = warnings + meta["warnings"]
        return records, meta
    co2 = api_defaults.get("co2_ppm", 420.0)
    dose = api_defaults.get("npk_dose_mg", {"n": 63.6, "p": 22.7, "k": 46.3})
    records = [{**w, "co2": co2, "n_mg": dose["n"], "p_mg": dose["p"],
                "k_mg": dose["k"], "tinggi_obs": None, "bobot_obs": None}
               for w in weather]
    meta = {"sumber": provider, "warnings": warnings, "n_hari": len(records)}
    return records, meta


def load_weather(cfg):
    """Satu pintu: cfg = AppConfig. Return (records, meta)."""
    if cfg.weather_provider == "dummy":
        return load_dummy_full()
    return load_api_full(cfg.weather_provider, cfg.weather_api_key,
                         cfg.weather_lat, cfg.weather_lon, cfg.weather_days,
                         cfg.api_defaults)


def ringkas_data(records):
    """Ringkasan untuk /api/meta (peta slider & info data)."""
    return {
        "n_hari": len(records),
        "tanggal_mulai": records[0]["tanggal"] if records else None,
        "tanggal_akhir": records[-1]["tanggal"] if records else None,
        "suhu": [round(float(r["suhu"]), 1) for r in records],
        "peff": [round(float(r["peff"]), 1) for r in records],
        "co2": [round(float(r["co2"])) for r in records if r.get("co2")],
        "n_mg": [round(float(r["n_mg"]), 1) for r in records if r.get("n_mg")],
        "obs_tinggi": [float(r["tinggi_obs"]) if r.get("tinggi_obs") is not None
                       else None for r in records],
        "obs_bobot": [float(r["bobot_obs"]) if r.get("bobot_obs") is not None
                      else None for r in records],
    }
