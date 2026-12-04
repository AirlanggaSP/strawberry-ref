#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Loader data cuaca dummy — baca data/dummy/cuaca_harian.csv (sementara).

CSV dummy memuat: hari_ke, tanggal (dd/mm/yyyy), suhu_rata_c,
kelembapan_rata_persen, co2_ppm, hujan_pEff_mm (sudah = rata-rata dua sensor
hujan, keputusan user), penyinaran_jam, pupuk_n/p/k_mg, tinggi_obs_cm,
bobot_obs_g (kolom observasi hanya ada di mode dummy — dipakai fitur
validasi sim vs observasi).
"""
import csv
from datetime import datetime
from pathlib import Path

DUMMY_CSV = Path(__file__).resolve().parents[2] / "data" / "dummy" / "cuaca_harian.csv"

KOLOM_WAJIB = ["tanggal", "suhu_rata_c", "kelembapan_rata_persen",
               "hujan_peff_mm", "penyinaran_jam"]


def _opt_float(v):
    """Konversi opsional -> float | None (kolom co2, pupuk, observasi)."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_dummy_weather(csv_path=None):
    """Baca CSV dummy -> list dict harian (skema motor + kolom tambahan).

    Kolom opsional (co2, pupuk, observasi) diteruskan bila ada."""
    path = Path(csv_path) if csv_path else DUMMY_CSV
    if not path.exists():
        raise FileNotFoundError(f"CSV dummy tidak ditemukan: {path}")
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        header = [h.strip().lower() for h in reader.fieldnames or []]
        hilang = [k for k in KOLOM_WAJIB if k not in header]
        if hilang:
            raise ValueError(f"Kolom wajib CSV hilang: {hilang}")
        for r in reader:
            r = {k.strip().lower(): v for k, v in r.items()}
            try:
                tgl = datetime.strptime(r["tanggal"].strip(), "%d/%m/%Y")
            except (KeyError, ValueError):
                tgl = None
            rec = {
                "tanggal": tgl.date().isoformat() if tgl else r["tanggal"].strip(),
                "suhu": r.get("suhu_rata_c"),
                "rh": r.get("kelembapan_rata_persen"),
                "peff": r.get("hujan_peff_mm") or r.get("hujan_pEff_mm"),
                "n_jam": r.get("penyinaran_jam"),
                # kolom tambahan khusus dummy (float | None)
                "co2": _opt_float(r.get("co2_ppm")),
                "n_mg": _opt_float(r.get("pupuk_n_mg")),
                "p_mg": _opt_float(r.get("pupuk_p_mg")),
                "k_mg": _opt_float(r.get("pupuk_k_mg")),
                "tinggi_obs": _opt_float(r.get("tinggi_obs_cm")),
                "bobot_obs": _opt_float(r.get("bobot_obs_g")),
            }
            rows.append(rec)
    return rows
